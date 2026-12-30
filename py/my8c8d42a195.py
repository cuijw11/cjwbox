# -*- coding: utf-8 -*-
# 七猫/奇妙短剧 (DuanJuAiQiMiao / qmplaylet.com) Py 源
# 逆向自 spider.jar -> zy_decrypted.dex :: Lcom/github/catvod/spider/DuanJuAiQiMiao;
# ==================== 本站内置精修源 ====================
# 归属：本项目内置成品源，非外链引用。源文件 mypy/my8c8d42a195.py，
#       改动直接改本文件；静态地址 /my/<本文件id>.py?sharecode=... 不变，订阅端刷新即生效。
# 站点/名称：七猫短剧
# 维护要点 / 排查顺序（改之前先读）：
#   历史大坑：曾把这些源的 m3u8 强制走本站 /hgstream 代理，结果 m3u8 被当 mp4 处理而全部失败，
#      已撤销并恢复"直接用源返回的原始直链"。排查时务必保持直链，不要重新改成全量代理。
#   站点域名/参数变更时改本文件对应 API 常量；播放失败先看 /api/play 原始直链是否还能访问。
# ======================================================

import sys, json, time, base64, hashlib, urllib.parse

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

try:
    import requests
    _HAS_REQ = True
except Exception:
    _HAS_REQ = False
    import urllib.request

SALT = 'd3dGiJc651gSQ8w1'
UP = '9saI0oy_HGitgNA8Fk3hfRqC4p'
LO = 'mBOuc6Kx5T-2zSZ1VvjQ7DwnLe'
DG = 'MUlErYWbdJ'
DOMAIN_API = 'https://neptune.qmplaylet.com/playlet-domain-android.json'
BC = 'https://api-store.qmplaylet.com'   # index / category / search
KS = 'https://api-read.qmplaylet.com'    # playlet info

DEVICE = {
    'static_score': '0.8',
    'uuid': '00000000-6f7c-e347-0000-000000000000',
    'device-id': '202504012213236fa2ed536aed584e0cc8a6a09fe2f2d4016cdc5bc74f2d5f',
    'mac': '', 'sourceuid': '9494817a02a93435', 'refresh-type': '0',
    'model': 'M2012K10C', 'wlb-imei': '', 'client-id': '6bcc46919d10d06a',
    'brand': 'Redmi', 'oaid': '', 'oaid-no-cache': '', 'sys-ver': '11',
    'trusted-id': '', 'phone-level': 'H', 'imei': '', 'wlb-uid': '9494817a02a93435',
}

def _md5(s):
    return hashlib.md5(s.encode('utf-8')).hexdigest()

def _c(s):
    return _md5(s + SALT)

def _d(m):
    return ''.join(k + '=' + str(m[k]) for k in sorted(m.keys()))

def _sign(m):
    return _c(_d(m))

class Spider(A):
    def __init__(self):
        super(Spider, self).__init__()
        self.name = '七猫短剧'
        self._bc = BC
        self._ks = KS
        self._headers = None

    def getName(self):
        return '七猫短剧'

    def init(self, extend=''):
        self.extend = extend or ''
        try:
            import requests as _r
            j = _r.get(DOMAIN_API, headers={'User-Agent': 'webviewversion/0'}, timeout=10).json()
            dom = (j.get('data') or {})
            if dom.get('bc'):
                self._bc = dom['bc']
            if dom.get('ks'):
                self._ks = dom['ks']
        except Exception:
            pass
        self._headers = self._build_headers()
        return

    def _build_headers(self):
        dev = dict(DEVICE)
        dev['session-id'] = str(int(time.time() * 1000))
        j = json.dumps(dev, separators=(',', ':'), ensure_ascii=False)
        b64 = base64.b64encode(j.encode('utf-8')).decode('ascii')
        def rp(ch):
            o = ord(ch)
            if ch == '+': return 'P'
            if ch == '/': return 'X'
            if '0' <= ch <= '9': return DG[o - 48]
            if 'A' <= ch <= 'Z': return UP[o - 65]
            if 'a' <= ch <= 'z': return LO[o - 97]
            return ch
        qm = ''.join(rp(c) for c in b64)
        auth = ('AUTHORIZATION=app-version=10001application-id=com.duoduo.readchannel=va-vivo_lf'
                'is-white=net-env=1platform=androidqm-params=' + qm + 'reg=')
        return {
            'authorization': '', 'reg': '', 'is-white': '',
            'user-agent': 'webviewversion/0', 'net-env': '1',
            'channel': 'va-vivo_lf', 'platform': 'android',
            'application-id': 'com.duoduo.read', 'app-version': '10001',
            'qm-params': qm, 'no-permiss': '3', 'sign': _c(auth),
        }

    def isVideoFormat(self, url):
        u = (url or '').lower()
        return any(x in u for x in ('.mp4', '.m3u8', '.mkv', '.flv'))

    def manualVideoCheck(self):
        return False

    def _get(self, url, timeout=15):
        h = self._headers or self._build_headers()
        if _HAS_REQ:
            return requests.get(url, headers=h, timeout=timeout).text
        req = urllib.request.Request(url, headers=h)
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.read().decode('utf-8', 'ignore')

    def _api(self, base, path, params):
        p = dict(params)
        p['sign'] = _sign(p)
        url = base + path + '?' + urllib.parse.urlencode(p)
        try:
            return json.loads(self._get(url))
        except Exception:
            return {}

    @staticmethod
    def _strip_tag(s):
        import re
        return re.sub(r'<[^>]+>', '', s or '')

    def _parse_list(self, data, idkey='playlet_id'):
        vlist = []
        for it in (data.get('list') or []):
            try:
                vlist.append({
                    'vod_id': str(it.get(idkey, '')),
                    'vod_name': self._strip_tag(it.get('title', '')),
                    'vod_pic': it.get('image_link', ''),
                    'vod_remarks': (str(it.get('total_num', '')) + '集') if it.get('total_num') else '',
                })
            except Exception:
                continue
        return vlist

    def homeVideoContent(self):
        j = self._api(self._bc, '/api/v1/playlet/index',
                      {'tag_id': '0', 'playlet_privacy': '1', 'operation': '1'})
        return {'list': self._parse_list(j.get('data', {}) or {})}

    def homeContent(self, filter):
        result = {'class': [], 'list': []}
        j = self._api(self._bc, '/api/v1/playlet/index',
                      {'tag_id': '0', 'playlet_privacy': '1', 'operation': '1'})
        data = j.get('data', {}) or {}
        for t in (data.get('tag_items') or []):
            tid = t.get('tag_id', '')
            nm = t.get('tag_name', '')
            if tid != '' and nm:
                result['class'].append({'type_id': str(tid), 'type_name': nm})
        if not result['class']:
            result['class'] = [
                {'type_id': '0', 'type_name': '推荐'},
                {'type_id': '-1', 'type_name': '新剧'},
            ]
        result['list'] = self._parse_list(data)
        return result

    def categoryContent(self, tid, pg, filter, extend):
        j = self._api(self._bc, '/api/v1/playlet/index',
                      {'tag_id': str(tid), 'playlet_privacy': '1', 'operation': '1',
                       'next_id': str(pg or 1)})
        return {'list': self._parse_list(j.get('data', {}) or {}),
                'page': int(pg or 1), 'pagecount': 999999, 'limit': 20, 'total': 999999}

    def detailContent(self, ids):
        if not ids:
            return {'list': []}
        pid = str(ids[0])
        j = self._api(self._ks, '/player/api/v1/playlet/info', {'playlet_id': pid})
        d = j.get('data', {}) or {}
        vod = {'vod_id': pid, 'vod_name': self._strip_tag(d.get('title', '')),
               'vod_pic': d.get('image_link', ''), 'vod_content': self._strip_tag(d.get('intro', '')),
               'vod_play_from': '七猫短剧', 'vod_play_url': ''}
        eps = []
        for it in (d.get('play_list') or []):
            sort = it.get('sort', 0)
            url = it.get('video_url', '')
            if url:
                eps.append('第%s集$%s' % (sort, url))
        if eps:
            vod['vod_play_url'] = '#'.join(eps)
        return {'list': [vod]}

    def searchContent(self, key, quick, pg='1'):
        j = self._api(self._bc, '/api/v1/playlet/search',
                      {'wd': key, 'page': str(pg or 1), 'read_preference': '0',
                       'client-id': '6bcc46919d10d06a', 'track_id': '1'})
        return {'list': self._parse_list(j.get('data', {}) or {}, idkey='id')}

    def playerContent(self, flag, id, vipFlags):
        return {'parse': 0, 'playUrl': str(id),
                'header': json.dumps({'User-Agent': 'Dalvik/2.1.0 (Linux; U; Android 11; M2012K10C Build/RP1A.200720.011)'})}

    def localProxy(self, param):
        return None

    def destroy(self):
        pass
