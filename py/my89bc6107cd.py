# -*- coding: utf-8 -*-
# TVBox / 影视仓 py 源 —— 采集协议站（苹果CMS provide/vod）自动生成
# 由「TVBox解密工具 · 源生成」生成，接口为标准采集协议，通常开箱即用
# 站点接口: https://mujiziyuan00.com/api.php/provide/vod/
# 日期: 2026-12-02
# ==================== 本站内置精修源 ====================
# 归属：本项目内置成品源，非外链引用。源文件 mypy/my89bc6107cd.py，
#       静态地址 /my/my89bc6107cd.py?sharecode=... 不变，订阅端刷新即生效。
# 站点/名称：母鸡影院
# 维护：坏了先取静态地址确认源码完整，再按本文件 home/category/detail/play 对应接口排查；
#       改完 python3 -m py_compile 校验语法，经 /my/ 静态地址即时生效（改文件无需重启）。
# ======================================================

import re, json, sys
import urllib.parse
from urllib.parse import quote
sys.path.append('..')
from base.spider import Spider
# ---- requests 兼容层（无 requests 时用标准库兜底）----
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
            self.apparent_encoding = "utf-8"
            self.headers = headers or {}
        def json(self):
            return json.loads(self.text)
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
        def get(self, url, **kw): return self._do(url, kw.get("headers"), kw.get("timeout", 15), kw.get("verify", True))
        def post(self, url, **kw): return self._do(url, kw.get("headers"), kw.get("timeout", 15), kw.get("verify", True))
    class _RequestsShim:
        @staticmethod
        def get(url, headers=None, timeout=15, verify=True, params=None, **kw):
            if params:
                sep = "&" if "?" in url else "?"
                url = url + sep + urllib.parse.urlencode(params)
            return _Session()._do(url, headers, timeout, verify)
        @staticmethod
        def Session(): return _Session()
    requests = _RequestsShim()
# ---- 兼容层结束 ----
# ===== 分类自定义（想自己排列/去掉分类，只改下面两行）=====
# 顺序：按下面的顺序显示，可填分类名或 type_id 数字；没写到的自动排后面；留空 [] = 用接口默认顺序
CLASS_ORDER = []
# 隐藏：不想显示的分类名写这里，如 ["伦理片", "预告片"]；留空 [] = 全部显示
CLASS_HIDE = []
def _apply_class(classes):
    try:
        if CLASS_HIDE:
            classes = [c for c in classes if str(c.get("type_name", "")) not in [str(x) for x in CLASS_HIDE]]
        if CLASS_ORDER:
            order = [str(x) for x in CLASS_ORDER]
            def _rank(c):
                n, i = str(c.get("type_name", "")), str(c.get("type_id", ""))
                for k, w in enumerate(order):
                    if w == n or w == i:
                        return k
                return len(order)
            classes = sorted(classes, key=_rank)
        return classes
    except Exception:
        return classes
# ===== 分类自定义结束 =====


class Spider(Spider):
    def getName(self):
        return "mujiziyuan00.com"

    def init(self, extend=""):
        self.api = "https://mujiziyuan00.com/api.php/provide/vod/"
        self.ua = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"

    def fetch(self, url, timeout=15):
        try:
            r = requests.get(url, headers={'User-Agent': self.ua}, timeout=timeout, verify=False)
            r.encoding = 'utf-8'
            return r.text
        except Exception:
            return ""

    def get_json(self, query):
        txt = self.fetch(self.api + '?' + query)
        try:
            return json.loads(txt)
        except Exception:
            try:
                return json.loads(txt[txt.find('{'):txt.rfind('}') + 1])
            except Exception:
                return {}

    def buildvod(self, v):
        vod = {
            'vod_id': str(v.get('vod_id', '')),
            'vod_name': v.get('vod_name', ''),
            'vod_pic': v.get('vod_pic', ''),
            'vod_remarks': v.get('vod_remarks', ''),
            'vod_year': v.get('vod_year', ''),
            'vod_area': v.get('vod_area', ''),
            'vod_actor': v.get('vod_actor', ''),
            'vod_director': v.get('vod_director', ''),
            'vod_content': re.sub(r'<[^>]+>', '', v.get('vod_content', '') or ''),
        }
        froms = str(v.get('vod_play_from', '') or '').split('$$$')
        plays = str(v.get('vod_play_url', '') or '').split('$$$')
        pf, pu = [], []
        for i, f in enumerate(froms):
            if not f:
                continue
            pf.append(f)
            pu.append(plays[i] if i < len(plays) else '')
        if pf:
            vod['vod_play_from'] = '$$$'.join(pf)
            vod['vod_play_url'] = '$$$'.join(pu)
        return {k: val for k, val in vod.items() if val not in ('', None)}

    def homeContent(self, filter):
        data = self.get_json('ac=list')
        classes = [{'type_id': '1', 'type_name': '电影'}, {'type_id': '2', 'type_name': '电视剧'}, {'type_id': '3', 'type_name': '综艺'}, {'type_id': '4', 'type_name': '动漫'}, {'type_id': '6', 'type_name': '动作'}, {'type_id': '23', 'type_name': '悬疑'}, {'type_id': '7', 'type_name': '喜剧'}, {'type_id': '8', 'type_name': '爱情'}, {'type_id': '9', 'type_name': '科幻'}, {'type_id': '10', 'type_name': '恐怖'}, {'type_id': '11', 'type_name': '剧情'}, {'type_id': '12', 'type_name': '战争'}, {'type_id': '20', 'type_name': '灾难'}, {'type_id': '39', 'type_name': '动画'}, {'type_id': '13', 'type_name': '陆剧'}, {'type_id': '14', 'type_name': '美剧'}, {'type_id': '15', 'type_name': '韩剧'}, {'type_id': '16', 'type_name': '日剧'}, {'type_id': '5', 'type_name': '短剧'}, {'type_id': '17', 'type_name': '港剧'}, {'type_id': '18', 'type_name': '台剧'}, {'type_id': '19', 'type_name': '泰剧'}, {'type_id': '25', 'type_name': '国综'}, {'type_id': '60', 'type_name': '台综'}, {'type_id': '26', 'type_name': '韩综'}, {'type_id': '27', 'type_name': '港综'}, {'type_id': '28', 'type_name': '美综'}, {'type_id': '55', 'type_name': '日综'}, {'type_id': '29', 'type_name': '国创'}, {'type_id': '30', 'type_name': '日漫'}, {'type_id': '61', 'type_name': '儿童'}, {'type_id': '31', 'type_name': '韩漫'}, {'type_id': '44', 'type_name': '美漫'}, {'type_id': '62', 'type_name': '古装仙侠'}, {'type_id': '63', 'type_name': '年代穿越'}, {'type_id': '64', 'type_name': '脑洞悬疑'}, {'type_id': '69', 'type_name': '现代都市'}]
        return {'class': _apply_class(classes)}

    def homeVideoContent(self):
        data = self.get_json('ac=detail&pg=1')
        return {'list': [self.buildvod(v) for v in data.get('list', [])]}

    def categoryContent(self, tid, pg, filter, extend):
        q = 'ac=detail&pg=' + str(pg)
        if str(tid) not in ('0', '', 'None'):
            q += '&t=' + str(tid)
        data = self.get_json(q)
        page = int(data.get('page', pg)) if str(data.get('page', '')).isdigit() else int(pg)
        pc = int(data.get('pagecount', 1)) if str(data.get('pagecount', '')).isdigit() else 1
        total = int(data.get('total', 0)) if str(data.get('total', '')).isdigit() else 0
        return {'list': [self.buildvod(v) for v in data.get('list', [])],
                'page': page, 'pagecount': pc, 'limit': 20, 'total': total, 'parse': 0}

    def detailContent(self, did):
        ids = did[0] if isinstance(did, (list, tuple)) else did
        data = self.get_json('ac=detail&ids=' + str(ids))
        result = []
        for v in data.get('list', []):
            vod = self.buildvod(v)
            vod['vod_id'] = str(ids)
            result.append(vod)
        return {'list': result}

    def searchContent(self, key, quick, pg='1'):
        data = self.get_json('ac=detail&wd=' + quote(str(key)) + '&pg=' + str(pg))
        pc = int(data.get('pagecount', 1)) if str(data.get('pagecount', '')).isdigit() else 1
        return {'list': [self.buildvod(v) for v in data.get('list', [])],
                'page': int(pg) if str(pg).isdigit() else 1,
                'pagecount': pc, 'limit': 20, 'total': 9999}

    def playerContent(self, flag, id, vipFlags):
        return {'parse': 0, 'playUrl': '', 'url': id, 'header': {'User-Agent': self.ua}}

    def localProxy(self, param):
        return [200, 'text/plain', 'ok']

    def isVideoFormat(self, url):
        return bool(re.search(r'\.(m3u8|mp4|mkv|avi|rmvb)(\?|$)', str(url), re.I))

    def manualVideoCheck(self):
        return False

    def destroy(self):
        pass