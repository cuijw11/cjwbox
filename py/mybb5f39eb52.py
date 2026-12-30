# -*- coding: utf-8 -*-
"""
短剧APP py 源 - 天堂 (csp_AppDrama 协议还原)
用法: 订阅 api 直接填本脚本地址即可, 无需加任何后缀
纯 Python 实现 AES-256 + RSA, 无第三方依赖
"""
# ==================== 本站内置精修源 ====================
# 归属：本项目内置成品源，非外链引用。源文件 mypy/mybb5f39eb52.py，
#       静态地址 /my/mybb5f39eb52.py?sharecode=... 不变，订阅端刷新即生效。
# 站点/名称：天堂短剧
# 维护：坏了先取静态地址确认源码完整，再按本文件 home/category/detail/play 对应接口排查；
#       改完 python3 -m py_compile 校验语法，经 /my/ 静态地址即时生效（改文件无需重启）。
# ======================================================

import base64, json, time, uuid, random, re, os, urllib.request, urllib.parse


# ============ 纯Python加密实现 AES-256 / RSA ============
# 纯 Python 实现 AES-256(ECB/CBC) + RSA PKCS1v1.5 加密, 无第三方依赖

# ---------- AES ----------
_SBOX = [
0x63,0x7c,0x77,0x7b,0xf2,0x6b,0x6f,0xc5,0x30,0x01,0x67,0x2b,0xfe,0xd7,0xab,0x76,
0xca,0x82,0xc9,0x7d,0xfa,0x59,0x47,0xf0,0xad,0xd4,0xa2,0xaf,0x9c,0xa4,0x72,0xc0,
0xb7,0xfd,0x93,0x26,0x36,0x3f,0xf7,0xcc,0x34,0xa5,0xe5,0xf1,0x71,0xd8,0x31,0x15,
0x04,0xc7,0x23,0xc3,0x18,0x96,0x05,0x9a,0x07,0x12,0x80,0xe2,0xeb,0x27,0xb2,0x75,
0x09,0x83,0x2c,0x1a,0x1b,0x6e,0x5a,0xa0,0x52,0x3b,0xd6,0xb3,0x29,0xe3,0x2f,0x84,
0x53,0xd1,0x00,0xed,0x20,0xfc,0xb1,0x5b,0x6a,0xcb,0xbe,0x39,0x4a,0x4c,0x58,0xcf,
0xd0,0xef,0xaa,0xfb,0x43,0x4d,0x33,0x85,0x45,0xf9,0x02,0x7f,0x50,0x3c,0x9f,0xa8,
0x51,0xa3,0x40,0x8f,0x92,0x9d,0x38,0xf5,0xbc,0xb6,0xda,0x21,0x10,0xff,0xf3,0xd2,
0xcd,0x0c,0x13,0xec,0x5f,0x97,0x44,0x17,0xc4,0xa7,0x7e,0x3d,0x64,0x5d,0x19,0x73,
0x60,0x81,0x4f,0xdc,0x22,0x2a,0x90,0x88,0x46,0xee,0xb8,0x14,0xde,0x5e,0x0b,0xdb,
0xe0,0x32,0x3a,0x0a,0x49,0x06,0x24,0x5c,0xc2,0xd3,0xac,0x62,0x91,0x95,0xe4,0x79,
0xe7,0xc8,0x37,0x6d,0x8d,0xd5,0x4e,0xa9,0x6c,0x56,0xf4,0xea,0x65,0x7a,0xae,0x08,
0xba,0x78,0x25,0x2e,0x1c,0xa6,0xb4,0xc6,0xe8,0xdd,0x74,0x1f,0x4b,0xbd,0x8b,0x8a,
0x70,0x3e,0xb5,0x66,0x48,0x03,0xf6,0x0e,0x61,0x35,0x57,0xb9,0x86,0xc1,0x1d,0x9e,
0xe1,0xf8,0x98,0x11,0x69,0xd9,0x8e,0x94,0x9b,0x1e,0x87,0xe9,0xce,0x55,0x28,0xdf,
0x8c,0xa1,0x89,0x0d,0xbf,0xe6,0x42,0x68,0x41,0x99,0x2d,0x0f,0xb0,0x54,0xbb,0x16]
_RCON = [0x01,0x02,0x04,0x08,0x10,0x20,0x40,0x80,0x1b,0x36,0x6c,0xd8,0xab,0x4d]

def _xtime(a):
    return ((a << 1) ^ 0x1b) & 0xff if a & 0x80 else (a << 1) & 0xff

def _mul(a, b):
    r = 0
    while b:
        if b & 1: r ^= a
        a = _xtime(a); b >>= 1
    return r

def _expand_key(key):
    nk = len(key) // 4
    nr = nk + 6
    w = [list(key[4*i:4*i+4]) for i in range(nk)]
    for i in range(nk, 4*(nr+1)):
        t = list(w[i-1])
        if i % nk == 0:
            t = t[1:] + t[:1]
            t = [_SBOX[x] for x in t]
            t[0] ^= _RCON[i//nk-1]
        elif nk > 6 and i % nk == 4:
            t = [_SBOX[x] for x in t]
        w.append([w[i-nk][j] ^ t[j] for j in range(4)])
    return w, nr

def _encrypt_block(block, w, nr):
    s = [list(block[4*i:4*i+4]) for i in range(4)]  # column-major
    def add_round(rnd):
        for c in range(4):
            for r in range(4): s[c][r] ^= w[rnd*4+c][r]
    add_round(0)
    for rnd in range(1, nr+1):
        for c in range(4):
            for r in range(4): s[c][r] = _SBOX[s[c][r]]
        for r in range(4):
            row = [s[c][r] for c in range(4)]
            s[0][r],s[1][r],s[2][r],s[3][r] = row[r:]+row[:r]
        if rnd != nr:
            for c in range(4):
                a = [s[c][r] for r in range(4)]
                s[c][0] = _mul(a[0],2)^_mul(a[1],3)^a[2]^a[3]
                s[c][1] = a[0]^_mul(a[1],2)^_mul(a[2],3)^a[3]
                s[c][2] = a[0]^a[1]^_mul(a[2],2)^_mul(a[3],3)
                s[c][3] = _mul(a[0],3)^a[1]^a[2]^_mul(a[3],2)
        add_round(rnd)
    out = bytearray(16)
    for c in range(4):
        for r in range(4): out[4*c+r] = s[c][r]
    return bytes(out)

def aes_encrypt(data, key, mode='ECB', iv=b''):
    w, nr = _expand_key(key)
    pad = 16 - len(data) % 16
    data = data + bytes([pad])*pad
    out = bytearray()
    prev = iv
    for i in range(0, len(data), 16):
        blk = data[i:i+16]
        if mode == 'CBC':
            blk = bytes(a^b for a,b in zip(blk, prev))
        enc = _encrypt_block(blk, w, nr)
        out += enc
        if mode == 'CBC': prev = enc
    return bytes(out)

def b_enc(plain, key, mode, iv=''):
    """对应dex的 b(): ECB->base64, CBC->hex"""
    kb = key.encode() if isinstance(key,str) else key
    ivb = iv.encode() if isinstance(iv,str) else iv
    ct = aes_encrypt(plain.encode('utf-8'), kb, mode, ivb)
    if mode == 'CBC': return ct.hex()
    return base64.b64encode(ct).decode()

# ---------- RSA PKCS1 v1.5 ----------
def _der_len(b, i):
    x = b[i]; i += 1
    if x & 0x80:
        n = x & 0x7f
        v = int.from_bytes(b[i:i+n], 'big'); i += n
    else: v = x
    return v, i

def rsa_pub_n_e(der):
    """从 X509 DER (SubjectPublicKeyInfo) 解析 (n, e)"""
    # SEQUENCE
    assert der[0] == 0x30
    _, i = _der_len(der, 1)
    # AlgorithmIdentifier SEQUENCE
    assert der[i] == 0x30
    l, i = _der_len(der, i+1)
    i += l
    # BIT STRING
    assert der[i] == 0x03
    l, i = _der_len(der, i+1)
    i += 1  # skip unused bits
    # RSAPublicKey SEQUENCE
    assert der[i] == 0x30
    _, i = _der_len(der, i+1)
    # INTEGER n
    assert der[i] == 0x02
    ln, i = _der_len(der, i+1)
    n = int.from_bytes(der[i:i+ln], 'big'); i += ln
    # INTEGER e
    assert der[i] == 0x02
    le, i = _der_len(der, i+1)
    e = int.from_bytes(der[i:i+le], 'big')
    return n, e

def rsa_enc(plain, pk_b64):
    der = base64.b64decode(pk_b64)
    n, e = rsa_pub_n_e(der)
    k = (n.bit_length()+7)//8
    msg = plain.encode('utf-8')
    maxlen = k - 11
    if len(msg) > maxlen: raise ValueError('message too long')
    # PKCS1 v1.5 encryption padding: 00 02 PS(非零随机,至少8字节) 00 M
    # emb 总长必须恰好为 k 字节
    ps = bytearray()
    while len(ps) < k - 3 - len(msg):
        b = os.urandom(1)[0] or 1
        ps.append(b)
    emb = b'\x00\x02' + bytes(ps) + b'\x00' + msg
    m = int.from_bytes(emb, 'big')
    c = pow(m, e, n)
    return base64.b64encode(c.to_bytes(k, 'big')).decode()

# ============================ 协议常量 ============================
CBC_KEY = 'ed5fdsgucxumegqa'          # 公共参数 CBC 加密 key/iv (dex 硬编码)
HANDSHAKE_PK = (
    'MIGfMA0GCSqGSIb3DQEBAQUAA4GNADCBiQKBgQCr8SzZhjYy+rsya1K09t8d2K50pWFoBkgUqMpKOiW+3IEVKd4eTdvg9RSOjQ82kypL6R9BnsmrS1V8s4PVDwjQbUtYhTPPC9Hz16qY7rpD6m0d2vr09/'
    'UpWQ5uOy9PR0QTrsioveZ+DIe9jc3C+zBCu/kZSY/R8stwJoiitki3gwIDAQAB'
)  # zone 握手用公钥(三源通用的有效公钥; 部分源配置内的公钥已失效)

# 三套源配置 (从 sun.json 解密所得)
APPS = {
    '华谊': {
        'appName': '华谊', 'pkg': 'com.lxf.sncgtzxyx', 'version': '6.0.0.1',
        'dataKey': 'V04XQZNYRWN6T0JODZFIAG5CTZB3PT0=',
        'dataIv': 'OC1A06E197EF10CF3F6058CA7A803B5E',
        'publicKey': 'MIGfMA0GCSqGSIb3DQEBAQUAA4GNADCBiQKBgQCr8SzZhjYy+rsya1K09t8d2K50pWFoBkgUqMpKOiW+3IEVKd4eTdvg9RSOjQ82kypL6R9BnsmrS1V8s4PVDwjQbUtYhTPPC9Hz16qY7rpD6m0d2vr09/UpWQ5uOy9PR0QTrsioveZ+DIe9jc3C+zBCu/kZSY/R8stwJoiitki3gwIDAQAB',
        'site': 'https://1851089669.cdn.123clouddisk.com/1851089669/44107727',
    },
    '苹果': {
        'appName': '小苹果', 'pkg': 'com.juechufsh.android.xpg1', 'version': '1.0.0.3',
        'dataKey': 'S0VNDTJHOFHHCNMRAW5IV2TOS2PBPQ==',
        'dataIv': 'OC1A06E197EF10CF3F6058CA7A803B5E',
        'publicKey': 'MIGfMA0GCSqGSIb3DQEBAQUAA4GNADCBiQKBgQCduNEnfxGaLuQRk5ABzXHhPV43zi00sCHjLo8BYc+Wi6xXm2b4v0i28Sq4WlNCKhseft9fz8kO/qLr6/022o1RcuOU7e4GFL3U9WnNODwRBYSYWd+K8nqpI/tAUDmZEBGRWqjrc7x6aMl3A+xpnWkLbPCLsuhbuuUE3tv09oeOpwIDAQAB',
        'site': 'https://xpgandroid03-1372779881.cos.ap-beijing.myqcloud.com/app_xpg_android.txt',
    },
    '天堂': {
        'appName': '电影天堂', 'pkg': 'com.dytiantang.one', 'version': '3.0.0.7',
        'dataKey': 'D2KREWRIBVNAUJJYEDL4VFHOY2Q0PQ==',
        'dataIv': 'OC1A06E197EF10CF3F6058CA7A803B5E',
        'publicKey': 'MIGfMA0GCSqGSIb3DQEBAQUAA4GNADCBiQKBgQCduNEnfxGaLuQRk5ABzXHhPV43zi00sCHjLo8BYc+Wi6xXm2b4v0i28Sq4WlNCKhseft9fz8kO/qLr6/022o1RcuOU7e4GFL3U9WnNODwRBYSYWd+K8nqpI/tAUDmZEBGRWqjrc7x6aMl3A+xpnWkLbPCLsuhbuuUE3tv09oeOpwIDAQAB',
        'site': 'https://dyttandroid04-1372779881.cos.ap-shanghai.myqcloud.com/app_dyttandroid.txt',
    },
}

# https://www.1905.com 无关; 以下是本源专用工具函数
def _f(n):
    cs = "1234567890ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"
    return ''.join(random.choice(cs) for _ in range(n - 1)) + '='

def _varint(n):
    o = bytearray()
    while n >= 0x80:
        o.append((n & 0x7f) | 0x80); n >>= 7
    o.append(n); return bytes(o)

def _fv(n, v): return _varint((n << 3) | 0) + _varint(v)
def _fb(n, b): return _varint((n << 3) | 2) + _varint(len(b)) + b
def _fs(n, s): return _fb(n, s.encode('utf-8') if isinstance(s, str) else s)
# 别名(兼容上面加密模块可能用到的命名)
varint = _varint

def _read_varint(b, i):
    v = 0; sh = 0
    while i < len(b):
        x = b[i]; i += 1; v |= (x & 0x7f) << sh; sh += 7
        if x < 0x80: break
    return v, i

def pb_parse(b):
    i = 0; res = {}
    while i < len(b):
        try: key, i = _read_varint(b, i)
        except Exception: break
        fn = key >> 3; wt = key & 7
        if wt == 0:
            v, i = _read_varint(b, i); res.setdefault(fn, []).append(('v', v))
        elif wt == 2:
            ln, i = _read_varint(b, i); res.setdefault(fn, []).append(('b', b[i:i+ln])); i += ln
        elif wt == 5:
            res.setdefault(fn, []).append(('f', b[i:i+4])); i += 4
        elif wt == 1:
            res.setdefault(fn, []).append(('f', b[i:i+8])); i += 8
        else: break
    return res

def gs(d, n):
    for t, v in d.get(n, []):
        if t == 'b':
            try: return v.decode('utf-8')
            except Exception: pass
    return ''

def gi(d, n, default=0):
    for t, v in d.get(n, []):
        if t == 'v': return v
    return default

def _http(url, data=None, headers=None, timeout=20):
    h = dict(headers or {})
    if data is not None and isinstance(data, bytes):
        h.setdefault('Content-Type', 'application/x-protobuf')
    req = urllib.request.Request(url, data=data, headers=h, method='POST' if data is not None else 'GET')
    return urllib.request.urlopen(req, timeout=timeout).read()

# ---- OK影视 / 影视仓 Py 引擎兼容头（必须继承 base.spider.Spider）----
# OK影视 Java 端加载后会依次调用 getDependence / homeVideoContent /
# isVideoFormat / manualVideoCheck / action / destroy，这些方法由基类提供。
# 若只写 class Spider(object)，第一次调用 getDependence() 就会 AttributeError，
# 表现为源加载不出来、一直转圈。
import sys as _sys
_sys.path.append('..')
try:
    from base.spider import Spider as A          # OK影视 / 影视仓 / T3
except Exception:
    try:
        from base.spider import BaseSpider as A  # hipy-server T4
    except Exception:
        try:
            from t4.base.spider import BaseSpider as A
        except Exception:
            class A(object):
                """无 base 模块时的兜底，补齐引擎会调用到的全部默认方法"""
                def __init__(self):
                    self.extend = ''

                def init(self, extend=''):
                    pass

                def getDependence(self):
                    return []

                def homeContent(self, filter=False):
                    return {}

                def homeVideoContent(self):
                    return {}

                def categoryContent(self, tid, pg, filter, extend):
                    return {}

                def detailContent(self, ids):
                    return {}

                def searchContent(self, key, quick=False, pg='1'):
                    return {}

                def playerContent(self, flag, id, vipFlags=None):
                    return {}

                def liveContent(self, url):
                    return {}

                def localProxy(self, param):
                    return None

                def isVideoFormat(self, url):
                    return False

                def manualVideoCheck(self):
                    return False

                def action(self, action):
                    return {}

                def destroy(self):
                    pass

                def getName(self):
                    return ''
# ---- 兼容头结束 ----


class Spider(A):
    VERSION = 'v-apdrama-py-1203'
    def __init__(self):
        super(Spider, self).__init__()
        self.app = '天堂'
        self.cfg = APPS['天堂']
        self.domain = ''
        self.dyn_pk = ''
        self._ready = False

    def getName(self):
        return '短剧APP(天堂)'

    def init(self, ext=None):
        self.app = '天堂'  # 固定源, 忽略订阅传入的 ext
        self.cfg = APPS[self.app]
        # 解析 domain
        try:
            txt = _http(self.cfg['site'], headers={'User-Agent': 'okhttp/3.12.1'}, timeout=15).decode('utf-8', 'ignore')
            dom = json.loads(txt).get('domain', '')
            if dom: self.domain = dom
        except Exception:
            pass
        if not self.domain:
            return
        # 握手拿动态公钥
        try:
            self._handshake()
            self._ready = True
        except Exception:
            pass

    def _handshake(self):
        ts = int(time.time() * 1000); rnd = _f(16)
        sign = rsa_enc(str(ts) + rnd, HANDSHAKE_PK)
        body = _fv(1, ts) + _fs(2, sign) + _fs(3, _f(8)) + _fs(4, rnd) + _fs(5, _f(8))
        resp = _http(self.domain + '/api/v5/find/app/zone', body, self._headers(HANDSHAKE_PK))
        ar = pb_parse(resp)
        if 3 in ar:
            rp = pb_parse(ar[3][0][1])
            # 公钥被拆分到多个 str 字段(顺序因源而异), 其中一个字段是 16 位随机串需剔除。
            # 真实 DER 公钥片段具有特征: 以 MIGf 起始段 / 3DQE / BiQK 开头, 或以 IDAQAB 结尾;
            # 随机串是 16 位、由大小写字母数字组成、无上述特征。
            segs = [(n, gs(rp, n)) for n in range(1, 6) if gs(rp, n)]
            ders = []
            for n, v in segs:
                if v.startswith('MIGf') or v.startswith('3DQE') or v.startswith('BiQ') or 'IDAQAB' in v:
                    ders.append((n, v))
            ders.sort()
            cand = ''.join(v for _, v in ders)
            if cand.startswith('MIGf') and cand.endswith('IDAQAB'):
                self.dyn_pk = cand
            else:
                # 兜底: 找以 MIGf 开头字段, 按字段号拼其余非随机段
                start = min([n for n, v in segs if v.startswith('MIGf')] or [1])
                self.dyn_pk = ''.join(v for n, v in segs if n >= start and len(v) != 16)

    def _device(self):
        u = uuid.uuid4().hex.upper(); ver = self.cfg['version']
        p = {
            'country': 'CN', 'vName': ver, 'cpuId': 'MT6893Z%2FCZA', 'young': 0,
            'facturer': 'MT6893Z', 'pkg': self.cfg['pkg'], 'uuid': u,
            'resolution': '1080x2272', 'mac': '02%3A00%3A00%3A00%3A00%3A00',
            'abid': '397', 'model': 'PKG110', 'plat': 'android', 'udid': u,
            'dpi': '440', 'net': '1', 'lang': 'zh', 'brand': 'OPPO',
            'density': '2.75', 'appName': self.cfg['appName'], 'cpu': 'arm64-v8a',
            'chid': '10000', 'carrier': '%E8%81%94%E9%80%9A', '_vOsCode': 33,
            'vOs': '13', 'v': 1, 'tenantId': '', 'vApp': ver.replace('.', ''),
            'device': 0, 'androidID': u[:16].lower(),
        }
        return p

    def _headers(self, pub, accept='application/x-protobuf'):
        p = self._device()
        ts = int(time.time() * 1000); rnd = _f(16)
        sp = b_enc(str(ts) + rnd, self.cfg['dataIv'], 'ECB')
        p.update({
            'sig': rsa_enc(str(ts) + rnd + p['vApp'], pub),
            'random_str': rnd, 'timestamp': ts, 'sig2': sp[:8], 'sig3': sp[8:],
        })
        enc = b_enc(json.dumps(p, ensure_ascii=False, separators=(',', ':')), CBC_KEY, 'CBC', CBC_KEY)
        pp = json.dumps({'paramsData': enc}, separators=(',', ':'))
        return {
            'User-Agent': 'okhttp/3.12.1', 'Accept': accept,
            'Content-Type': 'application/x-protobuf' if 'protobuf' in accept else 'application/json; charset=utf-8',
            'publicParams': pp,
        }

    def _secure(self, params):
        ts = int(time.time() * 1000); r8 = _f(8); r20 = _f(20)
        ps = '&'.join('%s=%s' % (k, v) for k, v in params.items() if v not in (None, ''))
        enc = b_enc(ps + str(ts), self.cfg['dataKey'], 'ECB')
        comb = r8 + enc
        return _fs(1, comb[:20]) + _fs(2, comb[20:]) + _fs(3, r20) + _fv(4, ts) + _fs(5, r8)

    def _api(self, path, params, accept='application/x-protobuf'):
        body = self._secure(params)
        pub = self.dyn_pk or self.cfg['publicKey']
        resp = _http(self.domain + path, body, self._headers(pub, accept))
        ar = pb_parse(resp)
        return ar

    def homeContent(self, filter=True):
        result = {}
        try:
            resp = _http(
                self.domain + '/api/v3/drama/getCategory?orderBy=type_id',
                headers=self._headers(self.cfg['publicKey'], 'application/json'), timeout=20
            ).decode('utf-8', 'ignore')
            data = json.loads(resp).get('data', [])
        except Exception:
            data = []
        classes = []
        for c in data:
            classes.append({'type_id': str(c.get('id', '')), 'type_name': str(c.get('name', ''))})
        result['class'] = classes
        vods = []
        if classes:
            vods = self._category_list(classes[0]['type_id'], '1')
        result['list'] = vods
        return result

    def homeVideoContent(self):
        return {'list': []}

    def _category_list(self, tid, pg, filters=None):
        params = {
            'pagesize': '21', 'typeId1': str(tid), 'page': str(pg),
            'vodOrderBy': (filters or {}).get('extend_sort', '最新'),
            'vodArea': (filters or {}).get('area', ''),
            'vodLang': (filters or {}).get('lang', ''),
            'vodClass': (filters or {}).get('class', ''),
            'vodYear': (filters or {}).get('year', ''),
        }
        try:
            ar = self._api('/api/proto/v5/drama/category', params)
            if 3 not in ar: return []
            page = pb_parse(ar[3][0][1])
            beans = [v for t, v in page.get(1, []) if t == 'b']
            vods = []
            for b in beans:
                d = pb_parse(b)
                cover = pb_parse([v for t, v in d.get(2, []) if t == 'b'][0]) if any(t == 'b' for t, v in d.get(2, [])) else {}
                pic = gs(cover, 2) or gs(cover, 1)
                vods.append({
                    'vod_id': str(gi(d, 3)),
                    'vod_name': gs(d, 5),
                    'vod_pic': pic,
                    'vod_remarks': gs(d, 13),
                })
            return vods
        except Exception:
            return []

    def categoryContent(self, tid, pg, filter, extend):
        vods = self._category_list(tid, pg, extend or {})
        return {'list': vods, 'page': int(pg) if str(pg).isdigit() else 1, 'pagecount': 9999, 'limit': 21, 'total': 99999}

    def detailContent(self, ids):
        vid = str(ids[0]) if ids else ''
        try:
            ar = self._api('/api/proto/v5/drama/getDetail', {'id': vid})
            if 3 not in ar: return {'list': []}
            d = pb_parse(ar[3][0][1])
        except Exception:
            return {'list': []}
        # 视频线路 + 选集：字段29按线路分组，每条线路下含多集。
        # 旧版按 src 去重导致每条线路只留 1 集（电视剧/剧集看不到 2~N 集），
        # 这里改为按线路分组、组内按集号排序，完整列出每一集。
        vids = [v for t, v in d.get(29, []) if t == 'b']
        groups = {}   # src -> [(ep_num, title, path)]
        group_order = []
        for vb in vids:
            vd = pb_parse(vb)
            src = gs(vd, 9) or '默认'
            path = gs(vd, 4)
            if not path: continue
            # 集序号：字段13为集序号，字段2为集号字符串
            ep = gi(vd, 13) or 0
            if not ep:
                try: ep = int(gs(vd, 2) or 0)
                except Exception: ep = 0
            # 标题：字段3是"第N集"，字段2是纯数字，优先字段3
            title = gs(vd, 3) or gs(vd, 2) or '正片'
            if src not in groups:
                groups[src] = []
                group_order.append(src)
            groups[src].append((ep, title, path))
        from_names = []
        play_urls = []
        for src in group_order:
            eps = groups[src]
            # 按集序号排序，稳定保持原顺序
            eps = sorted(eps, key=lambda x: x[0])
            parts = []
            used = set()
            for ep, title, path in eps:
                # 同一线路下去掉完全相同的 path 重复集
                if path in used: continue
                used.add(path)
                obj = json.dumps({'vodPlayFrom': src, 'playUrl': path}, ensure_ascii=False, separators=(',', ':'))
                pid = base64.b64encode(obj.encode('utf-8')).decode('ascii')
                parts.append(title + '$' + pid)
            if parts:
                from_names.append(src)
                play_urls.append('#'.join(parts))
        vod = {
            'vod_id': vid,
            'vod_name': gs(d, 9),
            'vod_pic': gs(pb_parse([v for t, v in d.get(2, []) if t == 'b'][0]), 1) if any(t == 'b' for t, v in d.get(2, [])) else '',
            'vod_content': gs(d, 6) or gs(d, 7),
            'vod_actor': gs(d, 25),
            'vod_area': gs(d, 1),
            'vod_year': str(gi(d, 18)),
            'vod_remarks': gs(d, 26),
            'vod_play_from': '$$$'.join(from_names),
            'vod_play_url': '$$$'.join(play_urls),
        }
        return {'list': [vod]}

    def searchContent(self, key, quick=False, pg='1'):
        try:
            ar = self._api('/api/proto/v5/drama/search', {
                'searchKeys': str(key), 'page': str(pg), 'pagesize': '21',
            })
            if 3 not in ar: return {'list': []}
            page = pb_parse(ar[3][0][1])
            beans = [v for t, v in page.get(1, []) if t == 'b']
            vods = []
            for b in beans:
                d = pb_parse(b)
                cover = pb_parse([v for t, v in d.get(2, []) if t == 'b'][0]) if any(t == 'b' for t, v in d.get(2, [])) else {}
                vods.append({
                    'vod_id': str(gi(d, 3)), 'vod_name': gs(d, 5),
                    'vod_pic': gs(cover, 2) or gs(cover, 1),
                    'vod_remarks': gs(d, 13),
                })
            return {'list': vods}
        except Exception:
            return {'list': []}

    def playerContent(self, flag, id, vipFlags):
        # id 是 base64({vodPlayFrom, playUrl})
        try:
            obj = json.loads(base64.b64decode(id).decode('utf-8'))
        except Exception:
            return {'parse': 0, 'playUrl': id}
        src = obj.get('vodPlayFrom', '')
        path = obj.get('playUrl', '')
        # 直链直接返回
        if re.search(r'\.(mp4|m3u8|flv|mkv|avi|ts|mov|mpd|m4a|wmv)(\?.*)?$', path or '', re.I):
            return {'parse': 0, 'playUrl': path, 'header': ''}
        # 需要换取真实地址: 用原始参数对象
        try:
            ar = self._api('/api/proto/v5/videoUsableUrl', obj)
            if 3 in ar:
                pb = pb_parse(ar[3][0][1])
                url = gs(pb, 1)
                if url:
                    return {'parse': 0, 'playUrl': url, 'header': ''}
        except Exception:
            pass
        return {'parse': 0, 'playUrl': path}
