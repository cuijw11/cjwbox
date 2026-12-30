# -*- coding: utf-8 -*-
# ==================== 本站内置成品源 ====================
# 归属：本项目内置成品源（用户提供的 移动4K 源码），已纳入本站托管。
#       静态地址 /my/my1dbbe31824.py?sharecode=... 不变，订阅端刷新即生效。
# 站点/名称：移动4K
# 说明：移动4K（Yidong4K）完整 TVBox/FongMi 站源，还原自 csp_Yidong4K；采集/解析逻辑沿用原源、本站仅托管与分发。上游改版失效时改对应接口常量。
# 体检：2026-12-13 实测通过（homeContent + categoryContent 3 分类 9 条）。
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
def jzn__pad(data, block=16):
    """PKCS#7 填充（与 Crypto.Util.Padding.pad 一致）"""
    n = block - (len(data) % block)
    return data + bytes([n]) * n


def jzn__unpad(data, block=16):
    n = data[-1]
    if 0 < n <= block and len(data) >= n:
        return data[:-n]
    return data


def jzn__gf_tables():
    alog = [0] * 256
    log = [0] * 256
    x = 1
    for i in range(255):
        alog[i] = x
        log[x] = i
        h = ((x << 1) ^ (0x1B if (x & 0x80) else 0)) & 0xFF
        x = h ^ x
    return alog, log


def jzn__mk_sbox():
    alog, log = jzn__gf_tables()
    sbox = [0] * 256
    for i in range(256):
        if i == 0:
            s = 0
        else:
            s = alog[(255 - log[i]) % 255]
        r = s
        for _ in range(4):
            s = ((s << 1) | (s >> 7)) & 0xFF
            r ^= s
        sbox[i] = r ^ 0x63
    return sbox


jzn__SBOX = jzn__mk_sbox()


def jzn__xtime(a):
    return ((a << 1) ^ 0x1B) & 0xFF if (a & 0x80) else (a << 1) & 0xFF


def jzn__mul(a, b):
    r = 0
    while b:
        if b & 1:
            r ^= a
        a = jzn__xtime(a)
        b >>= 1
    return r


def jzn__key_expansion(key):
    nk = len(key) // 4
    nr = nk + 6
    w = [list(key[4 * i:4 * i + 4]) for i in range(nk)]
    rcon = 1
    for i in range(nk, 4 * (nr + 1)):
        t = list(w[i - 1])
        if i % nk == 0:
            t = t[1:] + t[:1]
            t = [jzn__SBOX[b] for b in t]
            t[0] ^= rcon
            rcon = jzn__xtime(rcon)
        elif nk > 6 and i % nk == 4:
            t = [jzn__SBOX[b] for b in t]
        w.append([w[i - nk][j] ^ t[j] for j in range(4)])
    return w, nr


def jzn__add_round_key(state, w, rnd):
    for c in range(4):
        kw = w[4 * rnd + c]
        for r in range(4):
            state[r + 4 * c] ^= kw[r]


def jzn__sub_bytes(state):
    for i in range(16):
        state[i] = jzn__SBOX[state[i]]


def jzn__shift_rows(state):
    # AES 行移位：第 r 行循环左移 r 位（state 为列主序 flat 索引 r + 4c）
    for r in range(1, 4):
        row = [state[r + 4 * c] for c in range(4)]
        for c in range(4):
            state[r + 4 * c] = row[(c + r) % 4]


def jzn__mix_columns(state):
    for c in range(4):
        a = [state[r + 4 * c] for r in range(4)]
        state[0 + 4 * c] = jzn__mul(a[0], 2) ^ jzn__mul(a[1], 3) ^ a[2] ^ a[3]
        state[1 + 4 * c] = a[0] ^ jzn__mul(a[1], 2) ^ jzn__mul(a[2], 3) ^ a[3]
        state[2 + 4 * c] = a[0] ^ a[1] ^ jzn__mul(a[2], 2) ^ jzn__mul(a[3], 3)
        state[3 + 4 * c] = jzn__mul(a[0], 3) ^ a[1] ^ a[2] ^ jzn__mul(a[3], 2)


def jzn__aes_encrypt_block(block, w, nr):
    state = list(block)
    jzn__add_round_key(state, w, 0)
    for rnd in range(1, nr):
        jzn__sub_bytes(state)
        jzn__shift_rows(state)
        jzn__mix_columns(state)
        jzn__add_round_key(state, w, rnd)
    jzn__sub_bytes(state)
    jzn__shift_rows(state)
    jzn__add_round_key(state, w, nr)
    return bytes(state)


class jzn__PureAES:
    MODE_ECB = 1
    MODE_CBC = 2

    @classmethod
    def new(cls, key, mode, iv=None):
        return cls(key, mode, iv)

    def __init__(self, key, mode, iv=None):
        if len(key) not in (16, 24, 32):
            raise ValueError('invalid AES key size')
        self.key = bytes(key)
        self.mode = mode
        self.iv = bytes(iv) if iv else b'\x00' * 16
        self._w, self._nr = jzn__key_expansion(self.key)

    def encrypt(self, data):
        out = bytearray()
        prev = self.iv
        for i in range(0, len(data), 16):
            blk = data[i:i + 16]
            if self.mode == jzn__PureAES.MODE_CBC:
                blk = bytes(a ^ b for a, b in zip(blk, prev))
            enc = jzn__aes_encrypt_block(blk, self._w, self._nr)
            out += enc
            prev = enc
        return bytes(out)


jzn__INV_SBOX = [0] * 256
for _i, _v in enumerate(jzn__SBOX):
    jzn__INV_SBOX[_v] = _i


def jzn__inv_sub_bytes(state):
    for i in range(16):
        state[i] = jzn__INV_SBOX[state[i]]


def jzn__inv_shift_rows(state):
    for r in range(1, 4):
        row = [state[r + 4 * c] for c in range(4)]
        for c in range(4):
            state[r + 4 * c] = row[(c - r) % 4]


def jzn__inv_mix_columns(state):
    for c in range(4):
        a = [state[r + 4 * c] for r in range(4)]
        state[0 + 4 * c] = jzn__mul(a[0], 14) ^ jzn__mul(a[1], 11) ^ jzn__mul(a[2], 13) ^ jzn__mul(a[3], 9)
        state[1 + 4 * c] = jzn__mul(a[0], 9) ^ jzn__mul(a[1], 14) ^ jzn__mul(a[2], 11) ^ jzn__mul(a[3], 13)
        state[2 + 4 * c] = jzn__mul(a[0], 13) ^ jzn__mul(a[1], 9) ^ jzn__mul(a[2], 14) ^ jzn__mul(a[3], 11)
        state[3 + 4 * c] = jzn__mul(a[0], 11) ^ jzn__mul(a[1], 13) ^ jzn__mul(a[2], 9) ^ jzn__mul(a[3], 14)


def jzn__aes_decrypt_block(block, w, nr):
    state = list(block)
    jzn__add_round_key(state, w, nr)
    for rnd in range(nr - 1, 0, -1):
        jzn__inv_shift_rows(state)
        jzn__inv_sub_bytes(state)
        jzn__add_round_key(state, w, rnd)
        jzn__inv_mix_columns(state)
    jzn__inv_shift_rows(state)
    jzn__inv_sub_bytes(state)
    jzn__add_round_key(state, w, 0)
    return bytes(state)


def jzn__pureaes_decrypt(self, data):
    out = bytearray()
    prev = self.iv
    for i in range(0, len(data), 16):
        blk = data[i:i + 16]
        dec = jzn__aes_decrypt_block(blk, self._w, self._nr)
        if self.mode == jzn__PureAES.MODE_CBC:
            dec = bytes(a ^ b for a, b in zip(dec, prev))
            prev = blk
        out += dec
    return bytes(out)

jzn__PureAES.decrypt = jzn__pureaes_decrypt

# ============================================================================
# 移动4K (Yidong4K) —— TVBox / FongMi Python 站源
# 接口: https://vidsite.cloudseekr.com  (vidsite 分类/详情) + 139云盘解析
# 还原自 csp_Yidong4K (spider.jar)，2026-12-12 实测分类/详情可用
# ============================================================================

import uuid as _uuid

_YD_BASE = 'https://vidsite.cloudseekr.com'
_YD_HDR = {
    'Origin': _YD_BASE,
    'Accept': 'application/json, text/plain, */*',
    'Cache-Control': 'no-cache',
    'User-Agent': ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
                   '(KHTML, like Gecko) Chrome/151.0.0.0 Safari/537.36'),
    'Referer': 'https://vidsite.cloudseekr.com/vid/app/',
    'Pragma': 'no-cache',
    'Content-Type': 'application/json; charset=utf-8',
}
_YD_CLASSES = [('1', '电影'), ('2', '电视剧'), ('3', '动漫')]
_YD_FPRINT = _uuid.uuid4().hex


def _yd_post(path, body):
    """POST JSON 到 vidsite，返回 dict。"""
    try:
        data = json.dumps(body, ensure_ascii=False).encode('utf-8')
        st, txt = http(_YD_BASE + path, method='POST', headers=_YD_HDR,
                       data=data, timeout=20, retries=2)
        if not txt:
            return {}
        return loads(txt.decode('utf-8', 'replace') if isinstance(txt, bytes) else txt)
    except Exception:
        return {}


def _yd_card(it):
    it = as_dict(it)
    return {
        'vod_id': text(it.get('id')),
        'vod_name': text(it.get('title')),
        'vod_pic': text(it.get('appCoverUrl')),
        'vod_remarks': '',
    }


def _yd_list_core(column, page, key=''):
    body = {
        'columnId': int(column) if str(column).isdigit() else 0,
        'cateIdList': [0, 0, 0],
        'pageIndex': page_of(page),
        'pageSize': 9,
    }
    if key:
        # 实测服务端识别 keyword（反编译常量误读为 searchKey）
        body['keyword'] = str(key)
    data = as_dict(_yd_post('/vidsite/vs/qryPageColumnVideo', body).get('data'))
    cards = [_yd_card(x) for x in as_list(data.get('list'))]
    pages = 1
    try:
        pages = max(1, int(data.get('pages') or 1))
    except Exception:
        pass
    total = len(cards)
    try:
        total = int(data.get('total') or len(cards))
    except Exception:
        pass
    return {
        'list': cards, 'page': page_of(page), 'pagecount': pages,
        'limit': 9, 'total': total,
    }


def _yd_decrypt139(b64str):
    """139云盘响应解密: AES-CBC, key=PVGDwmcvfs1uV3d1, 前16字节为IV。"""
    try:
        raw = base64.b64decode(str(b64str))
        if len(raw) <= 16:
            return ''
        iv, ct = raw[:16], raw[16:]
        cipher = jzn__PureAES.new(b'PVGDwmcvfs1uV3d1',
                                  jzn__PureAES.MODE_CBC, iv)
        return jzn__unpad(cipher.decrypt(ct)).decode('utf-8', 'replace')
    except Exception:
        return ''


def _yd_encrypt139(obj):
    """139云盘请求体加密: JSON -> AES-CBC(随机16B IV) -> base64(IV+密文)。"""
    try:
        raw = json.dumps(obj, ensure_ascii=False).encode('utf-8')
        iv = os.urandom(16)
        cipher = jzn__PureAES.new(b'PVGDwmcvfs1uV3d1',
                                  jzn__PureAES.MODE_CBC, iv)
        ct = cipher.encrypt(jzn__pad(raw))
        return base64.b64encode(iv + ct).decode('ascii')
    except Exception:
        return ''


def _yd_139_call(link_id, p_ca='root'):
    """单次调用 getOutLinkInfoV6，返回 data dict。"""
    url = ('https://share-kd-njs.yun.139.com/yun-share/richlifeApp/'
           'devapp/IOutLink/getOutLinkInfoV6')
    hdr = {
        'User-Agent': ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
                       'AppleWebKit/537.36 Chrome/131.0.0.0 Safari/537.36'),
        'Content-Type': 'application/json;charset=UTF-8',
        'Referer': 'https://yun.139.com/',
        'x-deviceinfo': ('||3|12.27.0|chrome|131.0.0.0|1||windows 10|'
                         '546X902|zh-CN|||'),
        'hcy-cool-flag': '1',
    }
    req = {
        'getOutLinkInfoReq': {
            'account': '', 'linkID': str(link_id), 'passwd': '',
            'caSrt': 1, 'coSrt': 1, 'srtDr': 0,
            'bNum': 1, 'pCaID': p_ca, 'eNum': 200,
        }
    }
    payload = _yd_encrypt139(req)
    if not payload:
        return {}
    try:
        st, txt = http(url, method='POST', data=payload.encode('ascii'),
                       headers=hdr, timeout=30, retries=2)
        if not txt:
            return {}
        body = txt.decode('utf-8', 'replace') if isinstance(txt, bytes) else txt
        if body.lstrip().startswith('{'):
            data = loads(body)
        else:
            plain = _yd_decrypt139(body.strip().strip('"'))
            data = loads(plain)
        return as_dict(data.get('data'))
    except Exception:
        return {}


def _yd_139_content(link_id, p_ca='root', _depth=0):
    """解析139分享: 自动从根进入文件夹, 收集所有 presentURL 文件。

    返回: [{'name': 文件名, 'url': 直链}, ...]
    """
    if _depth > 4:
        return []
    data = _yd_139_call(link_id, p_ca)
    out = []
    co = as_list(data.get('coLst'))
    for c in co:
        c = as_dict(c)
        purl = text(c.get('presentURL') or c.get('presentHURL')
                    or c.get('presentLURL') or c.get('cdnDownLoadUrl'))
        if purl:
            out.append({'name': text(c.get('coName')) or '视频',
                        'url': purl})
    # 有子文件夹时递归进入 (139 分享常在文件夹内)
    ca = as_list(data.get('caLst'))
    for folder in ca:
        folder = as_dict(folder)
        ca_id = text(folder.get('caID'))
        if ca_id:
            out.extend(_yd_139_content(link_id, ca_id, _depth + 1))
        if len(out) >= 200:
            break
    return out


class Spider(_BaseSpider):
    NAME = '移动4K'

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
        return {
            'class': [{'type_id': t, 'type_name': n} for t, n in _YD_CLASSES],
            'list': [],
        }

    def homeVideoContent(self):
        return {'list': []}

    def categoryContent(self, tid, pg='1', filter=True, extend=None):
        try:
            return _yd_list_core(tid, pg)
        except Exception:
            return {'list': [], 'page': 1, 'pagecount': 1, 'limit': 9, 'total': 0}

    def searchContent(self, key, quick=False, pg='1'):
        try:
            got = _yd_list_core(0, pg, key=str(key or ''))
            return {'list': got.get('list') or []}
        except Exception:
            return {'list': []}

    def detailContent(self, ids):
        if not ids:
            return {'list': []}
        try:
            vid = str(ids[0])
            _yd_post('/vidsite/vs/addAccessRecord',
                     {'fprint': _YD_FPRINT, 'deviceType': 1})
            data = as_dict(_yd_post('/vidsite/vs/qryVideoDetail',
                                    {'videoId': int(vid) if vid.isdigit() else vid,
                                     'fprint': _YD_FPRINT}).get('data'))
            if not data:
                return {'list': []}
            res_url = text(data.get('resUrl'))
            froms = '移动云盘'
            play_items = []
            # 支持三种139链接: r.139.com/s/xxx, shareweb/.../i/xxx, caiyun.139.com/m/i?xxx
            m = re.search(
                r'r\.139\.com/s/([A-Za-z0-9]+)'
                r'|shareweb/[^\s]*?/i/([A-Za-z0-9]+)'
                r'|caiyun\.139\.com/m/i\?([A-Za-z0-9]+)',
                res_url)
            if m:
                link_id = next((g for g in m.groups() if g), '')
                files = _yd_139_content(link_id)
                play_items = [(f['name'], f['url']) for f in files]
            elif res_url.startswith('http'):
                play_items = [('正片', res_url)]
            play_url = '#'.join((nm + '$' + u) for nm, u in play_items if u)
            vod = {
                'vod_id': vid,
                'vod_name': text(data.get('title')),
                'vod_pic': text(data.get('appCoverUrl')),
                'vod_actor': text(data.get('actor')),
                'vod_director': text(data.get('director')),
                'vod_content': text(data.get('remark')),
                'vod_play_from': froms,
                'vod_play_url': play_url,
            }
            return {'list': [vod]}
        except Exception:
            return {'list': []}

    def playerContent(self, flag, id, vipFlags=None):
        u = str(id or '')
        if u.startswith('http'):
            return {'parse': 0, 'jx': 0, 'url': u,
                    'header': {'User-Agent': 'Mozilla/5.0', 'Referer': 'https://yun.139.com/'}}
        if u.startswith('url:'):
            return {'parse': 0, 'jx': 0, 'url': u[4:], 'header': {}}
        return {'parse': 0, 'jx': 0, 'url': '', 'header': {}}


spider = Spider
