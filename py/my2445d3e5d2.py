# -*- coding: utf-8 -*-
# ==================== 本站内置成品源 ====================
# 归属：本项目内置成品源（用户提供的 独播库 源码），已纳入本站托管。
#       静态地址 /my/my2445d3e5d2.py?sharecode=... 不变，订阅端刷新即生效。
# 站点/名称：独播库
# 说明：独播库 完整 TVBox/FongMi 站源（4 分类实测 60 条）；采集/解析逻辑沿用原源、本站仅托管与分发。上游改版失效时改对应接口常量。
# 体检：2026-12-13 实测通过（homeContent + categoryContent 均能出数据）。
# ======================================================
import base64
import gzip
import hashlib
import hmac
import json
import os
import re
import secrets
import socket
import ssl
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
import zlib

try:
    from base.spider import Spider as _BaseSpider
except Exception:
    _BaseSpider = object

UA_WEB = ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
          '(KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36')
UA_ANDROID = ('Mozilla/5.0 (Linux; Android 13; SM-S9080) AppleWebKit/537.36 '
              '(KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36')

NL = '\n'
_SEP = '\x1f'


# ============================================================================
# 基础工具
# ============================================================================

def text(value):
    return '' if value is None else str(value).strip()


def as_list(value):
    return value if isinstance(value, list) else []


def as_dict(value):
    return value if isinstance(value, dict) else {}


def loads(value):
    """宽松 JSON 解析：容忍前后缀、非 JSON 内容。"""
    try:
        if not value:
            return {}
        if isinstance(value, (bytes, bytearray)):
            value = value.decode('utf-8', 'replace')
        value = str(value).strip()
        if value[:1] not in ('{', '['):
            m = re.search(r'[\{\[].*[\}\]]', value, re.S)
            if not m:
                return {}
            value = m.group(0)
        return json.loads(value)
    except Exception:
        return {}


def page_of(value):
    m = re.match(r'\s*[+-]?\d+', '' if value is None else str(value))
    n = int(m.group(0)) if m else 0
    return max(1, n) if n else 1


def clean_name(value):
    """线路/标题清洗：去掉 $ # | 以及多余空白，避免破坏 TVBox 分隔符。"""
    s = text(value)
    for ch in ('$', '#', '$$$', '|'):
        s = s.replace(ch, ' ')
    return re.sub(r'\s+', ' ', s).strip()


def norm_title(value):
    s = text(value).lower()
    s = re.sub(r'[\s\-_:：·,，.。!！?？"“”\'’()（）\[\]【】]+', '', s)
    s = re.sub(r'(第[一二三四五六七八九十\d]+季|season\s*\d+|s\d{1,2})$', '', s)
    return s


def sim(a, b):
    """标题相似度（0~1），够用即可：完全一致/包含/字符级 Jaccard。"""
    x, y = norm_title(a), norm_title(b)
    if not x or not y:
        return 0.0
    if x == y:
        return 1.0
    if x in y or y in x:
        return 0.82
    sx, sy = set(x), set(y)
    inter = len(sx & sy)
    if not inter:
        return 0.0
    return inter / float(len(sx | sy))


def best_match(title, items, floor=0.62):
    best, score = None, 0.0
    for it in as_list(items):
        if not isinstance(it, dict):
            continue
        s = sim(title, it.get('vod_name') or it.get('name') or '')
        if s > score:
            best, score = it, s
    return best if score >= floor else None


_SEASON_SIMPLE = re.compile(
    r'(第[一二三四五六七八九十\d]+季|season\s*\d+|s\d{1,2})', re.I)
_QUALITY_NOISE = re.compile(
    r'(4k|8k|2160p?|1080p?|720p?|uhd|hdr\d*|蓝光|高清|超清|'
    r'国语|粤语|中字|字幕|完整版|未删减|合集|正片|bd|hd|dvd|web|remux)', re.I)


def strict_match(title, items):
    """详情页跨源补线路：只认「同一部片」，禁止片名包含式扩展匹配。

    旧 best_match 把「熊出没」⊂「熊出没之雪岭熊风」判成 0.82 分，
    于是剧集《熊出没》详情里挂进了电影版线路。这里要求核心片名完全
    一致，只允许剥掉画质/版本/年份后缀；季数标记不同一律不匹配。
    """
    import difflib

    def core(s):
        t = norm_title(str(s or ''))
        t = re.sub(r'[（(][^）)]*[）)]', '', t)
        t = _QUALITY_NOISE.sub('', t)
        t = re.sub(r'(19|20)\d{2}$', '', t)
        t = re.sub(r'第[一二三四五六七八九十\d]+[季部篇]$', '', t)
        return t.strip()

    want = core(title)
    if not want:
        return None
    wm = _SEASON_SIMPLE.search(str(title or ''))
    wtag = wm.group(0).lower() if wm else ''
    exact, near = [], []
    for it in as_list(items):
        if not isinstance(it, dict):
            continue
        name = str(it.get('vod_name') or it.get('name') or '')
        cm = _SEASON_SIMPLE.search(name)
        ctag = cm.group(0).lower() if cm else ''
        if wtag and ctag and wtag != ctag:
            continue
        got = core(name)
        if not got:
            continue
        if got == want:
            exact.append(it)
        elif (abs(len(got) - len(want)) <= 2
              and difflib.SequenceMatcher(None, got, want).ratio() >= 0.97):
            near.append(it)
    return (exact or near or [None])[0]


# ============================================================================
# 缓存
# ============================================================================

_CACHE = {}
_CACHE_LOCK = threading.Lock()
_TITLE_MEMO = {}          # vod_id -> 片名：个别源详情只回数字 id，补线路要靠它
_DETAIL_MEMO = {}         # 详情 id -> (时间, [(线路名, [(集名, 播放码)])])


def _memo_detail(cid, lines):
    """记住本次详情拼出的全部线路，播放失败时用它同集换源。"""
    if not cid or not lines:
        return
    now = time.time()
    if len(_DETAIL_MEMO) > 200:
        for k in [k for k, v in list(_DETAIL_MEMO.items())
                  if now - v[0] > 1800]:
            _DETAIL_MEMO.pop(k, None)
        if len(_DETAIL_MEMO) > 200:
            _DETAIL_MEMO.clear()
    _DETAIL_MEMO[str(cid)] = (now, lines)


def _unpack_lines(vod):
    """把 _pack 后的 vod_play_from/url 反解成 [(线路名, [(集名, 播放码)])]。"""
    froms = str(vod.get('vod_play_from') or '').split('$$$')
    urls = str(vod.get('vod_play_url') or '').split('$$$')
    out = []
    for i, name in enumerate(froms):
        name = str(name or '').strip()
        if not name:
            continue
        seg = urls[i] if i < len(urls) else ''
        eps = []
        for part in str(seg).split('#'):
            part = part.strip()
            if not part:
                continue
            nm, sep, pid = part.partition('$')
            if not sep:
                nm, pid = '', part
            eps.append((nm, pid))
        if eps:
            out.append((name, eps))
    return out


def _memo_title(code, name):
    """记下列表/搜索里看到的真实片名，供详情缺片名时兜底。"""
    t = str(name or '').strip()
    if not code or len(t) < 2 or t.isdigit():
        return
    if len(_TITLE_MEMO) > 4000:
        _TITLE_MEMO.clear()
    _TITLE_MEMO[str(code)] = t


def cache_get(key):
    with _CACHE_LOCK:
        hit = _CACHE.get(key)
        if not hit:
            return None
        if hit[0] < time.time():
            _CACHE.pop(key, None)
            return None
        return hit[1]


def cache_put(key, value, ttl):
    with _CACHE_LOCK:
        if len(_CACHE) > 800:
            now = time.time()
            dead = [k for k, v in _CACHE.items() if v[0] < now]
            for k in dead[:300]:
                _CACHE.pop(k, None)
            if len(_CACHE) > 1000:
                _CACHE.clear()
        _CACHE[key] = (time.time() + ttl, value)


# ============================================================================
# HTTP（统一层：gzip、连接复用靠 keep-alive 由 urllib 自行管理、瞬时错误重试）
# ============================================================================

_CTX = [None, False]


def ssl_ctx():
    if _CTX[1] is False:
        try:
            c = ssl.create_default_context()
            c.check_hostname = False
            c.verify_mode = ssl.CERT_NONE
            _CTX[0] = c
        except Exception:
            _CTX[0] = None
        _CTX[1] = True
    return _CTX[0]


def http(url, method='GET', headers=None, data=None, timeout=8.0,
         retries=2, backoff=0.35):
    """返回 (status, body_bytes)。网络/瞬时错误自动重试，绝不抛异常。"""
    url = safe_url(url)
    hdr = {'User-Agent': UA_WEB, 'Accept': '*/*', 'Accept-Encoding': 'gzip'}
    if headers:
        hdr.update(headers)
    tries = max(1, int(retries))
    last = (0, b'')
    for i in range(tries):
        if i:
            time.sleep(backoff * i)
        try:
            req = urllib.request.Request(url, data=data, headers=hdr, method=method)
            kw = {'timeout': timeout}
            ctx = ssl_ctx()
            if ctx is not None:
                kw['context'] = ctx
            with urllib.request.urlopen(req, **kw) as rsp:
                body = rsp.read()
                enc = (rsp.headers.get('Content-Encoding') or '').lower()
                if 'gzip' in enc:
                    try:
                        body = gzip.decompress(body)
                    except Exception:
                        pass
                elif 'deflate' in enc:
                    try:
                        body = zlib.decompress(body)
                    except Exception:
                        try:
                            body = zlib.decompress(body, -zlib.MAX_WBITS)
                        except Exception:
                            pass
                status = rsp.getcode()
                if status in (429, 500, 502, 503, 504) and i < tries - 1:
                    last = (status, body)
                    continue
                return (status, body)
        except urllib.error.HTTPError as exc:
            try:
                body = exc.read()
            except Exception:
                body = b''
            last = (exc.code, body)
            if exc.code in (429, 500, 502, 503, 504) and i < tries - 1:
                continue
            return last
        except (socket.timeout, ssl.SSLError, urllib.error.URLError, OSError):
            last = (0, b'')
            continue
        except Exception:
            last = (0, b'')
            continue
    return last


def http_text(url, method='GET', headers=None, data=None, timeout=8.0,
              retries=2, charset='utf-8'):
    st, body = http(url, method, headers, data, timeout, retries)
    if not body:
        return st, ''
    try:
        return st, body.decode(charset, 'replace')
    except Exception:
        return st, body.decode('utf-8', 'replace')


def http_json(url, method='GET', headers=None, data=None, timeout=8.0, retries=2):
    st, txt = http_text(url, method, headers, data, timeout, retries)
    if not txt:
        return {}
    return loads(txt)


def http_cached(key, ttl, fn):
    hit = cache_get(key)
    if hit is not None:
        return hit
    value = fn()
    if value:
        cache_put(key, value, ttl)
    return value


def is_url(value):
    try:
        p = urllib.parse.urlparse(text(value))
        return p.scheme in ('http', 'https') and bool(p.netloc)
    except Exception:
        return False


_URL_SAFE = ":/?#[]@!$&'()*+,;=%~"


def safe_url(value):
    """urllib 不接受 URL 里的非 ASCII（中文文件名很常见）→ 百分号编码掉。"""
    u = text(value).strip()
    try:
        u.encode('ascii')
        return u
    except Exception:
        try:
            return urllib.parse.quote(u, safe=_URL_SAFE)
        except Exception:
            return u


_STREAM_RE = re.compile(r'\.(?:m3u8|mpd)$', re.I)
_MEDIA_RE = re.compile(r'\.(?:mp4|m3u8|mpd|flv|avi|mkv|ts|mov|wmv|webm|m4v)$', re.I)


def is_stream_url(url):
    if not is_url(url):
        return False
    return bool(_STREAM_RE.search(urllib.parse.urlparse(text(url)).path))


def is_media_url(url):
    if not is_url(url):
        return False
    return bool(_MEDIA_RE.search(urllib.parse.urlparse(text(url)).path))


# ============================================================================

# ============================================================================
# 独播库 (Dbku) —— TVBox / FongMi Python 站源
# 接口: https://api.dbokutv.com  +  sign/token/ssid 动态签名
# 还原自 csp_Dbku (spider.jar)，2026-12-12 实测可用
# ============================================================================

import random as _random

_DBKU_HOST = 'https://api.dbokutv.com'
_DBKU_RND = 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789'
_DBKU_HDR = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)',
    'Connection': 'Keep-Alive',
    'Referer': 'https://www.dbku.tv/',
}
_DBKU_PLAY_HDR = {
    'User-Agent': ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
                   '(KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36'),
    'Accept-Encoding': 'gzip, deflate',
    'origin': 'https://w.duboku.io',
    'referer': 'https://w.duboku.io/',
}
_DBKU_CLASSES = [('1', '电影'), ('2', '电视剧'), ('3', '综艺'), ('4', '动漫')]

# 分类筛选项（还原自反编译常量）
_DBKU_FILTER_COMMON_YEAR = '全部|,2026|2026,2025|2025,2024|2024,2023|2023,2022|2022,2021|2021,2020|2020,更早|更早'
_DBKU_FILTER_AREA_1 = '全部|,大陆|大陆,香港|香港,台湾|台湾,韩国|韩国,日本|日本,欧美|欧美,泰国|泰国'
_DBKU_FILTER_AREA_2 = '全部|,大陆|大陆,香港|香港,台湾|台湾,韩国|韩国,日本|日本,新加坡|新加坡,泰国|泰国'
_DBKU_FILTER_AREA_3 = '全部|,大陆|大陆,香港|香港,台湾|台湾,韩国|韩国,日本|日本,欧美|欧美'
_DBKU_FILTER_AREA_4 = '全部|,大陆|大陆,日本|日本,欧美|欧美,韩国|韩国'
_DBKU_FILTER_TYPE_1 = ('全部|,喜剧|喜剧,爱情|爱情,动作|动作,科幻|科幻,悬疑|悬疑,惊悚|惊悚,恐怖|恐怖,战争|战争,crime|犯罪,纪录片|纪录片,剧情|剧情,歌舞|歌舞,家庭|家庭,历史|历史,奇幻|奇幻,冒险|冒险,传记|传记,动画|动画,短片|短片').replace('crime|犯罪', '犯罪|犯罪')
_DBKU_FILTER_TYPE_2 = '全部|,悬疑|悬疑,武侠|武侠,科幻|科幻,都市|都市,爱情|爱情,古装|古装,战争|战争,青春|青春,偶像|偶像,喜剧|喜剧,家庭|家庭,奇幻|奇幻,剧情|剧情,乡村|乡村,年代|年代,警匪|警匪,谍战|谍战,历险|历险,罪案|罪案,宫廷|宫廷,经典|经典,动作|动作,惊悚|惊悚,历史|历史,穿越|穿越,同性|同性'
_DBKU_FILTER_LANG_1 = '全部|,国语|国语,粤语|粤语,英语|英语,韩语|韩语,日语|日语,泰语|泰语'
_DBKU_FILTER_LANG_2 = '全部|,国语|国语,粤语|粤语,韩语|韩语,泰语|泰语,日语|日语'
_DBKU_FILTER_ORDER = '全部|,最新|1,最热|2,评分|3'


def _dbku_rand(n):
    return ''.join(_random.choice(_DBKU_RND) for _ in range(n))


def _dbku_interleave(a, b):
    m = max(len(a), len(b))
    return ''.join((a[i] if i < len(a) else '') + (b[i] if i < len(b) else '')
                   for i in range(m))


def _dbku_sign(url):
    """还原签名: ssid = base64url(interleave(str(j)+str(j2), ts)).replace('=','.')"""
    r = _random.randint(0, 800000000)
    j = 100000000 + r
    j2 = 900000000 - r
    ts = str(int(time.time()))
    raw = _dbku_interleave(str(j) + str(j2), ts)
    ssid = base64.b64encode(raw.encode('utf-8')).decode('ascii').replace('=', '.')
    return (url + '?sign=' + _dbku_rand(60) +
            '&token=' + _dbku_rand(38) + '&ssid=' + ssid)


def _dbku_get(path_or_url, headers=None, timeout=15):
    """path 形如 /home 或完整 URL；自动加签名。"""
    if str(path_or_url).startswith('http'):
        url = path_or_url
    else:
        url = _DBKU_HOST + path_or_url
    signed = _dbku_sign(url)
    st, txt = http_text(signed, headers=headers or _DBKU_HDR, timeout=timeout)
    return txt


def _dbku_decode(s):
    """还原 decode(): 每10字符反转拼接, '.'->'=', base64 解码。"""
    s = text(s).strip('"\'')
    if not s or s == 'null':
        return ''
    try:
        sb = ''.join(s[i:i + 10][::-1] for i in range(0, len(s), 10))
        sb = sb.replace('.', '=')
        sb += '=' * ((4 - len(sb) % 4) % 4)
        return base64.b64decode(sb).decode('utf-8', 'replace')
    except Exception:
        return ''


def _dbku_filter_values(spec):
    out = []
    for part in text(spec).split(','):
        if not part:
            continue
        n, _, v = part.partition('|')
        out.append({'n': n, 'v': v})
    return out


def _dbku_filters():
    def grp(key, name, spec):
        return {'key': key, 'name': name, 'init': '',
                'values': _dbku_filter_values(spec)}
    common = [
        grp('area', '地区', _DBKU_FILTER_AREA_1),
        grp('order', '排序', _DBKU_FILTER_ORDER),
        grp('class', '剧情', _DBKU_FILTER_TYPE_1),
        grp('lang', '语言', _DBKU_FILTER_LANG_1),
        grp('year', '年份', _DBKU_FILTER_COMMON_YEAR),
    ]
    common2 = [
        grp('area', '地区', _DBKU_FILTER_AREA_2),
        grp('order', '排序', _DBKU_FILTER_ORDER),
        grp('class', '剧情', _DBKU_FILTER_TYPE_2),
        grp('lang', '语言', _DBKU_FILTER_LANG_2),
        grp('year', '年份', _DBKU_FILTER_COMMON_YEAR),
    ]
    simple3 = [
        grp('area', '地区', _DBKU_FILTER_AREA_3),
        grp('order', '排序', _DBKU_FILTER_ORDER),
        grp('year', '年份', _DBKU_FILTER_COMMON_YEAR),
    ]
    simple4 = [
        grp('area', '地区', _DBKU_FILTER_AREA_4),
        grp('order', '排序', _DBKU_FILTER_ORDER),
        grp('year', '年份', _DBKU_FILTER_COMMON_YEAR),
    ]
    return {'1': common, '2': common2, '3': simple3, '4': simple4}


def _dbku_vod(item):
    vid = _dbku_decode(as_dict(item).get('DId') or as_dict(item).get('DuId'))
    pic = _dbku_decode(as_dict(item).get('TnId'))
    return {
        'vod_id': vid,
        'vod_name': text(as_dict(item).get('Name')),
        'vod_pic': pic if pic.startswith('http') else '',
        'vod_remarks': text(as_dict(item).get('Tag')),
        'vod_score': text(as_dict(item).get('Rating')),
        'vod_actor': text(as_dict(item).get('Actor')),
    }


class Spider(_BaseSpider):
    NAME = '独播库'

    def getName(self):
        return self.NAME

    def init(self, extend=''):
        return None

    def isVideoFormat(self, url):
        return is_media_url(url)

    def manualVideoCheck(self):
        return False

    def destroy(self):
        return None

    def homeContent(self, filter=True):
        out = {'class': [{'type_id': t, 'type_name': n}
                         for t, n in _DBKU_CLASSES], 'filters': {}, 'list': []}
        if filter:
            out['filters'] = _dbku_filters()
        try:
            data = loads(_dbku_get('/home'))
            cards = []
            for block in as_list(data):
                for it in as_list(as_dict(block).get('VodList')):
                    cards.append(_dbku_vod(it))
            out['list'] = cards[:60]
        except Exception:
            pass
        return out

    def homeVideoContent(self):
        try:
            data = loads(_dbku_get('/home'))
            cards = []
            for block in as_list(data):
                for it in as_list(as_dict(block).get('VodList')):
                    cards.append(_dbku_vod(it))
            return {'list': cards[:40]}
        except Exception:
            return {'list': []}

    def categoryContent(self, tid, pg='1', filter=True, extend=None):
        result = {'list': [], 'page': page_of(pg), 'pagecount': 1, 'limit': 18, 'total': 0}
        try:
            ext = extend if isinstance(extend, dict) else {}
            # 还原自 categoryOf: /vodlist?type={tid}&page={pg} + 筛选项
            params = ['type=' + urllib.parse.quote(str(tid)), 'page=' + str(page_of(pg))]
            for k in ('area', 'class', 'lang', 'year', 'order'):
                v = text(ext.get(k))
                if v:
                    params.append(k + '=' + urllib.parse.quote(v))
            path = '/vodlist?' + '&'.join(params)
            data = loads(_dbku_get(path))
            cards = [ _dbku_vod(it) for it in as_list(data) ]
            result['list'] = cards
            if cards:
                result['total'] = len(cards)
        except Exception:
            pass
        return result

    def searchContent(self, key, quick=False, pg='1'):
        try:
            # 签名只覆盖裸 URL，&wd= 参数在签名之后追加（与 csp_Dbku 一致）
            signed = _dbku_sign(_DBKU_HOST + '/vodsearch')
            url = signed + '&wd=' + urllib.parse.quote(str(key or ''))
            st, txt = http_text(url, headers=_DBKU_HDR, timeout=15)
            data = loads(txt)
            return {'list': [_dbku_vod(it) for it in as_list(data)]}
        except Exception:
            return {'list': []}

    def detailContent(self, ids):
        if not ids:
            return {'list': []}
        try:
            vid = str(ids[0])
            if not vid.startswith('/'):
                vid = _dbku_decode(vid) or vid
            data = loads(_dbku_get(vid))
            data = as_dict(data)
            playlist = as_list(data.get('Playlist'))
            lines = []
            for ep in playlist:
                ep = as_dict(ep)
                name = text(ep.get('EpisodeName'))
                pid = _dbku_decode(ep.get('VId'))
                if name and pid:
                    lines.append(name + '$' + pid)
            vod = {
                'vod_id': str(ids[0]),
                'vod_name': text(data.get('Name')),
                'vod_pic': _dbku_decode(data.get('TnId')),
                'vod_year': text(data.get('ReleaseYear')),
                'vod_area': text(data.get('Region')),
                'vod_actor': ','.join(as_list(data.get('Actor'))),
                'vod_director': text(data.get('Director')),
                'vod_content': text(data.get('Description')),
                'vod_class': '%s,%s,%s' % (text(data.get('Genre')),
                                           text(data.get('Scenario')),
                                           text(data.get('Language'))),
                'vod_play_from': '独播库',
                'vod_play_url': '#'.join(lines),
            }
            return {'list': [vod]}
        except Exception:
            return {'list': []}

    def playerContent(self, flag, id, vipFlags=None):
        try:
            pid = str(id or '')
            if pid.startswith('http'):
                return {'parse': 0, 'jx': 0, 'url': pid, 'header': _DBKU_PLAY_HDR}
            # 还原: HOST + pid -> 取 HId
            data = loads(_dbku_get(pid, headers=_DBKU_HDR))
            hid = _dbku_decode(as_dict(data).get('HId'))
            if hid.startswith('http'):
                return {'parse': 0, 'jx': 0, 'url': hid, 'header': _DBKU_PLAY_HDR}
        except Exception:
            pass
        return {'parse': 0, 'jx': 0, 'url': '', 'header': _DBKU_PLAY_HDR}

spider = Spider
