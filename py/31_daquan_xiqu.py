#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""大全[戏曲] TVBox/影视仓 py 源 —— 移植自 catvod csp_Xiqu (道然 fly.daoran.tv API)。

分类/详情/搜索/分集/播放全链路实测可用，返回 m3u8 直链（1080P）。
用法：影视仓添加订阅，api 指向本文件 URL，type=3。
"""
# ==================== 本站内置精修源 ====================
# 归属：本项目内置成品源，非外链引用。源文件 mypy/my35d4803047.py，
#       静态地址 /my/my35d4803047.py?sharecode=... 不变，订阅端刷新即生效。
# 站点/名称：戏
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
    IMG = "http://ottphoto.daoran.tv/HD/"
    DEFAULT_IMG = ("https://img0.baidu.com/it/u=4079405848,3806507810"
                   "&fm=253&fmt=auto&app=138&f=JPEG?w=500&h=750")
    HEADERS = {
        "Content-Type": "application/json; charset=UTF-8",
        "User-Agent": "okhttp/3.12.10",
        "Connection": "Keep-Alive",
        "md5": "SkvyrWqK9QHTdCT12Rhxunjx+WwMTe9y4KwgeASFDhbYabRSPskR0Q==",
        "Cookie": "JSESSIONID=41ABA76E6D45A44D6419B3F26A0851ED",
    }
    COMMON = {
        "userId": "d4b29595b6fe764e09078a0dad7352ff",
        "nodeCode": "001000",
        "project": "lyhxcx",
    }
    # homeContent 内置分类（原始 jar 中 csp_Xiqu 硬编码，type_id -> type_name）
    CATEGORIES = [
        ("yuju", "豫剧"), ("quju", "曲剧"), ("yued", "越调"), ("tkdq", "太康道情"),
        ("hndgs", "河南大鼓书"), ("hnqs", "河南琴书"), ("hnzz", "坠子"), ("pingshu", "评书"),
        ("jzyg", "宛梆"), ("huaju", "话剧"), ("pyx", "皮影戏"), ("hmx", "黄梅戏"),
        ("yueju", "越剧"), ("jingju", "京剧"), ("pingju", "评剧"), ("qinq", "秦腔"),
        ("hbbz", "河北梆子"), ("chaoju", "潮剧"), ("gddx", "粤剧"), ("huju", "沪剧"),
        ("ejx", "二夹弦"), ("kunqu", "昆曲"), ("huaiju", "淮剧"), ("danxian", "单弦"),
        ("xqx", "西秦戏"), ("wuju", "婺剧"), ("SDBZ", "上党梆子"), ("bzx", "白字戏"),
        ("dianju", "滇剧"), ("MZYY", "民族音乐"), ("yangju", "扬剧"), ("other", "其他"),
        ("else", "曲艺晚会"), ("ERT", "二人台"), ("blbz", "北路梆子"), ("caidiao", "彩调"),
        ("lq", "乐腔"), ("WK", "老年大学"), ("lvjv", "吕剧"), ("tjsd", "天津时调"),
        ("xq", "戏曲"), ("liuqx", "柳琴戏"), ("jydg", "京韵大鼓"), ("xj", "湘剧"),
        ("spd", "四平调"), ("qiongju", "琼剧"), ("xiju", "锡剧"), ("shaojv", "绍剧"),
        ("jddg", "京东大鼓"), ("luju", "庐剧"), ("xhdg", "西河大鼓"), ("huagx", "莆仙戏"),
        ("chuanju", "花鼓戏"), ("xiang", "川剧"), ("wb", "相声"), ("caichaxi", "晋中秧歌"),
        ("pujv", "采茶戏"), ("hj", "蒲剧"), ("minju", "汉剧"), ("jinju", "闽剧"),
        ("bjqs", "晋剧"), ("sgj", "北京琴书"), ("jiju", "山歌剧"), ("zzx", "吉剧"),
        ("gj", "正字戏"), ("chuju", "赣剧"), ("dpd", "麦田乡韾"), ("bdld", "楚剧")
    ]

    def init(self, extend=""):
        pass

    def getName(self):
        return "大全[戏曲]"

    def isVideoFormat(self, url):
        return False

    def manualVideoCheck(self):
        return False

    def getDependence(self):
        return []

    def _post(self, path, body):
        url = self.API + path
        payload = dict(body or {})
        payload.update(self.COMMON)
        data = json.dumps(payload, ensure_ascii=False).encode('utf-8')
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

    def _img(self, item):
        """按原 jar 逻辑：优先取 imgs.wh34 / wh57 / wh169，再取 img/vImg/hImg。"""
        p = ""
        if isinstance(item, dict):
            imgs = item.get('imgs') or {}
            if isinstance(imgs, str):
                try:
                    imgs = json.loads(imgs)
                except Exception:
                    imgs = {}
            for k in ('wh34', 'wh57', 'wh169'):
                if imgs.get(k):
                    p = imgs[k]
                    break
            if not p:
                for k in ('img', 'vImg', 'hImg'):
                    if item.get(k):
                        p = item[k]
                        break
        else:
            p = str(item or '')
        if not p:
            return self.DEFAULT_IMG
        if str(p).startswith('http'):
            return str(p)
        return self.IMG + str(p).lstrip('/')

    def _type_id(self, name):
        """按分类名反查 type_id（用于搜索结果 sect 过滤，兼容数字/拼音）。"""
        for tid, nm in self.CATEGORIES:
            if nm == name:
                return tid
        return name

    def _vod(self, x):
        x = x or {}
        return {
            "vod_id": str(x.get('code') or ''),
            "vod_name": str(x.get('name') or ''),
            "vod_pic": self._img(x),
            "vod_content": str(x.get('des') or x.get('subTitle') or ''),
            "vod_remarks": str(x.get('publishTime') or ''),
            "vod_year": str(x.get('publishTime') or '')[:4],
            "vod_actor": str(x.get('artistName') or x.get('artistNames') or ''),
        }

    def homeContent(self, filter=False):
        classes = [{"type_id": tid, "type_name": nm} for tid, nm in self.CATEGORIES]
        vods = []
        j = self._post('/search/album/screen', {
            "cur": "1", "free": 0, "orderby": "hot", "pageSize": 20,
            "resType": 1, "sect": self.CATEGORIES[0][0], "tagId": 0,
            "channel": "oppo", "item": "y9",
        })
        for x in (j.get('pb') or {}).get('dataList') or []:
            vods.append(self._vod(x))
        return {"class": classes, "filters": {}, "list": vods}

    def homeVideoContent(self):
        return {"list": self.homeContent(True).get('list', [])}

    def categoryContent(self, tid, pg, filter=False, extend=None):
        pg_i = max(1, int(str(pg or '1')))
        j = self._post('/search/album/screen', {
            "cur": str(pg_i), "free": 0, "orderby": "hot", "pageSize": 20,
            "resType": 1, "sect": str(tid), "tagId": 0,
            "channel": "oppo", "item": "y9",
        })
        pb = j.get('pb') or {}
        vods = [self._vod(x) for x in pb.get('dataList') or []]
        return {
            "list": vods, "page": pg_i,
            "pagecount": int(pb.get('totalPage') or 1), "limit": 20,
            "total": int(pb.get('totalCount') or len(vods)),
        }

    def detailContent(self, ids):
        aid = str(ids[0]) if ids else ''
        j = self._post('/album/res/list', {
            "albumCode": aid, "cur": "1", "pageSize": 100,
            "channel": "oppo", "item": "y9",
        })
        al = j.get('album') or {}
        eps = (j.get('pb') or {}).get('dataList') or []
        play_list = ['#'.join(
            "%s$%s" % (str(e.get('name') or ''), str(e.get('code') or ''))
            for e in eps
        )]
        vod = {
            "vod_id": aid,
            "vod_name": str(al.get('name') or ''),
            "vod_pic": self._img(al),
            "vod_content": str(al.get('des') or al.get('subTitle') or ''),
            "vod_actor": str(al.get('artistName') or al.get('artistNames') or ''),
            "vod_remarks": str(al.get('publishTime') or ''),
            "vod_year": str(al.get('publishTime') or '')[:4],
            "vod_score": str(al.get('score') or ''),
            "vod_play_from": "在线播放$$$",
            "vod_play_url": play_list[0],
        }
        return {"list": [vod]}

    def searchContent(self, key, quick=False, pg="1"):
        pg_i = max(1, int(str(pg or '1')))
        j = self._post('/search/album/list', {
            "cur": str(pg_i), "free": 0, "keyword": str(key or ''),
            "orderby": "hot", "pageSize": 200, "px": 2,
            "sect": [], "channel": "oppo", "item": "y9",
        })
        vods = [self._vod(x) for x in (j.get('pb') or {}).get('dataList') or []]
        return {"list": vods}

    def playerContent(self, flag, id, vipFlags=None):
        j = self._post('/play/get/playurl', {
            "item": "o3", "mask": 0, "px": 2, "resCode": str(id or ''),
        })
        pr = j.get('playres') or {}
        url = str(pr.get('playurl') or '')
        urls = j.get('playUrls') or []
        if not url and urls:
            first = urls[0] if isinstance(urls, list) else urls
            if isinstance(first, dict):
                url = str(first.get('hd') or first.get('playurl') or '')
            else:
                url = str(first)
        return {"parse": 0, "playUrl": url, "url": url, "header": ""}