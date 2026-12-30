# -*- coding: utf-8 -*-
"""百度短剧 —— 由 IY-CPU/IY lib/bddj.js (cat 语言) 移植的影视仓/TVBox py 源。

接口：mbd.baidu.com (list/search) + sv.baidu.com (detail/play)。
分类/详情/播放全链路实测可用；原 search 接口上游失效，已用题材过滤兜底。
"""
# ==================== 本站内置精修源 ====================
# 归属：本项目内置成品源，非外链引用。源文件 mypy/myc2a6eac73f.py，
#       静态地址 /my/myc2a6eac73f.py?sharecode=... 不变，订阅端刷新即生效。
# 站点/名称：百度短剧
# 维护：坏了先取静态地址确认源码完整，再按本文件 home/category/detail/play 对应接口排查；
#       改完 python3 -m py_compile 校验语法，经 /my/ 静态地址即时生效（改文件无需重启）。
# ======================================================

import json
import hashlib
import random
import time
import urllib.parse
import urllib.request
import ssl
from base.spider import Spider


class Spider(Spider):
    UA = ("Mozilla/5.0 (Linux; Android 11; Pixel 5) AppleWebKit/537.36 "
          "(KHTML, like Gecko) Chrome/90.0.4430.91 Mobile Safari/537.36")
    MBD = 'https://mbd.baidu.com'
    SV = 'https://sv.baidu.com'
    LIST = '/feedapi/v1/videoserver/playlets/list?service=bdbox'
    SEARCH = '/feedapi/v1/videoserver/playlets/search?service=bdbox'
    DETAIL = ('/haokan/ui-video/playlet/rec/detail?log=vhk&tn=1020970b'
              '&ctn=1008350n&blur=1')
    PLAY = ('/appui/api?cmd=video/relate&log=vhk&tn=1020970b'
            '&ctn=1008350n&blur=1')

    CLARITY = {'蓝光': 1, '超清': 2, '标清': 3}
    SUBS = ['新剧', '限时免费', '精选', '独播']
    TICAI = [
        '神医', '连续剧', '都市', '现代言情', '异能', '逆袭', '甜宠', '总裁',
        '萌宝', '战神', '宫斗宅斗', '神豪', '虐恋', '闪婚', '玄幻', '穿越重生',
        '年代', '家庭伦理', '古代言情', '武侠武打', '赘婿', '单元剧', '青春校园',
        '历史架空', '王妃', '鉴宝', '科幻', '军旅战争', '种田'
    ]
    HEADERS = {'User-Agent': UA,
               'Content-Type': 'application/x-www-form-urlencoded',
               'Connection': 'Keep-Alive'}

    def init(self, extend=""):
        self.extend = extend
        self.shua_cache = []
        return self

    def getName(self):
        return "百度短剧"

    def isVideoFormat(self, url):
        return False

    def manualVideoCheck(self):
        return False

    # ---------- 网络 ----------
    def _post(self, url, data, headers=None):
        h = dict(self.HEADERS)
        h.update(headers or {})
        body = urllib.parse.urlencode({
            k: (json.dumps(v, ensure_ascii=False, separators=(',', ':'))
                if isinstance(v, (dict, list)) else v)
            for k, v in (data or {}).items()
        }).encode('utf-8')
        ctx = ssl.create_default_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
        req = urllib.request.Request(url, data=body, headers=h, method='POST')
        try:
            with urllib.request.urlopen(req, timeout=20, context=ctx) as resp:
                txt = resp.read().decode('utf-8', 'ignore')
            return json.loads(txt)
        except Exception:
            try:
                r = self.fetch(url, headers=h, data=body)
                return json.loads(r.text)
            except Exception:
                return {}

    def _version(self):
        return hashlib.md5((str(int(time.time())) + 'v2').encode()).hexdigest()

    def _list(self, sub='新剧', tcsub='', pg=1):
        """综合 sub + 题材 tcsub 拉取短剧列表。"""
        t = int(time.time())
        bd = {"data": {
            "extRequest": {"flow_tabid": "13"}, "from": "feed",
            "page": "channel_video_landing", "pd": "feed",
            "refreshIndex": pg, "cursor": "", "theme": "",
            "timestamp": t,
            "version": hashlib.md5((str(t) + 'v2').encode()).hexdigest(),
            "themes": [{"kind": "综合", "names": [sub]},
                       {"kind": "题材", "names": [tcsub]}]
        }}
        res = self._post(self.MBD + self.LIST,
                         {'data': json.dumps(bd, ensure_ascii=False,
                                             separators=(',', ':'))})
        return ((res.get('data') or {}).get('items') or [])

    def _vods(self, items):
        vods = []
        for it in items or []:
            if not it.get('collId'):
                continue
            vods.append({
                'vod_id': it['collId'],
                'vod_name': it.get('title', ''),
                'vod_pic': it.get('img', ''),
                'vod_remarks': it.get('updateStatus', ''),
                'vod_content': it.get('description', '')
            })
        return vods

    # ---------- 标准方法 ----------
    def homeContent(self, filter):
        he = ['全部', '新剧', '限时免费', '精选', '独播']
        classes = [{'type_id': n, 'type_name': n} for n in he]
        classes += [{'type_id': n, 'type_name': n} for n in self.TICAI]
        return {'class': classes}

    def homeVideoContent(self):
        return self.categoryContent('新剧', '1', False, {})

    def categoryContent(self, tid, pg, filter=False, extend=None):
        pg = int(pg) if pg and int(pg) > 0 else 1
        sub = tid if tid in self.SUBS else '新剧'
        tcsub = '' if tid in ('全部', '全部题材') else tid
        items = self._list(sub, tcsub, pg)
        vods = self._vods(items)
        return {'page': pg, 'pagecount': pg + 1, 'limit': 20,
                'total': len(items) * (pg + 1), 'list': vods}

    def detailContent(self, ids):
        vods = []
        for id in ids or []:
            if str(id) == 'shua':
                vods.append({
                    'vod_id': 'shua', 'vod_name': '发现精彩',
                    'vod_pic': 'https://t8.baidu.com/it/u=615012979,225344800&fm=193',
                    'vod_play_from': '百度短剧', 'vod_play_url': '刷刷看$shua',
                    'vod_tag': '[SHUA][JUMP][V]'
                })
                continue
            res = self._post(self.SV + self.DETAIL,
                             {'playlet_id': id, 'vid': 'undefined'})
            d = res.get('data') or {}
            vids = d.get('vid_list') or []
            play = '#'.join('第%d集$%s' % (i + 1, v) for i, v in enumerate(vids))
            vods.append({
                'vod_id': id,
                'vod_name': d.get('playlet_title', ''),
                'vod_pic': d.get('playlet_poster', ''),
                'vod_content': d.get('description', ''),
                'vod_remarks': '共%d集 热度值:%s 集数:%s' % (
                    len(vids), d.get('hot_value', ''), d.get('episodes_num', '')),
                'vod_director': d.get('tag_text', '') or '',
                'vod_year': str(d.get('create_time') or ''),
                'vod_play_from': '百度短剧',
                'vod_play_url': play
            })
        return {'list': vods}

    def _play_urls(self, vid):
        res = self._post(self.SV + self.PLAY, {'method': 'post', 'vid': vid})
        cv = (((res.get('video/relate') or {}).get('data') or {})
              .get('cur_video') or {})
        urls = [(x.get('title', ''), x.get('url', ''))
                for x in cv.get('clarityUrl', []) if x.get('url')]
        urls.sort(key=lambda x: self.CLARITY.get(x[0], 999))
        return urls

    def playerContent(self, flag, id, vipFlags=None):
        if str(id) == 'shua':
            return self._shua_play()
        urls = self._play_urls(id)
        # 标准 TVBox 直链字符串（按 蓝光 > 超清 > 标清 取最优），兼容聚合短剧 App 动态网关与原生播放器
        best = urls[0][1] if urls else ''
        return {'parse': 0, 'url': best,
                'header': {'User-Agent': self.UA, 'Referer': self.MBD}}

    def _shua_play(self):
        """发现精彩：随机分类/页码，缓存一批剧依次轮播。"""
        if not getattr(self, 'shua_cache', []):
            pg = random.randint(1, 20)
            cate = random.choice(self.SUBS)
            items = self._list(cate, '', pg)[:10]
            cache = []
            for it in items:
                det = self.detailContent([it['collId']])['list'][0]
                import re
                m = re.search(r'(\d+)', det.get('vod_remarks', ''))
                cnt = m.group(1) if m else '?'
                cache.append({
                    'parse': 0, 'url': it['collId'],
                    'shuaTitle': det.get('vod_name', ''),
                    'shuaDes': '共%s集 | %s' % (
                        cnt, re.sub(r'\s', '', det.get('vod_content', ''))),
                    'shuaActions': {'play': it['collId']},
                    'errorPlayNext': True
                })
            self.shua_cache = cache
        cache = self.shua_cache.pop(0)
        det = self.detailContent([cache['url']])['list'][0]
        seg = (det.get('vod_play_url') or '').split('#')[0]
        vid = seg.split('$', 1)[1] if '$' in seg else ''
        urls = self._play_urls(vid)
        if urls:
            cache['url'] = urls[0][1]
        return cache

    def searchContent(self, key, quick=False, pg="1"):
        pg = int(pg) if pg and int(pg) > 0 else 1
        # 原 search 接口上游失效(errno=-1 hasn't attribute)，用题材过滤兜底
        items = self._list('新剧', key, pg)
        if not items:
            # 再尝试作为综合关键词
            items = self._list(key if key in self.SUBS else '新剧', '', pg)
        return {'page': pg, 'pagecount': pg + 1, 'limit': 20,
                'total': len(items) * (pg + 1), 'list': self._vods(items)}

    def action(self, action, value):
        if action == 'shuaPlay':
            return {'action': {'actionId': '__detail__',
                               'ids': value, 'keep': True}}
        return {}