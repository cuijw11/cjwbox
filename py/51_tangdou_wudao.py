#coding=utf-8
#!/usr/bin/python
# -*- coding: utf-8 -*-
# 💃糖豆[舞蹈] —— 逆向自 csp_AppTd (tan.apk) 的独立 py 源
# 站点/名称：💃 糖豆舞蹈
# 分类/搜索/详情/播放全部为明文 JSON，播放为 mp4 直链（高清1080p/标清720p，双线路）
# ==================== 本站内置精修源 ====================
# 归属：本项目内置成品源，非外链引用。源文件 mypy/mye84da66321.py，
#       改动直接改本文件；静态地址 /my/<本文件id>.py?sharecode=... 不变，订阅端刷新即生效。
# 站点：www.tangdou.com / api-h5.tangdou.com
# 维护要点 / 排查顺序（改之前先读）：
#   播放为 mp4 直链（1080p/720p 双线路）。历史大坑：曾把大 MP4 走服务端代理，需下载整段才返回导致首块极慢，
#      已恢复直链。排查时保持原始 CDN 直链，不要改走 /hgstream。接口变更改本文件 API 常量。
# ======================================================

import re
import sys
import json
import time
import urllib.parse
from urllib.parse import quote


# ---- requests 兼容层（部分壳不带 requests 时用标准库兜底）----
try:
    import requests as _rq
    if not hasattr(_rq, "get") or not hasattr(_rq, "Session"):
        raise ImportError("incomplete requests")
    requests = _rq
except Exception:
    import urllib.request as _uq
    import ssl as _ssl
    class _Resp:
        def __init__(self, text="", headers=None, status=200):
            self.text = text; self.content = text.encode("utf-8", "ignore")
            self.status_code = status; self.encoding = "utf-8"
            self.apparent_encoding = "utf-8"; self.headers = headers or {}
        def json(self): return json.loads(self.text)
    class _Session:
        def __init__(self): self.headers = {}
        def _do(self, url, headers=None, timeout=15, verify=True):
            h = dict(self.headers); h.update(headers or {})
            ctx = _ssl.create_default_context()
            ctx.check_hostname = False; ctx.verify_mode = _ssl.CERT_NONE
            try:
                with _uq.urlopen(_uq.Request(url, headers=h), timeout=timeout, context=ctx) as r:
                    raw = r.read(); ct = r.headers.get("Content-Type", "")
                    m = re.search(r"charset=([\w-]+)", ct, re.I); enc = m.group(1) if m else "utf-8"
                    try: txt = raw.decode(enc, "ignore")
                    except Exception: txt = raw.decode("utf-8", "ignore")
                    return _Resp(txt, dict(r.headers), r.status)
            except Exception: return _Resp("")
        def get(self, url, **kw): return self._do(url, kw.get("headers"), kw.get("timeout", 15))
        def post(self, url, **kw): return self._do(url, kw.get("headers"), kw.get("timeout", 15))
    class _Shim:
        @staticmethod
        def get(url, headers=None, timeout=15, verify=True, params=None, **kw):
            if params:
                sep = "&" if "?" in url else "?"
                url = url + sep + urllib.parse.urlencode(params)
            return _Session()._do(url, headers, timeout, verify)
        @staticmethod
        def Session(): return _Session()
    requests = _Shim()
# ---- 兼容层结束 ----

sys.path.append('..')
try:
    from base.spider import Spider as BaseSpider
except Exception:
    class BaseSpider(object):
        def init(self, extend=''): pass

API = 'https://api-h5.tangdou.com'
SITE = 'https://www.tangdou.com/'
UA = 'Mozilla/5.0 (Linux; Android 7.1.2; ASUS_I003DD) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Mobile Safari/537.36'


class Spider(BaseSpider):

    def init(self, extend=''):
        try:
            super(Spider, self).init(extend)
        except Exception:
            pass
        ms = int(time.time() * 1000)
        self.uuid = str(ms) + '_' + str(ms % 100000)
        self.header = {'Referer': SITE, 'User-Agent': UA, 'Connection': 'keep-alive'}
        # 分类：沿用 jar 内的 8 个舞蹈类目 + 年份 + 排序
        self.categories = [
            {'type_id': '0', 'type_name': '全部'},
            {'type_id': '1', 'type_name': '广场舞'},
            {'type_id': '2', 'type_name': '民族舞'},
            {'type_id': '3', 'type_name': '现代舞'},
            {'type_id': '4', 'type_name': '健身'},
            {'type_id': '5', 'type_name': '双人舞'},
            {'type_id': '6', 'type_name': '步法'},
            {'type_id': '7', 'type_name': '气球'},
            {'type_id': '8', 'type_name': '瑜伽'},
            {'type_id': '9', 'type_name': '二人转'},
        ]
        self.extends = [
            {'key': 'sort', 'name': '排序', 'value': [{'k': 'hot', 'v': '最热'}, {'k': 'rec', 'v': '推荐'}, {'k': 'new', 'v': '最新'}]},
        ]

    def getName(self):
        return '糖豆舞蹈'

    def isVideoFormat(self, url):
        return any(str(url).lower().endswith(x) for x in ('.mp4', '.m3u8', '.flv'))

    def manualVideoCheck(self):
        return False

    def _get(self, url, headers=None, timeout=20):
        h = dict(self.header)
        if headers:
            h.update(headers)
        try:
            r = requests.get(url, headers=h, timeout=timeout, verify=False)
            txt = r.text
            if not txt and getattr(r, 'content', None):
                txt = r.content.decode('utf-8', 'ignore')
            return txt
        except Exception:
            return ''

    def _json(self, url, headers=None):
        txt = self._get(url, headers)
        if not txt:
            return None
        try:
            return json.loads(txt)
        except Exception:
            return None

    def _parse_items(self, data):
        result = []
        if not data:
            return result
        for it in data:
            try:
                vid = str(it.get('vid', ''))
                if not vid:
                    continue
                title = it.get('title', '') or it.get('name', '')
                pic = it.get('cover', '') or it.get('img', '')
                if pic.startswith('//'):
                    pic = 'https:' + pic
                elif pic and not pic.startswith('http'):
                    pic = 'https://bimg.tangdou.com' + (pic if pic.startswith('/') else '/' + pic)
                result.append({
                    'vod_id': vid,
                    'vod_name': title,
                    'vod_pic': pic,
                    'vod_remarks': (str(it.get('duration', '')) + '秒') if it.get('duration') else '',
                })
            except Exception:
                continue
        return result

    def homeContent(self, filter=False):
        out = {'class': self.categories, 'list': []}
        if filter:
            out['filters'] = {'1': self.extends, '2': self.extends, '3': self.extends,
                              '4': self.extends, '5': self.extends, '6': self.extends,
                              '7': self.extends, '8': self.extends, '9': self.extends}
        url = API + '/mtangdou/home/feed?page=1&num=20&uuid=' + self.uuid
        j = self._json(url)
        if j:
            out['list'] = self._parse_items(j.get('data'))
        return out

    def homeVideoContent(self):
        url = API + '/mtangdou/home/feed?page=1&num=20&uuid=' + self.uuid
        j = self._json(url)
        return {'list': self._parse_items(j.get('data')) if j else []}

    def categoryContent(self, tid, pg, filter, extend):
        page = 1
        try:
            page = max(1, int(pg))
        except Exception:
            page = 1
        url = API + '/mtangdou/home/feed?page=%d&num=30&uuid=%s' % (page, self.uuid)
        if str(tid) != '0':
            url += '&type=' + quote(str(tid))
        if isinstance(extend, dict):
            sort = extend.get('sort', '')
            if sort == 'hot':
                url += '&sort=hot'
            elif sort == 'rec':
                url += '&sort=rec'
        j = self._json(url)
        items = self._parse_items(j.get('data')) if j else []
        return {'list': items, 'page': page, 'pagecount': 9999, 'limit': 30, 'total': len(items)}

    def detailContent(self, ids):
        if not ids:
            return {'list': []}
        vid = str(ids[0])
        out = {
            'vod_id': vid, 'vod_name': vid, 'vod_pic': '',
            'vod_content': '广场舞不只是简单的健身活动，更是当代中国一个独特的文化现象。它根植于普通人的生活，承载着许多人的健康追求和社交归属感。',
            'vod_play_from': '', 'vod_play_url': '',
        }
        # 元信息
        j = self._json(API + '/sample/share/main?vid=' + quote(vid))
        if j:
            d = j.get('data') or {}
            out['vod_name'] = d.get('title') or d.get('name') or vid
            pic = d.get('pic', '')
            if pic.startswith('//'):
                pic = 'https:' + pic
            out['vod_pic'] = pic
            if d.get('user_name'):
                out['vod_actor'] = d['user_name']
        # 播放地址
        ts = int(time.time() * 1000)
        ph = {'Host': 'aa.tangdou.com:12308'}
        purl = (API + '/tv_api.php?mod=tv&ac=mp4&uuid=' + self.uuid +
                '&version=7.1.2&client=3&channel_id=16&&time=' + str(ts) + '&vid=' + quote(vid))
        pj = self._json(purl, ph)
        flags, urls = [], []
        if pj:
            datas = pj.get('datas') or {}
            for key, label in (('hd', '高清'), ('sd', '标清')):
                arr = datas.get(key) or []
                lines = []
                for i, node in enumerate(arr):
                    u = node.get('url', '') if isinstance(node, dict) else str(node)
                    if u:
                        lines.append('线路%d$%s' % (i + 1, u))
                if lines:
                    flags.append(label)
                    urls.append('#'.join(lines))
        if flags:
            out['vod_play_from'] = '$$$'.join(flags)
            out['vod_play_url'] = '$$$'.join(urls)
        return {'list': [out]}

    def searchContent(self, key, quick, pg='1'):
        page = 1
        try:
            page = max(1, int(pg))
        except Exception:
            page = 1
        kw = str(key).strip()
        url = (API + '/mtangdou/search?word=' + quote(kw) +
               '&page=%d&num=30&uuid=%s' % (page, self.uuid))
        j = self._json(url)
        if j and j.get('data'):
            return {'list': self._parse_items(j.get('data'))}
        # 官方 search 接口已失效时，拉取多页 feed 本地过滤兜底
        result = []
        try:
            from concurrent.futures import ThreadPoolExecutor
            pages = list(range(1, 11))
            def fetch(p):
                u = API + '/mtangdou/home/feed?page=%d&num=30&uuid=%s' % (p, self.uuid)
                jj = self._json(u)
                return (jj.get('data') or []) if jj else []
            with ThreadPoolExecutor(max_workers=6) as ex:
                for arr in ex.map(fetch, pages):
                    for it in arr:
                        blob = str(it.get('title', '')) + str(it.get('name', '')) + ' '.join(
                            str(t.get('text', '')) for t in (it.get('tags') or []))
                        if kw and kw.lower() in blob.lower():
                            result.extend(self._parse_items([it]))
        except Exception:
            pass
        return {'list': result}

    def playerContent(self, flag, id, vipFlags):
        return {
            'parse': 0,
            'playUrl': '',
            'url': id,
            'header': {'Referer': SITE, 'User-Agent': UA},
        }

    def localProxy(self, param):
        return None
