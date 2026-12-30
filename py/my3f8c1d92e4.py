# -*- coding: utf-8 -*-
# ==================== 本站内置精修源 ====================
# 归属：本项目内置成品源，非外链引用。源文件 mypy/my3f8c1d92e4.py，
#       静态地址 /my/my3f8c1d92e4.py?sharecode=... 不变，订阅端刷新即生效。
# 站点/名称：茉莉影视
# 维护：坏了先取静态地址确认源码完整，再按本文件 home/category/detail/play 对应接口排查；
#       改完 python3 -m py_compile 校验语法，经 /my/ 静态地址即时生效（改文件无需重启）。
# ======================================================

import re, sys, json, time, base64
import urllib.parse
try:
    from Crypto.Cipher import AES
    from Crypto.Util.Padding import pad, unpad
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

# 茉莉Get (csp_AppGet) —— 苹果CMS APP 定制接口，AES-CBC 加密
SITE_URL = 'https://allinadmin.oss-cn-hangzhou.aliyuncs.com/bk/9.txt'
DATA_KEY = b'88689667dce61725'
DATA_IV = b'88689667dce61725'
UA = 'okhttp/3.14.9'


class Spider(A):
    def __init__(self):
        super(Spider, self).__init__()
        self.name = '茉莉影视'
        self.host = ''
        self._init_host()

    def getName(self):
        return self.name

    def init(self, extend=''):
        pass

    def _init_host(self):
        try:
            h = {'User-Agent': UA}
            txt = self.fetch(SITE_URL, headers=h)
            for line in (txt or '').split():
                line = line.strip()
                if line.startswith('http') and len(line) > 10:
                    self.host = line.rstrip('/')
                    break
        except Exception:
            self.host = ''
        if not self.host:
            self.host = 'http://103.236.72.182:3688'

    # ---------- 网络 ----------
    def fetch(self, url, headers=None, data=None, timeout=12):
        import requests
        if data is None:
            return requests.get(url, headers=headers or {}, timeout=timeout).text
        return requests.post(url, headers=headers or {}, data=data, timeout=timeout).text

    def _hdr(self):
        ts = str(int(time.time()))
        sign = ''
        if AES:
            try:
                sign = base64.b64encode(
                    AES.new(DATA_KEY, AES.MODE_CBC, DATA_IV).encrypt(pad(ts.encode('utf-8'), 16))
                ).decode()
            except Exception:
                sign = ''
        return {
            'User-Agent': UA,
            'Content-Type': 'application/x-www-form-urlencoded',
            'app-ui-mode': 'light',
            'app-api-verify-time': ts,
            'app-api-verify-sign': sign,
        }

    def _dec(self, s):
        if not s or not AES:
            return {}
        try:
            raw = AES.new(DATA_KEY, AES.MODE_CBC, DATA_IV).decrypt(base64.b64decode(s))
            try:
                txt = unpad(raw, 16).decode('utf-8')
            except Exception:
                txt = raw.decode('utf-8', 'ignore').strip()
            return json.loads(txt)
        except Exception:
            return {}

    def api(self, path, params=None):
        url = self.host + '/api.php/getappapi.index/' + path
        if params:
            url += '?' + urllib.parse.urlencode(params)
        try:
            txt = self.fetch(url, headers=self._hdr())
            data = json.loads(txt).get('data', '')
            return self._dec(data)
        except Exception:
            return {}

    # ---------- 业务 ----------
    def homeContent(self, filter):
        result = {}
        d = self.api('initV119')
        classes = []
        filters = {}
        for t in (d.get('type_list') or []):
            tid = str(t.get('type_id', ''))
            tn = t.get('type_name', '')
            if not tn or tn == '全部':
                continue
            classes.append({'type_id': tid, 'type_name': tn})
            filters[tid] = [
                {'key': 'class', 'name': '类型', 'value': [{'n': '全部', 'v': ''}]},
                {'key': 'area', 'name': '地区', 'value': [{'n': '全部', 'v': ''}]},
                {'key': 'year', 'name': '年份', 'value': [{'n': '全部', 'v': ''}]},
                {'key': 'by', 'name': '排序', 'value': [
                    {'n': '最新', 'v': 'time'}, {'n': '最热', 'v': 'hits'}]},
            ]
        result['class'] = classes
        result['filters'] = filters
        return result

    def homeVideoContent(self):
        return {'list': []}

    def _parse_list(self, items):
        out = []
        for v in (items or []):
            out.append({
                'vod_id': str(v.get('vod_id', '')),
                'vod_name': v.get('vod_name', ''),
                'vod_pic': v.get('vod_pic', ''),
                'vod_remarks': v.get('vod_remarks', ''),
            })
        return out

    def categoryContent(self, tid, pg, filter, extend):
        params = {'page': pg, 'type_id': tid}
        for k in ('class', 'lang', 'area', 'year', 'by', 'sort'):
            if extend.get(k):
                params[k] = extend[k]
        d = self.api('typeFilterVodList', params)
        lst = d.get('recommend_list') or d.get('list') or []
        return {'list': self._parse_list(lst), 'page': int(pg),
                'pagecount': 9999, 'limit': 30, 'total': 999999}

    def detailContent(self, ids):
        vid = str(ids[0]).split('---')[0]
        d = self.api('vodDetail', {'vod_id': vid})
        vod = d.get('vod') or {}
        if not vod:
            return {'list': []}
        detail = {
            'vod_id': vid,
            'vod_name': vod.get('vod_name', ''),
            'vod_pic': vod.get('vod_pic', ''),
            'vod_year': vod.get('vod_year', ''),
            'vod_area': vod.get('vod_area', ''),
            'vod_actor': vod.get('vod_actor', ''),
            'vod_director': vod.get('vod_director', ''),
            'vod_content': re.sub(r'<[^>]+>', '', str(vod.get('vod_content', ''))),
        }
        play_from, play_url = [], []
        for pl in (d.get('vod_play_list') or []):
            info = pl.get('player_info') or {}
            show = info.get('show', '') or '线路'
            names, urls = [], []
            for u in (pl.get('urls') or []):
                nm = u.get('name', '') or show
                # 只保留原生直链：url 字段本身是 http(s)，跳过加密短链/parse接口
                cand = u.get('url') or ''
                if not cand.startswith('http'):
                    continue
                names.append(nm)
                urls.append(cand)
            if urls:
                play_from.append(show)
                play_url.append('#'.join('{}${}'.format(n, x) for n, x in zip(names, urls)))
        if play_from:
            detail['vod_play_from'] = '$$$'.join(play_from)
            detail['vod_play_url'] = '$$$'.join(play_url)
        return {'list': [detail]}

    def searchContent(self, key, quick, pg=1):
        d = self.api('searchList', {'type_id': 0, 'keywords': key, 'page': pg})
        return {'list': self._parse_list(d.get('search_list') or []), 'page': int(pg),
                'pagecount': 9999, 'limit': 30, 'total': 999999}

    def playerContent(self, flag, id, vipFlags):
        try:
            if id.startswith('http'):
                return {'parse': 0, 'playUrl': id,
                        'header': json.dumps({'User-Agent': UA})}
        except Exception:
            pass
        return {'parse': 0, 'playUrl': str(id), 'header': json.dumps({'User-Agent': UA})}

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
