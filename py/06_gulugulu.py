# -*- coding: utf-8 -*-
import base64 as _b64, zlib as _zl
_K = bytes([0x5A, 0x37, 0x91, 0xC4, 0x2E, 0x88])
def _d(_s):
    _x = _zl.decompress(_b64.b64decode(_s))
    return bytes(_x[_i] ^ _K[_i % 6] for _i in range(len(_x))).decode('utf-8')
# ============================================================
# 扩展参数说明（TVBox 配置里 spider 的 ext 字段）
# ============================================================
# 格式：key=value&key=value，或 JSON 对象。
# 示例："ext":"ver=2.3.0&probe=0&proxy=https://host:port"
#
#   ver=2.3.0    指定 App 版本号（默认自动探测）；版本被服务端拒绝时用它强制指定
#   throttle=2.5  令牌桶补充速率（令牌/秒），0 = 不限流
#   burst=5      令牌桶容量（最大并发查询数）
#   probe=0      关闭版本自愈（零额外请求）
#   proxy=...    代理配置，三种格式：
#                   1) proxy=http://user:pass@host:port
#                   2) proxy=https://host:port
#                   3) proxy={"http":"...", "https":"..."}
#   debug=1      调试模式：失败原因与诊断信息直接显示在页面上
#   lines=...    线路指令：调序/改组/改名，不改代码即可生效
#                   紧凑串： "rose=P:1,NBY=C:0,newXX=新名:4K:0"
#                   语法  ： code=显示名:组:位次（均可省略）
#                   JSON  ： {"code": ["显示名?", "组?", "位次?"], ...}
# 也可用环境变量 HTTP_PROXY / HTTPS_PROXY。
# 所有请求复用同一 Session；不发 X-Forwarded-For 等代理泄露头。
# ============================================================

import base64,hashlib,hmac,json,os,re,secrets,threading,time,zlib
from urllib.parse import quote, urlparse, parse_qs




_gabi97341953 = 0xE1000000000000000000000000000000
_gxns96679530 = 0x11B
_gsuq71313531 = 0xFFFFFFFF00000001000000000000000000000000FFFFFFFFFFFFFFFFFFFFFFFF
_getn39674953 = _gsuq71313531 - 3
_gltz44293054 = 0x5AC635D8AA3A93E7B3EBBD55769886BC651D06B0CC53B0F63BCE3C3E27D2604B
_gbgx47338602 = 0xFFFFFFFF00000000FFFFFFFFFFFFFFFFBCE6FAADA7179E84F3B9CAC2FC632551
_gvmd06332837 = (0x6B17D1F2E12C4247F8BCE6E563A440F277037D812DEB33A0F4A13945D898C296,
         0x4FE342E2FE1A7F9B8EE7EB4A7C0F9E162BCE33576B315ECECBB6406837BF51F5)
_guxt03165543 = (_d('eNrjklr8UQIABIIB0Q=='), _d('eNrTYl3yCQAC9QHG'), _d('eNrTDPq0RWZvjusCABTOBEw='), _d('eNoTqTs0ge9GOeuSTwAX8QTd'))
def _fodn31473483(a):
    b = a << 1
    if b & 0x100:
        b ^= _gxns96679530
    return b & 0xFF
def _fkts85094685(a, b):
    result = 0
    while b:
        if b & 1:
            result ^= a
        hi = a & 0x80
        a = (a << 1) & 0xFF
        if hi:
            a ^= 0x1B
        b >>= 1
    return result
def _fsto38600680():
    exp = [0] * 256
    log = [0] * 256
    x = 1
    for i in range(255):
        exp[i] = x
        log[x] = i
        x = _fkts85094685(x, 0x03)
    sbox = [0] * 256
    inv_sbox = [0] * 256
    for i in range(256):
        inv = 0 if i == 0 else exp[(255 - log[i]) % 255]
        t = inv
        s = inv
        for _ in range(4):
            s = ((s << 1) | (s >> 7)) & 0xFF
            t ^= s
        sbox[i] = t ^ 0x63
        inv_sbox[sbox[i]] = i
    return bytes(sbox), bytes(inv_sbox)
_pc_SBOX, _pc_INV_SBOX = _fsto38600680()
def _fvzb18446189():
    te0, te1, te2, te3 = [], [], [], []
    for index in range(256):
        s = _pc_SBOX[index]
        s2 = _fodn31473483(s)
        s3 = s2 ^ s
        w = (s2 << 24) | (s << 16) | (s << 8) | s3
        te0.append(w)
        te1.append(((w >> 8) | (w << 24)) & 0xFFFFFFFF)
        te2.append(((w >> 16) | (w << 16)) & 0xFFFFFFFF)
        te3.append(((w >> 24) | (w << 8)) & 0xFFFFFFFF)
    return te0, te1, te2, te3
_pc_TE0, _pc_TE1, _pc_TE2, _pc_TE3 = _fvzb18446189()
_ggei55820238 = {}
_gmdy93554257 = {}
def _fnqz33174504(key):

    cached = _ggei55820238.get(key)
    if cached is not None:
        return cached
    table = _fjoq11436636(key)
    words = []
    for row in table:
        for i in range(4):
            words.append(int.from_bytes(row[i * 4:i * 4 + 4], _d('eNqziPsGAAJdAY0=')))
    _ggei55820238[key] = words
    return words
def _fjoq11436636(key):
    rcon = 1
    words = [list(key[i:i + 4]) for i in range(0, 32, 4)]
    while len(words) < 60:
        temp = words[-1][:]
        if len(words) % 8 == 0:
            temp = temp[1:] + temp[:1]
            temp = [_pc_SBOX[b] for b in temp]
            temp[0] ^= rcon
            rcon = _fodn31473483(rcon)
        elif len(words) % 8 == 4:
            temp = [_pc_SBOX[b] for b in temp]
        words.append([words[-8][i] ^ temp[i] for i in range(4)])
    return [sum((words[i:i + 4]), []) for i in range(0, 60, 4)]
def _fjgu10277730(state, encrypt=True):
    out = [0] * 16
    for r in range(4):
        for c in range(4):
            out[r + 4 * c] = state[r + 4 * ((c + (r if encrypt else -r)) % 4)]
    return out
def _fgkm47729881(state):
    out = state[:]
    for c in range(4):
        a = out[0 + 4 * c]
        b = out[1 + 4 * c]
        d = out[2 + 4 * c]
        e = out[3 + 4 * c]
        t = a ^ b ^ d ^ e
        out[0 + 4 * c] = a ^ t ^ _fodn31473483(a ^ b)
        out[1 + 4 * c] = b ^ t ^ _fodn31473483(b ^ d)
        out[2 + 4 * c] = d ^ t ^ _fodn31473483(d ^ e)
        out[3 + 4 * c] = e ^ t ^ _fodn31473483(e ^ a)
    return out
def _flfb82529286(x):
    return _fodn31473483(_fodn31473483(_fodn31473483(x))) ^ x
def _fdwt64981137(x):
    return _fodn31473483(_fodn31473483(_fodn31473483(x))) ^ _fodn31473483(x) ^ x
def _fkix42232205(x):
    return _fodn31473483(_fodn31473483(_fodn31473483(x))) ^ _fodn31473483(_fodn31473483(x)) ^ x
def _fchf94690254(x):
    return _fodn31473483(_fodn31473483(_fodn31473483(x))) ^ _fodn31473483(_fodn31473483(x)) ^ _fodn31473483(x)
def _fcry03860360(state):
    out = state[:]
    for c in range(4):
        a = out[0 + 4 * c]
        b = out[1 + 4 * c]
        d = out[2 + 4 * c]
        e = out[3 + 4 * c]
        out[0 + 4 * c] = _fchf94690254(a) ^ _fdwt64981137(b) ^ _fkix42232205(d) ^ _flfb82529286(e)
        out[1 + 4 * c] = _flfb82529286(a) ^ _fchf94690254(b) ^ _fdwt64981137(d) ^ _fkix42232205(e)
        out[2 + 4 * c] = _fkix42232205(a) ^ _flfb82529286(b) ^ _fchf94690254(d) ^ _fdwt64981137(e)
        out[3 + 4 * c] = _fdwt64981137(a) ^ _fkix42232205(b) ^ _flfb82529286(d) ^ _fchf94690254(e)
    return out
def _fplr67631097(block, rk):

    t0 = _pc_TE0
    t1 = _pc_TE1
    t2 = _pc_TE2
    t3 = _pc_TE3
    s0 = int.from_bytes(block[0:4], _d('eNqziPsGAAJdAY0=')) ^ rk[0]
    s1 = int.from_bytes(block[4:8], _d('eNqziPsGAAJdAY0=')) ^ rk[1]
    s2 = int.from_bytes(block[8:12], _d('eNqziPsGAAJdAY0=')) ^ rk[2]
    s3 = int.from_bytes(block[12:16], _d('eNqziPsGAAJdAY0=')) ^ rk[3]
    for r in range(1, 14):
        i = r << 2
        a0 = t0[s0 >> 24] ^ t1[(s1 >> 16) & 0xFF] ^ t2[(s2 >> 8) & 0xFF] ^ t3[s3 & 0xFF] ^ rk[i]
        a1 = t0[s1 >> 24] ^ t1[(s2 >> 16) & 0xFF] ^ t2[(s3 >> 8) & 0xFF] ^ t3[s0 & 0xFF] ^ rk[i + 1]
        a2 = t0[s2 >> 24] ^ t1[(s3 >> 16) & 0xFF] ^ t2[(s0 >> 8) & 0xFF] ^ t3[s1 & 0xFF] ^ rk[i + 2]
        a3 = t0[s3 >> 24] ^ t1[(s0 >> 16) & 0xFF] ^ t2[(s1 >> 8) & 0xFF] ^ t3[s2 & 0xFF] ^ rk[i + 3]
        s0, s1, s2, s3 = a0, a1, a2, a3
    sb = _pc_SBOX
    w0 = (sb[s0 >> 24] << 24) | (sb[(s1 >> 16) & 0xFF] << 16) | (sb[(s2 >> 8) & 0xFF] << 8) | sb[s3 & 0xFF]
    w1 = (sb[s1 >> 24] << 24) | (sb[(s2 >> 16) & 0xFF] << 16) | (sb[(s3 >> 8) & 0xFF] << 8) | sb[s0 & 0xFF]
    w2 = (sb[s2 >> 24] << 24) | (sb[(s3 >> 16) & 0xFF] << 16) | (sb[(s0 >> 8) & 0xFF] << 8) | sb[s1 & 0xFF]
    w3 = (sb[s3 >> 24] << 24) | (sb[(s0 >> 16) & 0xFF] << 16) | (sb[(s1 >> 8) & 0xFF] << 8) | sb[s2 & 0xFF]
    return ((w0 ^ rk[56]).to_bytes(4, _d('eNqziPsGAAJdAY0=')) + (w1 ^ rk[57]).to_bytes(4, _d('eNqziPsGAAJdAY0='))
            + (w2 ^ rk[58]).to_bytes(4, _d('eNqziPsGAAJdAY0=')) + (w3 ^ rk[59]).to_bytes(4, _d('eNqziPsGAAJdAY0=')))
def _fyhu02036667(block, round_keys):
    state = [s ^ k for s, k in zip(block, round_keys[14])]
    for r in range(13, 0, -1):
        state = _fjgu10277730(state, False)
        state = [_pc_INV_SBOX[b] for b in state]
        state = [s ^ k for s, k in zip(state, round_keys[r])]
        state = _fcry03860360(state)
    state = _fjgu10277730(state, False)
    state = [_pc_INV_SBOX[b] for b in state]
    return bytes([s ^ k for s, k in zip(state, round_keys[0])])
def _fzmx89004616(data, block_size=16):
    block_size = int(block_size)
    if block_size < 1 or block_size > 255:
        raise ValueError(_d('eNozjny+1OmhnfjnFY6vDcUfrQ15CwBVMglw'))
    data = bytes(data)
    size = block_size - (len(data) % block_size)
    return data + bytes([size]) * size
def _fast39661947(data, block_size=16):
    block_size = int(block_size)
    if block_size < 1 or block_size > 255:
        raise ValueError(_d('eNozjny+1OmhnfjnFY6vDcUfrQ15CwBVMglw'))
    data = bytes(data)
    if not data or len(data) % block_size:
        raise ValueError(_d('eNozjny+1OmhnfjB/tzbueJfl0a9rIr+ssrzjxEAp6ANdA=='))
    size = data[-1]
    if size < 1 or size > block_size or data[-size:] != bytes([size]) * size:
        raise ValueError(_d('eNozjny+1OmhnfjB/tzbueIPl3q9MY78BgBzAArr'))
    return data[:-size]
def _flmb35801894(key, iv, data):
    round_keys = _fnqz33174504(key)
    previous = bytes(iv)
    out = bytearray()
    for i in range(0, len(data), 16):
        block = bytes(b ^ p for b, p in zip(data[i:i + 16], previous))
        enc = _fplr67631097(block, round_keys)
        out += enc
        previous = enc
    return bytes(out)
def _fnrk52640849(key, iv, data):
    round_keys = _fjoq11436636(key)
    previous = bytes(iv)
    out = bytearray()
    for i in range(0, len(data), 16):
        block = data[i:i + 16]
        dec = _fyhu02036667(block, round_keys)
        out += bytes(b ^ p for b, p in zip(dec, previous))
        previous = block
    return bytes(out)
def _fyxo23270688(x, y):
    z = 0
    for i in range(128):
        if (x >> (127 - i)) & 1:
            z ^= y
        if y & 1:
            y = (y >> 1) ^ _gabi97341953
        else:
            y >>= 1
    return z
def _fwua95030113(v):

    if v & 1:
        return (v >> 1) ^ _gabi97341953
    return v >> 1
def _frsf27874918(h):
    table = _gmdy93554257.get(h)
    if table is not None:
        return table
    base = [h, _fwua95030113(h)]
    base.append(_fwua95030113(base[1]))
    base.append(_fwua95030113(base[2]))
    m = [0] * 16
    for i in range(16):
        value = 0
        for bit in range(4):
            if i & (1 << bit):
                value ^= base[3 - bit]
        m[i] = value
    _gmdy93554257[h] = m
    return m
def _feao56280535(x, table):
    z = 0
    for i in range(32):
        z = _fwua95030113(_fwua95030113(_fwua95030113(_fwua95030113(z))))
        z ^= table[(x >> (i * 4)) & 0xF]
    return z
def _fwuv05652375(h, aad, ciphertext):
    table = _frsf27874918(h)
    y = 0
    for i in range(0, len(aad), 16):
        block = int.from_bytes(aad[i:i + 16].ljust(16, b"\x00"), _d('eNqziPsGAAJdAY0='))
        y = _feao56280535(y ^ block, table)
    for i in range(0, len(ciphertext), 16):
        block = int.from_bytes(ciphertext[i:i + 16].ljust(16, b"\x00"), _d('eNqziPsGAAJdAY0='))
        y = _feao56280535(y ^ block, table)
    lengths = (len(aad) * 8).to_bytes(8, _d('eNqziPsGAAJdAY0=')) + (len(ciphertext) * 8).to_bytes(8, _d('eNqziPsGAAJdAY0='))
    return _feao56280535(y ^ int.from_bytes(lengths, _d('eNqziPsGAAJdAY0=')), table)
def _fexx27945125(key, nonce, data, aad=b""):
    round_keys = _fnqz33174504(key)
    h = int.from_bytes(_fplr67631097(b"\x00" * 16, round_keys), _d('eNqziPsGAAJdAY0='))
    j0 = nonce + b"\x00\x00\x00\x01"
    counter = int.from_bytes(j0, _d('eNqziPsGAAJdAY0='))
    out = bytearray()
    for i in range(0, len(data), 16):
        counter += 1
        keystream = _fplr67631097(counter.to_bytes(16, _d('eNqziPsGAAJdAY0=')), round_keys)
        chunk = data[i:i + 16]
        out += bytes(b ^ k for b, k in zip(chunk, keystream))
    ciphertext = bytes(out)
    s = _fwuv05652375(h, aad, ciphertext)
    tag_block = _fplr67631097(j0, round_keys)
    tag = (s ^ int.from_bytes(tag_block, _d('eNqziPsGAAJdAY0='))).to_bytes(16, _d('eNqziPsGAAJdAY0='))[:16]
    return ciphertext, tag
def _fvfq99918764(key, nonce, data, tag, aad=b""):
    round_keys = _fnqz33174504(key)
    h = int.from_bytes(_fplr67631097(b"\x00" * 16, round_keys), _d('eNqziPsGAAJdAY0='))
    j0 = nonce + b"\x00\x00\x00\x01"
    s = _fwuv05652375(h, aad, data)
    tag_block = _fplr67631097(j0, round_keys)
    expected = (s ^ int.from_bytes(tag_block, _d('eNqziPsGAAJdAY0='))).to_bytes(16, _d('eNqziPsGAAJdAY0='))[:16]
    if not hmac.compare_digest(expected, tag):
        raise ValueError(_d('eNqTLbnzJOqlrfiftbFPrZ0/rQEASTsI8A=='))
    counter = int.from_bytes(j0, _d('eNqziPsGAAJdAY0='))
    out = bytearray()
    for i in range(0, len(data), 16):
        counter += 1
        keystream = _fplr67631097(counter.to_bytes(16, _d('eNqziPsGAAJdAY0=')), round_keys)
        chunk = data[i:i + 16]
        out += bytes(b ^ k for b, k in zip(chunk, keystream))
    return bytes(out)
def _flot26194354(a, m):
    if m == 1:
        return 0
    t, newt = 0, 1
    r, newr = m, a % m
    while newr:
        q = r // newr
        t, newt = newt, t - q * newt
        r, newr = newr, r - q * newr
    if r != 1:
        raise ValueError(_d('eNozidi40vGNfvSHbXwPTRy/bIt9CwBUowmc'))
    return t % m
def _fuzu57852222(point):
    if point is None:
        return None
    x, y = point
    if y == 0:
        return None
    lam = (3 * x * x + _getn39674953) * _flot26194354(2 * y, _gsuq71313531) % _gsuq71313531
    x3 = (lam * lam - 2 * x) % _gsuq71313531
    y3 = (lam * (x - x3) - y) % _gsuq71313531
    return (x3, y3)
def _flkj12848532(p1, p2):
    if p1 is None:
        return p2
    if p2 is None:
        return p1
    x1, y1 = p1
    x2, y2 = p2
    if x1 == x2:
        if (y1 + y2) % _gsuq71313531 == 0:
            return None
        return _fuzu57852222(p1)
    lam = (y2 - y1) * _flot26194354(x2 - x1, _gsuq71313531) % _gsuq71313531
    x3 = (lam * lam - x1 - x2) % _gsuq71313531
    y3 = (lam * (x1 - x3) - y1) % _gsuq71313531
    return (x3, y3)
def _fgeo51447258(k, point):
    result = None
    addend = point
    while k:
        if k & 1:
            result = _flkj12848532(result, addend)
        addend = _fuzu57852222(addend)
        k >>= 1
    return result
class _ftdg66525875(object):

    __slots__ = (_d('eNpTAgAAIwAj'), _d('eNpTBgAAJAAk'))
    def __init__(self, x, y):
        self.x = int(x)
        self.y = int(y)
    def __mul__(self, scalar):
        shared = _fgeo51447258(int(scalar), (self.x, self.y))
        if shared is None:
            raise ValueError(_d('eNqTL7naw/fDNO7/Br6XeuI/Vnk8NIl7uhcAfKYLeA=='))
        return _ftdg66525875(shared[0], shared[1])
    __rmul__ = __mul__
class _fnmk21678163(object):
    __slots__ = (_d('eNrTivixKuomAAolA1g='),)
    def __init__(self, x, y):
        self.pointQ = _ftdg66525875(x, y)
class _fbue88989834(object):
    __slots__ = (_d('eNqzAwAAPwA/'), _d('eNpjdX+yzOmhJQALoQMz'))
    def __init__(self, d, x, y):
        self.d = int(d)
        self._public = _fnmk21678163(x, y)
    def public_key(self):
        return self._public
class _fsuk04211134(object):

    @staticmethod
    def generate(curve=_d('eNrjklr8UQIABIIB0Q=='), randfunc=None):
        if curve not in _guxt03165543:
            raise ValueError(_d('eNrTj3y0Me6HqevThV4rLJ0eb/LeVCX0CAB2ywrf') % (curve,))
        d = secrets.randbelow(_gbgx47338602 - 1) + 1
        point = _fgeo51447258(d, _gvmd06332837)
        return _fbue88989834(d, point[0], point[1])
    @staticmethod
    def construct(curve=_d('eNrjklr8UQIABIIB0Q=='), point_x=None, point_y=None):
        if curve not in _guxt03165543:
            raise ValueError(_d('eNrTj3y0Me6HqevThV4rLJ0eb/LeVCX0CAB2ywrf') % (curve,))
        if point_x is None or point_y is None:
            raise ValueError(_d('eNrjklr8UWKFVsSPVVErNIIebHT/Ze+ycYvjQxPnc3v4XpoEQ9l7AYj8E/0='))
        return _fnmk21678163(int(point_x), int(point_y))
class _fpzr67643839(object):
    __slots__ = (_d('eNpjjfmyFwAD0QIT'), _d('eNpjjXsOAAG1AUs='))
    def __init__(self, key, iv):
        key = bytes(key)
        if len(key) != 32:
            raise ValueError(_d('eNoBHgDh/xtywukcvWwX46Ff/TNF9LcO6XoEo+lM8S5Ssa9L8e+SD/I='))
        if iv is None:
            raise ValueError(_d('eNqTLL30xPm5XdDGbd4/9eMeL4xdYR25sbcCAJEQDAo='))
        iv = bytes(iv)
        if len(iv) != 16:
            raise ValueError(_d('eNqTLL30JP1eVdST7VErLII2fpVYYeH3dGEsAJbsDFQ='))
        self._key = key
        self._iv = iv
    def encrypt(self, data):
        data = bytes(data)
        if len(data) % 16:
            raise ValueError(_d('eNoBKADX/xl10uRK6S5WsahL5j1D+eRD/SlDsaZLqDsX/LFC/DNH/aEO5zwXoPKvghUI'))
        if not data:
            return b""
        return _flmb35801894(self._key, self._iv, data)
    def decrypt(self, data):
        data = bytes(data)
        if len(data) % 16:
            raise ValueError(_d('eNoBKADX/xl10uRK6S5WsahL5j1D+eRD/SlDsaZLqDsX/LFC/DNH/aEO5zwXoPKvghUI'))
        if not data:
            return b""
        return _fnrk52640849(self._key, self._iv, data)
class _fihi25665080(object):
    __slots__ = (_d('eNpjjfmyFwAD0QIT'), _d('eNpjjfy3yvctAAleA0E='), _d('eNpjjfqwvPCJfSQAENAD5A=='))
    def __init__(self, key, nonce, mac_len=16):
        key = bytes(key)
        if len(key) != 32:
            raise ValueError(_d('eNoBHgDh/xtywukcvWwX46Ff/TNF9LcO6XoEo+lM8S5Ssa9L8e+SD/I='))
        if nonce is None:
            raise ValueError(_d('eNqTLbnzxPm5XdDGbd4/9eMeL4xdYS3+f7XDa3sArDUNMw=='))
        nonce = bytes(nonce)
        if len(nonce) < 8:
            raise ValueError(_d('eNqTLbnzxOG5SciXJ85/NZ03LvNeYe28cYX3SyD7D98rZecv2wE6jxH8'))
        if mac_len not in (12, 13, 14, 15, 16):
            raise ValueError(_d('eNrTj3y0Me6HqevThV4rxMsuPXF6axLwdA0AhEUL6w=='))
        self._key = key
        self._nonce = nonce
        self._mac_len = mac_len
    def encrypt_and_digest(self, data):
        ciphertext, tag = _fexx27945125(self._key, self._nonce, bytes(data))
        return ciphertext, tag[:self._mac_len]
    def decrypt_and_verify(self, ciphertext, received_mac_tag):
        return _fvfq99918764(
            self._key, self._nonce, bytes(ciphertext), bytes(received_mac_tag)
        )
class _fqrj94889595(object):

    block_size = 16
    key_size = 32
    MODE_CBC = 2
    MODE_GCM = 11
    @staticmethod
    def new(key, mode, *args, **kwargs):
        if mode == _fqrj94889595.MODE_CBC:
            iv = args[0] if args else kwargs.get(_d('eNozdgQAAKkAdQ=='))
            return _fpzr67643839(key, iv)
        if mode == _fqrj94889595.MODE_GCM:
            nonce = args[0] if args else kwargs.get(_d('eNozifi/3BsABv8Cfg=='))
            return _fihi25665080(key, nonce, kwargs.get(_d('eNozD/s02+mtCQANhgN+'), 16))
        raise ValueError(_d('eNrTj3y0Me6HqevThV4rpIsOPXF+bhe0+gn3LwCccwzl') % (mode,))


try:
    from Crypto.Cipher import AES
    from Crypto.PublicKey import ECC
    from Crypto.Util.Padding import pad, unpad
    CRYPTO_BACKEND = _d('eNrT8vu0LfyHXsTX1c5vASjMBsY=')
except Exception:
    AES = _fqrj94889595
    ECC = _fsuk04211134
    pad = _fzmx89004616
    unpad = _fast39661947
    CRYPTO_BACKEND = _d('eNrTcnq8kPmHsvPP1Q4AHZEFNg==')
from base.spider import Spider

try:
    import requests
    HAS_REQUESTS = True
except Exception:
    HAS_REQUESTS = False
API_URL = _d('eNoBJADb/zJD5bQUp3UGofcAvG8ZoPccpmgFq/UXsWIAvqVe+HVV/+tYujlWEjA=')








API_CANDIDATES = (
    _d('eNozcn66RWR5KdvC7wx78iUXfJdZlsG6+qv4xiQGAKDeC7E='),
    _d('eNozcn66JXZTqcSCL7LL8pj2f5XdVcK6+J/UnkwAnscMVg=='),
    _d('eNozcn66RWR5KdvC7wx78iUXfJdZlsG6+qv4xiR+AKDtC8A='),
    _d('eNozcn66RWR5KdvC7wx78iUXfJdZlsG6+qv4xiR2AKDlC7g='),
)

API_PROBE_PATH = _d('eNorDXu4hfGXfuTTtc5vy93/rXB/rQwAZvQKXw==')

API_PATH_SUFFIX = _d('eNorDXu4hfGVicTzbwAcCgV1')

_API_BASE = API_CANDIDATES[0]

_API_BASE_TS = 0

_API_PROBE_INTERVAL = 300
USER_AGENT = _d('eNqTC3u8gXF3CdvCJ2xvrF2f/nN/XgwAWQwJuQ==')



PLAYER_UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
             "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")


PLAYER_HEADERS_BY_HOST = {}


DEFAULT_PLAYER_HEADERS = {
    _d('eNrjd/myjfmkbdD/DQAYNQUI'): PLAYER_UA,
}


PARSER_UA = PLAYER_UA






_PARSE_MIN_INTERVAL = 1.5
_PARSE_FAIL_THRESHOLD = 3
_PARSE_COOLDOWN = 60
_PARSE_COOLDOWN_MAX = 900

_PARSE_HOST_MIN_INTERVAL = 2.5

_PARSE_MAX_WAIT = 4.0

_PARSE_RETRY = 2

_PARSE_RETRY_DELAY = 1.2












_PARSE_FAMILY_KEYS = {

    _d('eNoBIgDd/zJD5bRdsnUY8qtI7j9Sv/VC4iIZ8qtDsmkFofUepztH+OszdxHi'): [
        _d('eNoBIADf/zJD5bRdsnUY8qsa43QG/a5WpjlY/P4dumoGoetP+DMYEEMQVg=='),
        _d('eNoBIgDd/zJD5bRdsnUY8qtI7j9Sv/VC4iIZ8qtDsmkFofQepztH+OszcBHh'),
    ],
    _d('eNozcn66JXZTqcSn1R7v7IP2f3V6pCT5abXzcmv3H68B0wAPDg=='): [
        _d('eNoBIgDd/zJD5bRdsnUY8qtI7j9Sv/VC4iIZ8qtDsmkFofUepztH+OszdxHi'),
        _d('eNoBIADf/zJD5bRdsnUY8qsa43QG/a5WpjlY/P4dumoGoetP+DMYEEMQVg=='),
    ],
    _d('eNoBIADf/zJD5bRdsnUY8qtI7j9SvKVe4XQG/a5WpjlY/OtP+DMYFXIQ2g=='): [
        _d('eNoBIgDd/zJD5bRdsnUY8qtI7j9Sv/VC4iIZ8qtDsmkFofUepztH+OszdxHi'),
        _d('eNoBIADf/zJD5bRdsnUY8qsa43QG/a5WpjlY/P4dumoGoetP+DMYEEMQVg=='),
    ],
}

_PARSE_FAMILY_OF = {
    _d('eNoBIgDd/zJD5bRdsnUY8qtI7j9Sv/VC4iIZ8qtDsmkFofQepztH+OszcBHh'): _d('eNrLjv69BwAFcwJ+'),
    _d('eNoBIgDd/zJD5bRdsnUY8qtI7j9Sv/VC4iIZ8qtDsmkFofUepztH+OszdxHi'): _d('eNrLjv69BwAFcwJ+'),
    _d('eNozcn66JXZTqcSn1R7v7IP2f3V6pCT5abXzcmv3H68B0wAPDg=='): _d('eNrLjv69BwAFcwJ+'),
    _d('eNoBIADf/zJD5bRdsnUY8qtI7j9SvKVe4XQG/a5WpjlY/OtP+DMYFXIQ2g=='): _d('eNrLjv69BwAFcwJ+'),
    _d('eNoBIADf/zJD5bRdsnUY8qsa43QG/a5WpjlY/P4dumoGoetP+DMYEEMQVg=='): _d('eNrLjv69BwAFcwJ+'),
}

_PARSE_ENDPOINT_FALLBACKS = {


    _d('eNoBIgDd/zJD5bRdsnUY8qtI7j9Sv/VC4iIZ8qtDsmkFofQepztH+OszcBHh'): [_d('eNoBIgDd/zJD5bRdsnUY8qtI7j9Sv/VC4iIZ8qtDsmkFofUepztH+OszdxHi'),],
    _d('eNozcn66JXZTqcSn1R7v7IP2f3V6pCT5abXzcmv3H68B0wAPDg=='): [_d('eNoBIgDd/zJD5bRdsnUY8qtI7j9Sv/VC4iIZ8qtDsmkFofUepztH+OszdxHi'),],
    _d('eNoBIADf/zJD5bRdsnUY8qsa43QG/a5WpjlY/P4dumoGoetP+DMYEEMQVg=='): [],
}



_PARSE_FAMILY_KEY_BORROW = {
    _d('eNoBIgDd/zJD5bRdsnUY8qtI7j9Sv/VC4iIZ8qtDsmkFofQepztH+OszcBHh'): [
        _d('eNoBIADf/zJD5bRdsnUY8qsa43QG/a5WpjlY/P4dumoGoetP+DMYEEMQVg=='),
    ],
    _d('eNoBIgDd/zJD5bRdsnUY8qtI7j9Sv/VC4iIZ8qtDsmkFofUepztH+OszdxHi'): [
        _d('eNoBIADf/zJD5bRdsnUY8qsa43QG/a5WpjlY/P4dumoGoetP+DMYEEMQVg=='),
    ],
    _d('eNozcn66JXZTqcSn1R7v7IP2f3V6pCT5abXzcmv3H68B0wAPDg=='): [
        _d('eNoBIADf/zJD5bRdsnUY8qsa43QG/a5WpjlY/P4dumoGoetP+DMYEEMQVg=='),
    ],
    _d('eNoBIADf/zJD5bRdsnUY8qtI7j9SvKVe4XQG/a5WpjlY/OtP+DMYFXIQ2g=='): [
        _d('eNoBIADf/zJD5bRdsnUY8qsa43QG/a5WpjlY/P4dumoGoetP+DMYEEMQVg=='),
    ],
}

_PARSE_ENDPOINT_KEYS = {
    _d('eNoBIADf/zJD5bRdsnUY8qsa43QG/a5WpjlY/P4dumoGoetP+DMYEEMQVg=='): _d('eNoBJADb/2xT8/McsG9TvKccumIapadL7XcOoPxLpWwA8PQf7TwA8vdIsFnuEvc='),
    _d('eNoBIgDd/zJD5bRdsnUY8qtI7j9Sv/VC4iIZ8qtDsmkFofUepztH+OszdxHi'): _d('eNoBJADb/2xT8/McsG9TvKccumIapadL7XcOoPxLpWwA8PQf7TwA8vdIsFnuEvc='),
}






_QUOTA_MARKS = (
    _d('eNrb36CsM8Fs/35FhalMexaYKG3i2D/ZTKfRfk+bsPIawz2LFAHmFA1f'),
    _d('eNrbs1pQsUt/0ww1pflce7dqKO222LyOUXGZHQB8AQmk'),
    _d('eNrb1yOttFN3z2pBxS79TTPUlOZzAQBHzgb7'),
    _d('eNrbNENNaT7X3q0aSrst9jcoK+9S2D9TFgBh8gi/'),
    _d('eNrTdvq3wX+Fvf+nhd5v7IMBM+sG/Q=='),
    _d('eNqzC/uxInyFWdyftVEr7P0/LfR+Yx8MAG1GCl0='),
    _d('eNqzC/uxInyFttO/Df4AIOIFng=='),
)


_QUOTA_EXHAUSTED = {}


def _fnot87973541():

    lt = time.localtime()
    return _d('eNqrZ1+6gHltFuvXl9w7MoIBLV8GRw==') % (lt.tm_year, lt.tm_mon, lt.tm_mday)


def _fdez08509895():

    lt = time.localtime()
    try:
        nxt = time.mktime((lt.tm_year, lt.tm_mon, lt.tm_mday + 1,
                           0, 0, 5, 0, 0, -1))
        return max(60.0, nxt - time.time())
    except Exception:
        return 3600.0



_STATE_KEY = b"\x7d\x31\xa4\xf2\x6b\x09\xc5\xe8\x3a\x1f"

def _fbaj65357753(text):





    if not text:
        return text
    try:
        raw = str(text).encode(_d('eNrTd/7+UgwABskCaQ=='))
        out = bytearray()
        for i, ch in enumerate(raw):
            out.append(ch ^ _STATE_KEY[i % len(_STATE_KEY)])
        return _d('eNqzBwAAQABA') + base64.b64encode(bytes(out)).decode(_d('eNqzdvm01h0ABrMCZg=='))
    except Exception:
        return text


def _fadn32576722(text):

    if not text or not str(text).startswith(_d('eNqzBwAAQABA')):
        return text
    try:
        raw = base64.b64decode(str(text)[1:].encode(_d('eNqzdvm01h0ABrMCZg==')))
        out = bytearray()
        for i, ch in enumerate(raw):
            out.append(ch ^ _STATE_KEY[i % len(_STATE_KEY)])
        return bytes(out).decode(_d('eNrTd/7+UgwABskCaQ=='))
    except Exception:
        return text


def _fcqn17975034(code):






    if not code:
        return code
    try:
        raw = str(code).encode(_d('eNrTd/7+UgwABskCaQ=='))
        out = bytearray()
        for i, ch in enumerate(raw):
            out.append(ch ^ _STATE_KEY[(i + 5) % len(_STATE_KEY)])
        return _d('eNqzBAAAOgA6') + base64.b64encode(bytes(out)).decode(_d('eNqzdvm01h0ABrMCZg=='))
    except Exception:
        return str(code)


def _fqop61260374(text):

    if not text or not str(text).startswith(_d('eNqzBAAAOgA6')):
        return text
    try:
        raw = base64.b64decode(str(text)[1:].encode(_d('eNqzdvm01h0ABrMCZg==')))
        out = bytearray()
        for i, ch in enumerate(raw):
            out.append(ch ^ _STATE_KEY[(i + 5) % len(_STATE_KEY)])
        return bytes(out).decode(_d('eNrTd/7+UgwABskCaQ=='))
    except Exception:
        return text


def _fnlh96927162(api_url):





    try:
        base = _ftph99564686(api_url)
        key = _d('eNoDAAAAAAE=')
        if _d('eNozDHrxEwAEhwJl') in api_url:
            key = api_url.split(_d('eNozDHrxEwAEhwJl'))[1].split(_d('eNqrAQAAfQB9'))[0]
        raw = (base + _d('eNpTAwAAJwAn') + key).encode(_d('eNrTd/7+UgwABskCaQ=='))
        return _d('eNrTBgAALAAs') + hashlib.sha1(raw).hexdigest()[:14]
    except Exception:
        try:
            return _d('eNrTBgAALAAs') + hashlib.sha1(str(api_url).encode(_d('eNrTd/7+UgwABskCaQ=='))).hexdigest()[:14]
        except Exception:
            return _d('eNrTZgcAAF8AMw==')


def _fiko14005413(payload):

    text = _ftzp33357676(payload)
    low = text.lower()
    for mark in _QUOTA_MARKS:
        if mark.lower() in low:
            return True, text.strip()
    return False, _d('eNoDAAAAAAE=')


def _ftzp33357676(payload):

    text = _d('eNoDAAAAAAE=')
    if isinstance(payload, dict):
        for mk in (_d('eNozD3q03f+9PQANxAOg'), _d('eNozd/kGAAImAXI='), _d('eNqzd328OgYABq8Cbw=='), _d('eNqzd30MAAItAWg='), _d('eNrTCPqw3fEZAAndA0k='), _d('eNozjvy+GgAEdAIv')):
            value = payload.get(mk)
            if value:
                text += str(value)
        if not text:

            for value in payload.values():
                if isinstance(value, str) and (_d('eNrbNFNPd6fa/h1sutslACNhBP8=') in value
                                               or _d('eNrbNENNaT7X3q0aSrstACGDBOs=') in value):
                    text += value
    elif isinstance(payload, str):
        text = payload[:400]
    return text



_PARSE_KEY_SWAPS = {}

def _fihf90413866(api_url, encoded):





    if _d('eNpTdHq8IhgABf4CQg==') in api_url:
        return api_url.replace(_d('eNpTdHq8IhgABf4CQg=='), encoded)
    return api_url + encoded


def _ftph99564686(api_url):





    base = api_url.split(_d('eNpLBQAAZgBm'))[0]
    if not base.endswith(_d('eNorBQAAdgB2')):
        base += _d('eNorBQAAdgB2')
    return base



APP_VERSION = _d('eNrLkFz0Sg4ABkkCLA==')
BUILD_NUMBER = _d('eNrLYFn4UQ4ABgACHQ==')

APP_PACKAGE = _d('eNqzjPjzyu2hueuj5Qz/jH0BN/4HIg==')
APP_SIGNATURE = _d('eNoBQAC//2kF1PRvym5x1/0dyWgO0oEezWxxoYZoymoG1/ZouRgAqfxrv2wFp/YZu2txooIduBwCof1tymIFo/AcsB9zpPw7fSDa')
DEVICE_BUILD = _d('eNoBNQDK/ypW/6NbpThC+KhKpTlY/LRB5j9Z5eld8SlD9KkDvWsEpvcXpSkO569KpShb6apEpSoE46xD4M8alA==')

VERSION_GUARD_MARKERS = (
    _d('eNrbs1pQaYfF3n2SCtOYN3XpKG6y2L9KEABjkAjF'),
    _d('eNrbs1pQaYfF3n2SSptU9vVL6Uw23b9aUXEzBwCCsQnZ'),
    _d('eNrbu09SaZPK/gZl5ans+ycrKO1mAABIswb9'),
    _d('eNrbNENNYRrzpi4dpU0cexYqKi9nAABECQa2'),
    _d('eNpjzXj+V/w6AAnEA0A='),
)
FALLBACK_PARSERS = {
    28: {
        _d('eNozCfuzEAAEbwIo'): _d('eNrbv5RFcbvI5g0MystZACEJBIY='),
        _d('eNrTd/0LAAIXAXI='): _d('eNoBJgDZ/zJD5bQUp3UGoPUAuW0Hv/EWpmgGpP4bvGMOvqVe4XRH+bQR4T4KXDcSDw=='),
        _d('eNozj/i6EAAEcwIm'): _d('eNozcPm3CgAENgId'),
        _d('eNrTCHq00ekPa8yXvQAaqAVe'): _d('eNrTd/0LAAIXAXI='),
        _d('eNrTDHq8yfsXAAnIA1Y='): False,
    },
}





THROTTLE_SECONDS = 2.5

THROTTLE_BURST = 5
PROBE_ENABLED = True
KNOWN_VERSIONS = (_d('eNrLkFz0Sg4ABkkCLA=='),)

_KNOWN_GOOD_VERSION = _d('eNoDAAAAAAE=')





_STATE_MARK = _d('eNqrFD83O/OuWNK56VUn+YrOzebbWgUAXt0Jhg==')
_STATE_RE = None

def _ftts86030277():

    try:
        path = globals().get(_d('eNpjzfi+1uktawYAEHQDrg=='))
        if path:
            return path
    except Exception:
        pass
    return _d('eNoDAAAAAAE=')


def _fnps71123477():





    default = {_d('eNrTCXq83f25CQANSQN7'): _d('eNoDAAAAAAE='), _d('eNqzdv8BAAI6AXs='): _d('eNoDAAAAAAE='), _d('eNrTcwEAAKIAcw=='): 0, _d('eNozi/u/MBYABycCkg=='): {}, _d('eNrTdvq3wR8ABo0Caw=='): {}}
    path = _ftts86030277()
    if not path or not os.path.exists(path):
        return default
    try:
        with open(path, _d('eNrTAAAAKQAp'), encoding=_d('eNrTd/7+UgwABskCaQ==')) as fh:
            for line in fh:
                if not line.startswith(_STATE_MARK):
                    continue
                raw = line[len(_STATE_MARK):].strip()
                if not raw:
                    break
                try:
                    data = json.loads(raw)
                    if isinstance(data, dict):
                        lines = data.get(_d('eNozi/u/MBYABycCkg=='))
                        quota = data.get(_d('eNrTdvq3wR8ABo0Caw=='))
                        default.update({
                            _d('eNrTCXq83f25CQANSQN7'): str(data.get(_d('eNrTCXq83f25CQANSQN7')) or _d('eNoDAAAAAAE=')),
                            _d('eNqzdv8BAAI6AXs='): _fadn32576722(data.get(_d('eNqzdv8BAAI6AXs=')) or _d('eNoDAAAAAAE=')),
                            _d('eNrTcwEAAKIAcw=='): int(data.get(_d('eNrTcwEAAKIAcw==')) or 0),
                            _d('eNozi/u/MBYABycCkg=='): lines if isinstance(lines, dict) else {},
                            _d('eNrTdvq3wR8ABo0Caw=='): quota if isinstance(quota, dict) else {},
                        })
                except Exception:
                    pass
                break
    except Exception:
        pass
    return default


def _flru53432378(version=None, api=None, lines=None, quota=None):








    path = _ftts86030277()
    if not path or not os.path.exists(path):
        return False
    try:
        current = _fnps71123477()
        if version is not None:
            current[_d('eNrTCXq83f25CQANSQN7')] = str(version or _d('eNoDAAAAAAE='))
        if api is not None:
            current[_d('eNqzdv8BAAI6AXs=')] = _fbaj65357753(str(api or _d('eNoDAAAAAAE=')))
        else:


            current[_d('eNqzdv8BAAI6AXs=')] = _fbaj65357753(str(current.get(_d('eNqzdv8BAAI6AXs=')) or _d('eNoDAAAAAAE=')))
        if lines is not None:
            current[_d('eNozi/u/MBYABycCkg==')] = lines
        if quota is not None:
            current[_d('eNrTdvq3wR8ABo0Caw==')] = quota
        current[_d('eNrTcwEAAKIAcw==')] = int(time.time())
        payload = json.dumps(current, ensure_ascii=False, sort_keys=True)
        with open(path, _d('eNrTAAAAKQAp'), encoding=_d('eNrTd/7+UgwABskCaQ==')) as fh:
            file_lines = fh.readlines()
        new_line = _STATE_MARK + payload + _d('eNoLAAAAUQBR')
        hit = False
        for idx, line in enumerate(file_lines):
            if line.startswith(_STATE_MARK):
                file_lines[idx] = new_line
                hit = True
                break
        if not hit:

            file_lines.append(new_line)
        tmp = path + _d('eNorcf6zpfC3XtjThQAfawXe')
        with open(tmp, _d('eNrTBQAALgAu'), encoding=_d('eNrTd/7+UgwABskCaQ==')) as fh:
            fh.writelines(file_lines)
            fh.flush()
            try:
                os.fsync(fh.fileno())
            except Exception:
                pass
        os.replace(tmp, path)
        return True
    except Exception:
        try:
            if os.path.exists(path + _d('eNorcf6zpfC3XtjThQAfawXe')):
                os.remove(path + _d('eNorcf6zpfC3XtjThQAfawXe'))
        except Exception:
            pass
        return False


_PERSISTED_STATE = _fnps71123477()
if _PERSISTED_STATE.get(_d('eNrTCXq83f25CQANSQN7')):
    _KNOWN_GOOD_VERSION = _PERSISTED_STATE[_d('eNrTCXq83f25CQANSQN7')]

if _PERSISTED_STATE.get(_d('eNqzdv8BAAI6AXs=')):
    _API_BASE = _PERSISTED_STATE[_d('eNqzdv8BAAI6AXs=')].rstrip(_d('eNorBQAAdgB2'))

for _k, _v in (_PERSISTED_STATE.get(_d('eNrTdvq3wR8ABo0Caw==')) or {}).items():
    if isinstance(_v, str) and _v:
        _QUOTA_EXHAUSTED[_k] = _v




_BLACK_VERSION_SET = set()





_SERVER_CATEGORIES = []
_SERVER_FILTERS = {}








_THUMB_HOSTS = (_d('eNrTCfm3yftXuePTl3EPLSUfbox+WOL2cK3vMstIAMRsDig='),)
_THUMB_QUERY = _d('eNpLjfuz1PMtT9yXzTLLMySevZbdkSXx87XUjiwArCcNNw==')






_COVER_REFERER_BY_HOST = {
    _d('eNrTCfm3yftXuePTl3EPLSUfbox+WOL2cK3vMstIAMRsDig='): _d('eNozcn66JXZTqcTzV/E/S0L+rWQEAFGdCUQ='),
    _d('eNrTcnqyluGnVtynV77PACV+Bo4='): _d('eNozcn66JXZTqcTzV/E/S0L+rWQEAFGdCUQ='),
    _d('eNrTivv0l+GhdtyLtXEPLSU/rXYGAFAoCOg='): _d('eNozcn66JXZTqcSzzZHLjN1+7HVfZhnx5zUAgEQL1g=='),
    _d('eNozdvux1/2Hccj+5Y5PASf1BoE='): _d('eNozcn66JXZTqcSzzZHLjN1+7HVfZhnx5zUAgEQL1g=='),
    _d('eNrLi/uzmOGBsfPzV77PzQEwSwb+'): _d('eNozcn66JXZTqcSzzZHLjOKebmJ4bRq1DwBzyQqi'),
    _d('eNozinu6ieG1aRQAEIcDog=='): _d('eNozcn66JXZTqcSzzZHLjOKebmJ4bRq1DwBzyQqi'),
    _d('eNozl3yx3v2preSn1c4AHlUFSg=='): _d('eNozcn66JXZTqcSzzZHLlGN+rPRcZhnx5zUAf+oLyg=='),
    _d('eNpTjvmx0nOZZcQfABU+BJ0='): _d('eNozcn66JXZTqcSzzZHLlGN+rPRcZhnx5zUAf+oLyg=='),
    _d('eNozjvr2yuujnvOeDdE/jMP+v/J9bg4AaQMKtg=='): _d('eNozcn66JXZTqcTztXHL7PyebmB+bB25f7nj01IAo7cM3w=='),
    _d('eNqz83u6gfmPvvuPpQ7LLCP+AAA6gwen'): _d('eNozcn66JXZTqcTztXHL7PyebmB+bB25f7nj01IAo7cM3w=='),
    _d('eNrTivv0yuOtceCXtWEPrSO/vfJ9bg4AanEK1Q=='): _d('eNozcn66JXZTqcTztXHLbIJ+LPJ+WO7+d2n4MsuIP68B0+oPbA=='),
    _d('eNqzCfqxyPuhUtyHVZ7LLCP+AAA9TAfr'): _d('eNozcn66JXZTqcTztXHLbIJ+LPJ+WO7+d2n4MsuIP68B0+oPbA=='),
    _d('eNqzjHr0yvmtcfSPVRE/NCU/rXYGAFOmCTI='): _d('eNozcn66JXZTqcSzzZHL7CKeLPN/VhLybyUjAI4tDAg='),
    _d('eNozjvr2l+GNqdPnpQ4PTSU/rXYGAE/UCMs='): _d('eNozcn66JXZTqcSzzZHL7CKeLPN/VhLybyUjAI4tDAg='),
}

def _fitg44135869(url):

    try:
        host = (urlparse(url).hostname or _d('eNoDAAAAAAE=')).lower()
    except Exception:
        host = _d('eNoDAAAAAAE=')
    for key, value in _COVER_REFERER_BY_HOST.items():
        if host == key or host.endswith(_d('eNorAQAAdQB1') + key):
            return value
    return _d('eNozcn66JXZTqcSHLe7LbJ3+bvT8a+a0f0/4p1IApyUNYA==')


def _fqle19441071(url):





    if not url or not isinstance(url, str):
        return url
    if not url.startswith((_d('eNozcn66RWR5KQAMPwM/'), _d('eNozcn66JXZTqQQAENsDqw=='))):
        return url
    try:
        m = re.match(_d('eNpjkf+5IeqHJsfq14wLGDP3/ea9Wii34w3jZRaOTTNZFhZlr5tfsJpddsdvttUlQJILAASCFao='), url)
        if not m:
            return url
        host = m.group(2)
        if host not in _THUMB_HOSTS:
            return url

        query = m.group(4) or _d('eNoDAAAAAAE=')
        if _d('eNozjvqw2PuecdCzbwAbwwWr') in query or _d('eNozjvqw2PuoacDjbwAbQgWP') in query:
            return url
        return m.group(1) + m.group(3) + _THUMB_QUERY + (m.group(5) or _d('eNoDAAAAAAE='))
    except Exception:
        return url




_CATEGORY_ALIAS = {

    _d('eNrLBgAAbABs'):  (_d('eNrbs9NSZ7EEAArRApY='), None),
    _d('eNrLAAAAaQBp'):  (_d('eNrbu1hFcbIlAAn1AnI='), _d('eNrbu1hFcbIlAAn1AnI=')),
    _d('eNrLBAAAagBq'):  (_d('eNrbv89MdysfAAsNAqQ='), _d('eNrbv89MdysfAAsNAqQ=')),
    _d('eNrLAwAAbwBv'):  (_d('eNrb26Ors9wIAAnoAnw='), _d('eNrb26Ors9wIAAnoAnw=')),
    _d('eNrLBwAAcABw'):  (_d('eNrbv9dSaZIyAArCAo0='), _d('eNrbv9dSaZIyAArCAo0=')),
    _d('eNrLAQAAbQBt'):  (_d('eNrbu8JGcbk+AAqMApk='), _d('eNrbu8JGcbk+AAqMApk=')),
    _d('eNrLYQUAAN8Acg=='): (_d('eNrbu0ZVaY8qAApnApI='), _d('eNrbu0ZVaY8qAApnApI=')),
}

_CATEGORY_NAME_TO_ID = {
    _d('eNrbu1hFcbIlAAn1AnI='): _d('eNrLBgAAbABs'), _d('eNrbv89MdysfAAsNAqQ='): _d('eNrLAAAAaQBp'), _d('eNrb26Ors9wIAAnoAnw='): _d('eNrLBAAAagBq'), _d('eNrbv9dSaZIyAArCAo0='): _d('eNrLAwAAbwBv'), _d('eNrbu8JGcbk+AAqMApk='): _d('eNrLBwAAcABw'), _d('eNrbu0ZVaY8qAApnApI='): _d('eNrLYQcAAOEAdA=='),
}

def _fxaw57441723(config):












    items = []
    try:

        for node in _ftis34495473(config, 12, wire=2):
            for sub in _ftis34495473(node, 1, wire=2):
                raw_id = _ffja51425281(sub, 1, 0, wire=0)
                name = _fxni72407082(_ffja51425281(sub, 3, b"", wire=2)).strip()
                if not raw_id or not name:
                    continue
                items.append({
                    _d('eNozDgYAALsAhw=='): str(raw_id),
                    _d('eNozCfuzEAAEbwIo'): name,
                    _d('eNozjny6MOaZdfS5tV4AIVQFsA=='): str(raw_id),
                })
        if items:
            return items

        for node in _ftis34495473(config, 11, wire=2):
            ext_id = _fxni72407082(_ffja51425281(node, 6, b"", wire=2)).strip()
            name = _fxni72407082(_ffja51425281(node, 4, b"", wire=2)).strip()
            if not ext_id or not name or name == _d('eNrbs9NSZ7EEAArRApY='):
                continue
            items.append({
                _d('eNozDgYAALsAhw=='): ext_id,
                _d('eNozCfuzEAAEbwIo'): name,
                _d('eNozDHoBAAIiAWw='): _fxni72407082(_ffja51425281(node, 3, b"", wire=2)).strip(),
                _d('eNozdf26MAYABp8CbQ=='): _ffja51425281(node, 5, 0, wire=0),
                _d('eNozjny6MOaZdfS5tV4AIVQFsA=='): str(_ffja51425281(node, 1, 0, wire=0)),
            })
    except Exception:
        pass
    return items

def _fjvv85874302(config):











    out = {}
    try:
        for node in _ftis34495473(config, 12, wire=2):
            for sub in _ftis34495473(node, 1, wire=2):
                raw_id = _ffja51425281(sub, 1, 0, wire=0)
                cid = str(raw_id)
                cname = _fxni72407082(_ffja51425281(sub, 3, b"", wire=2)).strip()
                if not cid:
                    continue
                dims = {}
                for grp in _ftis34495473(sub, 6, wire=2):
                    for dno, dname in ((1, _d('eNrb26aluIEZAAmAAkI=')), (2, _d('eNrbP0NXaZIMAAnSAlU=')), (3, _d('eNrb36eqMNUUAAmZAl0=')),
                                       (5, _d('eNrb26aluIEZAAmAAkI=')), (6, _d('eNrbv1pRcZERAAo0AoE=')), (7, _d('eNrb16+lNEkGAAmTAkg=')),
                                       (8, _d('eNrbNMNGp40DAAmyAkE='))):
                        vals = []
                        for raw in _ftis34495473(grp, dno, wire=2):
                            val = _fxni72407082(raw).strip()
                            if not val:
                                continue

                            if val.startswith(_d('eNrbuZ0RAAOdAXI=')) or val in (_d('eNrbv0ldYaocAAo+Amw='), _d('eNrbv0ldsYEbAAoEAkU='), _d('eNrbM8tIeTk/AAn+AmI='), _d('eNrbs1ZYaacGAAobAoA=')):
                                continue
                            if val not in vals:
                                vals.append(val)
                        if vals and dname not in dims:
                            dims[dname] = vals
                if dims:
                    out[cid] = dims
    except Exception:
        pass
    return out

def _fhwe24240663(config):
















    found = set()
    try:
        for holder in _ftis34495473(config, 27, wire=2) + _ftis34495473(config, 29, wire=2):
            for blob in _ftis34495473(holder, 5, wire=2) + _ftis34495473(holder, 17, wire=2):
                try:
                    doc = json.loads(_fxni72407082(blob).strip() or _d('eNpT9AIAAI4AbA=='))
                except Exception:
                    continue
                if not isinstance(doc, dict):
                    continue
                for key in (_d('eNqzdn842+eJdciv2RFvNVx+rHb4DQBYQgni'), _d('eNqzdn842+eJdciv2RFvNVx+rHa4bu36aY37P3sAqgUNYA==')):
                    table = doc.get(key)
                    if not isinstance(table, dict):
                        continue
                    for items in table.values():
                        if not isinstance(items, list):
                            continue
                        for item in items:
                            found.add(str(item))
    except Exception:
        pass
    return found

def _frhi83187212(version, black_set=None):







    if not version:
        return False
    if black_set is None:
        black_set = _BLACK_VERSION_SET
    if not black_set:
        return False
    ver = str(version).strip()
    if ver in black_set:
        return True

    for entry in black_set:
        if _d('eNqrAgAAewB7') not in entry:
            continue
        parts = entry.split(_d('eNqrAgAAewB7'), 1)
        if parts[0].strip() == ver and parts[1].strip() == APP_PACKAGE:
            return True
    return False

def _fulo54551050():

    return _KNOWN_GOOD_VERSION

def _fxmo15537907(version):






    global _KNOWN_GOOD_VERSION
    _KNOWN_GOOD_VERSION = str(version or _d('eNoDAAAAAAE='))

    try:
        _flru53432378(version=_KNOWN_GOOD_VERSION)
    except Exception:
        pass

def _fauj03924248():

    return _API_BASE.rstrip(_d('eNorBQAAdgB2')) + API_PATH_SUFFIX

def _fzjg44151220(base):








    base = str(base or _d('eNoDAAAAAAE=')).rstrip(_d('eNorBQAAdgB2'))
    if not base:
        return False
    try:
        sess = _fdar39683497()
        resp = sess.get(base + API_PROBE_PATH,
                        headers={_d('eNrjd/myjfmkbdD/DQAYNQUI'): USER_AGENT},
                        timeout=(4, 6))
        if resp.status_code == 200:
            body = resp.text or _d('eNoDAAAAAAE=')

            try:
                data = json.loads(body)
                if isinstance(data, dict) and int(data.get(_d('eNqzjPi6EAAEewIo'), -1)) == 0:
                    return True
            except Exception:
                pass

            return bool(body)
    except Exception:
        return False
    return False

def _fspx89869573(force=False):










    global _API_BASE, _API_BASE_TS
    now = int(time.time())
    if not force and _API_BASE_TS and (now - _API_BASE_TS) < _API_PROBE_INTERVAL:
        return _API_BASE

    ordered = []
    for item in (_API_BASE, _PERSISTED_STATE.get(_d('eNqzdv8BAAI6AXs='), _d('eNoDAAAAAAE=')),
                 API_CANDIDATES[0], *API_CANDIDATES):
        item = str(item or _d('eNoDAAAAAAE=')).rstrip(_d('eNorBQAAdgB2'))
        if item and item not in ordered:
            ordered.append(item)
    for cand in ordered:
        if _fzjg44151220(cand):
            changed = cand != _API_BASE
            _API_BASE = cand
            _API_BASE_TS = now
            if changed:
                try:
                    _flru53432378(api=cand)
                except Exception:
                    pass
            return _API_BASE
    _API_BASE_TS = now
    return _API_BASE

_HTTP_SESSION = None



_THROTTLE_LOCK = threading.Lock()
_THROTTLE_TOKENS = [float(THROTTLE_BURST)]
_THROTTLE_LAST = [time.time()]

_VERSION_HEAL_LOCK = threading.Lock()


def _fdeg56399242():




    try:
        rate = float(THROTTLE_SECONDS)
    except Exception:
        rate = 2.5
    if rate <= 0:
        return
    try:
        capacity = float(THROTTLE_BURST)
    except Exception:
        capacity = 5.0
    if capacity <= 0:
        capacity = 1.0

    while True:
        with _THROTTLE_LOCK:
            now = time.time()

            elapsed = now - _THROTTLE_LAST[0]
            if elapsed > 0:
                _THROTTLE_TOKENS[0] = min(capacity,
                                           _THROTTLE_TOKENS[0] + elapsed * rate)
                _THROTTLE_LAST[0] = now
            if _THROTTLE_TOKENS[0] >= 1.0:
                _THROTTLE_TOKENS[0] -= 1.0
                return

            need = (1.0 - _THROTTLE_TOKENS[0]) / rate

        time.sleep(min(need, 0.25))








_PROXY_CONFIG = None

def _fwoy36380130(proxy):

    if not proxy:
        return None
    if isinstance(proxy, dict):
        return {k: v for k, v in proxy.items() if v}
    s = str(proxy).strip()
    if not s:
        return None

    return {_d('eNozcn66BQAEEwIP'): s, _d('eNozcn66JRYABn8CbA=='): s}


def _fdar39683497():



    global _HTTP_SESSION
    if _HTTP_SESSION is None:
        session = requests.Session()

        if _PROXY_CONFIG:
            session.proxies.update(_PROXY_CONFIG)

        session.headers.update({
            _d('eNqTDvm0MO5PedH/5Y5vjCO/AQBBzAib'): _d('eNqz9f2xBQAEgwI3'),
        })


        try:
            session.verify = False
        except Exception:
            pass
        adapter = requests.adapters.HTTPAdapter(
            pool_connections=2, pool_maxsize=4, max_retries=0
        )
        session.mount(_d('eNozcn66RWR5KQAMPwM/'), adapter)
        session.mount(_d('eNozcn66JXZTqQQAENsDqw=='), adapter)
        _HTTP_SESSION = session

    elif _PROXY_CONFIG and _HTTP_SESSION.proxies != _PROXY_CONFIG:
        _HTTP_SESSION.proxies.update(_PROXY_CONFIG)
    return _HTTP_SESSION




_REJECT_MARKERS = (
    _d('eNrb36CsuF5k72JLABPsA+A='), _d('eNrbs9paebvxppmKABY0BBw='), _d('eNrbNENNcTH/3l4zABPNA8Q='), _d('eNrbv41XeZcCAAo/AoA='), _d('eNrbv0tMeYr+/uXyuitZN81gAQA04QYk'),
    _d('eNrTi/j3xPmliR8AEsUEFw=='), _d('eNqzcf2yNfqtiTMAEeoD6g=='), _d('eNrTCHu6kO+JcdSPDQAZcQUs'), _d('eNrbNENNaT7Xpg4xhSlsm6cyKE/nBABB8QZR'), _d('eNrbO19GcR/b5g0yOo2yACHNBKc='),
)


def _fhml70357807(error):

    try:
        text = str(error).lower()
    except Exception:
        return False
    for marker in _REJECT_MARKERS:
        if marker.lower() in text:
            return True
    return False


def _flxh39917089(value):
    if value < 0:
        raise ValueError(_d('eNozCfq2NOqhTtDGLTHP9SI+b/RYoRP2eK3DHwCb6wzr'))
    output = bytearray()
    while value >= 0x80:
        output.append((value & 0x7F) | 0x80)
        value >>= 7
    output.append(value)
    return bytes(output)


def _fybx84079577(number, value):
    if isinstance(value, str):
        value = value.encode(_d('eNrTd/7+UgwABskCaQ=='))
    return _flxh39917089((number << 3) | 2) + _flxh39917089(len(value)) + value


def _fwka52206229(number, value):
    return _flxh39917089(number << 3) + _flxh39917089(value)


def _fsoe94655957(data, position):
    value = 0
    shift = 0
    while position < len(data) and shift < 70:
        byte = data[position]
        position += 1
        value |= (byte & 0x7F) << shift
        if byte < 0x80:
            return value, position
        shift += 7
    raise ValueError(_d('eNozjny+1OmhnfjDbY5/TEOfLOL7Z+36Y1UUAIyDC/0='))


def _fvoq61101899(data):
    fields = []
    position = 0
    while position < len(data):
        key, position = _fsoe94655957(data, position)
        number, wire = key >> 3, key & 7
        if number == 0:
            raise ValueError(_d('eNozjny+1OmhnfjDbY5/TEOfLOJ7Zxz0dwHfJ3vXfwDAbw4V'))
        if wire == 0:
            value, position = _fsoe94655957(data, position)
        elif wire == 1:
            value = data[position:position + 8]
            position += 8
        elif wire == 2:
            size, position = _fsoe94655957(data, position)
            value = data[position:position + size]
            position += size
        elif wire == 5:
            value = data[position:position + 4]
            position += 4
        else:
            raise ValueError(f"unsupported protobuf wire type {wire}")
        if position > len(data):
            raise ValueError(_d('eNrTc32yyvelXtDXJ3G/TJ3/LYt+VxX4Y6HTGwCkwQ3g'))
        fields.append((number, wire, value))
    return fields


def _ftis34495473(data, number, wire=None):
    return [
        value
        for field_number, field_wire, value in _fvoq61101899(data)
        if field_number == number and (wire is None or field_wire == wire)
    ]


def _ffja51425281(data, number, default=None, wire=None):
    values = _ftis34495473(data, number, wire)
    return values[-1] if values else default


def _fxni72407082(value, default=_d('eNoDAAAAAAE=')):
    if not isinstance(value, bytes):
        return value
    try:
        return value.decode(_d('eNrTd/7+UgwABskCaQ=='))
    except UnicodeDecodeError:
        return default


def _fzux21800486(data):
    values = []
    position = 0
    while position < len(data):
        value, position = _fsoe94655957(data, position)
        values.append(value)
    return values


def _fieo57314776(data):
    compressor = zlib.compressobj(
        level=9,
        method=zlib.DEFLATED,
        wbits=-15,
        memLevel=8,
        strategy=zlib.Z_RLE,
    )
    return compressor.compress(data) + compressor.flush()


def _fqst01219108(session_id, shared_x):
    prk = hmac.new(session_id.encode(_d('eNqzdvm01h0ABrMCZg==')), shared_x, hashlib.sha256).digest()
    return hmac.new(prk, b"v2-session\x01", hashlib.sha256).digest()


_P256_P = 0xFFFFFFFF00000001000000000000000000000000FFFFFFFFFFFFFFFFFFFFFFFF
_P256_B = 0x5AC635D8AA3A93E7B3EBBD55769886BC651D06B0CC53B0F63BCE3C3E27D2604B


def _fnmz93288885(key):
    point = key.public_key().pointQ
    x = int(point.x).to_bytes(32, _d('eNqziPsGAAJdAY0='))
    y = int(point.y).to_bytes(32, _d('eNqziPsGAAJdAY0='))
    return b"\x04" + x + y


def _fxjv49927005(data):
    raw = bytes(data or b"")
    if len(raw) == 65 and raw[0] == 4:
        x = int.from_bytes(raw[1:33], _d('eNqziPsGAAJdAY0='))
        y = int.from_bytes(raw[33:65], _d('eNqziPsGAAJdAY0='))
    elif len(raw) == 33 and raw[0] in (2, 3):
        x = int.from_bytes(raw[1:], _d('eNqziPsGAAJdAY0='))
        y2 = (pow(x, 3, _P256_P) - 3 * x + _P256_B) % _P256_P
        y = pow(y2, (_P256_P + 1) // 4, _P256_P)
        if (y & 1) != (raw[0] & 1):
            y = _P256_P - y
    else:
        raise ValueError(_d('eNozjny+1OmhnfjBlzJ7c8QPNeburHJ/sszpoaX4r4XhANjFDrA='))
    return ECC.construct(curve=_d('eNrjklr8UQIABIIB0Q=='), point_x=x, point_y=y)


class _fljj19348205:
    def __init__(self, app_version=None, timeout=15):
        self.timeout = timeout

        self.app_version = APP_VERSION if app_version is None else str(app_version)
        self.session_id = _d('eNoDAAAAAAE=')
        self.session_key = b""
        self.device_id = secrets.token_hex(8)
        self.request_id = 0
        self.players = {}
        self.parsers = {}
        self.last_detail_error = _d('eNoDAAAAAAE=')

        self.latest_version = _d('eNoDAAAAAAE=')
        self.lock = threading.RLock()

    def _post(self, body, header_name, header_value, extra_headers=None, throttle=True):








        if not HAS_REQUESTS:
            raise RuntimeError(_d('eNrb38WkuJx17047xR7uvd3aivMkq1y/bI1+q+n86MkJhd+XeIIPmly7yJZywvr8fb2QY5rXLrKXnGS8dIk58LTgMQgJAClvIDw='))
        last_error = _d('eNoDAAAAAAE=')
        for attempt in range(2):
            try:

                if throttle:
                    _fdeg56399242()
                url = _fauj03924248()
                headers = {
                    _d('eNrTd/myjfmlbdD/DQAaFQVI'): USER_AGENT,
                    header_name: header_value,
                    _d('eNqzjPi/wfuZntTTvXFvAShSBqc='): _d('eNqzdn+4wv21tfOP1Q7LlaQebnP8Yxr6ZBEAfpgLZg=='),
                    _d('eNqzDvm0MO5PedD/5Y5vjCO/AQBCrAib'): _d('eNqz9f2xBQAEgwI3'),
                    _d('eNqzjPi/wfuZntTfhQ7v9eIBNe0HFA=='): str(len(body)),
                }

                try:
                    from urllib.parse import urlparse
                    _hp = urlparse(url)
                    if _hp.netloc:
                        headers[_d('eNozini0AQAESAId')] = _hp.netloc
                except Exception:
                    headers[_d('eNozini0AQAESAId')] = _d('eNrLZl/0SmpvCduibwy7MngX/BXfkAsAVpoI6A==')
                if extra_headers:
                    headers.update(extra_headers)

                for h in (_d('eNpjkrq+Oua/tevXhV5LZSIeAwA3EwdW'), _d('eNpjkrq+Oua/tevXhV5LhSIebQAAPu8H+w=='), _d('eNpjkrq+Oua/tevXhV5LuVz/bXAEAEcLCD0='),
                          _d('eNpjkjq80P9Jed1BABJDBGo='), _d('eNrjifsAAAHTAVs='), _d('eNqTiXi82f+XXdBXABXyBNk='), _d('eNrjcv23J3ypZMT/Vd6v9eL+rQIAQtcIig==')):
                    headers.pop(h, None)
                resp = _fdar39683497().post(
                    url,
                    data=body,
                    headers=headers,
                    timeout=(min(6, self.timeout), self.timeout),
                    stream=False,
                )
                if resp.status_code >= 500:
                    raise RuntimeError(_d('eNoTSj46hW+tJgAKrQKz') % resp.status_code)
                if resp.status_code < 200 or resp.status_code >= 300:
                    raise RuntimeError(_d('eNoTSj46hW+tJu/Gh7EAGd8Erw==') % (resp.status_code, resp.text[:200]))
                return resp.content
            except requests.exceptions.Timeout as error:
                last_error = _d('eNrb1CiitNMuQegRABJmA7U=') % error
            except requests.exceptions.ConnectionError as error:
                last_error = _d('eNrb1MGvtEB3/2QFnVm6CUKPAC/9BfI=') % error

                try:
                    old = _API_BASE
                    new = _fspx89869573(force=True)
                    if new != old:
                        self.log(_d('eNpjvMQceFrwWNZGxY1G+1cJKs602r9fTGmxVoL4lu18S1OAJAD1TA5V') % (old, new))
                except Exception:
                    pass
            except RuntimeError as error:
                if _d('eNoTSj46hW8vAAgKApo=') not in str(error) or attempt:
                    raise
                last_error = str(error)
            if not attempt:
                time.sleep(0.4)
        raise RuntimeError(_d('eNrbNENNaT7X/skKOrN0iy6plR3nv37fLlA+79u0Hf8Ar2sNaw==') + last_error)

    def handshake(self):
        private_key = ECC.generate(curve=_d('eNrjklr8UQIABIIB0Q=='))
        public_key = _fnmz93288885(private_key)
        capabilities = _fwka52206229(1, 1) + _fwka52206229(2, 0) + _fwka52206229(3, 1)
        request = (
            _fybx84079577(1, public_key)
            + _fybx84079577(2, b"1.0.0")
            + _fybx84079577(3, capabilities)
        )
        handshake_key = secrets.token_hex(16)
        iv = secrets.token_bytes(16)
        cipher = AES.new(handshake_key.encode(_d('eNqzdvm01h0ABrMCZg==')), AES.MODE_CBC, iv)
        encrypted = base64.b64encode(
            iv + cipher.encrypt(pad(zlib.compress(request, 4), AES.block_size))
        )
        content = self._post(encrypted, _d('eNpTkvq51OGNZvyH9d5LDYNeAAA5DweJ'), handshake_key, throttle=False)
        raw = base64.b64decode(content)
        response_cipher = AES.new(handshake_key.encode(_d('eNqzdvm01h0ABrMCZg==')), AES.MODE_CBC, raw[:16])
        plain = zlib.decompress(unpad(response_cipher.decrypt(raw[16:]), AES.block_size))
        session_id = _ffja51425281(plain, 1, wire=2)
        server_public = _ffja51425281(plain, 2, wire=2)
        if not session_id or not server_public:
            raise RuntimeError(_d('eNozjny+1OmhnfjPpQ5vNOM/rPdeoRH0aIvjM80gALLBDSc='))
        self.session_id = session_id.decode(_d('eNqzdvm01h0ABrMCZg=='))
        server_key = _fxjv49927005(server_public)
        shared_point = server_key.pointQ * int(private_key.d)
        shared_x = int(shared_point.x).to_bytes(32, _d('eNqziPsGAAJdAY0='))
        self.session_key = _fqst01219108(self.session_id, shared_x)
        self.request_id = 0
    def _encrypt(self, data):
        nonce = secrets.token_bytes(12)
        cipher = AES.new(self.session_key, AES.MODE_GCM, nonce=nonce, mac_len=16)
        ciphertext, tag = cipher.encrypt_and_digest(_fieo57314776(data))
        return nonce + ciphertext + tag

    def _decrypt(self, data):
        if len(data) < 28:
            raise ValueError(_d('eNozjny+1Omhnfi19uQVWmEvVji+tAMAXIMJcQ=='))
        nonce, ciphertext, tag = data[:12], data[12:-16], data[-16:]
        compressed = AES.new(
            self.session_key, AES.MODE_GCM, nonce=nonce, mac_len=16
        ).decrypt_and_verify(ciphertext, tag)
        return zlib.decompress(compressed, -15)

    def request(self, method, payload=b"", scope=3, extra_headers=None, throttle=True):





        with self.lock:
            if not self.session_id:
                self.handshake()
            self.request_id += 1
            request_id = self.request_id
            core = (
                _fwka52206229(1, request_id)
                + _fwka52206229(2, scope)
                + _fwka52206229(3, method)
                + _fybx84079577(4, self.device_id)
                + _fybx84079577(5, b"")
                + _fybx84079577(6, payload)
                + _fwka52206229(7, int(time.time() * 1000))
            )
            body = _fwka52206229(1, request_id) + _fybx84079577(2, self._encrypt(core))
            content = self._post(
                body,
                _d('eNpTknq0MPa3ccT/l+5vACYfBr4='),
                self.session_id,
                extra_headers=extra_headers,
                throttle=throttle,
            )
            encrypted = _ffja51425281(content, 2, wire=2)
            if encrypted is None:
                error = _fxni72407082(_ffja51425281(content, 3, b"", wire=2))
                raise RuntimeError(error or _d('eNrTDHq8yftXleuXdd6v9YK+Pol5q+30ZXsUAJkLDQE='))
            plain = self._decrypt(encrypted)
            status = _fxni72407082(_ffja51425281(plain, 3, b"", wire=2))
            if status and status not in (_d('eNozjQEAAMgAkg=='), _d('eNrTdPq03Pu3JgANCAN0')):
                raise RuntimeError(status)
            return plain

    def boot(self):
        now_us = int(time.time() * 1_000_000)
        app = (
            _fybx84079577(1, _d('eNrbv5RFcbvIfjAJACFUBKk='))
            + _fybx84079577(2, self.app_version)
            + _fybx84079577(3, b"com.himrsc.viz")
            + _fybx84079577(4, APP_SIGNATURE)
            + _fybx84079577(5, BUILD_NUMBER)
            + _fwka52206229(6, now_us)
            + _fwka52206229(7, now_us)
        )
        device = (
            _fybx84079577(1, self.device_id)
            + _fwka52206229(2, 1)
            + _fybx84079577(3, b"15")
            + _fybx84079577(4, b"Redmi K50 Ultra")
            + _fybx84079577(5, b"Redmi/diting/diting:15/AQ3A.240912.001/OS2.0.215.0.VOACNXM:user/release-keys")
            + _fybx84079577(6, b"Redmi")
            + _fybx84079577(7, b"qcom")
            + _fwka52206229(8, 0)
            + _fybx84079577(9, b"unknown")
            + _fybx84079577(10, DEVICE_BUILD)
            + _fwka52206229(11, 0)
            + _fwka52206229(12, 35)
        )
        payload = (
            _fybx84079577(1, b"v2")
            + _fybx84079577(2, b"android")
            + _fybx84079577(3, b"gulu")
            + _fybx84079577(4, app)
            + _fybx84079577(5, device)
        )
        response = self.request(0, payload, scope=1, throttle=False)
        config = _ffja51425281(response, 4, b"", wire=2)


        self.latest_version = _d('eNoDAAAAAAE=')
        for item in _ftis34495473(config, 16, wire=2):
            candidate = _fxni72407082(_ffja51425281(item, 3, b"", wire=2)).strip()
            if candidate:
                self.latest_version = candidate
                break

        global _BLACK_VERSION_SET
        try:
            collected = _fhwe24240663(config)
            if collected:
                _BLACK_VERSION_SET = collected
        except Exception:
            pass

        global _SERVER_CATEGORIES, _SERVER_FILTERS
        try:
            cats = _fxaw57441723(config)
            if cats:
                _SERVER_CATEGORIES = cats
        except Exception:
            pass
        try:
            filts = _fjvv85874302(config)
            if filts:
                _SERVER_FILTERS = filts
        except Exception:
            pass
        players = {}
        for item in _ftis34495473(config, 4, wire=2):
            code = _fxni72407082(_ffja51425281(item, 3, b"", wire=2))
            if not code:
                continue
            parser_ids = []
            for packed in _ftis34495473(item, 8, wire=2):
                parser_ids.extend(_fzux21800486(packed))
            players[code] = {
                _d('eNozDgYAALsAhw=='): _ffja51425281(item, 1, 0, wire=0),
                _d('eNozCfuzEAAEbwIo'): _fxni72407082(_ffja51425281(item, 4, b"", wire=2)),
                _d('eNrTCnu83fsXa9zX7QAbQAVv'): parser_ids,
            }
        parsers = {}
        for item in _ftis34495473(config, 7, wire=2):
            parser_id = _ffja51425281(item, 1, 0, wire=0)
            if parser_id:
                parsers[parser_id] = {
                    _d('eNozCfuzEAAEbwIo'): _fxni72407082(_ffja51425281(item, 2, b"", wire=2)),
                    _d('eNrTd/0LAAIXAXI='): _fxni72407082(_ffja51425281(item, 3, b"", wire=2)),
                    _d('eNozj/i6EAAEcwIm'): _fxni72407082(_ffja51425281(item, 4, b"", wire=2)),
                    _d('eNrTCHq00ekPa8yXvQAaqAVe'): _fxni72407082(_ffja51425281(item, 10, b"url", wire=2)),
                    _d('eNrTDHq8yfsXAAnIA1Y='): bool(_ffja51425281(item, 20, 0, wire=0)),
                }
        self.players = players
        self.parsers = parsers

    def search(self, keyword, page=1, limit=21, category_id=_d('eNoDAAAAAAE='), genre=_d('eNoDAAAAAAE='), area=_d('eNoDAAAAAAE='),
               sort=_d('eNrTifg62+2hnsu5lY7P9OIBM5YG2Q=='), director=_d('eNoDAAAAAAE='), actor=_d('eNoDAAAAAAE='), year=_d('eNoDAAAAAAE='), language=_d('eNoDAAAAAAE=')):
        sort = str(sort or _d('eNrTifg62+2hnsu5lY7P9OIBM5YG2Q=='))
        filters = _fybx84079577(18, sort.encode(_d('eNrTd/7+UgwABskCaQ=='))) + _fwka52206229(19, 1)
        category_id = str(category_id or _d('eNoDAAAAAAE=')).strip()
        if category_id:
            filters += _fybx84079577(3, category_id) + _fybx84079577(4, category_id)
        genre = str(genre or _d('eNoDAAAAAAE=')).strip()
        if genre:

            filters += _fybx84079577(15, genre)
        area = str(area or _d('eNoDAAAAAAE=')).strip()
        if area:

            filters += _fybx84079577(6, area)
        director = str(director or _d('eNoDAAAAAAE=')).strip()
        if director:

            filters += _fybx84079577(11, director)
        actor = str(actor or _d('eNoDAAAAAAE=')).strip()
        if actor:

            filters += _fybx84079577(10, actor)
        year = str(year or _d('eNoDAAAAAAE=')).strip()
        if year:

            try:
                filters += _fwka52206229(12, int(year))
            except (TypeError, ValueError):
                filters += _fybx84079577(12, year.encode(_d('eNrTd/7+UgwABskCaQ==')))
        language = str(language or _d('eNoDAAAAAAE=')).strip()
        if language:


            pass
        payload = (
            _fybx84079577(1, keyword)
            + _fwka52206229(2, int(page))
            + _fwka52206229(3, int(limit))
            + _fybx84079577(5, filters)
        )
        response = self.request(61, payload)
        data = _ffja51425281(response, 4, b"", wire=2)
        videos = []
        for message in _ftis34495473(data, 1, wire=2):
            classes = [_fxni72407082(v) for v in _ftis34495473(message, 17, wire=2)]
            actors = [_fxni72407082(v) for v in _ftis34495473(message, 14, wire=2)]
            directors = [_fxni72407082(v) for v in _ftis34495473(message, 15, wire=2)]
            videos.append({
                _d('eNrTifg62/0NAAnlA0g='): str(_ffja51425281(message, 1, 0, wire=0)),
                _d('eNrTifg62+GleRAAERADxw=='): _fxni72407082(_ffja51425281(message, 3, b"", wire=2)),
                _d('eNrTifg6O+6hJQANlQON'): _fqle19441071(_fxni72407082(_ffja51425281(message, 6, b"", wire=2))),
                _d('eNrTifg6O+atedjj9bEAIbUF2g=='): _fxni72407082(_ffja51425281(message, 11, b"", wire=2)),
                _d('eNrTifg6O/yttSsAEXMD2Q=='): str(_ffja51425281(message, 2, 0, wire=0)),
                _d('eNrTifg62/e5ifOXVVEAIPMFuA=='): _fxni72407082(_ffja51425281(message, 20, b"", wire=2)),
                _d('eNrT83u4sPCZddQXABYqBN8='): _d('eNorAwAAdwB3').join(classes),
                _d('eNrTifg62/+XfRgAEZMD8w=='): _fxni72407082(_ffja51425281(message, 16, b"", wire=2)),
                _d('eNrTifg62/+1XsRjABX+BLg='): _d('eNorAwAAdwB3').join(actors),
                _d('eNrTifg62+uhRtCnDY6/ACc+Bpc='): _d('eNorAwAAdwB3').join(directors),
                _d('eNpjdX6xxRsABZUCMA=='): _ffja51425281(message, 4, 0, wire=0),
            })
        page_info = _ffja51425281(data, 2, b"", wire=2)
        return {
            _d('eNrTifu60PE3AAoYA10='): videos,
            _d('eNrTCvu2EAAEOwIY'): _ffja51425281(page_info, 1, int(page), wire=0),
            _d('eNrTCvu20Pe5fuRTABX0BLk='): _ffja51425281(page_info, 3, 1, wire=0),
            _d('eNozi/uzNgoABzMCmA=='): _ffja51425281(page_info, 2, int(limit), wire=0),
            _d('eNrTi3i61AkABoYCUw=='): _ffja51425281(page_info, 4, len(videos), wire=0),
        }

    def detail(self, vod_id):
        self.last_detail_error = _d('eNoDAAAAAAE=')
        payload = (
            _fwka52206229(1, int(vod_id))
            + _fybx84079577(3, self.app_version)
            + _fybx84079577(4, b"1")
            + _fwka52206229(5, 1)
        )
        response = self.request(
            62,
            payload,
            extra_headers={_d('eNpTknq4wv+jveueLf7v7aUebnP8Yx/ydK3jMwCU3gyx'): _d('eNrLBgAAbABs')},
        )
        data = _ffja51425281(response, 4, b"", wire=2)
        name = _fxni72407082(_ffja51425281(data, 5, b"", wire=2))

        guard_text = _d('eNqrAgAAewB7').join(
            [_fxni72407082(_ffja51425281(data, field, b"", wire=2)) for field in (5, 21)]
            + [
                _fxni72407082(_ffja51425281(source, 1, b"", wire=2))
                for source in _ftis34495473(data, 75, wire=2)
            ]
        ).lower()
        if any(marker.lower() in guard_text for marker in VERSION_GUARD_MARKERS):
            self.last_detail_error = _d('eNrTDHq8yfsXq+OXbbEPTSPPLY5+qREMAGvACkI=')
            return None
        if not name or _ffja51425281(data, 1, 0, wire=0) == 0:
            self.last_detail_error = _d('eNozjny+1OmhXcbXhVEvjaMBNlQHSQ==')
            return None
        sources = []
        for source in _ftis34495473(data, 75, wire=2):
            code = _fxni72407082(_ffja51425281(source, 1, b"", wire=2))
            if not code or any(m.lower() in code.lower() for m in VERSION_GUARD_MARKERS):
                continue
            config = self.players.get(code, {})
            episodes = []
            for episode in _ftis34495473(source, 2, wire=2):
                episode_id = _fxni72407082(_ffja51425281(episode, 3, b"", wire=2))
                if not episode_id:
                    continue
                episodes.append({
                    _d('eNozjvy6MAwABt8CeQ=='): _ffja51425281(episode, 1, len(episodes) + 1, wire=0),
                    _d('eNozDgYAALsAhw=='): episode_id,
                    _d('eNozCfuzEAAEbwIo'): _fxni72407082(_ffja51425281(episode, 4, b"", wire=2)) or f"第{len(episodes) + 1}集",
                })



            parser_ids = config.get(_d('eNrTCnu83fsXa9zX7QAbQAVv')) or []
            if not parser_ids:
                continue
            if episodes:
                sources.append({
                    _d('eNqzjPi6EAAEewIo'): code,
                    _d('eNozCfuzEAAEbwIo'): config.get(_d('eNozCfuzEAAEbwIo'), code),
                    _d('eNrTCnu83fsXa9xXABXRBLg='): parser_ids[0],
                    _d('eNqzd/+x3fGNvQsAEd4D5g=='): episodes,
                })
        return {
            _d('eNozDgYAALsAhw=='): str(_ffja51425281(data, 1, vod_id, wire=0)),
            _d('eNozCfuzEAAEbwIo'): name,
            _d('eNrTivsEAAIvAXs='): _fqle19441071(_fxni72407082(_ffja51425281(data, 13, b"", wire=2))),
            _d('eNrTCPqzNOaxJgANjgOE'): _fxni72407082(_ffja51425281(data, 22, b"", wire=2)),
            _d('eNqzjPi/wfuZHgAOPAOg'): _fxni72407082(_ffja51425281(data, 21, b"", wire=2)),

            _d('eNqzjP6wPfatJgAOXgOv'): [
                _fxni72407082(value) for value in _ftis34495473(data, 12, wire=2)
            ],
            _d('eNqzdv2yFAAETAIa'): _fxni72407082(_ffja51425281(data, 28, b"", wire=2)),
            _d('eNpTDvqwDQAEHAIc'): _fxni72407082(_ffja51425281(data, 30, b"", wire=2)),

            _d('eNozC/u/OPqlbRAAEi4EAg=='): _fxni72407082(_ffja51425281(data, 29, b"", wire=2)),

            _d('eNqzjzy3yv+pPQANegOE'): _fxni72407082(_ffja51425281(data, 6, b"", wire=2)),
            _d('eNrTjHiyzfetJgANbAN/'): sources,
        }

    def play(self, parser_id, play_id):
        payload = _fwka52206229(1, int(parser_id)) + _fybx84079577(2, play_id)
        response = self.request(69, payload)
        data = _ffja51425281(response, 4, b"", wire=2)
        return _fxni72407082(_ffja51425281(data, 2, b"", wire=2))


class Spider(Spider):

    _filter_genres = [_d('eNrbv9dSYbIIAAqvAn0='), _d('eNrbv5BXcbk+AAm5AmU='), _d('eNrbu19BaS0vAAp8Ank='), _d('eNrbO4FBcboxAAkIAjk='), _d('eNrbs41RaZ0cAAngAmI='), _d('eNrbv89MaS0vAArbApA='), _d('eNrbs59TYQojAAnWAjo='), _d('eNrbu9dOebISAArOApE='),
                      _d('eNrbs9VWeYckAArdAqM='), _d('eNrbv9dSeZcxAAslAsY='), _d('eNrbv5FZd7siAAoXAnk='), _d('eNrbP0lMcboxAAl2AlM='), _d('eNrbs0VaaY0QAAouAmw='), _d('eNrbP1NdcYoqAAnJAlo=')]
    _filter_areas = [_d('eNrbP9lMdzsfAAo6Ans='), _d('eNrbPJFDaZo6AAjmAiw='), _d('eNrbv0NRaboZAApmAog='), _d('eNrb2ymvuNUUAAmfAnE='), _d('eNrbs8BEaZMKAApMAok='), _d('eNrbvMJCcaspAApiAp8='), _d('eNrbtEdBcaspAApgApo='), _d('eNrb08KiuNUUAAkUAlA='),
                     _d('eNrb06KouNUUAAmIAm0='), _d('eNrbv0tRcYoeAApfAn4=')]
    _filter_sorts = [(_d('eNrbs1pSea3q5gWWABUFBAI='), _d('eNrTifg62+2hnsu5lY7P9OIBM5YG2Q==')), (_d('eNrbv8xSea3q5gWWABXYBCA='), _d('eNrTifg62+2hnsu5zd5vDQEtFAaY')),
                     (_d('eNrbs8BEea3q5gWWABVqBBI='), _d('eNrTifg62+2hnsu5Bf4fASZPBlw=')), (_d('eNrbs1pQaYcFAAoXAos='), _d('eNrTifg6O+qheRAAEWAD2Q==')),
                     (_d('eNrbNENUcRkfAAk7AjU='), _d('eNrTifg6O/a1qesXABZEBMs='))]

    @classmethod
    def _filters_for(cls, tid):













        tid = str(tid)
        server = _SERVER_FILTERS.get(tid) or {}

        def _row(key, pairs):
            return {
                _d('eNozDHoBAAIiAWw='): key,
                _d('eNozCfuzEAAEbwIo'): key,
                _d('eNrTCfu70RsABt0CfA=='): [{_d('eNozAQAANQA1'): _d('eNrbv8lSd60CAArfAqU='), _d('eNrTAQAALQAt'): _d('eNoDAAAAAAE=')}] + [{_d('eNozAQAANQA1'): n, _d('eNrTAQAALQAt'): v} for n, v in pairs],
            }

        rows = []

        genres = server.get(_d('eNrb26aluIEZAAmAAkI=')) or cls._filter_genres
        rows.append(_row(_d('eNrb26aluIEZAAmAAkI='), [(g, g) for g in genres]))

        areas = server.get(_d('eNrbv1pRcZERAAo0AoE=')) or cls._filter_areas
        rows.append(_row(_d('eNrbv1pRcZERAAo0AoE='), [(a, a) for a in areas]))

        rows.append(_row(_d('eNrbs5NZcQo7AAmpAjU='), list(cls._filter_sorts)))

        for key in (_d('eNrbP0NXaZIMAAnSAlU='), _d('eNrb16+lNEkGAAmTAkg=')):
            vals = server.get(key)
            if vals:
                rows.append(_row(key, [(v, v) for v in vals]))
        return rows

    def _apply_server_categories(self):
















        cats = list(_SERVER_CATEGORIES or [])
        if not cats:
            return False
        self._server_categories = cats
        self.categories = [{_d('eNozDgYAALsAhw=='): c[_d('eNozDgYAALsAhw==')], _d('eNozCfuzEAAEbwIo'): c[_d('eNozCfuzEAAEbwIo')]} for c in cats]
        return True

    def _normalize_category_id(self, tid):















        tid = str(tid or _d('eNoDAAAAAAE=')).strip()
        if not tid:
            return tid

        for cat in (self._server_categories or []):
            if cat.get(_d('eNozDgYAALsAhw==')) == tid:
                return tid

        info = _CATEGORY_ALIAS.get(tid)
        if info:
            b_name, a_name = info
            if a_name:
                a_id = _CATEGORY_NAME_TO_ID.get(a_name)
                if a_id:
                    self.log(_d('eNoBMADP/wHSA1HLEcZqsSGmDr2GKuRnzHoS4uwL+3MXdHOcbeeldXyubdahdXyUqH9EueFdoTUKGK8=')
                             % (tid, b_name, a_id, a_name))
                    return a_id

            self.log(_d('eNoBSgC1/wHSA1HLEcZqsSGmDr2GKuRnzHoS4uwL+3MXdFiGbdKgeWWGbtSSdEuNbs2XdGuXbeCjdEyob+uMfniibta+d0qGYNendGCqb8qxWOMmig==')
                     % (tid, b_name))
            return _d('eNoDAAAAAAE=')
        return tid

    @staticmethod
    def _extend_value(extend, key):

        if not extend:
            return _d('eNoDAAAAAAE=')
        if isinstance(extend, str):
            try:
                extend = json.loads(extend)
            except Exception:
                return _d('eNoDAAAAAAE=')
        if isinstance(extend, dict):
            return str(extend.get(key) or _d('eNoDAAAAAAE=')).strip()
        return _d('eNoDAAAAAAE=')

    def __init__(self):
        self.ext = _d('eNoDAAAAAAE=')
        self.debug = False
        self.name = _d('eNrbv5RFcbvIfjCZVwMAK/4Fkw==')
        self.app_version = APP_VERSION
        self.forced_version = _d('eNoDAAAAAAE=')
        self.version_name = APP_VERSION
        self.build_number = BUILD_NUMBER
        self.package = _d('eNqzjPjzyuWjudv3NQwf7IMAOQsHTg==')
        self.api_version = _d('eNrTYQUAAF8AMg==')
        self.ua = USER_AGENT

















        self.LINE_CANON = {

            _d('eNozCXq2x+OjfiQAEaAD6g=='): (_d('eNrbs1BRcY/s/nW8H1IBH0sFSA=='), _d('eNrjAgAACwAL'), 0),
            _d('eNqTrFjaDwADqQHG'):     (_d('eNrbtENZYbpEXg0AEA4DRw=='),   _d('eNrjAgAACwAL'), 1),
            _d('eNrTiHi0EAAEEQIE'):     (_d('eNrbv5RdcbdmRg0AEAUDVQ=='),   _d('eNrjAgAACwAL'), 2),
            _d('eNqzjHi+Ng4ABu8ChA=='):    (_d('eNrbv5RdcbdmRg0AEAUDVQ=='),   _d('eNrjAgAACwAL'), 2),
            _d('eNoTKF7aDwADdgG4'):     (_d('eNrb3Kqp2CCaVwMADnUDAg=='),   _d('eNrjAgAACwAL'), 3),
            _d('eNrT8vu7GAAEMwIZ'):     (_d('eNrbM49TaT7nnpUCuuvEASBYBJU='), _d('eNrjAgAACwAL'), 4),
            _d('eNoTzL3fBgAD0wHk'):     (_d('eNrbM49TaT5nRg0ADv0DEg=='),   _d('eNrjAgAACwAL'), 5),
            _d('eNrTdnm+Ng4ABlkCYg=='):    (_d('eNrbO4lfp1EUAAklAiE='),     _d('eNrjAgAACwAL'), 6),
            _d('eNpTCnyx0QEABk0CTQ=='):    (_d('eNrbv5RFcbtIXg0AD7ADPw=='),   _d('eNrjAgAACwAL'), 7),

            _d('eNozcP+71uExAAnnA0U='):   (_d('eNrb26qvuJczowYAD60DPQ=='),   _d('eNrLqwEAAVoA6w=='), 0),
            _d('eNpT8Pu6DgAEBgIS'):     (_d('eNrbu8JGcbl+Rg0AEQoDfQ=='),   _d('eNrLqAEAAU4A5Q=='), 0),

            _d('eNqziPu71uehWRwAEkYEAg=='): (_d('eNrbv4RVca8iAAnGAmg='),     _d('eNoTBQAAFgAW'), 0),
            _d('eNrTdgMAAJ4Acg=='):       (_d('eNrbtElfp0EdAAoTAmc='),     _d('eNoTBQAAFgAW'), 1),
            _d('eNrTjnuxFgAERwIf'):     (_d('eNrbP0lMcRIXAAlDAiU='),     _d('eNoTBQAAFgAW'), 2),
            _d('eNozD3i6CQAETAIf'):     (_d('eNrbtJdZaYMIAAnJAlk='),     _d('eNoTBQAAFgAW'), 3),
            _d('eNpTjniyPhoABnkCag=='):    (_d('eNrb182pu9oeAAlxAmo='),     _d('eNoTBQAAFgAW'), 4),

            _d('eNqz83u6wXm3Pj8AEJIDXg=='): (_d('eNrbP9lCsY8LAAnIAkQ='),     _d('eNqTBAAAGgAa'), 0),
            _d('eNoz8/3zPXoDAAsGA4I='):   (_d('eNrbvEFOsVkCAAmhAj4='),     _d('eNqTBAAAGgAa'), 1),
            _d('eNqzCfzzPXoDAAs+A4w='):   (_d('eNrbvIpfcaUmAAmkAmA='),     _d('eNqTBAAAGgAa'), 2),
            _d('eNqzCHy913m3Pj8AENwDbg=='): (_d('eNrbs1ZVt5cNAAoKAk8='),     _d('eNqTBAAAGgAa'), 3),

            _d('eNoTKT0BAAHxAVI='):      (_d('eNrbtFZYZwsnAAnUAlw='),     _d('eNqTBgAAHAAc'), 0),
            _d('eNrTjvu/OPaBdSQAEf4D/Q=='): (_d('eNrbvIpZcb4lAAlwAlo='),     _d('eNqTBgAAHAAc'), 1),
            _d('eNozcvu6DgAENgIc'):     (_d('eNrbtFdBaac8AApaAoo='),     _d('eNqTBgAAHAAc'), 2),

            _d('eNoTrrraBgAD7gHp'):     (_d('eNrbvIpZcb4lAAlwAlo='),     _d('eNqTBgAAHAAc'), 1),
            _d('eNrTcP2zDgAEGQIY'):     (_d('eNrbtFdBaac8AApaAoo='),     _d('eNqTBgAAHAAc'), 2),

            _d('eNqzCPqx1/GZLQAOEwOk'):  (_d('eNrbP1lMeZfC3l49nZnqACHcBMo='),     _d('eNpjAgAAAwAD'), 0),
            _d('eNrTi/i0N/yNJgAODQOi'):  (_d('eNrbv5RFcbtIXs2ebwAYnATx'),     _d('eNpjAgAAAwAD'), 1),
            _d('eNqzDHm6CQAEYAIl'):     (_d('eNqTLDk66aTwu4vMmQAa7QTs'),     _d('eNpjAgAAAwAD'), 2),
            _d('eNpTiP+xzBEABpYCXw=='):    (_d('eNrbu0ZVaY8qAApnApI='),         _d('eNpjAgAAAwAD'), 3),
            _d('eNpTiP+xzHEXAAmvAxk='):   (_d('eNrbv1pRaYfh/l1WOp18+5dL6m7lAwBNAgd8'), _d('eNpjAgAAAwAD'), 4),
        }

        self.LINE_ALIAS = {
            _d('eNrbs1JAd534piU8iqsZASGvBJc='): _d('eNrT8vu7GAAEMwIZ'), _d('eNrbM49TaT7nnpUCuuvENy3hUVzNCABFIAbE'): _d('eNrT8vu7GAAEMwIZ'),
            _d('eNrjqTuos1d0/yYJABJyA9M='): _d('eNoTzL3fBgAD0wHk'), _d('eNrbM49TaT4nT91Bnb2i+zdJAAAvXAYA'): _d('eNoTzL3fBgAD0wHk'),
            _d('eNrbM49TaT5nRg0ADv0DEg=='): _d('eNoTzL3fBgAD0wHk'), _d('eNrbM49TaT7nnpUCuuvEASBYBJU='): _d('eNrT8vu7GAAEMwIZ'),
            _d('eNrb3Kqp2CCaVwMADnUDAg=='): _d('eNoTKF7aDwADdgG4'), _d('eNrbvNhceasZAApMApw='): _d('eNoTKF7aDwADdgG4'), _d('eNrbvNhceavZvl4GpQ0SACMHBNE='): _d('eNoTKF7aDwADdgG4'),
            _d('eNrbsV5cca/M3j2aatv4ACOWBQU='): _d('eNqziPu71uehWRwAEkYEAg=='), _d('eNrbsV5cca/M/iUWatv4ACNmBP4='): _d('eNqziPu71uehWRwAEkYEAg=='), _d('eNrbv4RVca8iAAnGAmg='): _d('eNqziPu71uehWRwAEkYEAg=='),
            _d('eNrbsV5cp0F98xR+tW18ACDyBJI='): _d('eNrTdgMAAJ4Acg=='), _d('eNrbtElfp0EdAAoTAmc='): _d('eNrTdgMAAJ4Acg=='),
            _d('eNrbsV5csZt/U6OR2jY+ACBmBIk='): _d('eNrTjnuxFgAERwIf'), _d('eNrbP0lMcRIXAAlDAiU='): _d('eNrTjnuxFgAERwIf'),
            _d('eNrbsV5caYPInjYBtW18ACGHBKE='): _d('eNozD3i6CQAETAIf'), _d('eNrbtJdZaYMIAAnJAlk='): _d('eNozD3i6CQAETAIf'),
            _d('eNrbsV5cd7X9puWyatv4ACOMBPY='): _d('eNpTjniyPhoABnkCag=='), _d('eNrb182pu9oeAAlxAmo='): _d('eNpTjniyPhoABnkCag=='),
            _d('eNrbv5RdcbcmAAnXAnE='): _d('eNrTiHi0EAAEEQIE'), _d('eNrbv5RdcbdmRg0AEAUDVQ=='): _d('eNrTiHi0EAAEEQIE'), _d('eNrbv5RdcbcmT91BABMLA7w='): _d('eNqzjHi+Ng4ABu8ChA=='),
            _d('eNrbtEFLcbIlAAoMAno='): _d('eNrTjvu/OPaBdSQAEf4D/Q=='), _d('eNrbtEFLcbJlXg0AEFgDZA=='): _d('eNrTjvu/OPaBdSQAEf4D/Q=='), _d('eNrbvIpZcb4lAAlwAlo='): _d('eNrTjvu/OPaBdSQAEf4D/Q=='),
            _d('eNoTrrraBgAD7gHp'): _d('eNrTjvu/OPaBdSQAEf4D/Q=='),
            _d('eNrb06Sm2CUHAAklAi4='): _d('eNozcvu6DgAENgIc'), _d('eNrbtFdBaac8AApaAoo='): _d('eNozcvu6DgAENgIc'),
            _d('eNrTcP2zDgAEGQIY'): _d('eNozcvu6DgAENgIc'),
            _d('eNrbu1FacaXRnlYDABU8A/c='): _d('eNrTdnm+Ng4ABlkCYg=='), _d('eNrbO4lfp1EUAAklAiE='): _d('eNrTdnm+Ng4ABlkCYg=='),
            _d('eNrbs1BRcY/s/nW8H1IBH0sFSA=='): _d('eNozCXq2x+OjfiQAEaAD6g=='), _d('eNrbv5RFcbtIXg0AD7ADPw=='): _d('eNpTCnyx0QEABk0CTQ=='), _d('eNrbv5RFcbtIXs2ebwAYnATx'): _d('eNrTi/i0N/yNJgAODQOi'),
            _d('eNrbtENZYbpEXg0AEA4DRw=='): _d('eNqTrFjaDwADqQHG'), _d('eNrbtENZYbpERg0AEAIDQQ=='): _d('eNqTrFjaDwADqQHG'),
            _d('eNrb26qvuJczowYAD60DPQ=='): _d('eNozcP+71uExAAnnA0U='), _d('eNrbu8JGcbl+Rg0AEQoDfQ=='): _d('eNpT8Pu6DgAEBgIS'), _d('eNrbP9lCsY8LAAnIAkQ='): _d('eNqz83u6wXm3Pj8AEJIDXg=='),
            _d('eNrbvEFOsVkCAAmhAj4='): _d('eNoz8/3zPXoDAAsGA4I='), _d('eNrbvIpfcaUmAAmkAmA='): _d('eNqzCfzzPXoDAAs+A4w='), _d('eNrbs1ZVt5cNAAoKAk8='): _d('eNqzCHy913m3Pj8AENwDbg=='), _d('eNrbtFZYZwsnAAnUAlw='): _d('eNoTKT0BAAHxAVI='),
        }








        self.LINE_GROUP_BASE = {
            _d('eNrjAgAACwAL'): 0, _d('eNrLqwEAAVoA6w=='): 1000, _d('eNrLqAEAAU4A5Q=='): 2000, _d('eNoTBQAAFgAW'): 3000, _d('eNqTBAAAGgAa'): 4000, _d('eNqTBgAAHAAc'): 5000, _d('eNpjAgAAAwAD'): 9000,
        }













        self.LINE_OVERRIDE = {}

        self.LINE_AUTO_GROUP = (
            (_d('eNrLqwEAAVoA6w=='), _d('eNrLqwEAAVoA6w==')),
            (_d('eNrLqAEAAU4A5Q=='), _d('eNrLqAEAAU4A5Q==')),
            (_d('eNrLZl/5BQAECwIQ'), _d('eNrLqAEAAU4A5Q==')),
            (_d('eNrbtIRHcTUjAAlQAjA='), _d('eNrjAgAACwAL')),
            (_d('eNrbs1JAd504AAn1Amg='), _d('eNrjAgAACwAL')),
            (_d('eNrLiwEAAToAyw=='), _d('eNrLqwEAAVoA6w==')),
            (_d('eNrLiAEAAS4AxQ=='), _d('eNrLqAEAAU4A5Q==')),
        )

        self.LINE_GROUPS = (_d('eNrjAgAACwAL'), _d('eNrLqwEAAVoA6w=='), _d('eNrLqAEAAU4A5Q=='), _d('eNoTBQAAFgAW'), _d('eNqTBAAAGgAa'), _d('eNqTBgAAHAAc'), _d('eNpjAgAAAwAD'))
        self.LINE_GROUP_LABEL = {
            _d('eNrjAgAACwAL'): _d('eNrb182puJoBAAkOAh8='), _d('eNrLqwEAAVoA6w=='): _d('eNrLqwEAAVoA6w=='), _d('eNrLqAEAAU4A5Q=='): _d('eNrLqAEAAU4A5Q=='), _d('eNoTBQAAFgAW'): _d('eNrbP5NTuVUQAAklAhs='),
            _d('eNqTBAAAGgAa'): _d('eNrbvEFMdysfAAn/Amo='), _d('eNqTBgAAHAAc'): _d('eNrb18+kOF8MAAkEAiY='), _d('eNpjAgAAAwAD'): _d('eNrbv8tQYTIrAApxAmM='),
        }

        self._load_line_override()



        _pending = getattr(self, _d('eNpjdf+yyuuhScC5Fe7P7F0AMfYGwA=='), None)
        if _pending:
            self._pending_lines = None
            try:
                self._apply_line_directive(_pending)
            except Exception:
                pass
        self.categories = [
            {_d('eNozDgYAALsAhw=='): _d('eNrLAAAAaQBp'), _d('eNozCfuzEAAEbwIo'): _d('eNrbu1hFcbIlAAn1AnI=')},
            {_d('eNozDgYAALsAhw=='): _d('eNrLBAAAagBq'), _d('eNozCfuzEAAEbwIo'): _d('eNrbu1hFp5Nv/z4zABSeA/s=')},
            {_d('eNozDgYAALsAhw=='): _d('eNrLAwAAbwBv'), _d('eNozCfuzEAAEbwIo'): _d('eNrb26Ors9wIAAnoAnw=')},
            {_d('eNozDgYAALsAhw=='): _d('eNrLBwAAcABw'), _d('eNozCfuzEAAEbwIo'): _d('eNrbv9dSaZIyAArCAo0=')},
            {_d('eNozDgYAALsAhw=='): _d('eNrLAQAAbQBt'), _d('eNozCfuzEAAEbwIo'): _d('eNrbu8JGcbk+AAqMApk=')},
            {_d('eNozDgYAALsAhw=='): _d('eNrLYQUAAN8Acg=='), _d('eNozCfuzEAAEbwIo'): _d('eNrbu0ZVaY8qAApnApI=')},
        ]




        self._server_categories = []



        self._vod_meta_cache = {}
        self.player_config = {}
        self.parser_apis = dict(FALLBACK_PARSERS)


        self._parse_last = {}

        self._parse_fail = {}

        self._parse_cooldown = {}

        self._no_key_swap = False

        self._last_parse_blocked = False

        self._last_parse_reason = _d('eNoDAAAAAAE=')

        self._verified_cache = {}
        self.protocol = _fljj19348205(app_version=self.app_version)
        self.last_error = _d('eNoDAAAAAAE=')
        self._fallback_players()
        self.protocol.players = dict(self.player_config)
        self.protocol.parsers = dict(self.parser_apis)




    def _load_line_override(self):





        try:
            state = _fnps71123477()
            raw = state.get(_d('eNozi/u/MBYABycCkg==')) or {}
            if not isinstance(raw, dict):
                return
            out = {}
            for code, item in raw.items():
                if not isinstance(code, str) or not code:
                    continue

                code = _fqop61260374(code)
                if not isinstance(item, dict):
                    continue
                name = str(item.get(_d('eNozAQAANQA1')) or _d('eNoDAAAAAAE=')).strip()
                group = str(item.get(_d('eNqzBQAAPgA+')) or _d('eNoDAAAAAAE=')).strip()
                if not name or group not in self.LINE_GROUPS:
                    continue
                try:
                    rank = int(item.get(_d('eNrTAAAAKQAp')) or 0)
                except (TypeError, ValueError):
                    rank = 0
                pid = item.get(_d('eNrTAgAAKwAr'))
                try:
                    pid = int(pid) if pid else 0
                except (TypeError, ValueError):
                    pid = 0
                out[code] = {_d('eNozAQAANQA1'): name, _d('eNqzBQAAPgA+'): group, _d('eNrTAAAAKQAp'): rank, _d('eNrTAgAAKwAr'): pid}
            self.LINE_OVERRIDE = out
            self._rebuild_line_priority()
        except Exception as error:
            self.log(_d('eNoBKADX/wHSA1HLEcZqsSOUN7KAPiyIDr2sByGfCr+9MSyTNb+TICyaLWAXtLdIWhAn') % error)

    def _save_line_override(self):

        try:
            builtin = getattr(self, _d('eNoTq7vfWHhauvJeFwAajQUt'), {}) or {}
            diff = {}
            for code, item in (getattr(self, _d('eNoTq7vfWHicp+jwtPQz8gAr9gZW'), {}) or {}).items():
                base = builtin.get(code)
                if not base:
                    diff[code] = item
                    continue

                if (item.get(_d('eNozAQAANQA1')) == base[0] and item.get(_d('eNqzBQAAPgA+')) == base[1]
                        and item.get(_d('eNrTAAAAKQAp')) == base[2]):
                    continue
                diff[code] = item
            state = _fnps71123477()

            safe_lines = {}
            for code, item in (diff or {}).items():
                safe_lines[_fcqn17975034(code)] = item
            _flru53432378(version=state.get(_d('eNrTCXq83f25CQANSQN7')), api=state.get(_d('eNqzdv8BAAI6AXs=')),
                        lines=safe_lines)
            return True
        except Exception as error:
            self.log(_d('eNoBKADX/wHSA1HLEcZqsSOUN7KAPiyIDr2sByGfCr6IDCGDEL+TICyaLWAXtLdAQw+M') % error)
            return False

    def _canon_entry(self, code):





        override = (getattr(self, _d('eNoTq7vfWHicp+jwtPQz8gAr9gZW'), {}) or {}).get(code)
        if override:
            return (override.get(_d('eNozAQAANQA1')) or code, override.get(_d('eNqzBQAAPgA+')) or _d('eNqTBAAAGgAa'),
                    int(override.get(_d('eNrTAAAAKQAp')) or 0))
        base = (getattr(self, _d('eNoTq7vfWHhauvJeFwAajQUt'), {}) or {}).get(code)
        if base:
            return base
        return None

    def _rebuild_line_priority(self):






        try:
            base = getattr(self, _d('eNoTq7vfWHieo+LIlMJT0ilXADqzB5s='), {}) or {}
            canon = getattr(self, _d('eNoTq7vfWHhauvJeFwAajQUt'), {}) or {}
            merged = {}

            canon_seq = {}
            for idx, code in enumerate(canon):
                canon_seq[code] = idx
            for code in set(list(canon.keys())
                            + list((getattr(self, _d('eNoTq7vfWHicp+jwtPQz8gAr9gZW'), {}) or {}).keys())):
                entry = self._canon_entry(code)
                if not entry:
                    continue
                name, group, rank = entry
                merged[code] = (name, group, int(rank or 0))

            by_group = {}
            for code, (name, group, rank) in merged.items():
                seq = canon_seq.get(code)
                if seq is None:

                    seq = len(canon) + hash(code) % 1000
                by_group.setdefault(group, []).append((rank, seq, code, name))
            priority = {}
            seq_map = {}
            for group, items in by_group.items():
                items.sort(key=lambda x: (x[0], x[1]))
                offset = base.get(group, 4000)
                for idx, (rank, seq, code, name) in enumerate(items):
                    priority[code] = offset + idx
                    seq_map[code] = idx
            self.line_priority = priority

            alias = dict(getattr(self, _d('eNoTq7vfWHhSrO7CdAAabwUq'), {}) or {})
            for code, (name, group, rank) in merged.items():
                alias.setdefault(name, code)
            self.LINE_ALIAS = alias

            self.play_order = [
                merged[c][0] for c in sorted(
                    merged, key=lambda c: (priority.get(c, 99999), c))]
            return True
        except Exception as error:
            self.log(_d('eNoBKADX/wHSA1HLEcZqsSOUN7KAPiCSEL+yGSOUL7OwHCGVMr+TICyaLWAXtLdI8hAj') % error)
            return False

    def _auto_group_for(self, name):





        try:
            text = str(name or _d('eNoDAAAAAAE='))
            upper = text.upper()
            for key, group in self.LINE_AUTO_GROUP:
                if key.upper() in upper:
                    return group
            if _d('eNrbsV4cAAOgAX8=') in text:
                return _d('eNoTBQAAFgAW')
            return _d('eNqTBAAAGgAa')
        except Exception:
            return _d('eNqTBAAAGgAa')

    def _next_rank_in_group(self, group):

        try:
            ranks = []
            for code in (getattr(self, _d('eNoTq7vfWHhauvJeFwAajQUt'), {}) or {}):
                entry = self._canon_entry(code)
                if entry and entry[1] == group:
                    ranks.append(int(entry[2] or 0))
            for code in (getattr(self, _d('eNoTq7vfWHicp+jwtPQz8gAr9gZW'), {}) or {}):
                item = self.LINE_OVERRIDE[code]
                if item.get(_d('eNqzBQAAPgA+')) == group:
                    ranks.append(int(item.get(_d('eNrTAAAAKQAp')) or 0))
            return (max(ranks) + 1) if ranks else 0
        except Exception:
            return 0

    def register_server_line(self, code, server_name=_d('eNoDAAAAAAE='), parser_id=0):












        try:
            code = str(code or _d('eNoDAAAAAAE=')).strip()
            if not code:
                return False
            known = ((getattr(self, _d('eNoTq7vfWHhauvJeFwAajQUt'), {}) or {})
                     .get(code) is not None
                     or code in (getattr(self, _d('eNoTq7vfWHicp+jwtPQz8gAr9gZW'), {}) or {}))
            if known:
                return False
            name = self._clean_display_name(server_name or _d('eNoDAAAAAAE=')) or code

            alias = getattr(self, _d('eNoTq7vfWHhSrO7CdAAabwUq'), {}) or {}
            hit = alias.get(name)
            if hit and hit != code:

                base = self._canon_entry(hit)
                if base:
                    self.LINE_OVERRIDE[hit] = {
                        _d('eNozAQAANQA1'): name, _d('eNqzBQAAPgA+'): base[1], _d('eNrTAAAAKQAp'): base[2],
                        _d('eNrTAgAAKwAr'): self._parser_id_of(hit),
                    }
                    self._rebuild_line_priority()
                    self._save_line_override()
                    return True
            group = self._auto_group_for(name)
            rank = self._next_rank_in_group(group)
            self.LINE_OVERRIDE[code] = {
                _d('eNozAQAANQA1'): name, _d('eNqzBQAAPgA+'): group, _d('eNrTAAAAKQAp'): rank, _d('eNrTAgAAKwAr'): int(parser_id or 0),
            }
            self._rebuild_line_priority()
            self._save_line_override()
            self.log(_d('eNpjvMQceFrwWNZGpR0We3v1dGaq729QVt5uvGmm4j++tZrie36ByJ3KU3mqhB69BQDFgBO4') % (code, name, group))
            return True
        except Exception as error:
            self.log(_d('eNpjvMQceFrwWNZGpR0We3v1dGaq712npdNgsX+ygs4s3QTxLdsB9dIOGw==') % error)
            return False

    def _parser_id_of(self, code):

        item = (getattr(self, _d('eNoTq7vfWHicp+jwtPQz8gAr9gZW'), {}) or {}).get(code) or {}
        if item.get(_d('eNrTAgAAKwAr')):
            return int(item[_d('eNrTAgAAKwAr')])
        cfg = (getattr(self, _d('eNrTiv6w1/sXa8i/VR4PbQEvKAbf'), {}) or {}).get(code) or {}
        ids = cfg.get(_d('eNrTCnu83fsXa9zX7QAbQAVv')) or []
        if ids:
            return int(ids[0])
        return 0

    def move_line(self, code, target_group=None, position=None):










        try:
            code = str(code or _d('eNoDAAAAAAE=')).strip()
            if not code:
                return False
            entry = self._canon_entry(code)
            if not entry:
                return False
            name, old_group, _old_rank = entry
            group = target_group if target_group in self.LINE_GROUPS else old_group
            if position is None:
                rank = self._next_rank_in_group(group)
                if group == old_group:

                    rank = self._next_rank_in_group(group) + 1
            else:
                try:
                    rank = int(position)
                except (TypeError, ValueError):
                    rank = 0
                if rank < 0:
                    rank = 0

            self._reorder_group(group, code, rank)
            self.LINE_OVERRIDE[code] = {
                _d('eNozAQAANQA1'): name, _d('eNqzBQAAPgA+'): group, _d('eNrTAAAAKQAp'): rank,
                _d('eNrTAgAAKwAr'): self._parser_id_of(code),
            }
            self._rebuild_line_priority()
            self._save_line_override()
            self.log(_d('eNoBLADT/wHSA1HLEcZqsSOUN7KAPiOJM7+9Of4OrSkXueFdpWQS4u0ObOe6d2iPqH9TtdQUtA==') % (
                name, old_group, group, rank))
            return True
        except Exception as error:
            self.log(_d('eNpjvMQceFrwWNZG5SnmmxrslDuN9++1VOyy3NRs8o9vrSYAzKsNBg==') % error)
            return False

    def _reorder_group(self, group, moving_code, target_rank):




        try:
            members = []
            for code in set(list((getattr(self, _d('eNoTq7vfWHhauvJeFwAajQUt'), {}) or {}).keys())
                            + list((getattr(self, _d('eNoTq7vfWHicp+jwtPQz8gAr9gZW'), {}) or {}).keys())):
                entry = self._canon_entry(code)
                if entry and entry[1] == group:
                    members.append((int(entry[2] or 0), code))
            members.sort(key=lambda x: (x[0], x[1]))
            names = []
            for rank, code in members:
                names.append((code, self._canon_entry(code)[0]))
            names = [n for n in names if n[0] != moving_code]
            idx = min(max(target_rank, 0), len(names))
            names.insert(idx, (moving_code, self._canon_entry(moving_code)[0]))

            for i, (code, name) in enumerate(names):
                pid = self._parser_id_of(code)
                base = (getattr(self, _d('eNoTq7vfWHhauvJeFwAajQUt'), {}) or {}).get(code)
                if base and base[0] == name and base[1] == group and base[2] == i:

                    self.LINE_OVERRIDE.pop(code, None)
                else:
                    self.LINE_OVERRIDE[code] = {
                        _d('eNozAQAANQA1'): name, _d('eNqzBQAAPgA+'): group, _d('eNrTAAAAKQAp'): i, _d('eNrTAgAAKwAr'): pid,
                    }
            return True
        except Exception as error:
            self.log(_d('eNpjvMQceFrwWNZG5ak8+zeK6K5k3bOTWbHLclOzyT++tZoAyFYMrw==') % error)
            return False

    def set_line_name(self, code, new_name):





        try:
            code = str(code or _d('eNoDAAAAAAE=')).strip()
            new_name = self._clean_display_name(new_name or _d('eNoDAAAAAAE='))
            if not code or not new_name:
                return False
            entry = self._canon_entry(code)
            if not entry:
                return False
            name, group, rank = entry
            self.LINE_OVERRIDE[code] = {
                _d('eNozAQAANQA1'): new_name, _d('eNqzBQAAPgA+'): group, _d('eNrTAAAAKQAp'): rank, _d('eNrTAgAAKwAr'): self._parser_id_of(code),
            }
            self._rebuild_line_priority()
            self._save_line_override()
            self.log(_d('eNpjvMQceFrwWNZG5SnmmxrslHYZ7l8u849vrab4nl9AEgDRTg1l') % (name, new_name))
            return True
        except Exception as error:
            self.log(_d('eNpjvMQceFrwWNZG5SnmmxrslHYZ7l8uo9hluanZ5B/fWk0AzRcNAQ==') % error)
            return False



    def getName(self):
        return _d('eNrbv5RFcbvIfjAJACFUBKk=')

    def getDependence(self):
        return []

    @staticmethod
    def _parse_extend(extend):

        text = str(extend or _d('eNoDAAAAAAE=')).strip()
        if not text:
            return {}
        try:
            obj = json.loads(text)
            if isinstance(obj, dict):
                return {str(k).strip(): str(v).strip() for k, v in obj.items()}
        except (TypeError, ValueError):
            pass
        out = {}



        segs = []
        cur = []
        depth = 0
        in_str = False
        quote = _d('eNoDAAAAAAE=')
        for ch in text:
            if in_str:
                cur.append(ch)
                if ch == quote:
                    in_str = False
                continue
            if ch in (_d("eNqrAAAAeQB5"), _d('eNqrBQAAfgB+')):
                in_str = True
                quote = ch
                cur.append(ch)
                continue
            if ch in _d('eNpTzAEAALAAjg=='):
                depth += 1
            elif ch in _d('eNpTzwIAALoAkg=='):
                depth -= 1
            if ch in _d('eNqrAQAAfQB9') and depth <= 0:
                segs.append(_d('eNoDAAAAAAE=').join(cur))
                cur = []
                continue
            cur.append(ch)
        segs.append(_d('eNoDAAAAAAE=').join(cur))
        for part in segs:
            part = part.strip().rstrip(_d('eNpLBAAAYgBi'))
            if not part or _d('eNpLBwAAaABo') not in part:
                continue
            key, value = part.split(_d('eNpLBwAAaABo'), 1)
            out[key.strip()] = value.strip()
        return out
        





    def _apply_extend(self, extend):
        self.ext = str(extend or _d('eNoDAAAAAAE='))
        conf = self._parse_extend(self.ext)
        ver = conf.get(_d('eNrTCXoMAAIOAWI='), conf.get(_d('eNrTCXq83f25CQANSQN7'), conf.get(_d('eNqzdn84yfuXZty/VQAa5QVq'))))
        if ver is not None:
            ver = str(ver)
            self.forced_version = ver
            self.app_version = ver
            self.version_name = ver or APP_VERSION
        elif getattr(self, _d('eNqziXi83PsNq+OXbbEPTSMBNOgHEg=='), _d('eNoDAAAAAAE=')) and getattr(self, _d('eNqz938KAAJDAXQ='), _d('eNoDAAAAAAE=')) == _d('eNoDAAAAAAE='):
            self.app_version = self.forced_version
            self.version_name = self.forced_version
        else:
            self.forced_version = _d('eNoDAAAAAAE=')
            self.app_version = APP_VERSION
            self.version_name = APP_VERSION
        flag = str(conf.get(_d('eNqzC/q80RMABwcCfg=='), _d('eNoDAAAAAAE='))).strip().lower()
        if flag:
            self.debug = flag in (_d('eNrLBgAAbABs'), _d('eNrTc32yEAAD9AH5'), _d('eNpTDnoEAAHyAVg='), _d('eNozjQQAAMUAjw=='), _d('eNqzC/q80RMABwcCfg=='))
        throttle = conf.get(_d('eNrTi3+8OuqPWRAAEdQD+g=='))
        if throttle is not None:
            try:
                value = float(str(throttle).strip())
                if value >= 0:
                    globals()[_d('eNrjqz/cXXVHrOjc9OzTopVXpwMAQy4ITw==')] = value
            except (TypeError, ValueError):
                pass
        burst = conf.get(_d('eNqzcHq8PQoABpYCbw=='))
        if burst is not None:
            try:
                value = int(str(burst).strip())
                if value > 0:
                    globals()[_d('eNrjqz/cXXVHrOhcW/UtzmQAMxEGzw==')] = value
            except (TypeError, ValueError):
                pass
        proxy = conf.get(_d('eNrTcv23JxwABrQCgQ=='))
        if proxy is not None:
            globals()[_d('eNrjSr3Xln1dvvJCW9JZOQArQQZR')] = flag not in (_d('eNrLAgAAawBr'), _d('eNqzCfu73RsABzkCkg=='), _d('eNoziQAAAMIAjQ=='), _d('eNozDfwOAAI7AX4='))
        protocol = getattr(self, _d('eNrTcv23wfG1aTQAESkD2g=='), None)
        if protocol is not None:
            protocol.app_version = self.app_version

        lines_conf = conf.get(_d('eNozi/u/MBYABycCkg=='))
        if lines_conf:




            if getattr(self, _d('eNoTq7vfWHhauvJeFwAajQUt'), None):
                self._apply_line_directive(lines_conf)
            else:
                self._pending_lines = lines_conf

    def _apply_line_directive(self, raw):










        try:
            data = None
            text = str(raw or _d('eNoDAAAAAAE=')).strip()
            if text.startswith(_d('eNpTBAAAIgAi')):
                try:
                    data = json.loads(text)
                except (TypeError, ValueError):
                    data = None
            if not isinstance(data, dict):





                data = {}
                for part in re.split(_d('eNpjlF41EwACRgFg'), text):
                    if _d('eNpLBwAAaABo') not in part:
                        continue
                    code, spec = part.split(_d('eNpLBwAAaABo'), 1)
                    code = code.strip()
                    if not code:
                        continue
                    bits = spec.split(_d('eNpLAAAAYQBh'))

                    while len(bits) < 3:
                        bits.append(_d('eNoDAAAAAAE='))
                    name = bits[0].strip()
                    group = bits[1].strip().upper()
                    pos = bits[2].strip()

                    item = [name if name else None]
                    if group:
                        item.append(group)
                    if pos:
                        try:
                            item.append(int(pos))
                        except (TypeError, ValueError):
                            pass
                    data[code] = item
            for code, spec in data.items():
                code = str(code or _d('eNoDAAAAAAE=')).strip()
                if not code:
                    continue
                if isinstance(spec, dict):
                    name = spec.get(_d('eNozCfuzEAAEbwIo')) or spec.get(_d('eNozAQAANQA1'))
                    group = spec.get(_d('eNqzdf23MQ4ABwQCkA==')) or spec.get(_d('eNqzBQAAPgA+'))
                    pos = spec.get(_d('eNrTini0NuqhaSQAETsD2w=='), spec.get(_d('eNrTingEAAITAWU='), spec.get(_d('eNrTAAAAKQAp'))))
                elif isinstance(spec, (list, tuple)):
                    name = spec[0] if len(spec) > 0 else None
                    group = spec[1] if len(spec) > 1 else None
                    pos = spec[2] if len(spec) > 2 else None
                else:
                    name = spec
                    group = None
                    pos = None


                known = ((getattr(self, _d('eNoTq7vfWHhauvJeFwAajQUt'), {}) or {}).get(code) is not None
                         or code in (getattr(self, _d('eNoTq7vfWHicp+jwtPQz8gAr9gZW'), {}) or {}))
                if not known:
                    try:
                        self.register_server_line(code, str(name or code), 0)
                    except Exception:
                        pass

                if name and str(name).strip():
                    self.set_line_name(code, str(name))

                group = str(group).strip().upper() if group else None
                if group in self.LINE_GROUPS or pos is not None:
                    try:
                        pos = int(pos) if pos is not None else None
                    except (TypeError, ValueError):
                        pos = None
                    self.move_line(code, group, pos)
            self.log(_d('eNpjvMQceFrwWNZGxZlW+3tZlXcp7O3V05mpvme3mMJUnQTxLdsB8GQN2w==') % text[:200])
            return True
        except Exception as error:
            self.log(_d('eNpjvMQceFrwWNZG5SnmmxrslBbx7+sxVVquv2marGKX5aZmk398azUBHO4PIQ==') % error)
            return False

    def setExtendInfo(self, extend):










        self._apply_extend(extend)
        return None

    def homeLayout(self):
        return 0

    def init(self, extend=_d('eNoDAAAAAAE=')):
        self._apply_extend(getattr(self, _d('eNqz938KAAJDAXQ='), _d('eNoDAAAAAAE=')) or extend or _d('eNoDAAAAAAE='))
        if not hasattr(self, _d('eNrTcv23wfG1aTQAESkD2g==')) or self.protocol is None:
            self.__init__()
            self._apply_extend(self.ext)


        _pend = getattr(self, _d('eNpjdf+yyuuhScC5Fe7P7F0AMfYGwA=='), None)
        if _pend and getattr(self, _d('eNoTq7vfWHhauvJeFwAajQUt'), None):
            self._pending_lines = None
            try:
                self._apply_line_directive(_pend)
            except Exception:
                pass
        try:
            self.protocol.app_version = self.app_version
            self.protocol.handshake()
            self.protocol.boot()
            self._merge_config()


            try:
                if self._apply_server_categories():
                    self.log(_d('eNoBMQDO/wHSA1HLEcZqsSGmDr2GKiyPIL+AIyK1PLyhISCWMryrHCGkKb2cPiOnALyrPf4OrSnwJhQ1')
                             % _d('eNorEwcAAQUAjg==').join(_d('eNqrd9n5MHYhAAs2A1w=') % (c[_d('eNozCfuzEAAEbwIo')], c[_d('eNozDgYAALsAhw==')])
                                         for c in self._server_categories))
            except Exception:
                pass
            self.last_error = _d('eNoDAAAAAAE=')
        except Exception as error:
            self.last_error = _d('eNozjvyxQWStJu+W7QAYfASX') % (type(error).__name__, error)
            self.log(_d('eNpjvMQceFrwWNZGABCvA+U=') + self.last_error)




        cached = _fulo54551050()
        if cached and cached != self.app_version and not self.forced_version:
            self.app_version = cached
            self.version_name = cached
            self.protocol.app_version = cached
            self.log(_d('eNpjvMQceFrwWNZG3R6eTV06ypOk98/iVF7OsGe17RPu3wC4ogyc') % cached)

    def _merge_config(self):
















        players = dict(getattr(self, _d('eNrTiv6w1/sXa8i/VR4PbQEvKAbf'), {}) or {})
        canon = getattr(self, _d('eNoTq7vfWHhauvJeFwAajQUt'), {}) or {}
        new_codes = []
        for code, server_cfg in (self.protocol.players or {}).items():
            server_cfg = server_cfg or {}
            parser_ids = server_cfg.get(_d('eNrTCnu83fsXa9zX7QAbQAVv')) or []
            if not parser_ids:


                players.setdefault(code, {
                    _d('eNozCfuzEAAEbwIo'): self._canon_name(code, server_cfg.get(_d('eNozCfuzEAAEbwIo'), _d('eNoDAAAAAAE='))),
                    _d('eNrTCnu83fsXa9zX7QAbQAVv'): [],
                })
                continue
            local = players.get(code) or {}

            display = self._canon_name(code, server_cfg.get(_d('eNozCfuzEAAEbwIo'), _d('eNoDAAAAAAE=')))
            players[code] = {
                _d('eNozCfuzEAAEbwIo'): display,
                _d('eNrTCnu83fsXa9zX7QAbQAVv'): parser_ids,
                _d('eNozDgYAALsAhw=='): server_cfg.get(_d('eNozDgYAALsAhw==')),
            }

            if code not in canon and code not in (getattr(self, _d('eNoTq7vfWHicp+jwtPQz8gAr9gZW'), {}) or {}):
                new_codes.append((code, server_cfg.get(_d('eNozCfuzEAAEbwIo'), _d('eNoDAAAAAAE=')), parser_ids[0]))

        for code, server_name, parser_id in new_codes:
            if self.register_server_line(code, server_name, parser_id):
                players[code] = {
                    _d('eNozCfuzEAAEbwIo'): self._canon_name(code, server_name),
                    _d('eNrTCnu83fsXa9zX7QAbQAVv'): [parser_id],
                    _d('eNozDgYAALsAhw=='): (self.protocol.players or {}).get(code, {}).get(_d('eNozDgYAALsAhw==')),
                }
        self.player_config = players
        self.protocol.players = dict(players)
        parsers = dict(FALLBACK_PARSERS)
        parsers.update(getattr(self, _d('eNrTCnu83fsXa9jDtbEAIJwFpg=='), {}) or {})
        parsers.update(self.protocol.parsers or {})
        self.parser_apis = parsers
        self.protocol.parsers = dict(parsers)

    def _reset_session(self):
        self.protocol.session_id = _d('eNoDAAAAAAE=')
        self.protocol.session_key = b""
        self.protocol.request_id = 0

    @staticmethod
    def _is_poisoned(names):
        markers = (_d('eNrbs1pQaYfF3n2SCtOYN3XpKG6y2L9KEABjkAjF'), _d('eNrbs1pQaYfF3n2SSptU9vVL6Uw23b9aUXEzBwCCsQnZ'), _d('eNrbu09SaZPK/gZl5ans+ycrKO1mAABIswb9'), _d('eNrbNENNYRrzpi4dpU0cexYqKi9nAABECQa2'))
        return any(any(m in (name or _d('eNoDAAAAAAE=')) for m in markers) for name in names)

    def _version_candidates(self):







        candidates = []

        def add(value):
            if value not in candidates:
                candidates.append(value)




        def add_unless_blacklisted(value):
            if not value:
                return
            if _frhi83187212(value):
                self.log(_d('eNoBNADL/wHSA1HLEcZqsSOnALyrPeQL+3rSDWzIFNfSG2XJI/XeKlXLGNfSHFHLDt/YLUjGP+nfLkONbhmB') % value)
                return
            add(value)



        latest = getattr(getattr(self, _d('eNrTcv23wfG1aTQAESkD2g=='), None), _d('eNozC3u6MPYPq+OXbbEPTSMBNZQHKA=='), _d('eNoDAAAAAAE=')) or _d('eNoDAAAAAAE=')
        if latest:
            add(latest)

        cached = _fulo54551050()
        if cached:
            add_unless_blacklisted(cached)

        for known in KNOWN_VERSIONS:
            add_unless_blacklisted(known)

        add(self.app_version)
        add(APP_VERSION)

        add(_d('eNoDAAAAAAE='))
        return candidates

    def _ensure_version(self, already_failed=False, search_args=None):





















        if not PROBE_ENABLED:
            return None
        args = search_args or (_d('eNoDAAAAAAE='), 1, 3)







        with _VERSION_HEAL_LOCK:
            if _fulo54551050() and _fulo54551050() != self.app_version \
                    and not self.forced_version:

                cached = _fulo54551050()
                self.app_version = cached
                self.version_name = cached
                self.protocol.app_version = cached
                self.log(_d('eNoBLQDS/wHSA1HLEcZqsSGKBb2jOSCVHr2NLiOGA7+AIyCRJr+THCO0DL2+GSKyJHoS4pSQEak=') % cached)
            return self._ensure_version_locked(already_failed, args)

    def _ensure_version_locked(self, already_failed, args):


        def _do_probe():

            return self.protocol.search(
                args[0], args[1], args[2], args[3],
                genre=args[4], area=args[5], sort=args[6],
                director=args[7] if len(args) > 7 else _d('eNoDAAAAAAE='),
                actor=args[8] if len(args) > 8 else _d('eNoDAAAAAAE='),
                year=args[9] if len(args) > 9 else _d('eNoDAAAAAAE='),
            )


        cached = _fulo54551050()
        if cached and cached != self.app_version and not self.forced_version:
            self.app_version = cached
            self.version_name = cached
            self.protocol.app_version = cached
            self.log(_d('eNpjvMQceFrwWNZGxWX8e3YZKy6z2NvNpNgssHefpNImlSqhRwDjKg1b') % cached)


        if not already_failed:
            try:
                probe = _do_probe()
                names = [v.get(_d('eNrTifg62+GleRAAERADxw=='), _d('eNoDAAAAAAE=')) for v in probe.get(_d('eNrTifu60PE3AAoYA10='), [])[:3]]
                if names and not self._is_poisoned(names):
                    self.last_error = _d('eNoDAAAAAAE=')
                    _fxmo15537907(self.app_version)
                    return probe

            except Exception as error:
                self.last_error = _d('eNrTCXq83f25ScbjhS5vLZ2/LBBZqwkAYegJkg==') % error



        latest = getattr(getattr(self, _d('eNrTcv23wfG1aTQAESkD2g=='), None), _d('eNozC3u6MPYPq+OXbbEPTSMBNZQHKA=='), _d('eNoDAAAAAAE=')) or _d('eNoDAAAAAAE=')
        if latest and latest != self.app_version:
            target = latest
        else:

            candidates = self._version_candidates()
            try:
                index = candidates.index(self.app_version)
            except ValueError:
                index = -1
            target = None
            for candidate in candidates[index + 1:]:
                if candidate != self.app_version:
                    target = candidate
                    break
        if target is None:
            self.last_error = ("version_guard: 当前版本被拒绝，且已无更多候选；"
                            "请在扩展参数中指定 ver=新版本号")
            self.log(_d('eNpjvMQceFrwWNZGABCvA+U=') + self.last_error)
            return None

        nxt = target

        try:
            self._reset_session()
            self.protocol.app_version = nxt
            self.protocol.handshake()
            self.protocol.boot()

            result = _do_probe()
            fresh = [v.get(_d('eNrTifg62+GleRAAERADxw=='), _d('eNoDAAAAAAE=')) for v in result.get(_d('eNrTifu60PE3AAoYA10='), [])[:3]]
            if fresh and not self._is_poisoned(fresh):
                self.app_version = nxt
                self.version_name = nxt or APP_VERSION
                self._merge_config()
                self.last_error = _d('eNoDAAAAAAE=')
                _fxmo15537907(nxt)
                self.log(_d('eNoBJADb/wHSA1HLEcZqsSOnALyrPSGZOrKwOyGkIL+/FiKjKr6PK+QL+xVGD64=') % (nxt or _d('eNorumBRxw4AByoCAA==')))

                return result
            self.last_error = _d('eNoBLgDR/yxS47dH5zRo9rFP+j4NsSGuEbO3GCOnALyrPeQL+3rfLlDLE8TSEEPIHerRHGoPYxZN') % (nxt or _d('eNorumBRxw4AByoCAA=='))
        except Exception as error:

            self.last_error = _d('eNrTCXq83f25ScbDbY6v7DO+L3V/Yh+8+mHspnoXALxvDgM=') % (nxt or _d('eNorumBRxw4AByoCAA=='), error)
        try:
            self._reset_session()
            self.protocol.app_version = self.app_version
        except Exception:
            pass
        self.log(_d('eNpjvMQceFrwWNZGABCvA+U=') + str(self.last_error)[:120])
        return None

    def _probe_detail_version(self, vod_id):







        with _VERSION_HEAL_LOCK:
            return self._probe_detail_version_locked(vod_id)

    def _probe_detail_version_locked(self, vod_id):

        original = self.protocol.app_version
        candidates = self._version_candidates()
        try:
            start = candidates.index(original)
        except ValueError:
            start = -1

        ordered = candidates[start + 1:] + candidates[:start + 1]
        for version in ordered:
            try:
                self.protocol.app_version = version
                detail = self.protocol.detail(vod_id)
                if detail:
                    self.app_version = version
                    self.version_name = version or APP_VERSION
                    self.last_error = _d('eNoDAAAAAAE=')
                    _fxmo15537907(version)
                    self.log(_d('eNoBJADb/wHSA1HLEcZqsSyBLry0FCOnALyrPSGZOr+/FiKjKr6PK+QL+xJPD4s=') % (version or _d('eNorumBRxw4AByoCAA==')))


                    self._merge_config()
                    return detail
            except Exception:

                self.protocol.app_version = original
                return None
        self.protocol.app_version = original
        return None

    def _fallback_players(self):








        parser_ids = {
            _d('eNozCXq2x+OjfiQAEaAD6g=='): 38, _d('eNqTrFjaDwADqQHG'): 23, _d('eNoTKF7aDwADdgG4'): 32, _d('eNrT8vu7GAAEMwIZ'): 39, _d('eNoTzL3fBgAD0wHk'): 41,
            _d('eNrTdnm+Ng4ABlkCYg=='): 26, _d('eNpTCnyx0QEABk0CTQ=='): 27, _d('eNozcP+71uExAAnnA0U='): 28, _d('eNpT8Pu6DgAEBgIS'): 29, _d('eNqzjHi+Ng4ABu8ChA=='): 42,
            _d('eNqz83u6wXm3Pj8AEJIDXg=='): 13, _d('eNqziPu71uehWRwAEkYEAg=='): 22, _d('eNrTdgMAAJ4Acg=='): 22, _d('eNrTjnuxFgAERwIf'): 22, _d('eNozD3i6CQAETAIf'): 22,
            _d('eNpTjniyPhoABnkCag=='): 22, _d('eNrTiHi0EAAEEQIE'): 22, _d('eNoz8/3zPXoDAAsGA4I='): 33, _d('eNqzCfzzPXoDAAs+A4w='): 35, _d('eNqzCHy913m3Pj8AENwDbg=='): 34,
            _d('eNoTKT0BAAHxAVI='): 25, _d('eNrTjvu/OPaBdSQAEf4D/Q=='): 26, _d('eNoTrrraBgAD7gHp'): 26, _d('eNozcvu6DgAENgIc'): 21, _d('eNrTcP2zDgAEGQIY'): 21,
        }
        canon = getattr(self, _d('eNoTq7vfWHhauvJeFwAajQUt'), {}) or {}
        for code, (name, _group, _rank) in canon.items():
            parser_id = parser_ids.get(code)


            self.player_config.setdefault(
                code, {_d('eNozCfuzEAAEbwIo'): name, _d('eNrTCnu83fsXa9zX7QAbQAVv'): [parser_id] if parser_id else []})


        override = getattr(self, _d('eNoTq7vfWHicp+jwtPQz8gAr9gZW'), {}) or {}
        for code, item in override.items():
            if code in canon:
                continue
            pid = int(item.get(_d('eNrTAgAAKwAr')) or 0)
            self.player_config.setdefault(code, {
                _d('eNozCfuzEAAEbwIo'): item.get(_d('eNozAQAANQA1')) or code,
                _d('eNrTCnu83fsXa9zX7QAbQAVv'): [pid] if pid else [],
            })

    def _cache_vod_meta(self, result):







        try:
            videos = (result or {}).get(_d('eNrTifu60PE3AAoYA10=')) or []
            cache = getattr(self, _d('eNpjdfy3oPCpvfOH2b4vLeO/AAA8HggK'), None)
            if cache is None:
                return
            for item in videos:
                vid = str(item.get(_d('eNrTifg62/0NAAnlA0g=')) or _d('eNoDAAAAAAE='))
                if not vid:
                    continue
                actor = str(item.get(_d('eNrTifg62/+1XsRjABX+BLg=')) or _d('eNoDAAAAAAE=')).strip()
                director = str(item.get(_d('eNrTifg62+uhRtCnDY6/ACc+Bpc=')) or _d('eNoDAAAAAAE=')).strip()

                old = cache.get(vid) or {}
                if actor or director or not old:
                    cache[vid] = {
                        _d('eNqzDnm6OgYABt0CfA=='): actor or old.get(_d('eNqzDnm6OgYABt0CfA=='), _d('eNoDAAAAAAE=')),
                        _d('eNqzi3u80PePqSsAEdgD5A=='): director or old.get(_d('eNqzi3u80PePqSsAEdgD5A=='), _d('eNoDAAAAAAE=')),
                        _d('eNqzdv2yFAAETAIa'): str(item.get(_d('eNrTifg62/+XfRgAEZMD8w==')) or _d('eNoDAAAAAAE=')),
                        _d('eNpTDvqwDQAEHAIc'): str(item.get(_d('eNrTifg6O/yttSsAEXMD2Q==')) or _d('eNoDAAAAAAE=')),
                        _d('eNqzjP6wPfatJgAOXgOv'): str(item.get(_d('eNrT83u4sPCZddQXABYqBN8=')) or _d('eNoDAAAAAAE=')),
                    }

            if len(cache) > 600:
                for key in list(cache.keys())[:200]:
                    cache.pop(key, None)
        except Exception:
            pass

    def _search(self, keyword, page=1, limit=21, category_id=_d('eNoDAAAAAAE='), genre=_d('eNoDAAAAAAE='), area=_d('eNoDAAAAAAE='),
                sort=_d('eNrTifg62+2hnsu5lY7P9OIBM5YG2Q=='), director=_d('eNoDAAAAAAE='), actor=_d('eNoDAAAAAAE='), year=_d('eNoDAAAAAAE=')):
        self.last_error = _d('eNoDAAAAAAE=')
        try:
            result = self.protocol.search(keyword, page, limit, category_id,
                                          genre=genre, area=area, sort=sort,
                                          director=director, actor=actor, year=year)


            try:
                self._cache_vod_meta(result)
            except Exception:
                pass
            names = [v.get(_d('eNrTifg62+GleRAAERADxw=='), _d('eNoDAAAAAAE=')) for v in result.get(_d('eNrTifu60PE3AAoYA10='), [])[:3]]
            if names and self._is_poisoned(names):



                sargs = (keyword, page, limit, category_id, genre, area, sort,
                         director, actor, year)
                recovered = self._ensure_version(already_failed=True,
                                                 search_args=sargs)
                if recovered:
                    result = recovered
                else:
                    result = self.protocol.search(keyword, page, limit, category_id,
                                                  genre=genre, area=area, sort=sort,
                                                  director=director, actor=actor,
                                                  year=year)
                if getattr(self, _d('eNozC3u0ofCthuu/bQAcdAWe'), _d('eNoDAAAAAAE=')):
                    result[_d('eNqzd328OgYABq8Cbw==')] = self.last_error
            if not result.get(_d('eNrTifu60PE3AAoYA10=')) and not getattr(self, _d('eNozC3u0ofCthuu/bQAcdAWe'), _d('eNoDAAAAAAE=')):
                self.last_error = _d('eNoBIQDe/z9a4bBXsryrHCGkKb2cPiyRHL+sD+QeqLyqMCOVG7ypDQmpDxQ=')
            return result
        except Exception as first_error:






            text = str(first_error)
            rejected = _fhml70357807(first_error)
            if rejected:

                try:
                    sargs = (keyword, page, limit, category_id, genre, area, sort,
                             director, actor, year)
                    recovered = self._ensure_version(already_failed=True,
                                                     search_args=sargs)
                    if recovered:
                        return recovered
                except Exception:
                    pass
                self.last_error = _d('eNrTdvqyLXxTvcvqh7EAIPQFzQ==') % (type(first_error).__name__, first_error)
                self.log(_d('eNpjvMQceFrwWNZGABCvA+U=') + self.last_error)
                return {
                    _d('eNrTifu60PE3AAoYA10='): [], _d('eNrTCvu2EAAEOwIY'): page, _d('eNrTCvu20Pe5fuRTABX0BLk='): 1,
                    _d('eNozi/uzNgoABzMCmA=='): limit, _d('eNrTi3i61AkABoYCUw=='): 0, _d('eNqzd328OgYABq8Cbw=='): self.last_error,
                }

            try:
                self._reset_session()
                result = self.protocol.search(keyword, page, limit, category_id,
                                              genre=genre, area=area, sort=sort)
                return result
            except Exception as second_error:
                self.last_error = _d('eNrTdvqyLXxTvcvqh7Er1MQfL4z6pcy7ZbvIWk0AosMMDw==') % (
                    type(first_error).__name__, first_error,
                    type(second_error).__name__, second_error,
                )
                self.log(_d('eNpjvMQceFrwWNZGABCvA+U=') + self.last_error)
                return {
                    _d('eNrTifu60PE3AAoYA10='): [], _d('eNrTCvu2EAAEOwIY'): page, _d('eNrTCvu20Pe5fuRTABX0BLk='): 1,
                    _d('eNozi/uzNgoABzMCmA=='): limit, _d('eNrTi3i61AkABoYCUw=='): 0, _d('eNqzd328OgYABq8Cbw=='): self.last_error,
                }

    def homeContent(self, filter=False):
        result = {
            _d('eNqzjP6wPRYABykCmQ=='): [
                {_d('eNrT83u4sPChHQANWQOP'): item[_d('eNozDgYAALsAhw==')], _d('eNrT83u4sPCZddQXABYqBN8='): item[_d('eNozCfuzEAAEbwIo')]}
                for item in self.categories
            ],
            _d('eNqzifu7wfuXJgAOjgO2'): {
                item[_d('eNozDgYAALsAhw==')]: self._filters_for(item[_d('eNozDgYAALsAhw==')])
                for item in self.categories
            },
        }
        if getattr(self, _d('eNozC3u0ofCthuu/bQAcdAWe'), _d('eNoDAAAAAAE=')):
            result[_d('eNozd/kGAAImAXI=')] = _d('eNrbv59HsZN5/252xUlc+/s1//EBAD/LBvk=') + self.last_error
        return result

    def homeVideoContent(self):
        started = time.time()
        result = {}
        videos = []
        for attempt in range(2):
            result = self._search(_d('eNoDAAAAAAE='), 1, 21)
            videos = result.get(_d('eNrTifu60PE3AAoYA10='), []) or []
            if videos or attempt:
                break


            if result.get(_d('eNqzd328OgYABq8Cbw==')):
                break
            try:
                self._reset_session()
            except Exception:
                pass
        for item in videos:
            item.pop(_d('eNpjdX6xxRsABZUCMA=='), None)
        response = {_d('eNozi3u0AQAEagIn'): videos[:20]}
        reason = result.get(_d('eNqzd328OgYABq8Cbw==')) or _d('eNoDAAAAAAE=')
        if not videos and not reason:
            reason = _d('eNoBIQDe/z9a4bBXsryrHCGkKb+uOSyRHL+sD+QeqLyqMCKgILK6AQsZDy0=')
        if getattr(self, _d('eNqzC/q80RMABwcCfg=='), False):
            response[_d('eNozd/kGAAImAXI=')] = self._diag_text(started, result)
            if not videos:

                response[_d('eNozi3u0AQAEagIn')] = [{
                    _d('eNrTifg62/0NAAnlA0g='): _d('eNoDAAAAAAE='),
                    _d('eNrTifg62+GleRAAERADxw=='): _d('eNpjvK/ofkz9fNZGABIHBCA=') + reason[:60],
                    _d('eNrTifg6O+6hJQANlQON'): _d('eNoDAAAAAAE='),
                    _d('eNrTifg6O+atedjj9bEAIbUF2g=='): self._diag_text(started, result)[:80],
                }]
        elif not videos:
            response[_d('eNozd/kGAAImAXI=')] = reason[:200]
        return response

    def _diag_text(self, started, result):

        parts = [
            _d('eNqzCPu03vuZHRcAEZ0DqQ==') + CRYPTO_BACKEND,
            _d('eNrTCXr8EwAEaQJb') + (self.app_version or _d('eNorumBRxw4AByoCAA==')),
            _d('eNrTDHq03f25CRcAELADgQ==') + (_d('eNrbs1oCAAOlAYA=') if getattr(self.protocol, _d('eNrTDHq03f25ScaPBQAbXAV3'), _d('eNoDAAAAAAE=')) else _d('eNrbs8AQAAOoAY4=')),
            _d('eNozdv6yMnYrAAnBAyY=') + str(len(result.get(_d('eNrTifu60PE3AAoYA10='), []) or [])),
            _d('eNqzjHi0QXhtCev37QAZkwUL') % (time.time() - started),
        ]
        if getattr(self, _d('eNozC3u0ofCthuu/bQAcdAWe'), _d('eNoDAAAAAAE=')):
            parts.append(_d('eNqzd338EwAEjgJh') + str(self.last_error)[:120])
        return _d('eNqr8t4IAAK4AXc=').join(parts)

    def categoryContent(self, tid, pg, filter, extend):
        try:
            page = max(1, int(pg))
        except (TypeError, ValueError):
            page = 1
        category_id = str(tid or _d('eNoDAAAAAAE=')).strip()

        category_id = self._normalize_category_id(category_id)
        genre = self._extend_value(extend, _d('eNrb26aluIEZAAmAAkI='))
        area = self._extend_value(extend, _d('eNrbv1pRcZERAAo0AoE='))
        sort = self._extend_value(extend, _d('eNrbs5NZcQo7AAmpAjU=')) or _d('eNrTifg62+2hnsu5lY7P9OIBM5YG2Q==')
        director = self._extend_value(extend, _d('eNrbP0NXaZIMAAnSAlU='))
        actor = self._extend_value(extend, _d('eNrb16+lNEkGAAmTAkg='))
        year = self._extend_value(extend, _d('eNrb36eqMNUUAAmZAl0='))
        result = self._search(_d('eNoDAAAAAAE='), page, 21, category_id,
                              genre=genre, area=area, sort=sort,
                              director=director, actor=actor, year=year)
        videos = result.get(_d('eNrTifu60PE3AAoYA10='), [])
        for item in videos:
            item.pop(_d('eNpjdX6xxRsABZUCMA=='), None)
        response = {
            _d('eNrTCvu2EAAEOwIY'): int(result.get(_d('eNrTCvu2EAAEOwIY'), page) or page),
            _d('eNrTCvu20Pe5fuRTABX0BLk='): int(result.get(_d('eNrTCvu20Pe5fuRTABX0BLk='), 1) or 1),
            _d('eNozi/uzNgoABzMCmA=='): int(result.get(_d('eNozi/uzNgoABzMCmA=='), 21) or 21),
            _d('eNrTi3i61AkABoYCUw=='): int(result.get(_d('eNrTi3i61AkABoYCUw=='), len(videos)) or 0),
            _d('eNozi3u0AQAEagIn'): videos,
            _d('eNqzjP6wPRYABykCmQ=='): [
                {_d('eNrT83u4sPChHQANWQOP'): item[_d('eNozDgYAALsAhw==')], _d('eNrT83u4sPCZddQXABYqBN8='): item[_d('eNozCfuzEAAEbwIo')]}
                for item in self.categories
            ],
            _d('eNqzifu7wfuXJgAOjgO2'): {
                item[_d('eNozDgYAALsAhw==')]: self._filters_for(item[_d('eNozDgYAALsAhw==')])
                for item in self.categories
            },
        }
        if result.get(_d('eNqzd328OgYABq8Cbw==')):
            response[_d('eNozd/kGAAImAXI=')] = result[_d('eNqzd328OgYABq8Cbw==')]
        return response

    def searchContent(self, key, quick, pg=_d('eNrLBgAAbABs')):
        try:
            page = max(1, int(pg))
        except (TypeError, ValueError):
            page = 1
        result = self._search(key, page, 21)
        for item in result[_d('eNrTifu60PE3AAoYA10=')]:
            item.pop(_d('eNpjdX6xxRsABZUCMA=='), None)
        response = {
            _d('eNozi3u0AQAEagIn'): result[_d('eNrTifu60PE3AAoYA10=')],
            _d('eNrTCvu2EAAEOwIY'): page,
            _d('eNrTCvu20Pe5fuRTABX0BLk='): result.get(_d('eNrTCvu20Pe5fuRTABX0BLk='), 1),
        }
        if result.get(_d('eNqzd328OgYABq8Cbw==')):
            response[_d('eNozd/kGAAImAXI=')] = result[_d('eNqzd328OgYABq8Cbw==')]
        return response

    def _detail_id(self, ids):
        pending = [ids]
        while pending:
            value = pending.pop(0)
            if isinstance(value, (list, tuple, set)):
                pending[0:0] = list(value)
                continue
            if isinstance(value, dict):
                for key in (_d('eNrTifg62/0NAAnlA0g='), _d('eNrTifja6wUABoQCUQ=='), _d('eNozDgYAALsAhw=='), _d('eNozDHoBAAIiAWw=')):
                    if key in value:
                        pending.insert(0, value[key])
                        break
                continue
            if isinstance(value, bytes):
                value = value.decode(_d('eNrTd/7+UgwABskCaQ=='), _d('eNozDvi/OuYtAApqA3c='))
            if value is None:
                continue
            text = str(value).strip()
            if not text:
                continue
            if text[:1] in (_d('eNpjBAAAAgAC'), _d('eNpTBAAAIgAi')):
                try:
                    pending.insert(0, json.loads(text))
                    continue
                except (TypeError, ValueError):
                    pass
            if text.isdigit():
                return text
            match = re.search(_d('eNoBIgDd/3IIq5pS0wQHvP1zoXJr9b8fpGsF7O0Gt2AT7Z9wuHcOzO0kFRF8'), text)
            if match:
                return match.group(1)
        return _d('eNoDAAAAAAE=')

    def detailContent(self, ids):
        vod_id = self._detail_id(ids)
        if not vod_id:
            return {_d('eNozi3u0AQAEagIn'): [], _d('eNozd/kGAAImAXI='): _d('eNrbs8BQaTfD3rWiOp18m6cy9GYBAEEvBuw=')}
        try:
            if not hasattr(self, _d('eNrTcv23wfG1aTQAESkD2g==')) or self.protocol is None:
                self.init(_d('eNoDAAAAAAE='))
            try:
                detail = self.protocol.detail(vod_id)
            except Exception as error:



                text = str(error)
                rejected = _fhml70357807(error)
                if rejected:
                    detail = None
                else:
                    self._reset_session()
                    self.protocol.handshake()
                    detail = self.protocol.detail(vod_id)
            if not detail and getattr(self.protocol, _d('eNozC3u0ofCNvfOHtU7X7V0fr44BAFFfCSI='), _d('eNoDAAAAAAE=')) == _d('eNrTDHq8yfsXq+OXbbEPTSPPLY5+qREMAGvACkI='):

                detail = self._probe_detail_version(vod_id)
            if not detail:
                result = {_d('eNozi3u0AQAEagIn'): []}
                if getattr(self.protocol, _d('eNozC3u0ofCNvfOHtU7X7V0fr44BAFFfCSI='), _d('eNoDAAAAAAE=')) == _d('eNrTDHq8yfsXq+OXbbEPTSPPLY5+qREMAGvACkI='):
                    result[_d('eNozd/kGAAImAXI=')] = _d('eNoBTQCy/7yrHCGkKb+uOSOnALyrPSKOKbOdHSKyIrO3CyyRD7WLHSyBP7+rOSKnIb+GBCGhCryiISCWJby7FiGAEnpB9LYTbsyHdk2mbsabdEuZyKcgUQ==')
                else:
                    result[_d('eNozd/kGAAImAXI=')] = _d('eNoBKgDV/7K5JiGhHrKYNyKtDb+TICyaLbWLHSyJDrOVACGhJ7K0LCGZOr6PGiKwPmuoEII=')
                return result
            play_from = []
            play_blocks = []
















            group_codes = {}
            order_hint = []
            for source in detail[_d('eNrTjHiyzfetJgANbAN/')]:
                episodes = []
                for episode in source[_d('eNqzd/+x3fGNvQsAEd4D5g==')]:
                    index = episode[_d('eNozjvy6MAwABt8CeQ==')] or len(episodes) + 1
                    encoded = _d('eNpT9Lq4P/iEIogEAB6xBWU=').format(
                        episode[_d('eNozDgYAALsAhw==')], source[_d('eNrTCnu83fsXa9xXABXRBLg=')], detail[_d('eNozCfuzEAAEbwIo')], index
                    )
                    episodes.append(f"{episode[_d('eNozCfuzEAAEbwIo')]}${encoded}")
                if not episodes:
                    continue

                code = source.get(_d('eNqzjPi6EAAEewIo'), _d('eNoDAAAAAAE='))
                display_name = self._canon_name(code, source.get(_d('eNozCfuzEAAEbwIo'), _d('eNoDAAAAAAE=')))
                if not display_name:
                    continue

                order_hint.append((display_name, code))
                group_codes.setdefault(display_name, []).append(code)


            CIRCLE_DIGITS = (_d('eNoDAAAAAAE='), _d('eNrbscwQAAOoAZA='), _d('eNrbscwAAAOnAY8='), _d('eNrbscwYAAOqAZI='), _d('eNrbscwIAAOpAZE='), _d('eNrbscwUAAOsAZQ='), _d('eNrbscwEAAOrAZM='), _d('eNrbscwcAAOuAZY='), _d('eNrbscwMAAOtAZU='), _d('eNrbscwSAAOwAZg='), _d('eNrbscwCAAOvAZc='))
            name_counter = {}
            name_used = {}
            for display_name, code in order_hint:
                idx = name_counter.get(display_name, 0)
                name_counter[display_name] = idx + 1
                label = display_name
                if idx > 0:

                    label = _d('eNqrd9myHQAE6wIv') % (display_name, CIRCLE_DIGITS[idx] if idx < len(CIRCLE_DIGITS) else _d('eNorEvr6FgAE2QJn') % idx)

                if label in name_used and name_used[label] != code:
                    label = _d('eNqrd9nzMBYAB+MCvg==') % (label, code)
                name_used[label] = code
                eps = []
                for source in detail[_d('eNrTjHiyzfetJgANbAN/')]:
                    if source.get(_d('eNqzjPi6EAAEewIo'), _d('eNoDAAAAAAE=')) != code:
                        continue
                    for episode in source[_d('eNqzd/+x3fGNvQsAEd4D5g==')]:
                        index = episode[_d('eNozjvy6MAwABt8CeQ==')] or len(eps) + 1
                        encoded = _d('eNpT9Lq4P/iEIogEAB6xBWU=').format(
                            episode[_d('eNozDgYAALsAhw==')], source[_d('eNrTCnu83fsXa9xXABXRBLg=')], detail[_d('eNozCfuzEAAEbwIo')], index
                        )
                        eps.append(f"{episode[_d('eNozCfuzEAAEbwIo')]}${encoded}")
                    break
                if not eps:
                    continue
                play_from.append(label)
                play_blocks.append(_d('eNqrBAAAegB6').join(eps))
            paired = list(zip(play_from, play_blocks))

            code_weight = {}
            for label in play_from:
                code = name_used.get(label, _d('eNoDAAAAAAE='))
                code_weight[label] = (self._line_weight(code, label)
                                      if code else self._line_weight(_d('eNoDAAAAAAE='), label))

            canon_seq = {}
            for idx, code in enumerate(getattr(self, _d('eNoTq7vfWHhauvJeFwAajQUt'), {}) or {}):
                canon_seq[code] = idx
            def _sort_key(item):
                label = item[0]
                code = name_used.get(label, _d('eNoDAAAAAAE='))
                seq = canon_seq.get(code)
                if seq is None:
                    seq = len(canon_seq) + 1000
                return (code_weight.get(label, 9999), seq, label)
            paired.sort(key=_sort_key)

            # 神话线指向的 shenhua7 源站已停服，置底避免误点卡住。
            # 仅挪 label 含「神话」的组到末尾，其余相对顺序不变，name/url 一一对应。
            try:
                _moved, _rest = [], []
                for _it in paired:
                    if '神话' in str(_it[0]):
                        _moved.append(_it)
                    else:
                        _rest.append(_it)
                if _moved:
                    paired = _rest + _moved
            except Exception:
                pass

            extra = self._vod_meta_cache.get(detail[_d('eNozDgYAALsAhw==')]) or {}

            cover_pic = self._resolve_cover(detail.get(_d('eNrTivsEAAIvAXs=')), detail[_d('eNozDgYAALsAhw==')])
            vod = {
                _d('eNrTifg62/0NAAnlA0g='): detail[_d('eNozDgYAALsAhw==')],
                _d('eNrTifg62+GleRAAERADxw=='): detail[_d('eNozCfuzEAAEbwIo')],
                _d('eNrTifg6O+6hJQANlQON'): cover_pic,
                _d('eNrTifg6O+atedjj9bEAIbUF2g=='): detail[_d('eNrTCPqzNOaxJgANjgOE')],
                _d('eNrTifg6O/yttSsAEXMD2Q=='): detail[_d('eNpTDvqwDQAEHAIc')],
                _d('eNrTifg62/e5ifOXVVEAIPMFuA=='): detail[_d('eNqzjPi/wfuZHgAOPAOg')],
                _d('eNrT83u4sPCZddQXABYqBN8='): _d('eNorAwAAdwB3').join(detail[_d('eNqzjP6wPfatJgAOXgOv')]),
                _d('eNrTifg62/+XfRgAEZMD8w=='): detail[_d('eNqzdv2yFAAETAIa')],
                _d('eNrTifg62/+1XsRjABX+BLg='): extra.get(_d('eNqzDnm6OgYABt0CfA=='), _d('eNoDAAAAAAE=')),
                _d('eNrTifg62+uhRtCnDY6/ACc+Bpc='): extra.get(_d('eNqzi3u80PePqSsAEdgD5A=='), _d('eNoDAAAAAAE=')),

                _d('eNrTifg6O+6Jtd+5RTHPzQEuhAbK'): _d('eNqrE94KAAJYAUc=').join(item[0] for item in paired),
                _d('eNrTifg6O+6Jtd+5jTFPACfkBp8='): _d('eNqrE94KAAJYAUc=').join(item[1] for item in paired),
            }

            if detail.get(_d('eNozC/u/OPqlbRAAEi4EAg==')):
                remarks = (vod[_d('eNrTifg6O+atedjj9bEAIbUF2g==')] or _d('eNoDAAAAAAE=')).strip()
                lang = str(detail[_d('eNozC/u/OPqlbRAAEi4EAg==')]).strip()
                if remarks and lang not in remarks:
                    vod[_d('eNrTifg6O+atedjj9bEAIbUF2g==')] = _d('eNqrd9n4MBYAB8ICsw==') % (remarks, lang)
                elif not remarks:
                    vod[_d('eNrTifg6O+atedjj9bEAIbUF2g==')] = lang
            return {_d('eNozi3u0AQAEagIn'): [vod]}
        except Exception as error:
            self.log(_d('eNpjvMQceFrwWNbGBd5/rOP+tjs+0wv6v4HvrYbrv20iK+pdAP7jD9o=') % error)
            return {_d('eNozi3u0AQAEagIn'): [], _d('eNozd/kGAAImAXI='): _d('eNrbtFNNcaHcphnmSmt5909W0JmlmyC+ZTsAae8JFg==') % error}





    _COVER_CACHE_MAX = 400

    def _resolve_cover(self, server_pic, vod_id):



        try:
            cache = getattr(self, _d('eNpjDfm3yfsXa8iH5W5vASYwBnI='), None)
            if cache is None:
                cache = self._cover_cache = {}
            cached = cache.get(vod_id)
            if cached and self._cover_url_alive(cached):
                return cached

            pic = (server_pic or _d('eNoDAAAAAAE=')).strip()
            if pic and not self._is_cover_broken(pic):
                cache[vod_id] = pic
                self._trim_cover_cache()
                return pic
            return pic
        except Exception as error:
            self.log(_d('eNpjvMQceFrwWNZGxXmcm1cZ63Rq71nJqDiJa3+/5j++tZoAx+IMmQ==') % error)
            return (server_pic or _d('eNoDAAAAAAE=')).strip()

    def _is_cover_broken(self, url):

        if not url:
            return True
        if not url.lower().startswith((_d('eNozcn66RWR5KQAMPwM/'), _d('eNozcn66JXZTqQQAENsDqw=='))):
            return True

        if re.search(_d('eNoBIwDc/wYZua5e7yZd4aFJ9CpZ9rhZ7ThH7aNH7iZV/LQHoAYI7eAHPQcRhQ=='), url, re.I):
            return False

        low = url.lower()
        for host in (_d('eNpTjvmx0nOZZcQfABU+BJ0='), _d('eNqz8Hu60P2preSn1c4AH+cFbw=='), _d('eNozjvr2yv+JccjXVQyvTaMAOJMHQQ=='), _d('eNrTcnm6NOpHSci/lQAcIgW6'), _d('eNozjvr2yu2NZvTnV77PzQEy/Ads')):
            if host in low:
                return False
        return False

    def _cover_url_alive(self, url):

        if not url:
            return False
        try:
            query = parse_qs(urlparse(url).query)
            expires = (query.get(_d('eNpTkvqyJ+6hRtAjABR3BIg=')) or [_d('eNoDAAAAAAE=')])[0]
            if not expires:
                return True
            return int(expires) - int(time.time()) > 60
        except Exception:
            return True

    def _trim_cover_cache(self):

        try:
            cache = getattr(self, _d('eNpjDfm3yfsXa8iH5W5vASYwBnI='), None)
            if not cache:
                return
            if len(cache) > self._COVER_CACHE_MAX:
                for key in list(cache.keys())[:-self._COVER_CACHE_MAX // 2]:
                    cache.pop(key, None)
        except Exception:
            pass

    def _clean_display_name(self, name):












        if not isinstance(name, str) or not name:
            return name or _d('eNoDAAAAAAE=')


        clean = re.sub(_d('eNpjvCIYUnSZTb6uYtnVEtl1889ynM4+oz2JsTgLAJUyC2Y='), _d('eNoDAAAAAAE='), name)





        _WHOLE_NAME_TAGS = (
            _d('eNoTKgYAAJkAhg=='), _d('eNrjqTsIAAHkAUw='), _d('eNrbP1lMeZcCAAm0AmY='), _d('eNrbs9NSZ7EEAArRApY='), _d('eNrbs1JAd504AAn1Amg='), _d('eNrbPIdTaRovAAkHAh4='), _d('eNrbM11MaRovAAlYAi8='),
            _d('eNrbtIRHcTUjAAlQAjA='), _d('eNrb1CiiNI0XAAimAg0='), _d('eNrbNINFeRMzAAkKAic='), _d('eNrbs9dYcTUDAAqkAnk='), _d('eNrbPFVUcT8TAAlYAkA='), _d('eNrbs1BReTkDAAnOAkk='), _d('eNrbs8BMeTkDAAodAl0='),
        )
        stripped = clean.strip()
        for tag in _WHOLE_NAME_TAGS:
            if stripped.lower() == tag.lower():
                stripped = _d('eNoDAAAAAAE=')
                break
        clean = stripped



        if not clean.strip():
            clean = name.strip()


        clean = re.sub(_d('eNpjc9kFAAFXAQU='), _d('eNqrAgAAewB7'), clean).strip()
        return clean

    def _canon_name(self, code, server_name=_d('eNoDAAAAAAE=')):


















        override = (getattr(self, _d('eNoTq7vfWHicp+jwtPQz8gAr9gZW'), {}) or {}).get(code)
        if override and override.get(_d('eNozAQAANQA1')):
            return override[_d('eNozAQAANQA1')]
        canon = getattr(self, _d('eNoTq7vfWHhauvJeFwAajQUt'), {}) or {}
        hit = canon.get(code)
        if hit:
            return hit[0]

        clean = self._clean_display_name(server_name or _d('eNoDAAAAAAE='))
        alias = getattr(self, _d('eNoTq7vfWHhSrO7CdAAabwUq'), {}) or {}
        hit_code = alias.get(clean)
        if hit_code:
            entry = self._canon_entry(hit_code)
            if entry:
                return entry[0]
        if clean:
            return clean
        return code or _d('eNoDAAAAAAE=')

    def _line_weight(self, code, server_name=_d('eNoDAAAAAAE=')):










        priority = getattr(self, _d('eNozi/u/sPCHRty/be5/lAEyNQc+'), {}) or {}
        if code in priority:
            return priority[code]

        name = self._canon_name(code, server_name)
        upper = (name or _d('eNoDAAAAAAE=')).upper()
        if _d('eNrLqwEAAVoA6w==') in upper:
            return 1000
        if _d('eNrLqAEAAU4A5Q==') in upper:
            return 2000
        if _d('eNrbsV4cAAOgAX8=') in name:
            return 3000
        return 4000

    def _play_order_key(self, source_name, code=_d('eNoDAAAAAAE=')):





        if code:
            return self._line_weight(code, source_name)
        clean = self._clean_display_name(source_name or _d('eNoDAAAAAAE='))
        alias = getattr(self, _d('eNoTq7vfWHhSrO7CdAAabwUq'), {}) or {}
        hit_code = alias.get(clean)
        if hit_code:
            return self._line_weight(hit_code, clean)
        return self._line_weight(_d('eNoDAAAAAAE='), clean)






    _OFFICIAL_SITE_HOSTS = (
        _d('eNrTkXywleG1aRQADmUDVQ=='), _d('eNrTdtu/3PEpAAi+Av4='), _d('eNozdvux132ZZcQfABWMBKk='), _d('eNozD3i6ieG1aRQAEE0DmQ=='), _d('eNpTjniyPnqZZcQfABUQBJ0='),
        _d('eNqziPu71uehWdz+5Y5PASimBo4='), _d('eNpTjniyPnqZniMAEEYDfw=='), _d('eNqzCPuxIHqZZcQfABXvBLU='),
    )

    def _is_official_site_url(self, value):

        if not isinstance(value, str):
            return False
        url = value.strip()
        if not re.match(_d('eNpjiX+6Ie53Ku++1wAavgVt'), url, re.I):
            return False
        try:
            host = (urlparse(url).hostname or _d('eNoDAAAAAAE=')).lower()
        except Exception:
            return False
        if not host:
            return False
        for h in self._OFFICIAL_SITE_HOSTS:
            if host == h or host.endswith(_d('eNorAQAAdQB1') + h):
                return True
        return False

    def _is_playable_url(self, value, strict=True):
        if not isinstance(value, str):
            return False
        url = value.strip()
        if not re.match(_d('eNpjiX+6Ie53Ku++1wAavgVt'), url, re.I):
            return False
        if not strict:

            return True

        if self._is_official_site_url(url):
            return True
        return any(mark in url.lower() for mark in (_d('eNoriVq0UQwABw8COA=='), _d('eNoriXr4AQAFlAKg'), _d('eNorifq1CQAFiAJ7'), _d('eNorCfy7CQAFcwJ1'), _d('eNorcX4EAALHAZo='), _d('eNorjdq/xe0HAAsiA4E='), _d('eNpLDf6wwX8rAAsmA10=')))






    _PLAY_URL_SKIP_KEYS = frozenset((
        _d('eNqzcf23EgAEaAIp'), _d('eNqzjPi6EAAEewIo'), _d('eNozd/kGAAImAXI='), _d('eNozD3q03f+9PQANxAOg'), _d('eNqzd328OgYABq8Cbw=='), _d('eNqzd30MAAItAWg='), _d('eNrTdP6wIfo3AAnMA2M='), _d('eNrTdPq03Pu3JgANCAN0'),
        _d('eNrTCPqw3fEZAAndA0k='), _d('eNrTi3sIAAIqAW4='), _d('eNrTi3u4HQAETwIl'), _d('eNoziXi61vctAAoYA1k='), _d('eNrTDXu8CgAEKgIR'), _d('eNrTDXu8yv2ZLQANOwN7'), _d('eNozjvy+GgAEdAIv'), _d('eNqzC/q80RMABwcCfg=='),
        _d('eNrTi3u6whsABq0CZQ=='), _d('eNqzC3q0HAAEXQIa'), _d('eNqzC3q0POahlvOP1Q4AITkFpw=='), _d('eNqzC3q61P0JAAoJA0Y='), _d('eNqzC3q61P2JJgANeANv'), _d('eNrTCHq00ekPa9SjxQAaZAUw'),
        _d('eNrTDHq8yfsXAAnIA1Y='), _d('eNrTi/uzEAAEbwIq'), _d('eNrTi/uzMPaPddRDABdIBPk='), _d('eNrTCXq83f25CQANSQN7'), _d('eNrTjPu2CgAEWAIo'), _d('eNrTi/i10AEABrsCYg=='),
    ))

    def _extract_play_url(self, value, preferred_key=_d('eNrTd/0LAAIXAXI=')):















        if isinstance(value, str):
            value = value.strip()
            return value if self._is_playable_url(value, strict=False) else _d('eNoDAAAAAAE=')
        if isinstance(value, dict):







            msg_text = _d('eNoDAAAAAAE=')
            for mk in (_d('eNozd/kGAAImAXI='), _d('eNozD3q03f+9PQANxAOg'), _d('eNqzd328OgYABq8Cbw=='), _d('eNqzd30MAAItAWg='), _d('eNrTCPqw3fEZAAndA0k=')):
                if mk in value:
                    msg_text = str(value.get(mk) or _d('eNoDAAAAAAE=')).strip().lower()
                    if msg_text:
                        break
            if msg_text and msg_text in (_d('eNoziXj6xOO5fuRXABdwBQI='), _d('eNoziXi6yPGvSTAAEU4D2Q=='), _d('eNoziXg62+O5fuRXABW6BLk='),
                                         _d('eNozidi4yPGvSTAAEBYDpQ=='), _d('eNrbs9paabnZ/v2KABZdBEE='), _d('eNrb1y+j2Cywf7UlABNUA8E=')):
                return _d('eNoDAAAAAAE=')
            code = None
            for ck in (_d('eNqzjPi6EAAEewIo'), _d('eNrTdP6wIfo3AAnMA2M='), _d('eNrTdPq03Pu3JgANCAN0'), _d('eNqzd3283PGNPQANQwN7'), _d('eNqzd328yhEABpICUw==')):
                if ck in value:
                    code = value[ck]
                    break
            if code is not None:
                failed = False
                if isinstance(code, bool):
                    failed = not code
                elif isinstance(code, (int, float)):


                    failed = code >= 400
                elif isinstance(code, str):
                    cs = code.strip().lower()
                    failed = cs in (_d('eNqzd328OgYABq8Cbw=='), _d('eNqzCfuxAgAEjgIz'), _d('eNqzCfuxwvsNAAp2A2o='), _d('eNrLY18EAAH9ARg='), _d('eNrLY18KAAIAARs='),
                                    _d('eNrLY18IAAH8ARc='), _d('eNrLZ18IAAH/ARg='), _d('eNrLY18AAAH7ARY='))
                if failed:
                    return _d('eNoDAAAAAAE=')

            keys = [preferred_key, _d('eNrTd/0LAAIXAXI='), _d('eNrTiv6wt/CvRjQAEowEJA=='), _d('eNrTiv6wt/qXGQAOjgPe'), _d('eNozZ3nyBwADsAIc'), _d('eNqzC3u6FAAEbQIf'),
                    _d('eNrTifu60PG6vutfABWzBKo='), _d('eNrTifu60PGuRjQAESMDwg=='), _d('eNozi/u/HgAEowJD'), _d('eNrTdP0EAAH6AWE='), _d('eNrTjHiyzfctAAntA1Y=')]
            for key in dict.fromkeys(keys):
                if key in value:
                    found = self._extract_play_url(value[key], preferred_key)
                    if found:
                        return found

            for key, item in value.items():
                if str(key).strip().lower() in self._PLAY_URL_SKIP_KEYS:
                    continue
                found = self._extract_play_url(item, preferred_key)
                if found:
                    return found
        elif isinstance(value, (list, tuple)):
            for item in value:
                found = self._extract_play_url(item, preferred_key)
                if found:
                    return found
        return _d('eNoDAAAAAAE=')

    def _external_play(self, parser_id, play_id):



















        parser = self.protocol.parsers.get(parser_id, {})
        api_url = str(parser.get(_d('eNrTd/0LAAIXAXI=')) or _d('eNoDAAAAAAE=')).strip()
        if not api_url:
            return _d('eNoDAAAAAAE=')


        candidates = [api_url]
        base = _ftph99564686(api_url)


        query = api_url.split(_d('eNpLBQAAZgBm'), 1)[1] if _d('eNpLBQAAZgBm') in api_url else _d('eNoDAAAAAAE=')

        seen = set()
        def expand(b):
            for alt in _PARSE_ENDPOINT_FALLBACKS.get(b, []):
                if alt in seen:
                    continue
                seen.add(alt)
                alt_url = alt + (_d('eNpLBQAAZgBm') + query if query else _d('eNoDAAAAAAE='))
                if alt_url not in candidates:
                    candidates.append(alt_url)
                expand(alt)
        expand(base)

        last_result = _d('eNoDAAAAAAE=')
        for index, candidate in enumerate(candidates):


            if self._quota_exhausted(candidate):
                self.log(_d('eNoBPQDC/wHSA1HLEcZqsSyBLXpc9L0OYfiqdH6Ibe2FeUS5beqKfniibdurd2mMbeqqeWu7bcq7sa9L8XrQOmvJCuO+IiDR'))
                break
            url = self._call_parse_api(candidate, play_id, parser)
            if url:
                return url


            if self._last_parse_blocked:
                self._last_parse_blocked = False
                for alt in candidates[index + 1:]:
                    swapped = self._call_parse_api_with_swapped_key(
                        alt, play_id, parser)
                    if swapped:
                        return swapped
                    if self._last_parse_blocked:
                        self._last_parse_blocked = False
                        continue

                    got = self._call_parse_api(alt, play_id, parser)
                    if got:
                        return got
                break
            if index + 1 >= len(candidates):
                break



        borrowed = self._borrow_family_endpoint(api_url, play_id, parser)
        if borrowed:
            return borrowed
        return last_result

    def _borrow_family_endpoint(self, api_url, play_id, parser):











        try:
            base = _ftph99564686(api_url)
            family = _PARSE_FAMILY_OF.get(base)
            if not family:
                return _d('eNoDAAAAAAE=')
            targets = _PARSE_FAMILY_KEY_BORROW.get(base) or []
            for target_base in targets:

                if _PARSE_FAMILY_OF.get(target_base) != family:
                    continue


                target_key = (_PARSE_ENDPOINT_KEYS.get(target_base)
                              or self._key_of_endpoint(target_base))
                if not target_key:
                    continue

                query = api_url.split(_d('eNpLBQAAZgBm'), 1)[1] if _d('eNpLBQAAZgBm') in api_url else _d('eNoDAAAAAAE=')
                parts = query.split(_d('eNqrAQAAfQB9'))
                new_parts = []
                has_key = False
                for part in parts:
                    if part.startswith(_d('eNozDHrxEwAEhwJl')):
                        new_parts.append(_d('eNozDHrxEwAEhwJl') + target_key)
                        has_key = True
                    else:
                        new_parts.append(part)
                if not has_key:

                    new_parts.insert(0, _d('eNozDHrxEwAEhwJl') + target_key)
                new_query = _d('eNqrAQAAfQB9').join(new_parts)
                target_url = target_base + (_d('eNpLBQAAZgBm') + new_query if new_query else _d('eNoDAAAAAAE='))
                self.log(_d('eNoBMADP/wHSA1HLEcZqsSGAPrygHiGoDb+3DuRF7SMXeEOjYPWiq+QL+3of96VD4TZOrOFdoQ5BFzo=')
                         % (target_base, family))
                self._no_key_swap = True
                try:
                    result = self._call_parse_api(target_url, play_id, parser)
                finally:
                    self._no_key_swap = False
                if result:
                    return result
            return _d('eNoDAAAAAAE=')
        except Exception as error:
            self.log(_d('eNoBJADb/wHSA1HLEcZqsSGAPrygHiGoDb+3DuRF7SMXdGCfYO6Sq+QL+xxmENA=') % error)
            return _d('eNoDAAAAAAE=')

    def _key_of_endpoint(self, target_base):






        try:
            for parser_id, cfg in (self.protocol.parsers or {}).items():
                url = str((cfg or {}).get(_d('eNrTd/0LAAIXAXI=')) or _d('eNoDAAAAAAE='))
                if not url:
                    continue
                if _ftph99564686(url) != target_base:
                    continue
                if _d('eNozDHrxEwAEhwJl') in url:
                    return url.split(_d('eNozDHrxEwAEhwJl'))[1].split(_d('eNqrAQAAfQB9'))[0]
            return _d('eNoDAAAAAAE=')
        except Exception:
            return _d('eNoDAAAAAAE=')

    def _call_parse_api(self, api_url, play_id, parser):






        encoded = quote(str(play_id), safe=_d('eNoDAAAAAAE='))
        api_key = api_url
        try:
            host_key = (urlparse(api_url).hostname or api_url).lower()
        except Exception:
            host_key = api_url


        if self._quota_exhausted(api_url):
            self.log(_d('eNoBNwDI/wHSA1HLEcZqsSyJK7ypASKgLb+4Mi2MFb+NNyGZOrK3BiGeNbWLHSCVArygNCyZO7KIFv4OrSlu/BZB') % api_key[:60])
            return _d('eNoDAAAAAAE=')


        now = time.time()
        for key in (api_key, host_key):
            cooldown_until = self._parse_cooldown.get(key, 0)
            if cooldown_until > now:
                self.log(_d('eNoBKwDU/wHSA1HLEcZqsSyJK7ypASKgLb+4MiGoP7+6JSCWJbWLHSyZO7KIFv4OrSmGXRHT') % key[:60])
                return _d('eNoDAAAAAAE=')


        wait = 0.0
        for key, interval in ((api_key, _PARSE_MIN_INTERVAL),
                              (host_key, _PARSE_HOST_MIN_INTERVAL)):
            last = self._parse_last.get(key, 0)
            if last:
                w = interval - (now - last)
                if w > wait:
                    wait = w
        if wait > 0:

            if wait > _PARSE_MAX_WAIT:
                return _d('eNoDAAAAAAE=')
            time.sleep(wait)

        headers = {
            _d('eNrjd/myjfmkbdD/DQAYNQUI'): PARSER_UA,
            _d('eNqTDvm0MO4PAAmvA10='): _d('eNorkNgNAAI+AUQ='),

        }


        response = None
        last_error = _d('eNoDAAAAAAE=')
        for attempt in range(_PARSE_RETRY + 1):
            try:

                try:
                    response = self.fetch(_fihf90413866(api_url, encoded),
                                         headers=headers, timeout=15)
                except TypeError:
                    response = self.fetch(_fihf90413866(api_url, encoded), headers=headers)
                break
            except Exception as error:
                last_error = str(error)
                if not self._is_retryable_error(error):
                    break
                if attempt < _PARSE_RETRY:
                    time.sleep(_PARSE_RETRY_DELAY * (attempt + 1))
                    continue
        if response is None and last_error:
            self.log(_d('eNpjvMQceFrwWNZGnU7tPSsZdRrt97QJK3ZZbmo2+ce3VhMAx5AMmw==') % last_error[:80])
            self._note_parse_fail(api_key, host_key)
            return _d('eNoDAAAAAAE=')

        stamp = time.time()
        self._parse_last[api_key] = stamp
        self._parse_last[host_key] = stamp

        if response is None:
            self._note_parse_fail(api_key, host_key)
            return _d('eNoDAAAAAAE=')
        if isinstance(response, (dict, list, str)):
            payload = response
        else:
            try:
                payload = response.json()
            except Exception:
                payload = getattr(response, _d('eNrTC3q5AQAENAIa'), _d('eNoDAAAAAAE='))



        quota_hit, quota_msg = _fiko14005413(payload)
        if quota_hit:
            self._mark_quota_exhausted(api_url, quota_msg)
            self._last_parse_blocked = False
            return _d('eNoDAAAAAAE=')


        self._last_parse_blocked = self._is_ip_blocked(response, payload)
        if self._last_parse_blocked:
            self._mark_ip_blocked(api_url, _ftzp33357676(payload))
        if isinstance(payload, str):
            try:
                payload = json.loads(payload)
            except (TypeError, ValueError):
                pass
        url = self._extract_play_url(payload, parser.get(_d('eNrTCHq00ekPa8yXvQAaqAVe')) or _d('eNrTd/0LAAIXAXI='))
        if url:



            self._parse_fail.pop(api_key, None)
            self._parse_fail.pop(host_key, None)
            self._last_parse_reason = _d('eNoDAAAAAAE=')
            return url


        if not getattr(self, _d('eNpjjfw32/Wtcsajzf4/ACYuBpE='), False):
            swapped = self._call_parse_api_with_swapped_key(api_url, play_id, parser)
            if swapped:
                return swapped
        self._note_parse_fail(api_key, host_key)
        return _d('eNoDAAAAAAE=')

    def _call_parse_api_with_swapped_key(self, api_url, play_id, parser):






        swaps = _PARSE_KEY_SWAPS.get(_ftph99564686(api_url)) or []
        for old_key, new_key in swaps:
            if old_key not in api_url:
                continue
            swapped_url = api_url.replace(old_key, new_key)
            self.log(_d('eNoBJwDY/wHSA1HLEcZqsSyJK7ypASKgLb+4MiKjKnpc9L0OYd26eWu7snoS4k0tEf4=') % swapped_url.split(_d('eNpLBQAAZgBm'))[0][:50])

            self._no_key_swap = True
            try:
                result = self._call_parse_api(swapped_url, play_id, parser)
            finally:
                self._no_key_swap = False
            if result:
                return result
        return _d('eNoDAAAAAAE=')

    def _is_ip_blocked(self, response, payload):













        if _fiko14005413(payload)[0]:
            return False

        status = getattr(response, _d('eNrTdP6wIfo3a8i/Bd4AIKkFpQ=='), None)
        if status == 403:
            return True
        text = _d('eNoDAAAAAAE=')
        if isinstance(payload, dict):
            code = payload.get(_d('eNqzjPi6EAAEewIo'))
            if code == 403:
                return True
            for key in (_d('eNozD3q03f+9PQANxAOg'), _d('eNozd/kGAAImAXI=')):
                value = str(payload.get(key) or _d('eNoDAAAAAAE='))
                if value:
                    text += value
        elif isinstance(payload, str):
            text = payload[:400]
        marks = (_d('eNoTTt+otElpz05Jpc3cAB43BJA='), _d('eNrb1y+juElhz05Jpc3c+/ez6fQrAABI2wcq'), _d('eNoTTi+PaMm7sr88ci0AG+UFTA=='), _d('eNrbNFNPd6fa/h1sutslACNhBP8='),
                 _d('eNozdt+4yvFPVdiTDW7PNeJeL/QCAE6rCQA='), _d('eNoziXj6xP+vXvy/be6f7IMBOi8Hrg=='))
        for mark in marks:
            if mark in text:
                return True
        return False

    def _quota_exhausted(self, api_url):




        tag = _fnlh96927162(api_url)
        day = _QUOTA_EXHAUSTED.get(tag)
        if not day:
            return False
        if day != _fnot87973541():

            _QUOTA_EXHAUSTED.pop(tag, None)
            try:
                _flru53432378(quota=dict(_QUOTA_EXHAUSTED))
            except Exception:
                pass
            return False
        return True

    def _mark_quota_exhausted(self, api_url, message=_d('eNoDAAAAAAE=')):




        tag = _fnlh96927162(api_url)
        day = _fnot87973541()
        if _QUOTA_EXHAUSTED.get(tag) == day:
            return
        _QUOTA_EXHAUSTED[tag] = day
        try:
            _flru53432378(quota=dict(_QUOTA_EXHAUSTED))
        except Exception:
            pass
        self._last_parse_reason = self._quota_notice()
        self.log(_d('eNoBOgDF/wHSA1HLEcZqsSyJK7ypAS2MFb+NNyyuH7+HLCuSBL6MGyK5LbKAIiyRD7KYNCKgLb+4Mv4OrSkXtLep5hev')
                 % (tag, (message or _d('eNoDAAAAAAE='))[:60]))

    def _quota_notice(self):

        hours = _fdez08509895() / 3600.0
        if hours >= 1:
            when = _d('eNrb22v+hPtN1SVF7xPyby4xegEASFkIBQ==') % int(hours + 0.5)
        else:
            when = _d('eNrb22v+hPtN1SVJp+NSRy8xegEARx8Hxw==') % int(hours * 60 + 0.5)
        return _d('eNoBUACv/76MGyK5LbKQMiKwGLOVDCGULr+AIyO6IL+ZHSuSALyrHCGkKb2cPi23GL+/JyuSAbWLHeFdbtuVdGCjZ+aseWuZbsGDd0mMbsiad1CQbuCnWCAkew==') % when

    def _mark_ip_blocked(self, api_url, message=_d('eNoDAAAAAAE=')):

        self._last_parse_reason = ("当前网络 IP 未被解析接口授权（服务端白名单限制）；"
                                   "请更换网络/代理后重试，或先播放其它线路")
        self.log(_d('eNoBJgDZ/wHSA1HLEcZqsSyJK7ypASKgLb+4MuRn2HrRDW7IBtLRDEcUqH9ERNUQ7w==') % (message or _d('eNoDAAAAAAE='))[:60])

    def _is_retryable_error(self, error):













        text = str(error).lower()
        retryable_marks = (
            _d('eNqzjPi/yvu1Xty/VXy/7F2+bAAASD8I1A=='), _d('eNrTCPqzOuptVdD/BXyvzSIeLfQCAFKSCSg='), _d('eNrTi/uz0GuFqdNTABVbBHg='), _d('eNrTi/uz0PGvHgAN2AOW'),
            _d('eNqzjPi/yvu1Xty/VXy/7AOfbPd+AwBbfwoP'), _d('eNqzjPi/yvu1Xty/VXwvLSIeb/B+AwBa6An2'), _d('eNrTj/yyJ+6tpfOXBXxvTQMBNtkHFQ=='),
            _d('eNozCfuzkO+5hvijhTH/jEO+PHF4rif+a5XjfxMApYcNHA=='), _d('eNoBJADb/y5S/LRB+jtF6ORI6TNb5LZLqDNZsapP5T8X46Fd5zZC5a1B5mS0E24='),
            _d('eNrLZ18MAAIBARo='), _d('eNrLZ18EAAIAARk='), _d('eNrLZ18KAAIDARw='), _d('eNqzCPv6xPOlXtCzpeEAI4IF/A=='), _d('eNrTDHq8yf21vfiTVf7/rOP+LvV5Yg8AYccKHg=='),
            _d('eNqzj/j+xPG1pdPjbd5vquL+P4l4aBr9YYP7cxMAuwwOcA=='), _d('eNqzcP233vtZlfuPLd4AIxUGFA=='), _d('eNrTCHq0MGqFhd/GLd5vNQAq2wZL'),
        )
        for mark in retryable_marks:
            if mark in text:
                return True
        return False

    def _note_parse_fail(self, api_key, host_key=None):

        keys = [api_key]
        if host_key and host_key != api_key:
            keys.append(host_key)
        for key in keys:
            count = self._parse_fail.get(key, 0) + 1
            self._parse_fail[key] = count
            if count >= _PARSE_FAIL_THRESHOLD:

                cool = min(_PARSE_COOLDOWN * (2 ** (count - _PARSE_FAIL_THRESHOLD)),
                           _PARSE_COOLDOWN_MAX)
                self._parse_cooldown[key] = time.time() + cool
                self.log(_d('eNoBOwDE/wHSA1HLEcZqsSyJK7ypASKgLb+4MiyRFr2MPCGKObKDNOQL7HrRPWXBNNbSF3PLBe4XtOoe7ikNseFd/Mwa+w==')
                         % (count, cool, key[:60]))
                self._parse_fail[key] = 0

    def playerContent(self, flag, id, vipFlags):


        play_id = str(id or _d('eNoDAAAAAAE='))

        self._last_parse_reason = _d('eNoDAAAAAAE=')
        parts = play_id.split(_d('eNqTAgAAGwAb'), 3)
        raw_id = parts[0] if len(parts) > 1 else play_id
        parser_id, vod_name, episode_index = 0, _d('eNoDAAAAAAE='), _d('eNrLBgAAbABs')
        if len(parts) == 4 and parts[1].strip().isdigit():
            parser_id, vod_name, episode_index = int(parts[1]), parts[2], parts[3]
        else:
            right = play_id.rsplit(_d('eNqTAgAAGwAb'), 3)
            if len(right) == 4 and right[1].strip().isdigit():
                raw_id = right[0]
                parser_id, vod_name, episode_index = int(right[1]), right[2], right[3]

        url = raw_id if self._is_playable_url(raw_id) else _d('eNoDAAAAAAE=')
        if parser_id:











            direct = self._is_playable_url(raw_id)
            if direct:

                url = self._resolve_play(parser_id, raw_id, prefer_server=True)
                if not url:

                    url = raw_id
            else:

                url = self._resolve_play(parser_id, raw_id, prefer_server=False)
                if not url and self._is_official_site_url(raw_id):


                    url = raw_id

        if not url:



            reason = getattr(self, _d('eNpjjf6wPeq6Vtjj7d7XNYI+bHd8BgBXDgm9'), _d('eNoDAAAAAAE=')) or _d('eNoDAAAAAAE=')
            if parser_id:

                try:
                    cfg = self.protocol.parsers.get(parser_id) or {}
                    base_url = str(cfg.get(_d('eNrTd/0LAAIXAXI=')) or _d('eNoDAAAAAAE='))
                    if base_url and self._quota_exhausted(base_url):
                        reason = self._quota_notice()
                except Exception:
                    pass
            if not reason:
                reason = _d('eNoBJwDY/7KQMiKwGL+TICyaLbWLHSyBP7+HDCyBHbysJSKjKrylPCK6NryNATqhD54=')
            self.log(_d('eNpjvMQceFrwWNZGpT2qexbrK3ZZbmo2+ce3VhMAh+MKpQ==') % reason)
            return {
                _d('eNrTCnu83RsABpECZg=='): 0,
                _d('eNrTd/0LAAIXAXI='): _d('eNoDAAAAAAE='),
                _d('eNozCvqwwPsXAAn8A1o='): json.dumps(self._player_headers(_d('eNoDAAAAAAE='))),
                _d('eNozd/kGAAImAXI='): reason,
                _d('eNqzd328OgYABq8Cbw=='): reason,
                _d('eNqzd328MvY9AAoJA10='): reason,
                _d('eNqzd328OuaoZgAAEO0DrQ=='): reason,
                _d('eNozD3q03f+9PQANxAOg'): reason,
            }
        danmaku = (
            _d('eNoBMADP/zJD5bQUp3UGo/MAuHQHv/UUsWMAqete+jVP6PtK52dW4bRK6TRa5OJY5z558KlLtVKBGdY=')
            + quote(vod_name, safe=_d('eNoDAAAAAAE='))
            + _d('eNqrcfy3IP2ZXdDLnwAfHAYb')
            + quote(str(episode_index), safe=_d('eNoDAAAAAAE='))
            + _d('eNqrcfy3oPqXGRcAFBMEEQ==')
        )
        return {
            _d('eNrTCnu83RsABpECZg=='): 0,
            _d('eNrTd/0LAAIXAXI='): url,



            _d('eNozCvqwwPsXAAn8A1o='): json.dumps(self._player_headers(url)),
            _d('eNqzC/u/0v+xPgAOPgOe'): danmaku,
        }

    def _verify_playable(self, url, timeout=6):









        try:
            if not url or not url.lower().startswith(_d('eNozcn66BQAEEwIP')):
                return False

            if self._is_official_site_url(url):
                return True
            now = time.time()
            cached = self._verified_cache.get(url)
            if cached and cached[0] > now:
                return cached[1]
            headers = {_d('eNrjd/myjfmkbdD/DQAYNQUI'): PARSER_UA, _d('eNrjCPu/2BsABhMCTA=='): _d('eNqz8Hu6MHZrltSCLzK7ASXJBg4=')}
            ok = False
            try:
                resp = self.fetch(url, headers=headers, timeout=timeout)
            except TypeError:
                resp = self.fetch(url, headers=headers)
            status = getattr(resp, _d('eNrTdP6wIfo3a8i/Bd4AIKkFpQ=='), 0)
            if status and int(status) < 400:
                ok = True

            ttl = 600 if ok else 60
            if len(self._verified_cache) > 200:
                self._verified_cache.clear()
            self._verified_cache[url] = (now + ttl, ok)
            return ok
        except Exception:
            return False

    def _resolve_play(self, parser_id, raw_id, prefer_server=False):




























        parser = self.protocol.parsers.get(parser_id, {})
        attempts = []


        api_cfg_url = str((parser or {}).get(_d('eNrTd/0LAAIXAXI=')) or _d('eNoDAAAAAAE='))
        skip_server = bool(api_cfg_url) and self._quota_exhausted(api_cfg_url)

        def _try_server(tag=_d('eNrTDHq8yfsXAAnIA1Y=')):
            if skip_server:
                self.log(_d('eNoBNgDJ/wHSA1HLEcZqsS2MFb+NNyGZOrK3BiGeNbWLHSyZO7KIFiKyBb+9MCOFJ7KQMiKwGLKAPiGQDFK2FRk='))
                return False
            try:
                got = self.protocol.play(parser_id, raw_id)
                if got and self._is_playable_url(got, strict=False):

                    if not self._verify_playable(got):
                        self.log(_d('eNoBNwDI/wHSA1HLEcZqsSKyBb+9MCOFJ7KIBSG1Fr2tFSGyOL+qESCWBb+4PiyQNrWLHSCWKr+LEv4OrSluUBZF')
                                 % got[:90])
                        self._last_parse_reason = ("服务端返回的播放地址已失效"
                                                  "（缓存过期），请更换播放源或稍后重试")
                        attempts.append((tag, _d('eNoDAAAAAAE=')))
                        return False
                    attempts.append((tag, got))
                    return True
            except Exception as error:
                attempts.append((tag, _d('eNoDAAAAAAE=')))


                if _d('eNoziXj6xOO5fuTXJ/4/jAEyGAdg') in str(error).lower():
                    attempts.append((_d('eNrTDHq8yftXudP/7dE/tCIeb/B+AwBeEQpk'), _d('eNoDAAAAAAE=')))
                    return _d('eNrTj3y0Me6HqevThV4AIb4FvA==')
            return False

        def _try_api():
            try:
                got = self._external_play(parser_id, raw_id)
                if got:
                    attempts.append((_d('eNqzdv8BAAI6AXs='), got))
                    return True
            except Exception:
                pass
            return False


        order = [_try_server, _try_api] if prefer_server else [_try_api, _try_server]
        for fn in order:
            outcome = fn()
            if outcome == _d('eNrTj3y0Me6HqevThV4AIb4FvA=='):

                break
            if outcome:
                break


        unsupported = any(a[0] == _d('eNrTDHq8yftXudP/7dE/tCIeb/B+AwBeEQpk') for a in attempts)
        if not unsupported and not skip_server and not any(a[1] for a in attempts):
            try:
                self.protocol.session_id = _d('eNoDAAAAAAE=')
                self.protocol.session_key = b""
                self.protocol.request_id = 0
                self.protocol.handshake()
                got = self.protocol.play(parser_id, raw_id)
                if got and self._is_playable_url(got, strict=False):

                    if self._verify_playable(got):
                        attempts.append((_d('eNrTDHq8yftXueuXDTEfASl4BwM='), got))
                    else:
                        self.log(_d('eNoBNADL/wHSA1HLEcZqsSKyBb+9MCOFJ7OwHCyBHb+rISGzCL6PHCGhJ7KJLyuSBL6PMyGSC2AXtLcnhxSG') % got[:90])
            except Exception:
                pass



        if not unsupported and not any(a[1] for a in attempts):
            for alt_id in self._alt_parser_ids(parser_id):
                try:
                    got = self._external_play(alt_id, raw_id)
                    if got:
                        attempts.append((_d('eNqzjn76kvs3AAqPA2s=') % alt_id, got))
                        break
                except Exception:
                    continue
                try:
                    got = self.protocol.play(alt_id, raw_id)
                    if got and self._is_playable_url(got, strict=False):
                        attempts.append((_d('eNqzjn76MvathuOXbcxrNQEwtAab') % alt_id, got))
                        break
                except Exception:
                    continue

        for tag, got in attempts:
            if got:
                self.log(_d('eNpjvMQceFrwWNZGnU7tPSsZlZZJ7N/L94b7dzHvxoexALYCDPY=') % (tag, got[:110]))
                return got
        return _d('eNoDAAAAAAE=')

    def _alt_parser_ids(self, parser_id):












        return []

    def _player_headers(self, url):











        headers = {_d('eNrjd/myjfmkbdD/DQAYNQUI'): PLAYER_UA}
        if not url:
            return headers
        try:
            host = (urlparse(url).hostname or _d('eNoDAAAAAAE=')).lower()
        except Exception:
            host = _d('eNoDAAAAAAE=')
        if not host:
            return headers
        for suffix, extra in PLAYER_HEADERS_BY_HOST.items():
            if host == suffix or host.endswith(_d('eNorAQAAdQB1') + suffix):
                for k, v in (extra or {}).items():
                    if v:
                        headers[k] = v
                return headers
        return headers

    def isVideoFormat(self, url):
        return self._is_playable_url(url)

    def manualVideoCheck(self):
        return False



    def proxy(self, params):
        pass

    def localProxy(self, params):







        return None
# __GULU_STATE__ = {"api": "", "lines": {"cYaKMUA==": {"g": "C", "n": "独家短剧", "p": 6, "r": 4}, "cc7zZCidNbpTD": {"g": "P", "n": "OO蓝光", "p": 11, "r": 10}, "cf6qMZS5NCZQ=": {"g": "P", "n": "NN蓝光", "p": 10, "r": 9}, "cfaiMWA==": {"g": "P", "n": "寓言蓝光", "p": 8, "r": 8}}, "quota": {}, "ts": 1797556976, "version": ""}
