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

# 站点/名称：🦢 天鹅（csp_AppTe / api.bteys.com）
# 维护要点 / 排查顺序（改之前先读）：
#   1. 上游所有接口返回 {"code":1,"data":"<AES-CBC Base64>"}，key=fb2ab11fa8111d7f、iv=43xGSCM9PQX8lTgU；
#      解密尾部可能残留 1~16 个 padding 字节，json.loads 前统一 rstrip 控制字符。
#   2. 若首页/分类空：先测 /api/film/library?type=1&... 是否仍返回 code=1 及可解密 data。
#   3. 播放：优先直链 m3u8/mp4；app_parse 解析接口才发二次请求取 JSON.url。
#   4. 全站 header 必带 clientname=baitiane 与 version=220，缺失会被上游拒签。
# ======================================================

API = 'https://api.bteys.com'
CKEY = b'fb2ab11fa8111d7f'
CIV = b'43xGSCM9PQX8lTgU'
HEADERS = {'User-Agent': UA, 'clientname': 'baitiane', 'version': '220'}
KEEP_KEYS = ('selfbte','zijianm3u8','shvip','qsvip','SH4K','jsm3u8','1080zyk','bfzym3u8','ffm3u8','hnm3u8')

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


def _decrypt_b64(s):
    raw = aes_cbc_decrypt(base64.b64decode(s), CKEY, CIV)
    return raw.decode('utf-8', 'ignore').rstrip('\x00\x01\x02\x03\x04\x05\x06\x07\x08\x09\x0a\x0b\x0c\x0d\x0e\x0f\x10')

def _request(url):
    d = json.loads(http_get(url, HEADERS))
    data = d.get('data')
    if not data: return None
    try:
        return json.loads(_decrypt_b64(data))
    except Exception:
        return None

def _join(arr):
    if not arr: return ''
    return '/'.join(str(x) for x in arr if x)

def _vitem(it):
    return {
        'vod_id': str(it.get('id', '')),
        'vod_name': str(it.get('title') or it.get('name') or ''),
        'vod_pic': str(it.get('picUrl') or it.get('pic') or ''),
        'vod_remarks': str(it.get('msg') or it.get('remark') or ''),
    }

class Spider(A):
    def getName(self): return '🦢 天鹅'
    def init(self, extend=''): pass
    def isVideoFormat(self, url): return False
    def manualVideoCheck(self): return False

    def homeContent(self, filter):
        d = _request(API + '/api/film/library?type=1&ext_type=all&area=all&year=all&by=all&page=1&clientname=baitiane&version=220') or {}
        cls = []
        for t in ((d.get('Classify') or {}).get('types') or []):
            tid = str(t.get('type_id', ''))
            if tid and tid != 'all':
                cls.append({'type_id': tid, 'type_name': str(t.get('type_name') or tid)})
        return {'class': cls}

    def homeVideoContent(self):
        arr = _request(API + '/api/index/index?clientname=baitiane&version=220')
        vids = []
        if isinstance(arr, list):
            for sec in arr:
                for key in ('list', 'vidoes'):
                    for it in (sec.get(key) or []):
                        if isinstance(it, dict) and it.get('id'):
                            vids.append(_vitem(it))
        return {'list': vids}

    def categoryContent(self, tid, pg, filter, extend):
        pg = str(pg or '1')
        url = (API + '/api/film/library?type=' + urllib.parse.quote(str(tid)) +
               '&ext_type=all&area=all&year=all&by=all&page=' + pg +
               '&clientname=baitiane&version=220')
        d = _request(url) or {}
        vids = []
        for it in (d.get('Library') or []):
            vids.append({
                'vod_id': str(it.get('id', '')),
                'vod_name': str(it.get('title') or ''),
                'vod_pic': str(it.get('pic') or ''),
                'vod_remarks': str(it.get('remark') or ''),
            })
        return {'list': vids, 'page': int(pg) if pg.isdigit() else 1,
                'pagecount': 99, 'limit': 20, 'total': 999}

    def searchContent(self, key, quick, pg='1'):
        url = (API + '/api/search/searchvideo?keyword=' + urllib.parse.quote(str(key)) +
               '&page=1&pagesize=10&clientname=baitiane&version=220')
        arr = _request(url)
        vids = []
        if isinstance(arr, list):
            for it in arr:
                vids.append({
                    'vod_id': str(it.get('id', '')),
                    'vod_name': str(it.get('title') or ''),
                    'vod_pic': str(it.get('pic') or ''),
                    'vod_remarks': str(it.get('remark') or ''),
                })
        return {'list': vids}

    def detailContent(self, ids):
        if not ids: return {'list': []}
        vid = str(ids[0])
        d = _request(API + '/api/index/detail?id=' + urllib.parse.quote(vid) + '&clientname=baitiane&version=220') or {}
        det = d.get('detail') or {}
        if not det: return {'list': []}
        vod = {
            'vod_id': str(det.get('id') or vid),
            'vod_name': str(det.get('title') or ''),
            'vod_pic': str(det.get('pic') or ''),
            'vod_year': str(det.get('year') or ''),
            'vod_content': str(det.get('blurb') or ''),
            'vod_actor': _join(det.get('actors')),
            'vod_director': _join(det.get('director')),
            'vod_area': _join(det.get('area')),
        }
        froms, plays = [], []
        for p in (det.get('players') or []):
            key = str(p.get('key') or '')
            ap = p.get('app_parse') or {}
            purl = str(ap.get('url') or '').strip()
            segs = []
            for d2 in (p.get('datas') or []):
                text = str(d2.get('text') or '正片')
                u = str(d2.get('play_url') or '').strip()
                if not u: continue
                if u.startswith('http'):
                    segs.append(text + '$' + u)
                elif purl:
                    segs.append(text + '$' + purl + urllib.parse.quote(u, safe=''))
            if segs and (key in KEEP_KEYS or purl):
                froms.append(str(p.get('name') or key))
                plays.append('#'.join(segs))
        vod['vod_play_from'] = '$$$'.join(froms)
        vod['vod_play_url'] = '$$$'.join(plays)
        return {'list': [vod]}

    def playerContent(self, flag, id, vipFlags):
        u = str(id or '')
        if not u.startswith('http'):
            return {'parse': 0, 'url': ''}
        # 直链 m3u8/mp4 直接播；app_parse 解析接口才请求并取 JSON.url
        if any(ext in u.lower() for ext in ('.m3u8', '.mp4', '.flv', '.ts')):
            return {'parse': 0, 'url': u, 'header': HEADERS}
        try:
            d = json.loads(http_get(u, HEADERS))
            ru = str(d.get('url') or '')
            if ru: return {'parse': 0, 'url': ru, 'header': HEADERS}
        except Exception:
            pass
        return {'parse': 0, 'url': u, 'header': HEADERS}
