# -*- coding: utf-8 -*-
# ==================== 本站内置成品源 ====================
# 归属：本项目内置成品源，非外链引用。静态地址 /my/<本文件id>.py?sharecode=... 不变，
#       改动直接改本文件，订阅端刷新即生效。
# 来源：https://9877.kstore.space/sun.json（TVBox 2423 AES-CBC 加密订阅）解出的
#       csp_ 内置 spider APK -> classes.dex，已逐条还原为自有 Python 源码。
# ======================================================

import sys, json, time, base64, hashlib, uuid, urllib.parse, urllib.request

sys.path.append('..')
try:
    from base.spider import Spider as A
except Exception:
    try:
        from base.spider import BaseSpider as A
    except Exception:
        class A(object):
            def __init__(self): self.extend = ''
            def getDependence(self): return []
            def homeVideoContent(self): return {}
            def isVideoFormat(self, url): return False
            def manualVideoCheck(self): return False
            def action(self, action): return {}
            def destroy(self): pass

UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36'

def http_get(url, headers=None, timeout=18):
    req = urllib.request.Request(url, headers=headers or {'User-Agent': UA})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode('utf-8', 'ignore')

def http_post(url, data, headers=None, timeout=18):
    req = urllib.request.Request(url, data=data.encode('utf-8') if isinstance(data, str) else data,
                                 headers=headers or {'User-Agent': UA}, method='POST')
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode('utf-8', 'ignore')

# 站点/名称：👀 看么（csp_KanJuMe / yunqiapi.kanju.me）
# 维护要点 / 排查顺序（改之前先读）：
#   1. 所有请求需带 sign / version / appId / uuid / timestamp 五个头；
#      sign = 16位随机IV + Base64(AES-256-CBC(PKCS7, {version,appId,uuid,timestamp}, key=2hDMEj..., iv=该IV))。
#      uuid 用固定设备 UUID（每次 init 生成一次并沿用），timestamp 为毫秒时间戳。
#   2. 响应 JSON 的 obj 字段同样是「16位IV + Base64密文」，用同一 key 解密并去 PKCS7 padding。
#   3. /v2-0/vods/parse 的 seriousIndex 为 1-based（第1集=1），传 0 会报 ArrayIndexOutOfBoundsException。
#   4. 若全部失效：先测 /v1-0/category 验签，再测 /v2-0/vods/parse 取流。
# ======================================================

API = 'https://yunqiapi.kanju.me'
KEY = b'2hDMEjC1usrfKYrjge9cEaDBZKcUTVvj'
DEV_UUID = str(uuid.uuid4())
BHEAD = {'User-Agent': UA, 'Accept-Language': 'zh-CN,zh;q=0.9', 'Content-Type': 'application/json; charset=utf-8'}

# ---------- 纯 Python AES-128/192/256-CBC (PKCS7)，无第三方依赖 ----------
def _gmul(a, b):
    r = 0
    for _ in range(8):
        if b & 1: r ^= a
        hi = a & 0x80
        a = (a << 1) & 0xff
        if hi: a ^= 0x1b
        b >>= 1
    return r

def _ginv(a):
    if not a: return 0
    r, b, e = 1, a, 254
    while e:
        if e & 1: r = _gmul(r, b)
        b = _gmul(b, b); e >>= 1
    return r

def _rotl(x, n): return ((x << n) | (x >> (8 - n))) & 0xff

_SBOX = []
for _i in range(256):
    _v = _ginv(_i)
    _SBOX.append(_v ^ _rotl(_v,1) ^ _rotl(_v,2) ^ _rotl(_v,3) ^ _rotl(_v,4) ^ 0x63)
_SBOX = tuple(_SBOX)
_INV = [0] * 256
for _i, _v in enumerate(_SBOX): _INV[_v] = _i
_INV = tuple(_INV)
_RCON = (0x01,0x02,0x04,0x08,0x10,0x20,0x40,0x80,0x1b,0x36,0x6b,0xd6,0xab,0x4d)

def _expand(key):
    nk = len(key) // 4
    nr = nk + 6
    w = [list(key[i:i+4]) for i in range(0, len(key), 4)]
    for i in range(nk, 4*(nr+1)):
        t = w[i-1][:]
        if i % nk == 0:
            t = [_SBOX[t[1]] ^ _RCON[i//nk-1], _SBOX[t[2]], _SBOX[t[3]], _SBOX[t[0]]]
        elif nk > 6 and i % nk == 4:
            t = [_SBOX[x] for x in t]
        w.append([w[i-nk][j] ^ t[j] for j in range(4)])
    return w, nr

def _enc_block(b, w, nr):
    s = [b[r+4*c] ^ w[c][r] for c in range(4) for r in range(4)]
    for rnd in range(1, nr+1):
        s = [_SBOX[x] for x in s]
        t = [0]*16
        for c in range(4):
            for r in range(4): t[c*4+r] = s[((c+r)%4)*4+r]
        s = t
        if rnd < nr:
            t = [0]*16
            for c in range(4):
                a0,a1,a2,a3 = s[c*4:c*4+4]
                t[c*4+0] = _gmul(a0,2) ^ _gmul(a1,3) ^ a2 ^ a3
                t[c*4+1] = a0 ^ _gmul(a1,2) ^ _gmul(a2,3) ^ a3
                t[c*4+2] = a0 ^ a1 ^ _gmul(a2,2) ^ _gmul(a3,3)
                t[c*4+3] = _gmul(a0,3) ^ a1 ^ a2 ^ _gmul(a3,2)
            s = t
        k = w[rnd*4:(rnd+1)*4]
        s = [s[c*4+r] ^ k[c][r] for c in range(4) for r in range(4)]
    return bytes(s[r+4*c] for c in range(4) for r in range(4))

def _dec_block(b, w, nr):
    s = [b[r+4*c] ^ w[4*nr+c][r] for c in range(4) for r in range(4)]
    for rnd in range(nr-1, -1, -1):
        t = [0]*16
        for c in range(4):
            for r in range(4): t[c*4+r] = s[((c-r)%4)*4+r]
        s = [_INV[x] for x in t]
        k = w[rnd*4:(rnd+1)*4]
        s = [s[c*4+r] ^ k[c][r] for c in range(4) for r in range(4)]
        if rnd > 0:
            t = [0]*16
            for c in range(4):
                a0,a1,a2,a3 = s[c*4:c*4+4]
                t[c*4+0] = _gmul(a0,14) ^ _gmul(a1,11) ^ _gmul(a2,13) ^ _gmul(a3,9)
                t[c*4+1] = _gmul(a0,9) ^ _gmul(a1,14) ^ _gmul(a2,11) ^ _gmul(a3,13)
                t[c*4+2] = _gmul(a0,13) ^ _gmul(a1,9) ^ _gmul(a2,14) ^ _gmul(a3,11)
                t[c*4+3] = _gmul(a0,11) ^ _gmul(a1,13) ^ _gmul(a2,9) ^ _gmul(a3,14)
            s = t
    return bytes(s[r+4*c] for c in range(4) for r in range(4))

def aes_cbc_encrypt(data, key, iv):
    w, nr = _expand(key); out = bytearray(); prev = bytes(iv)
    padn = 16 - (len(data) % 16)
    data = data + bytes([padn])*padn
    for i in range(0, len(data), 16):
        blk = bytes(data[i+j] ^ prev[j] for j in range(16))
        enc = _enc_block(blk, w, nr)
        out += enc; prev = enc
    return bytes(out)

def aes_cbc_decrypt(data, key, iv):
    w, nr = _expand(key); out = bytearray(); prev = bytes(iv)
    for i in range(0, len(data)-15, 16):
        enc = data[i:i+16]
        dec = _dec_block(enc, w, nr)
        out += bytes(dec[j] ^ prev[j] for j in range(16))
        prev = enc
    return bytes(out)
# -----------------------------------------------------------------------


def _sign_headers():
    iv = uuid.uuid4().hex[:16]
    ts = int(time.time() * 1000)
    payload = json.dumps({'version': '3.6.6', 'appId': 'd7123193b285',
                          'uuid': DEV_UUID, 'timestamp': ts}, separators=(',', ':'))
    enc = aes_cbc_encrypt(payload.encode('utf-8'), KEY, iv.encode('utf-8'))
    sign = iv + base64.b64encode(enc).decode().replace('\n', '').replace('\r', '')
    h = dict(BHEAD)
    h.update({'sign': sign, 'version': '3.6.6', 'appId': 'd7123193b285',
              'uuid': DEV_UUID, 'timestamp': str(ts)})
    return h

def _request(url, body=None):
    h = _sign_headers()
    raw = http_post(url, body, h) if body else http_get(url, h)
    d = json.loads(raw)
    obj = d.get('obj')
    if not obj or not isinstance(obj, str): return None
    iv = obj[:16].encode('utf-8')
    plain = aes_cbc_decrypt(base64.b64decode(obj[16:]), KEY, iv)
    padn = plain[-1] if plain else 0
    if 1 <= padn <= 16 and plain[-padn:] == bytes([padn]) * padn:
        plain = plain[:-padn]
    return json.loads(plain.decode('utf-8'))

def _vitem(it):
    return {
        'vod_id': str(it.get('vodId', '')),
        'vod_name': str(it.get('vodName') or ''),
        'vod_pic': str(it.get('vodPic') or ''),
        'vod_remarks': str(it.get('vodRemarks') or ''),
    }

class Spider(A):
    def getName(self): return '👀 看么'
    def init(self, extend=''): pass
    def isVideoFormat(self, url): return False
    def manualVideoCheck(self): return False

    def homeContent(self, filter):
        arr = _request(API + '/v1-0/category')
        cls = []
        if isinstance(arr, list):
            for it in arr:
                cls.append({'type_id': str(it.get('typeId', '')),
                            'type_name': str(it.get('typeName') or '')})
        return {'class': cls}

    def categoryContent(self, tid, pg, filter, extend):
        pg = str(pg or '1')
        url = (API + '/v1-0/vods/by-category?current=' + pg +
               '&size=15&category=' + urllib.parse.quote(str(tid)))
        d = _request(url) or {}
        vids = [_vitem(it) for it in (d.get('records') or [])]
        return {'list': vids, 'page': int(pg) if pg.isdigit() else 1,
                'pagecount': int(d.get('pages') or 1), 'limit': 15,
                'total': int(d.get('total') or 0)}

    def searchContent(self, key, quick, pg='1'):
        url = (API + '/v1-0/vods/by-name?current=1&size=15&name=' +
               urllib.parse.quote(str(key)))
        d = _request(url) or {}
        return {'list': [_vitem(it) for it in (d.get('records') or [])]}

    def detailContent(self, ids):
        if not ids: return {'list': []}
        vid = str(ids[0])
        d = _request(API + '/v1-0/vods/detail/' + urllib.parse.quote(vid))
        if not d: return {'list': []}
        vod = {
            'vod_id': vid,
            'vod_name': str(d.get('vodName') or ''),
            'vod_pic': str(d.get('vodPicSlide') or d.get('vodPic') or ''),
            'vod_year': str(d.get('vodYear') or ''),
            'vod_area': str(d.get('vodArea') or ''),
            'vod_remarks': str(d.get('vodRemarks') or ''),
            'vod_actor': str(d.get('vodActor') or ''),
            'vod_director': str(d.get('vodDirector') or ''),
            'vod_content': str(d.get('vodContent') or d.get('vodBlurb') or ''),
        }
        froms, plays = [], []
        for ch in (d.get('playChannels') or []):
            code = str(ch.get('code') or '')
            name = str(ch.get('name') or code)
            serials = ch.get('serial') or []
            segs = []
            for i, s in enumerate(serials):
                segs.append(str(s) + '$' + code + '|' + vid + '|' + str(i + 1))
            if segs:
                froms.append(name)
                plays.append('#'.join(segs))
        vod['vod_play_from'] = '$$$'.join(froms)
        vod['vod_play_url'] = '$$$'.join(plays)
        return {'list': [vod]}

    def playerContent(self, flag, id, vipFlags):
        parts = str(id or '').split('|')
        if len(parts) < 3: return {'parse': 0, 'url': ''}
        code, vid, idx = parts[0], parts[1], parts[2]
        body = json.dumps({'code': code, 'seriousIndex': int(idx), 'vodId': vid}, separators=(',', ':'))
        d = _request(API + '/v2-0/vods/parse', body) or {}
        u = str(d.get('url') or '')
        if not u: return {'parse': 0, 'url': ''}
        ua = str(d.get('userAgent') or '') or UA
        return {'parse': 0, 'url': u, 'header': {'User-Agent': ua}}
