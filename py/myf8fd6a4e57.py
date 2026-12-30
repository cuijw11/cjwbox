# -*- coding: utf-8 -*-
# 🐰兔小贝2 —— 逆向自 csp_XYQHiker 规则（作者：香雅情）的独立 py 源
# 站点/名称：🐰 兔小贝2
# 分类：/subject/{cateId} 专题页（共47个专题，每个专题视频全在一页）
# 搜索：/search/{wd}   播放：详情页 <mip-search-video video-src="...mp4"> 直链
# 与「兔小贝」区别：本版用 subject 专题分类（原创儿歌/睡前儿歌/三字经/十万个为什么…），
# 分类走 HTML 解析而非 JSONP。
# ==================== 本站内置精修源 ====================
# 归属：本项目内置成品源，非外链引用。源文件 mypy/myf8fd6a4e57.py，
#       静态地址 /my/myf8fd6a4e57.py?sharecode=... 不变，订阅端刷新即生效。
# 站点：-*- coding: utf-8 -*- ｜ 名称：🐰 兔小贝2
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

# 47 个专题分类：名称 & 对应 subject id（来自 XYQHiker 配置的 分类名称 / 替换词）
CATEGORIES = [
    ('17', '兔小贝原创儿歌'), ('16', '睡前儿歌'), ('1', 'Everybody动起来'), ('2', '爸爸妈妈小时候的儿歌'),
    ('3', '宝宝吃饭香'), ('4', '乖宝宝不哭闹'), ('5', '好宝宝爱上学'), ('6', '欢快儿歌'),
    ('9', '经典儿歌'), ('10', '快乐的节日'), ('11', '快乐的童年'), ('12', '流行儿歌'),
    ('13', '美丽四季'), ('14', '男孩最爱'), ('15', '女孩最爱'), ('19', '我爱爸爸妈妈'),
    ('20', '我的动物朋友'), ('21', '我的祖国和我'), ('22', '舞蹈音乐'), ('23', '英文儿歌'),
    ('24', '粤语儿歌'), ('25', '早教好习惯'), ('56', '放暑假啦'), ('57', '我能照顾好自己'),
    ('58', '画一个梦'), ('59', '哆啦A梦的神奇口袋'), ('60', '你是我的小天使'), ('61', '最动听的笑声'),
    ('62', '许个愿吧'), ('63', '阳光下的我们'), ('89', '智慧成语故事'), ('90', '名人成语故事'),
    ('88', '励志成语故事'), ('87', '神话成语故事'), ('39', '古诗启蒙'), ('43', '三字经'),
    ('46', '弟子规'), ('48', '千字文'), ('54', '十万个为什么'), ('55', '神奇的大自然'),
    ('50', '英语宝典'), ('51', '数学课堂'), ('53', '动物奇缘'), ('84', '安全教育'),
]

class Spider(Spider):
    def getName(self):
        return '兔小贝2'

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

    def homeContent(self, filter):
        classes = [{'type_id': tid, 'type_name': name} for tid, name in CATEGORIES]
        # 首页必须带内容，否则 TVBox 显示「找不到数据」：预取第一个专题填充首页
        items = []
        try:
            items = (self.categoryContent(CATEGORIES[0][0], 1, {}, {}) or {}).get('list', [])
        except Exception:
            pass
        return {'class': classes, 'filters': {}, 'list': items}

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

    def categoryContent(self, tid, pg, filter, extend):
        url = BASE + '/subject/' + str(tid)
        html = self.fetch(url)
        items = self._parse_items(html, BASE)
        # subject 专题视频全在一页，pg>1 直接返回空
        if pg > 1: items = []
        return {'list': items, 'page': 1, 'pagecount': 1, 'limit': len(items) or 40, 'total': len(items)}

    def detailContent(self, ids):
        vid = ids[0] if isinstance(ids, list) else ids
        url = BASE + '/play/' + str(vid)
        html = self.fetch(url)
        title = ''
        m = re.search(r'<h1[^>]*>(.*?)</h1>', html, re.S)
        if m: title = re.sub(r'<[^>]+>', '', m.group(1)).strip()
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
            'vod_content': '兔小贝2 · ' + (title or ''),
            'vod_play_from': '兔小贝2',
            'vod_play_url': (title or '正片') + '$' + play_url
        }
        return {'list': [vod]}

    def searchContent(self, key, quick=False, pg=1):
        url = BASE + '/search/' + quote(str(key))
        html = self.fetch(url)
        return {'list': self._parse_items(html, BASE), 'page': pg, 'pagecount': 1, 'limit': 40, 'total': 9999}

    def playerContent(self, flag, id, vipFlags):
        return {'parse': 0, 'playUrl': '', 'url': id, 'header': {'User-Agent': UA_MOBILE, 'Referer': BASE + '/'}}

    def localProxy(self, param):
        return [200, 'text/plain', 'ok']

if __name__ == '__main__':
    Spider().run()
