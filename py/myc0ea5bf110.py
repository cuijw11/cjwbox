# -*- coding: utf-8 -*-
# ==================== 本站内置成品源 ====================
# 归属：本项目内置成品源（用户提供的 汽水音乐 源码），已纳入本站托管。
#       静态地址 /my/myc0ea5bf110.py?sharecode=... 不变，订阅端刷新即生效。
# 站点/名称：汽水音乐
# 说明：汽水音乐（csp_QiShui）抖音系 luna API，电台/歌单/歌曲实测可用；采集/解析逻辑沿用原源、本站仅托管与分发。上游改版失效时改对应接口常量。
# 体检：2026-12-13 实测通过；本版修复封面解析（cover_url_list 兼容 list/dict）。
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
# 汽水音乐 (csp_QiShui) - 还原自 aidaox jar / QiShui.java
# 站点: https://api.qishui.com (抖音系 luna API), 2026-12-13 实测可用
# 音乐源: discover 推荐 -> 电台/歌单 -> 歌曲 -> seo_track 取音频直链
# id 编码: radio|xxx / playlist|xxx / track|xxx
# ============================================================================
_QS_HOST = 'https://api.qishui.com'
_QS_UA = ('Mozilla/5.0 (Linux; Android 10; TVBox) '
          'AppleWebKit/537.36 Chrome/124 Safari/537.36')
_QS_APP_ICON = ('https://is1-ssl.mzstatic.com/image/thumb/Purple211/v4/23/19/5a/'
                '23195ac8-3fbf-d33b-16ed-20854f9afd35/'
                'AppIcon-0-0-1x_U007epad-0-1-0-85-220.png/512x512bb.jpg')
_QS_MODES = [('default', '默认模式'), ('familiar', '熟悉模式'), ('fresh', '新鲜模式')]


def _qs_hdr(json_body=False):
    h = {'User-Agent': _QS_UA,
         'Accept': 'application/json, text/plain, */*',
         'Referer': 'https://music.douyin.com/'}
    if json_body:
        h['Content-Type'] = 'application/json; charset=utf-8'
    return h


def _qs_get(path):
    try:
        st, txt = http(_QS_HOST + path, headers=_qs_hdr(), timeout=20, retries=2)
        body = txt.decode('utf-8', 'ignore') if isinstance(txt, bytes) else (txt or '')
        return loads(body) if body else {}
    except Exception:
        return {}


def _qs_post(path, obj):
    try:
        st, txt = http(_QS_HOST + path, method='POST',
                       data=json.dumps(obj, ensure_ascii=False).encode('utf-8'),
                       headers=_qs_hdr(True), timeout=20, retries=2)
        body = txt.decode('utf-8', 'ignore') if isinstance(txt, bytes) else (txt or '')
        return loads(body) if body else {}
    except Exception:
        return {}


def _qs_unwrap(o):
    """解包 item 包装层: 找到含 id 的实体"""
    if not isinstance(o, dict):
        return {}
    for k in ('track', 'music', 'song', 'item', 'data', 'entity'):
        v = o.get(k)
        if isinstance(v, dict) and v.get('id'):
            return v
    # entity.track_wrapper.track
    ent = o.get('entity')
    if isinstance(ent, dict):
        tw = ent.get('track_wrapper')
        if isinstance(tw, dict) and isinstance(tw.get('track'), dict):
            return tw['track']
        for k in ('track', 'music', 'song'):
            v = ent.get(k)
            if isinstance(v, dict) and v.get('id'):
                return v
    return o if o.get('id') else {}


def _qs_cover(obj):
    """从 cover_url_list / url_cover 取封面。
    注意上游 cover_url_list 可能是列表（discover 卡片），也可能是单个 dict。"""
    if isinstance(obj, list):
        obj = obj[0] if obj else {}
    if not isinstance(obj, dict):
        return ''
    uri = text(obj.get('uri'))
    urls = obj.get('urls') or []
    prefix = text(obj.get('template_prefix'))
    if urls and uri:
        base = text(urls[0]).rstrip('/')
        url = base + '/' + uri.lstrip('/')
        if prefix:
            return url + '~' + prefix + '-ori.image'
        return url
    return uri


def _qs_track_vod(t):
    t = _qs_unwrap(t)
    if not t:
        return None
    tid = text(t.get('id'))
    if not tid:
        return None
    name = text(t.get('name')) or '未知歌曲'
    artists = t.get('artists') or []
    artist = ' / '.join(text(a.get('name') or a.get('simple_display_name'))
                        for a in artists if isinstance(a, dict))
    album = t.get('album') or {}
    pic = _qs_cover(t.get('url_cover') or album.get('url_cover'))
    remark = artist or text(album.get('name')) or '汽水音乐'
    return {'vod_id': 'track|' + tid, 'vod_name': name,
            'vod_pic': pic, 'vod_remarks': remark, 'vod_tag': ''}


def _qs_parse_resources(resources):
    """解析 discover 的 resources 为卡片"""
    out = []
    for r in (resources or []):
        if not isinstance(r, dict):
            continue
        style = r.get('style') or {}
        title = text(style.get('title') or r.get('title') or style.get('desc'))
        pic = _qs_cover(style.get('cover_url_list') or r.get('cover_url_list'))
        link = text(style.get('link') or r.get('link'))
        typ, rid = '', ''
        m = re.search(r'queue_id=(\d+)', link)
        if m:
            typ, rid = 'radio', m.group(1)
        else:
            m = re.search(r'playlist_id=(\d+)', link)
            if m:
                typ, rid = 'playlist', m.group(1)
            elif r.get('resource_id'):
                rt = text(r.get('type'))
                typ = 'radio' if 'radio' in rt else ('playlist' if 'playlist' in rt else '')
                rid = text(r.get('resource_id'))
        if not rid:
            continue
        out.append({'vod_id': typ + '|' + rid, 'vod_name': title or '汽水推荐',
                    'vod_pic': pic or _QS_APP_ICON,
                    'vod_remarks': '电台' if typ == 'radio' else '歌单',
                    'vod_tag': 'folder'})
    return out


class Spider(_BaseSpider):
    NAME = '汽水音乐'

    def getName(self):
        return self.NAME

    def init(self, extend=''):
        return None

    def isVideoFormat(self, url):
        return True

    def manualVideoCheck(self):
        return False

    def destroy(self):
        return None

    def homeContent(self, filter=True):
        classes = [{'type_id': 'home', 'type_name': '推荐'},
                   {'type_id': 'discover', 'type_name': '发现'}]
        classes += [{'type_id': t, 'type_name': n} for t, n in _QS_MODES]
        return {'class': classes, 'filters': {}, 'list': []}

    def homeVideoContent(self):
        return self.categoryContent('discover', '1', True, {})

    def categoryContent(self, tid, pg='1', filter=True, extend=None):
        tid = text(tid)
        try:
            pg_i = max(int(pg), 1)
        except Exception:
            pg_i = 1
        # radio|id -> 电台歌曲
        if tid.startswith('radio|'):
            return self._radio(tid.split('|', 1)[1], pg_i)
        if tid.startswith('playlist|'):
            return self._playlist(tid.split('|', 1)[1], pg_i)
        if tid.startswith('track|'):
            return {'list': [], 'page': 1, 'pagecount': 1, 'limit': 20, 'total': 0}
        # discover 推荐
        if tid in ('discover', 'home', 'default', 'familiar', 'fresh', ''):
            return self._discover(pg_i)
        return self._discover(pg_i)

    def _discover(self, pg):
        j = _qs_post('/luna/discover', {'ab_param': '', 'first_request': True})
        cards = []
        for block in (j.get('blocks') or []):
            for inner in (block.get('inner_block') or []):
                cards += _qs_parse_resources(inner.get('resources'))
            cards += _qs_parse_resources(block.get('resources'))
        # 去重
        seen, out = set(), []
        for c in cards:
            if c['vod_id'] not in seen:
                seen.add(c['vod_id'])
                out.append(c)
        return {'list': out, 'page': 1, 'pagecount': 1, 'limit': 20, 'total': len(out)}

    def _radio(self, rid, pg):
        body = {'radio_id': rid, 'played_media': [],
                'feed_radio_media_extra': {'real_groups': []},
                'flow_type': 2, 'full_media': True}
        j = _qs_post('/luna/feed/radio/tracks', body)
        items = j.get('items') or []
        out = []
        for it in items:
            v = _qs_track_vod(it)
            if v:
                out.append(v)
        return {'list': out, 'page': 1, 'pagecount': 1, 'limit': 20, 'total': len(out)}

    def _playlist(self, pid, pg):
        body = {'playlist_id': pid, 'count': 100, 'reverse': False,
                'ab_param': '', 'limited_free_scene': 0}
        j = _qs_post('/luna/playlist/detail?max_length=4194304', body)
        items = j.get('media_resources') or []
        out = []
        for it in items:
            v = _qs_track_vod(it)
            if v:
                out.append(v)
        return {'list': out, 'page': 1, 'pagecount': 1, 'limit': 20, 'total': len(out)}

    def searchContent(self, key, quick=False, pg='1'):
        q = str(key or '').strip()
        if not q:
            return {'list': []}
        try:
            pg_i = max(int(pg), 1)
        except Exception:
            pg_i = 1
        body = {'search_type': 'track', 'q': q,
                'search_id': hashlib.md5(q.encode('utf-8')).hexdigest(),
                'search_method': 'input', 'search_scene': 'search_result',
                'cursor': '' if pg_i <= 1 else str((pg_i - 1) * 20)}
        j = _qs_post('/luna/search/track?device_platform=web', body)
        # 从 result_groups 中找 tracks 组
        tracks = []
        for grp in (j.get('result_groups') or []):
            for it in (grp.get('data') or grp.get('tracks') or []):
                v = _qs_track_vod(it)
                if v:
                    tracks.append(v)
        if not tracks:
            tracks = [v for it in (j.get('data') or []) for v in [_qs_track_vod(it)] if v]
        if not tracks:
            # 搜索API上游限制, 降级: 遍历发现页电台歌曲本地匹配
            seen = set()
            disc = _qs_post('/luna/discover', {'ab_param': '', 'first_request': True})
            rids = []
            for block in (disc.get('blocks') or []):
                for inner in (block.get('inner_block') or []):
                    for r in (inner.get('resources') or []):
                        st = (r.get('style') or {}).get('link') or ''
                        mm = re.search(r'queue_id=(\d+)', st)
                        if mm and mm.group(1) not in rids:
                            rids.append(mm.group(1))
            for rid in rids[:12]:
                body = {'radio_id': rid, 'played_media': [],
                        'feed_radio_media_extra': {'real_groups': []},
                        'flow_type': 2, 'full_media': True}
                rj = _qs_post('/luna/feed/radio/tracks', body)
                for it in (rj.get('items') or []):
                    v = _qs_track_vod(it)
                    if v and v['vod_id'] not in seen and q.lower() in v['vod_name'].lower():
                        seen.add(v['vod_id'])
                        tracks.append(v)
                if len(tracks) >= 30:
                    break
        return {'list': tracks}

    def detailContent(self, ids):
        if not ids:
            return {'list': []}
        raw = text(ids[0])
        if raw.startswith('track|'):
            tid = raw.split('|', 1)[1]
            return {'list': [self._track_detail(tid)]}
        # 电台/歌单: 用首屏歌曲列表作为详情播放列表
        r = self.categoryContent(raw, '1', True, {})
        items = r.get('list') or []
        lines = []
        for v in items[:200]:
            lines.append(v['vod_name'] + '$' + v['vod_id'])
        name = text(raw).split('|')[-1]
        return {'list': [{
            'vod_id': raw, 'vod_name': '汽水' + ('电台' if raw.startswith('radio') else '歌单'),
            'vod_remarks': name, 'vod_play_from': '汽水音乐',
            'vod_play_url': '#'.join(lines),
        }]}

    def _track_detail(self, tid):
        j = _qs_get('/luna/h5/seo_track?track_id=' + urllib.parse.quote(tid) + '&device_platform=web')
        st = j.get('seo_track') or {}
        t = st.get('track') or {}
        name = text(t.get('name')) or '未知歌曲'
        artists = t.get('artists') or []
        artist = ' / '.join(text(a.get('name') or a.get('simple_display_name'))
                        for a in artists if isinstance(a, dict))
        album = t.get('album') or {}
        pic = _qs_cover(t.get('url_cover') or album.get('url_cover'))
        lyric = text((j.get('lyric') or {}).get('content'))[:1800]
        return {
            'vod_id': 'track|' + tid, 'vod_name': name,
            'vod_pic': pic, 'vod_actor': artist,
            'vod_content': '专辑：' + (text(album.get('name')) or '未知专辑') + '\n' + lyric,
            'vod_play_from': '汽水音乐',
            'vod_play_url': name + '$track|' + tid,
        }

    def playerContent(self, flag, id, vipFlags=None):
        raw = text(id)
        tid = raw.split('|', 1)[-1]
        if not tid:
            return {'parse': 0, 'jx': 0, 'url': '', 'header': {}}
        j = _qs_get('/luna/h5/seo_track?track_id=' + urllib.parse.quote(tid) + '&device_platform=web')
        tp = j.get('track_player') or {}
        vm = tp.get('video_model')
        url = ''
        if vm:
            try:
                vj = loads(vm) if isinstance(vm, str) else vm
            except Exception:
                vj = {}
            for v in (vj.get('video_list') or []):
                u = text(v.get('main_url')) or text(v.get('backup_url'))
                if u:
                    url = u
                    break
        if not url:
            upi = text(tp.get('url_player_info'))
            if upi:
                try:
                    rj = _qs_get_from_url(upi)
                    for pi in (rj.get('Result', {}).get('Data', {}).get('PlayInfoList') or []):
                        u = text(pi.get('MainPlayUrl')) or text(pi.get('BackupPlayUrl'))
                        if u:
                            url = u
                            break
                except Exception:
                    pass
        return {'parse': 0, 'jx': 0, 'url': url, 'header': _qs_hdr()}

    def _qs_get_from_url(self, url):
        try:
            st, txt = http(url, headers=_qs_hdr(), timeout=20, retries=1)
            body = txt.decode('utf-8', 'ignore') if isinstance(txt, bytes) else (txt or '')
            return loads(body.lstrip('\ufeff')) if body else {}
        except Exception:
            return {}
