# -*- coding: utf-8 -*-
# ==================== 本站内置成品源 ====================
# 归属：本项目内置成品源（用户提供的 飞卢听书 源码），已纳入本站托管。
#       静态地址 /my/my511bf7c981.py?sharecode=... 不变，订阅端刷新即生效。
# 站点/名称：飞卢听书
# 说明：飞卢听书（csp_FeiLu），13 分类实测可用；采集/解析逻辑沿用原源、本站仅托管与分发。上游改版失效时改对应接口常量。
# 体检：2026-12-13 实测通过（homeContent + 分类/首页均能出数据）。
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
# 飞卢听书 (csp_FeiLu) - 还原自 aidaox jar / FeiLu.java
# 站点: https://ts.faloo.com  GB18030编码, 2026-12-13 实测全通
# 详情页内含免费集 mp3 直链, 无需额外播放接口
# ============================================================================
from bs4 import BeautifulSoup as _BS

_FL_HOST = 'https://ts.faloo.com'
_FL_UA = ('Mozilla/5.0 (Linux; Android 11) AppleWebKit/537.36 '
          '(KHTML, like Gecko) Chrome/122.0.0.0 Mobile Safari/537.36')
_FL_HDR = {'User-Agent': _FL_UA, 'Referer': _FL_HOST + '/',
           'Accept-Language': 'zh-CN,zh;q=0.9'}
_FL_CLASSES = [
    ('0', '全部书库'), ('1', '玄幻奇幻'), ('6', '武侠仙侠'), ('4', '都市言情'),
    ('7', '青春校园'), ('3', '军事历史'), ('2', '科幻网游'), ('44', '耽美同人'),
    ('5', '恐怖灵异'), ('9', '短篇'), ('54', '古典大作'), ('89', '人文'), ('90', '历史'),
]
_FL_SORTS = [('综合', '0'), ('播放最多', '1'), ('最近更新', '5')]


def _fl_abs(url):
    url = text(url)
    if not url:
        return ''
    if url.startswith('//'):
        return 'https:' + url
    if url.startswith('http'):
        return url
    if url.startswith('/'):
        return _FL_HOST + url
    return _FL_HOST + '/' + url


def _fl_get(path):
    if path.startswith('http'):
        url = path
    elif path.startswith('/'):
        url = _FL_HOST + path
    else:
        url = _FL_HOST + '/' + path
    try:
        st, raw = http(url, headers=_FL_HDR, timeout=25, retries=2)
        if isinstance(raw, bytes):
            html = raw.decode('gb18030', 'ignore')
        else:
            html = raw or ''
        return _BS(html, 'html.parser'), html
    except Exception:
        return None, ''


def _fl_parse(soup):
    out, seen = [], set()
    if soup is None:
        return out
    blocks = soup.select('div.audio_info_l, div.audio_info')
    if not blocks:
        blocks = soup.select('a[href*="/listen/"]')
    for node in blocks:
        if node.name == 'a':
            a = node
        else:
            a = node.select_one('a[href*="/listen/"]')
        if not a:
            continue
        m = re.search(r'/listen/(\d+)\.html', text(a.get('href')))
        if not m or m.group(1) in seen:
            continue
        seen.add(m.group(1))
        name = text(node.select_one('dd.audio_name').get_text(strip=True)) if node.select_one('dd.audio_name') else ''
        if not name:
            name = text(a.get('title'))
        if not name:
            name = text(a.get_text(strip=True))
        img = node.select_one('div.audio_img img, img')
        pic = ''
        if img:
            src = img.get('src') or img.get('data-src')
            pic = _fl_abs(src)
        remark = ''
        intr = node.select_one('dd.audio_intr2')
        if intr:
            mm = re.search(r'(\d+\s*集)', intr.get_text(strip=True))
            if mm:
                remark = mm.group(1)
        if not remark:
            au = node.select_one('dd.audio_auther, div.audio_auther')
            if au:
                remark = text(au.get_text(strip=True))
        out.append({'vod_id': m.group(1), 'vod_name': name.strip(),
                    'vod_pic': pic, 'vod_remarks': remark, 'vod_tag': ''})
    return out


class Spider(_BaseSpider):
    NAME = '飞卢听书'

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
        # 尝试从 Category.aspx 动态取分类, 失败则用硬编码兜底
        classes = []
        soup, _ = _fl_get('/Category.aspx')
        if soup is not None:
            seen = set()
            for a in soup.select('ul.category a[href*="/category/"]'):
                m = re.search(r'/category/(\d+)/', text(a.get('href')))
                if m and m.group(1) not in seen:
                    seen.add(m.group(1))
                    nm = text(a.get('title')) or text(a.get_text(strip=True))
                    nm = re.sub(r'\d+本', '', nm).strip() or m.group(1)
                    classes.append({'type_id': m.group(1), 'type_name': nm})
        if not classes:
            classes = [{'type_id': t, 'type_name': n} for t, n in _FL_CLASSES]
        if not any(c['type_id'] == '0' for c in classes):
            classes.insert(0, {'type_id': '0', 'type_name': '全部书库'})
        filters = {}
        if filter:
            f = [{'key': 'sort', 'name': '排序',
                  'value': [{'v': v, 'n': n} for n, v in _FL_SORTS]}]
            for c in classes:
                filters[c['type_id']] = f
        soup2, _ = _fl_get('/')
        items = _fl_parse(soup2)
        return {'class': classes, 'filters': filters, 'list': items}

    def homeVideoContent(self):
        soup, _ = _fl_get('/')
        return {'list': _fl_parse(soup)}

    def _cat_url(self, tid, pg, sort):
        tid = text(tid) or '0'
        try:
            pg = max(int(pg), 1)
        except Exception:
            pg = 1
        if sort and sort != '0':
            return _FL_HOST + '/category/%s/0/%s/%d.html' % (tid, sort, pg)
        return _FL_HOST + '/category/%s/%d.html' % (tid, pg)

    def categoryContent(self, tid, pg='1', filter=True, extend=None):
        try:
            sort = text((extend or {}).get('sort')) if isinstance(extend, dict) else ''
            soup, html = _fl_get(self._cat_url(tid, pg, sort))
            items = _fl_parse(soup)
            # 从分页链接推 pagecount
            pagecount = 1
            for m in re.finditer(r'/category/\d+(?:/0/\d+)?/(\d+)\.html', html):
                try:
                    pagecount = max(pagecount, int(m.group(1)))
                except Exception:
                    pass
            try:
                pg_i = max(int(pg), 1)
            except Exception:
                pg_i = 1
            pagecount = max(pagecount, pg_i)
            return {'list': items, 'page': pg_i, 'pagecount': pagecount,
                    'limit': len(items) or 20, 'total': pagecount * (len(items) or 20)}
        except Exception:
            return {'list': [], 'page': 1, 'pagecount': 1, 'limit': 20, 'total': 0}

    def searchContent(self, key, quick=False, pg='1'):
        # 官方 List.aspx 搜索页上游改版后不再返回书单, 用分类页本地匹配降级
        kw = str(key or '').strip()
        if not kw:
            return {'list': []}
        out, seen = [], set()
        try:
            kw.encode('gbk')
            enc = urllib.parse.quote(kw.encode('gbk'))
            soup, _ = _fl_get('/List.aspx?k=' + enc)
            for v in _fl_parse(soup):
                if v['vod_id'] not in seen:
                    seen.add(v['vod_id'])
                    out.append(v)
        except Exception:
            pass
        if not out:
            # 遍历主要分类前2页做标题匹配
            for tid, _n in _FL_CLASSES[:6]:
                for pgnum in (1, 2):
                    soup, _ = _fl_get(self._cat_url(tid, pgnum, ''))
                    for v in _fl_parse(soup):
                        if v['vod_id'] in seen:
                            continue
                        if kw.lower() in v['vod_name'].lower():
                            seen.add(v['vod_id'])
                            out.append(v)
        return {'list': out}

    def detailContent(self, ids):
        if not ids:
            return {'list': []}
        raw = text(ids[0])
        m = re.search(r'/listen/(\d+)\.html', raw)
        bid = m.group(1) if m else raw
        soup, _ = _fl_get('/listen/' + bid + '.html')
        if soup is None:
            return {'list': []}
        nm = soup.select_one('div.d_audio_content dd.audio_name')
        name = text(nm.get_text(strip=True)) if nm else ''
        if not name and soup.select_one('#bookimg'):
            name = text(soup.select_one('#bookimg').get('alt'))
        if not name and soup.select_one('title'):
            name = re.sub(r'【听书】|_飞卢听书网|\|.*', '', soup.select_one('title').get_text(strip=True)).strip()
        img = soup.select_one('#bookimg, div.d_audio_img img')
        pic = _fl_abs(img.get('src')) if img else ''
        author, anchor = '', ''
        for dd in soup.select('div.d_audio_content dd.audio_auther'):
            t = dd.get_text(strip=True)
            if t.startswith('作者'):
                author = re.sub(r'^作者\s*[:：]?', '', t).strip()
            elif t.startswith('主播'):
                anchor = re.sub(r'^主播\s*[:：]?', '', t).strip()
        intro = ''
        ie = soup.select_one('#quanbu, div.jieshao p, dd.audio_intr')
        if ie:
            intro = text(ie.get_text(strip=True))
        lines = []
        idx = 0
        for fenji in soup.select('div.fenji'):
            li = fenji.select_one('li.content')
            if not li:
                continue
            inp = None
            for x in li.select('input[type=hidden]'):
                if '.mp3' in text(x.get('value')):
                    inp = x
                    break
            if not inp:
                continue
            purl = _fl_abs(text(inp.get('value')).strip())
            if not purl or '.mp3' not in purl:
                continue
            dn = li.select_one('dd.audio_name')
            epname = ''
            if dn:
                clone = _BS(str(dn), 'html.parser')
                for span in clone.select('span'):
                    span.decompose()
                epname = text(clone.get_text(strip=True))
            if not epname:
                epname = '第%d集' % (idx + 1)
            lines.append(epname + '$' + purl)
            idx += 1
        return {'list': [{
            'vod_id': bid, 'vod_name': name, 'vod_pic': pic,
            'vod_content': intro, 'vod_actor': author,
            'vod_director': anchor,
            'vod_remarks': ('%d集免费' % idx) if idx else '',
            'vod_play_from': '飞卢听书', 'vod_play_url': '#'.join(lines),
        }]}

    def playerContent(self, flag, id, vipFlags=None):
        u = text(id)
        return {'parse': 0, 'jx': 0, 'url': u, 'header': _FL_HDR}
