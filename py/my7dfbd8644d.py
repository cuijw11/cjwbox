# -*- coding: utf-8 -*-
# 🐰兔小贝 —— 逆向自 csp_XYQHiker 规则（作者：香雅情）的独立 py 源
# 站点/名称：🐰 兔小贝
# 分类：JSONP 接口 /list/mip-data?typeId={cateId}&page={catePg}&callback=jsonp
# 搜索：/search/index?key={wd}   播放：详情页 <mip-search-video video-src="...mp4"> 直链
# 分类（兔小贝版）：儿歌/故事/国学/启蒙 四大根分类（JSONP 分页，每页30条）
# ==================== 本站内置精修源 ====================
# 归属：本项目内置成品源，非外链引用。源文件 mypy/my7dfbd8644d.py，
#       静态地址 /my/my7dfbd8644d.py?sharecode=... 不变，订阅端刷新即生效。
# 站点：-*- coding: utf-8 -*- ｜ 名称：🐰 兔小贝
# 维护：坏了先取静态地址确认源码完整，再按本文件 home/category/detail/play 对应接口排查；
#       改完 python3 -m py_compile 校验语法，经 /my/ 静态地址即时生效（改文件无需重启）。
# ======================================================

import re
import sys
import json
import urllib.parse
from urllib.parse import quote

# ---- requests 兼容层 ----
try:
    import requests as _rq
    if not hasattr(_rq, "get") or not hasattr(_rq, "Session"):
        raise ImportError("incomplete requests")
    requests = _rq
    try:
        _og = requests.get
        def _gnv(*a, **kw):
            kw.setdefault("verify", False)
            return _og(*a, **kw)
        requests.get = _gnv
    except Exception:
        pass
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
        def _do(self, url, headers=None, timeout=15):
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
    class _Shim:
        @staticmethod
        def get(url, headers=None, timeout=15, verify=True, params=None, **kw):
            if params:
                sep = "&" if "?" in url else "?"
                url = url + sep + urllib.parse.urlencode(params)
            return _Session()._do(url, headers, timeout)
        @staticmethod
        def Session(): return _Session()
    requests = _Shim()

from base.spider import Spider



UA_MOBILE = 'Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36'
BASE = 'https://www.tuxiaobei.com'

# 四大根分类（JSONP typeId）
CATEGORIES = [
    ('2', '儿歌'), ('3', '故事'), ('4', '国学'), ('25', '启蒙'),
]

class Spider(Spider):
    def getName(self):
        return '兔小贝'

    def init(self, extend=''):
        self.session = requests.Session()
        self.headers = {'User-Agent': UA_MOBILE, 'Referer': BASE + '/'}

    def fetch(self, url, headers=None, timeout=12):
        try:
            h = dict(self.headers); h.update(headers or {})
            r = self.session.get(url, headers=h, timeout=timeout)
            return r.text if hasattr(r, 'text') else ''
        except Exception:
            return ''

    # ---------- 首页/分类 ----------
    def homeContent(self, filter):
        classes = [{'type_id': tid, 'type_name': name} for tid, name in CATEGORIES]
        return {'class': classes, 'filters': {}, 'list': []}

    def categoryContent(self, tid, pg, filter, extend):
        url = BASE + '/list/mip-data?typeId=%s&page=%s&callback=jsonp' % (tid, pg)
        txt = self.fetch(url)
        items = []
        try:
            m = re.search(r'jsonp\((.*)\)\s*;?\s*$', txt, re.S)
            data = json.loads(m.group(1)) if m else {}
            rows = (data.get('data') or {}).get('items') or []
        except Exception:
            rows = []
        for it in rows:
            vid = it.get('video_id')
            if not vid: continue
            items.append({
                'vod_id': str(vid),
                'vod_name': it.get('name') or '',
                'vod_pic': it.get('image') or '',
                'vod_remarks': it.get('duration_string') or ''
            })
        return {'list': items, 'page': pg, 'pagecount': 9999, 'limit': 30, 'total': len(items)}

    # ---------- 详情 ----------
    def detailContent(self, ids):
        vid = ids[0] if isinstance(ids, list) else ids
        url = BASE + '/play/' + str(vid)
        html = self.fetch(url)
        title = ''
        m = re.search(r'<h1[^>]*>(.*?)</h1>', html, re.S)
        if m: title = re.sub(r'<[^>]+>', '', m.group(1)).strip()
        # 取 mip-search-video 的 video-src 作为播放直链
        play_url = ''
        m2 = re.search(r'video-src=["\']([^"\']+\.mp4[^"\']*)["\']', html)
        if m2: play_url = m2.group(1)
        pic = ''
        m3 = re.search(r'poster=["\']([^"\']+)["\']', html)
        if m3: pic = m3.group(1)
        vod = {
            'vod_id': str(vid),
            'vod_name': title or '兔小贝',
            'vod_pic': pic,
            'vod_content': '兔小贝 · ' + (title or ''),
            'vod_play_from': '兔小贝',
            'vod_play_url': (title or '正片') + '$' + play_url
        }
        return {'list': [vod]}

    # ---------- 搜索（通用 .items 解析）----------
    def _parse_items(self, html, prefix):
        result = []
        for block in re.findall(r'<div class="items">(.*?)(?=<div class="items">|<!--items end-->|$)', html, re.S):
            href = re.search(r'<a href="([^"]*/play/\d+)"', block)
            img = re.search(r'<mip-img[^>]*src="([^"]+)"', block)
            title = re.search(r'<p class="title">(.*?)</p>', block, re.S)
            tm = re.search(r'<span class="time">(.*?)</span>', block, re.S)
            if not href: continue
            link = href.group(1)
            if link.startswith('/'): link = prefix + link
            result.append({
                'vod_id': link.rstrip('/').split('/')[-1],
                'vod_name': re.sub(r'<[^>]+>', '', title.group(1)).strip() if title else '',
                'vod_pic': img.group(1) if img else '',
                'vod_remarks': re.sub(r'<[^>]+>', '', tm.group(1)).strip() if tm else ''
            })
        return result

    def searchContent(self, key, quick=False, pg=1):
        url = BASE + '/search/index?key=' + quote(str(key))
        html = self.fetch(url)
        return {'list': self._parse_items(html, BASE), 'page': pg, 'pagecount': 1, 'limit': 40, 'total': 9999}

    # ---------- 播放 ----------
    def playerContent(self, flag, id, vipFlags):
        return {'parse': 0, 'playUrl': '', 'url': id, 'header': {'User-Agent': UA_MOBILE, 'Referer': BASE + '/'}}

    def localProxy(self, param):
        return [200, 'text/plain', 'ok']

if __name__ == '__main__':
    Spider().run()
