#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""戏曲多多 TVBox/影视仓 py 源 —— 移植自 catvod csp_AppLY (道然 fly.daoran.tv API)
分类/详情/分集/播放全链路实测可用（m3u8 直链，1080P）。"""
# ==================== 本站内置精修源 ====================
# 归属：本项目内置成品源，非外链引用。源文件 mypy/my8a15067d18.py，
#       静态地址 /my/my8a15067d18.py?sharecode=... 不变，订阅端刷新即生效。
# 站点/名称：🌸欣赏[戏曲]
# 维护：坏了先取静态地址确认源码完整，再按本文件 home/category/detail/play 对应接口排查；
#       改完 python3 -m py_compile 校验语法，经 /my/ 静态地址即时生效（改文件无需重启）。
# ======================================================

import json
import urllib.parse
import urllib.request

try:
    from base.spider import Spider as BaseSpider
except ImportError:
    class BaseSpider:
        def fetch(self, url, headers=None):
            req = urllib.request.Request(url, headers=headers or {})
            with urllib.request.urlopen(req, timeout=15) as resp:
                data = resp.read()
            class R:
                text = data.decode('utf-8', errors='ignore')
                content = data
                status_code = getattr(resp, 'status', 200)
            return R()


class Spider(BaseSpider):
    API = "https://fly.daoran.tv/API_ROP"
    IMG = "https://ottphoto.daoran.tv/HD/"
    HEADERS = {
        "Content-Type": "application/json;charset=utf-8",
        "User-Agent": "okhttp/3.9.1",
        "md5": "SkvyrWqK9QHTdCT12Rhxunjx+WwMTe9y4KwgeASFDhbYabRSPskR0Q==",
    }
    # 分类按截图顺序固定：前 36 个（9 行 ×4）依次排列，未列出的保持 API 原顺序跟随在后
    CATEGORY_ORDER = [
        "yuju", "quju", "yued", "tkdq",
        "hndgs", "hnqs", "hnzz", "jydg",
        "jddg", "xhdg", "pyx", "pingshu",
        "xiang", "huaju", "danxian", "hmx",
        "jingju", "spd", "yueju", "pingju",
        "qinq", "hbbz", "chaoju", "gddx",
        "ejx", "huju", "kunqu", "pujv",
        "minju", "jinju", "jiju", "qiongju",
        "caichaxi", "hj", "huaiju", "pxx",
    ]

    def init(self, extend=""):
        pass

    def isVideoFormat(self, url):
        return False

    def manualVideoCheck(self):
        return False

    def _post(self, path, body):
        url = self.API + path
        data = json.dumps(body, ensure_ascii=False).encode('utf-8')
        try:
            req = urllib.request.Request(url, data=data, headers=self.HEADERS, method='POST')
            with urllib.request.urlopen(req, timeout=20) as resp:
                txt = resp.read().decode('utf-8', 'ignore')
            return json.loads(txt)
        except Exception:
            try:
                r = self.fetch(url, headers=self.HEADERS)
                return json.loads(r.text)
            except Exception:
                return {}

    def _img(self, p):
        p = str(p or '')
        if not p:
            return ''
        if p.startswith('http'):
            return p
        return self.IMG + p.lstrip('/')

    def _sects(self):
        j = self._post('/page/setinf/get', {
            "leastNum": "0", "memberId": "yszyz",
            "project": "lyhxcx", "userId": "yszyz",
        })
        return j.get('sects') or []

    def homeContent(self, filter=False):
        classes = []
        for s in self._sects():
            classes.append({"type_id": str(s.get('code') or ''), "type_name": str(s.get('name') or '')})
        # 按截图顺序固定分类，未列出的保持原顺序排在后面
        _rank = {c: i for i, c in enumerate(self.CATEGORY_ORDER)}
        classes.sort(key=lambda c: _rank.get(c['type_id'], len(self.CATEGORY_ORDER)))
        vods = []
        j = self._post('/search/album/list', {
            "cur": "1", "free": "0", "item": "o5",
            "pageSize": "20", "sect": [classes[0]['type_id']] if classes else [],
        })
        for x in (j.get('pb') or {}).get('dataList') or []:
            vods.append({
                "vod_id": str(x.get('code') or ''),
                "vod_name": str(x.get('name') or ''),
                "vod_pic": self._img(x.get('img')),
                "vod_remarks": str(x.get('publishTime') or ''),
            })
        return {"class": classes, "filters": {}, "list": vods}

    def homeVideoContent(self):
        return {"list": self.homeContent(True).get('list', [])}

    def categoryContent(self, tid, pg, filter=False, extend=None):
        pg_i = max(1, int(str(pg or '1')))
        j = self._post('/search/album/list', {
            "cur": str(pg_i), "free": "0", "item": "o5",
            "pageSize": "20", "sect": [str(tid)],
        })
        pb = j.get('pb') or {}
        vods = []
        for x in pb.get('dataList') or []:
            vods.append({
                "vod_id": str(x.get('code') or ''),
                "vod_name": str(x.get('name') or ''),
                "vod_pic": self._img(x.get('img')),
                "vod_remarks": str(x.get('publishTime') or ''),
            })
        total = int(pb.get('totalPage') or 1)
        return {"list": vods, "page": pg_i, "pagecount": total, "limit": 20, "total": int(pb.get('totalCount') or len(vods))}

    def detailContent(self, ids):
        aid = str(ids[0]) if ids else ''
        j = self._post('/album/res/list', {
            "albumCode": aid, "cur": "1", "project": "lyhxcx",
            "pageSize": 2147483647, "selectFlag": "0", "userId": "yszyz",
        })
        al = j.get('album') or {}
        eps = (j.get('pb') or {}).get('dataList') or []
        play_list = ['#'.join("%s$%s" % (str(e.get('name') or ''), str(e.get('code') or '')) for e in eps)]
        vod = {
            "vod_id": aid,
            "vod_name": str(al.get('name') or ''),
            "vod_pic": self._img(al.get('img')),
            "vod_content": str(al.get('des') or ''),
            "vod_actor": str(al.get('artistName') or ''),
            "vod_director": str(al.get('vod_director') or ''),
            "vod_remarks": str(al.get('publishTime') or ''),
            "vod_play_from": "在线播放$$$",
            "vod_play_url": play_list[0],
        }
        return {"list": [vod]}

    def searchContent(self, key, quick=False, pg="1"):
        pg_i = max(1, int(str(pg or '1')))
        j = self._post('/search/album/list', {
            "cur": str(pg_i), "free": "0", "item": "o5",
            "pageSize": "20", "keyword": str(key or ''),
        })
        vods = []
        for x in (j.get('pb') or {}).get('dataList') or []:
            vods.append({
                "vod_id": str(x.get('code') or ''),
                "vod_name": str(x.get('name') or ''),
                "vod_pic": self._img(x.get('img')),
                "vod_remarks": str(x.get('publishTime') or ''),
            })
        return {"list": vods}

    def playerContent(self, flag, id, vipFlags=None):
        j = self._post('/play/get/playurl', {
            "item": "y9", "nodeCode": "001000", "project": "lyhxcx",
            "px": "2", "resCode": str(id or ''),
            "userId": "92315ec6e58a45ba7f47fd143b3d7956",
        })
        url = str((j.get('playres') or {}).get('playurl') or '')
        return {"parse": 0, "playUrl": url, "url": url, "header": ""}
