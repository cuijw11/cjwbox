# -*- coding: utf-8 -*-
# ==================== 本站内置精修源 ====================
# 归属：本项目内置成品源，非外链引用。源文件 mypy/my5c1a7d93f2.py，
#       静态地址 /my/my5c1a7d93f2.py?sharecode=... 不变，订阅端刷新即生效。
# 站点/名称：热播影视
# 维护：坏了先取静态地址确认源码完整，再按本文件 home/category/detail/play 对应接口排查；
#       改完 python3 -m py_compile 校验语法，经 /my/ 静态地址即时生效（改文件无需重启）。
# ======================================================

import re, sys, json, time, hashlib
import urllib.parse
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

# 热播影视 (csp_AppRJ) —— MD5 签名 + 明文 JSON，POST
HOST = 'http://v.rbotv.cn'
KEY = '7gp0bnd2sr85ydii2j32pcypscoc4w6c7g5spl'
UA = 'okhttp-okgo/jeasonlzy'


class Spider(A):
    def __init__(self):
        super(Spider, self).__init__()
        self.name = '热播影视'
        self.host = HOST

    def getName(self):
        return self.name

    def init(self, extend=''):
        pass

    def _post(self, path, params):
        import requests
        ts = str(int(time.time()))
        d = dict(params or {})
        d['timestamp'] = ts
        d['sign'] = hashlib.md5((KEY + ts).encode('utf-8')).hexdigest()
        try:
            r = requests.post(self.host + path, data=d,
                              headers={'User-Agent': UA}, timeout=12)
            return r.json()
        except Exception:
            return {}

    def homeContent(self, filter):
        d = self._post('/v3/type/top_type', {})
        data = d.get('data') or {}
        classes, filters = [], {}
        for t in (data.get('list') or []):
            tid = str(t.get('type_id', ''))
            tn = t.get('type_name', '')
            if not tn:
                continue
            classes.append({'type_id': tid, 'type_name': tn})
            f = []
            if t.get('extend') and len(t['extend']) > 1:
                f.append({'key': 'class', 'name': '类型',
                          'value': [{'n': x, 'v': x} for x in t['extend']]})
            if t.get('area') and len(t['area']) > 1:
                f.append({'key': 'area', 'name': '地区',
                          'value': [{'n': x, 'v': x} for x in t['area']]})
            if t.get('year') and len(t['year']) > 1:
                f.append({'key': 'year', 'name': '年份',
                          'value': [{'n': x, 'v': x} for x in t['year']]})
            filters[tid] = f
        return {'class': classes, 'filters': filters}

    def homeVideoContent(self):
        return {'list': []}

    def _parse(self, items):
        out = []
        for v in (items or []):
            out.append({
                'vod_id': str(v.get('vod_id', '')),
                'vod_name': v.get('vod_name', ''),
                'vod_pic': v.get('vod_pic') or v.get('vod_pic_thumb', ''),
                'vod_remarks': v.get('vod_remarks', ''),
            })
        return out

    def categoryContent(self, tid, pg, filter, extend):
        params = {'type_id': tid, 'page': pg, 'limit': 12}
        for k in ('class', 'area', 'year', 'lang'):
            if extend.get(k):
                params[k] = extend[k]
        d = self._post('/v3/home/type_search', params)
        lst = (d.get('data') or {}).get('list') or []
        return {'list': self._parse(lst), 'page': int(pg),
                'pagecount': 9999, 'limit': 30, 'total': 999999}

    def detailContent(self, ids):
        vid = str(ids[0]).split('---')[0]
        d = self._post('/v3/home/vod_details', {'vod_id': vid})
        vod = d.get('data') or {}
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
            'vod_remarks': vod.get('vod_remarks', ''),
        }
        play_from, play_url = [], []
        for pl in (vod.get('vod_play_list') or []):
            show = pl.get('name') or pl.get('title') or '线路'
            names, urls = [], []
            for u in (pl.get('urls') or []):
                cand = u.get('url') or ''
                # 只保留原生直链，跳过加密短链/需 parse 的资源
                if not cand.startswith('http'):
                    continue
                names.append(u.get('name', '') or show)
                urls.append(cand)
            if urls:
                play_from.append(show)
                play_url.append('#'.join('{}${}'.format(n, x) for n, x in zip(names, urls)))
        if play_from:
            detail['vod_play_from'] = '$$$'.join(play_from)
            detail['vod_play_url'] = '$$$'.join(play_url)
        return {'list': [detail]}

    def searchContent(self, key, quick, pg=1):
        d = self._post('/v3/home/search', {'keyword': key, 'page': pg, 'limit': 12})
        return {'list': self._parse((d.get('data') or {}).get('list') or []),
                'page': int(pg), 'pagecount': 9999, 'limit': 30, 'total': 999999}

    def playerContent(self, flag, id, vipFlags):
        try:
            if str(id).startswith('http'):
                ref = ''
                m = re.match(r'(https?://[^/]+)', str(id))
                if m:
                    ref = m.group(1) + '/'
                h = {'User-Agent': UA}
                if ref:
                    h['Referer'] = ref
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
