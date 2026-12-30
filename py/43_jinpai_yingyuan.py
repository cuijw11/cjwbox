# -*- coding: utf-8 -*-
# mw-movie 通用模板 · 完整 API 档
# 逆向自文才影视 / 借影师：接口族 /api/mw-movie/anonymous/，签名 sha1(md5(参数&key=&t=))
# 分类/首页/详情/搜索/播放全部走 JSON API，与"金牌档"的网页路由+正则互补。
# 生成时间：2026-12-02

# ==================== 本站内置精修源 ====================
# 归属：本项目内置成品源，非外链引用。源文件 mypy/mycfd90dbd5e.py，
#       静态地址 /my/mycfd90dbd5e.py?sharecode=... 不变，订阅端刷新即生效。
# 站点/名称：金牌影院
# 维护：坏了先取静态地址确认源码完整，再按本文件 home/category/detail/play 对应接口排查；
#       改完 python3 -m py_compile 校验语法，经 /my/ 静态地址即时生效（改文件无需重启）。
# ======================================================

import sys
import hashlib
import time
import uuid
import json
import re
import threading
import requests
try:
    import requests as _rq
    if not hasattr(_rq, "get") or not hasattr(_rq, "Session"):
        raise ImportError("incomplete requests")
    requests = _rq
    try:
        _orig_get = requests.get
        def _get_nv(*a, **kw):
            kw.setdefault("verify", False)
            return _orig_get(*a, **kw)
        requests.get = _get_nv
    except Exception:
        pass
except Exception:
    import urllib.request as _uq
    import urllib.parse as _up
    import ssl as _ssl
    class RequestException(Exception):
        pass
    class _Resp:
        def __init__(self, text="", headers=None, status=200):
            self.text = text
            self.content = text.encode("utf-8", "ignore")
            self.status_code = status
            self.encoding = "utf-8"
            self.apparent_encoding = "utf-8"
            self.headers = headers or {}
        def json(self):
            return json.loads(self.text)
    class _RequestsShim:
        RequestException = RequestException
        @staticmethod
        def get(url, headers=None, timeout=15, verify=True, params=None, **kw):
            if params:
                sep = "&" if "?" in url else "?"
                url = url + sep + _up.urlencode(params)
            ctx = _ssl.create_default_context()
            ctx.check_hostname = False
            ctx.verify_mode = _ssl.CERT_NONE
            try:
                with _uq.urlopen(_uq.Request(url, headers=headers or {}), timeout=timeout, context=ctx) as r:
                    raw = r.read()
                    ct = r.headers.get("Content-Type", "")
                    m = re.search(r"charset=([\w-]+)", ct, re.I)
                    enc = m.group(1) if m else "utf-8"
                    try:
                        txt = raw.decode(enc, "ignore")
                    except Exception:
                        txt = raw.decode("utf-8", "ignore")
                    return _Resp(txt, dict(r.headers), r.status)
            except Exception:
                return _Resp("")
    requests = _RequestsShim()
sys.path.append('..')
from base.spider import Spider




class Spider(Spider):
    def getName(self):
        return "金牌影院"

    def init(self, extend=""):
        self.host = 'https://www.x8kb9k8.com'.rstrip('/')
        self.key = 'cb808529bae6b6be45ecfab29a4889bc'
        self.ua = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                   "(KHTML, like Gecko) Chrome/126.0.6478.61 Safari/537.36")
        # 支持 extend 里传多域名（逗号分隔）自动选最快，覆盖模板内置域名
        try:
            if extend:
                ext = json.loads(extend) if isinstance(extend, str) else extend
                site = ext.get('site') if isinstance(ext, dict) else None
                if site:
                    self.host = self.host_late(site)
        except Exception:
            pass

    def getDependence(self):
        return []

    def isVideoFormat(self, url):
        return False

    def manualVideoCheck(self):
        return False

    def destroy(self):
        pass

    # ---------- 网络 ----------
    def fetch(self, url, headers=None):
        return requests.get(url, headers=headers or self.getheaders(), timeout=15)

    def md5(self, s):
        return hashlib.md5(s.encode('utf-8')).hexdigest()

    def js(self, param):
        return '&'.join('%s=%s' % (k, v) for k, v in param.items())

    def getheaders(self, param=None):
        if param is None:
            param = {}
        param = dict(param)
        t = str(int(time.time() * 1000))
        param['key'] = self.key
        param['t'] = t
        sign = hashlib.sha1(self.md5(self.js(param)).encode('utf-8')).hexdigest()
        return {
            'User-Agent': self.ua,
            'Accept': 'application/json, text/plain, */*',
            'sign': sign,
            't': t,
            'deviceid': str(uuid.uuid4())
        }

    def host_late(self, url_list):
        if isinstance(url_list, str):
            urls = [u.strip() for u in url_list.split(',') if u.strip()]
        else:
            urls = [u for u in url_list if u]
        if len(urls) <= 1:
            return urls[0] if urls else self.host
        results = {}
        threads = []
        def test_host(url):
            try:
                st = time.time()
                requests.get(url, timeout=1.0)
                results[url] = (time.time() - st) * 1000
            except Exception:
                results[url] = float('inf')
        for url in urls:
            th = threading.Thread(target=test_host, args=(url,))
            threads.append(th)
            th.start()
        for th in threads:
            th.join()
        try:
            return min(results.items(), key=lambda x: x[1])[0]
        except Exception:
            return urls[0]

    # ---------- 数据字段转换（驼峰/ vod/type 前缀 → 下划线）----------
    def convert_field_name(self, field):
        field = field.lower()
        if field.startswith('vod') and len(field) > 3:
            field = field.replace('vod', 'vod_', 1)
        if field.startswith('type') and len(field) > 4:
            field = field.replace('type', 'type_', 1)
        return field

    def getvod(self, array):
        return [{self.convert_field_name(k): v for k, v in item.items()} for item in array]

    # ---------- 首页分类 + 筛选 ----------
    def homeContent(self, filter):
        try:
            cdata = self.fetch(self.host + '/api/mw-movie/anonymous/get/filer/type').json()
            fdata = self.fetch(self.host + '/api/mw-movie/anonymous/v1/get/filer/list').json()
            classes = []
            for k in cdata.get('data', []):
                classes.append({'type_name': k['typeName'], 'type_id': str(k['typeId'])})
            sort_values = [{"n": "最近更新", "v": "2"},
                           {"n": "人气高低", "v": "3"},
                           {"n": "评分高低", "v": "4"}]
            filters = {}
            for tid, d in (fdata.get('data') or {}).items():
                cur = list(sort_values)
                if str(tid) == '1' and cur:
                    cur = cur[1:]
                filters[str(tid)] = [
                    {"key": "type", "name": "类型",
                     "value": [{"n": i["itemText"], "v": i["itemValue"]} for i in d.get("typeList", [])]},
                    *([{"key": "v_class", "name": "剧情",
                        "value": [{"n": i["itemText"], "v": i["itemText"]} for i in d["plotList"]]}]
                      if d.get("plotList") else []),
                    {"key": "area", "name": "地区",
                     "value": [{"n": i["itemText"], "v": i["itemText"]} for i in d.get("districtList", [])]},
                    {"key": "year", "name": "年份",
                     "value": [{"n": i["itemText"], "v": i["itemText"]} for i in d.get("yearList", [])]},
                    {"key": "lang", "name": "语言",
                     "value": [{"n": i["itemText"], "v": i["itemText"]} for i in d.get("languageList", [])]},
                    {"key": "sort", "name": "排序", "value": cur}
                ]
            return {'class': classes, 'filters': filters}
        except Exception:
            return {'class': [
                {'type_id': '1', 'type_name': '电影'},
                {'type_id': '2', 'type_name': '电视剧'},
                {'type_id': '3', 'type_name': '综艺'},
                {'type_id': '4', 'type_name': '动漫'}
            ], 'filters': {}}

    def homeVideoContent(self):
        try:
            data1 = self.fetch(self.host + '/api/mw-movie/anonymous/v1/home/all/list').json()
            data2 = self.fetch(self.host + '/api/mw-movie/anonymous/home/hotSearch').json()
            data = []
            for i in (data1.get('data') or {}).values():
                data.extend(i.get('list', []))
            data.extend(data2.get('data', []))
            return {'list': self.getvod(data)}
        except Exception:
            return {'list': []}

    # ---------- 分类列表 ----------
    def categoryContent(self, tid, pg, filter, extend):
        params = {
            "area": extend.get('area', ''),
            "filterStatus": "1",
            "lang": extend.get('lang', ''),
            "pageNum": pg,
            "pageSize": "30",
            "sort": extend.get('sort', '1'),
            "sortBy": "1",
            "type": extend.get('type', ''),
            "type1": tid,
            "v_class": extend.get('v_class', ''),
            "year": extend.get('year', '')
        }
        try:
            data = self.fetch(self.host + '/api/mw-movie/anonymous/video/list?' + self.js(params),
                              headers=self.getheaders(params)).json()
            return {
                'list': self.getvod(data['data']['list']),
                'page': pg, 'pagecount': 9999, 'limit': 90, 'total': 999999
            }
        except Exception:
            return {'list': [], 'page': pg, 'pagecount': 0, 'limit': 0, 'total': 0}

    # ---------- 详情 ----------
    def detailContent(self, ids):
        vid = ids[0]
        try:
            data = self.fetch(self.host + '/api/mw-movie/anonymous/video/detail?id=' + vid,
                              headers=self.getheaders({'id': vid})).json()
            vod = self.getvod([data['data']])[0]
            vod['vod_play_from'] = '金牌影院'
            eps = vod.get('episodelist', [])
            vod['vod_play_url'] = '#'.join(
                ('%s$%s@@%s' % (i['name'] if len(eps) > 1 else vod.get('vod_name', ''), vid, i['nid']))
                for i in eps
            )
            vod.pop('episodelist', None)
            return {'list': [vod]}
        except Exception:
            return {'list': []}

    # ---------- 搜索 ----------
    def searchContent(self, key, quick, pg="1"):
        params = {"keyword": key, "pageNum": pg, "pageSize": "8", "sourceCode": "1"}
        try:
            data = self.fetch(self.host + '/api/mw-movie/anonymous/video/searchByWord?' + self.js(params),
                              headers=self.getheaders(params)).json()
            return {'list': self.getvod(data['data']['result']['list']), 'page': pg}
        except Exception:
            return {'list': [], 'page': pg}

    # ---------- 播放地址 ----------
    def playerContent(self, flag, pid, vipFlags):
        header = {
            'User-Agent': self.ua,
            'Origin': self.host,
            'Referer': self.host + '/'
        }
        try:
            ids = pid.split('@@')
            pdata = self.fetch(
                self.host + '/api/mw-movie/anonymous/v2/video/episode/url?clientType=1&id=%s&nid=%s' % (ids[0], ids[1]),
                headers=self.getheaders({'clientType': '1', 'id': ids[0], 'nid': ids[1]})
            ).json()
            vlist = []
            for i in pdata['data']['list']:
                vlist.extend([i['resolutionName'], i['url']])
            return {'parse': 0, 'url': vlist, 'header': header}
        except Exception:
            return {'parse': 0, 'url': '', 'header': header}

    def localProxy(self, param):
        pass
