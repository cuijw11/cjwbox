# -*- coding: utf-8 -*-
# ==================== 本站内置精修源 ====================
# 归属：本项目内置成品源，非外链引用。源文件 mypy/my9b2d4f7a31.py，
#       静态地址 /my/my9b2d4f7a31.py?sharecode=... 不变，订阅端刷新即生效。
# 站点/名称：剧圈影视
# 维护：坏了先取静态地址确认源码完整，再按本文件 home/category/detail/play 对应接口排查；
#       改完 python3 -m py_compile 校验语法，经 /my/ 静态地址即时生效（改文件无需重启）。
# ======================================================

import re, sys, json, time, base64, uuid, zlib, os, hashlib
try:
    from Crypto.Cipher import AES
    from Crypto.Util.Padding import pad
except Exception:
    AES = None
try:
    from base.spider import Spider as A
except Exception:
    class A(object):
        def __init__(self): pass
        def getDependence(self): return []
        def homeVideoContent(self): return {}
        def isVideoFormat(self, url): return False
        def manualVideoCheck(self): return False
        def action(self, action): return {}
        def destroy(self): pass
sys.path.append('..')

# 剧圈99 (csp_App99) —— AES-256(uuid) + SHA256 签名 + zlib，POST
HOST = 'http://124.221.3.182:19987/app/bn'
BS = '054FA8DDA4319C6B6A9B954CA5777541C993F00B1B0BD4394F7EDE48184C4594'
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/158.0.0.0 Safari/537.36  Edg/158.0.0.0'
VERSION = '1.2.0'
NAME = '剧圈圈'


class Spider(A):
    def __init__(self):
        super(Spider, self).__init__()
        self.name = '剧圈影视'
        self.uid = str(uuid.uuid4())
        self.key = self.uid.replace('-', '').encode('utf-8')  # 32 bytes AES-256
        self.token = ''
        self.categories = []

    def getName(self):
        return self.name

    def init(self, extend=''):
        pass

    def _enc(self, body):
        iv = os.urandom(16)
        data = json.dumps(body, ensure_ascii=False).encode('utf-8')
        enc = AES.new(self.key, AES.MODE_CBC, iv).encrypt(pad(data, 16))
        return base64.b64encode(iv + enc).decode('utf-8')

    def _dec(self, text):
        try:
            raw = base64.b64decode(text)
            dec = AES.new(self.key, AES.MODE_CBC, raw[:16]).decrypt(raw[16:])
            txt = zlib.decompress(dec, 15).decode('utf-8')
            return json.loads(txt)
        except Exception:
            return {}

    def call(self, path, body):
        import requests
        nonce = base64.b64encode(os.urandom(16)).decode('utf-8')
        ts = str(int(time.time()))
        body = dict(body or {})
        body.update({'nonce': nonce, 'timestamp': ts, 'token': self.token})
        sign = hashlib.sha256(':'.join([self.uid, ts, nonce, VERSION]).encode('utf-8')).hexdigest()
        headers = {
            'User-Agent': UA, 'Content-Type': 'application/json',
            'Accept': 'application/json', 'client_type': 'android',
            'uuid': self.uid, 'timestamp': ts, 'sign': sign,
            'nonce': nonce, 'version': VERSION, 'api_version': 'v1'
        }
        try:
            r = requests.post(HOST + path, data=self._enc(body).encode('utf-8'),
                              headers=headers, timeout=15)
            return self._dec(r.text)
        except Exception:
            return {}

    def _ensure_init(self):
        if self.categories:
            return
        d = self.call('/app/systemInit', {'v': VERSION, 'n': NAME, 's': BS,
                                          'pl': '1', 'apiVersion': 'v2'})
        cat = d.get('categorys') or {}
        self.categories = cat.get('data') or []
        self.token = d.get('token') or self.token

    def homeContent(self, filter):
        self._ensure_init()
        classes, filters = [], {}
        for t in self.categories:
            tid = str(t.get('id', ''))
            tn = t.get('name', '')
            if not tn:
                continue
            classes.append({'type_id': tid, 'type_name': tn})
            f = []
            try:
                ext = json.loads(t.get('type_extend') or '{}')
                for key, label in (('class', '类型'), ('area', '地区'),
                                   ('lang', '语言'), ('year', '年份')):
                    vals = [x for x in str(ext.get(key, '')).split(',') if x]
                    if vals:
                        f.append({'key': key, 'name': label,
                                  'value': [{'n': x, 'v': x} for x in vals]})
            except Exception:
                pass
            filters[tid] = f
        return {'class': classes, 'filters': filters}

    def homeVideoContent(self):
        return {'list': []}

    def _parse(self, items):
        out = []
        for v in (items or []):
            out.append({
                'vod_id': str(v.get('id', '')),
                'vod_name': v.get('name', ''),
                'vod_pic': v.get('pic', ''),
                'vod_remarks': v.get('remarks', ''),
            })
        return out

    def categoryContent(self, tid, pg, filter, extend):
        self._ensure_init()
        body = {'kw': '', 'page': str(pg), 'pid': str(tid),
                'orderBy': 'time', 'isCategory': 1}
        for k in ('class', 'area', 'lang', 'year'):
            if extend.get(k):
                body[k] = extend[k]
        d = self.call('/vod/search', body)
        return {'list': self._parse(d.get('data') or []), 'page': int(pg),
                'pagecount': d.get('page_count') or 9999, 'limit': 30,
                'total': d.get('total_count') or 999999}

    def detailContent(self, ids):
        self._ensure_init()
        vid = str(ids[0]).split('---')[0]
        d = self.call('/vod/detail', {'id': vid})
        vod = d.get('data') or {}
        if not vod:
            return {'list': []}
        detail = {
            'vod_id': vid,
            'vod_name': vod.get('name', ''),
            'vod_pic': vod.get('pic', ''),
            'vod_year': vod.get('year', ''),
            'vod_area': vod.get('area', ''),
            'vod_actor': vod.get('actor', ''),
            'vod_director': vod.get('director', ''),
            'vod_content': re.sub(r'<[^>]+>', '', str(vod.get('content', ''))),
            'vod_remarks': vod.get('remarks', ''),
        }
        pf = vod.get('play_from') or ''
        pu = vod.get('play_url') or ''
        # 只保留 http 直链，去掉加密/需 parse 的线路
        keep_f, keep_u = [], []
        for f, u in zip(str(pf).split('$$$'), str(pu).split('$$$')):
            segs = []
            for seg in u.split('#'):
                parts = seg.split('$', 1)
                if len(parts) == 2 and parts[1].startswith('http'):
                    segs.append(seg)
            if segs:
                keep_f.append(f)
                keep_u.append('#'.join(segs))
        if keep_f:
            detail['vod_play_from'] = '$$$'.join(keep_f)
            detail['vod_play_url'] = '$$$'.join(keep_u)
        return {'list': [detail]}

    def searchContent(self, key, quick, pg=1):
        self._ensure_init()
        d = self.call('/vod/search', {'kw': key, 'page': str(pg),
                                      'isCategory': 0, 'orderBy': 'time'})
        return {'list': self._parse(d.get('data') or []), 'page': int(pg),
                'pagecount': 9999, 'limit': 30, 'total': 999999}

    def playerContent(self, flag, id, vipFlags):
        try:
            if str(id).startswith('http'):
                m = re.match(r'(https?://[^/]+)', str(id))
                h = {'User-Agent': UA}
                if m:
                    h['Referer'] = m.group(1) + '/'
                return {'parse': 0, 'playUrl': str(id), 'header': json.dumps(h)}
        except Exception:
            pass
        return {'parse': 0, 'playUrl': str(id), 'header': ''}

    def isVideoFormat(self, url):
        return any(url.lower().endswith(x) for x in ('.m3u8', '.mp4', '.ts', '.flv'))

    def manualVideoCheck(self):
        return False

    def localProxy(self, params):
        return None

    def action(self, action):
        return {}


if __name__ == '__main__':
    pass
