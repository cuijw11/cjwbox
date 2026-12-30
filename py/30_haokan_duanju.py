# -*- coding: utf-8 -*-
"""好看短剧 —— 移植自 csp_ShortHaokan (百度好看 sv.baidu.com)。

分类/详情/分集/播放全链路实测可用，播放取 1080p 直链。
"""
# ==================== 本站内置精修源 ====================
# 归属：本项目内置成品源，非外链引用。源文件 mypy/my1a99a833a6.py，
#       改动直接改本文件；静态地址 /my/<本文件id>.py?sharecode=... 不变，订阅端刷新即生效。
# 站点/名称：好看短剧
# 维护要点 / 排查顺序（改之前先读）：
#   历史大坑：百度 CDN 有 Referer 防盗链——带 App 域名 Referer 请求返回 403，无 Referer / 好看 Referer 才 206。
#      App 侧靠 index.html 的 <meta name="referrer" content="no-referrer"> + video 的 referrerpolicy=no-referrer 解决，
#      这两个标记千万别删。若突然全站 403，先查它们是否还在，再查本文件 UA / HEADERS 是否过期。
# ======================================================

import json
import time
import requests
from base.spider import Spider

UA = ('Mozilla/5.0 (Linux; Android 11; M2012K10C Build/RP1A.200720.011; wv) '
      'AppleWebKit/537.36 (KHTML, like Gecko) Version/4.0 Chrome/87.0.4280.141 '
      'Mobile Safari/537.36 haokan/7.80.0.18 (Baidu; P1 11)/imoaiX_03_11_C01K2102M/'
      '1043677m/5ACDB023CFB9D64743B08E51953F7C76%7CVSAJ32AVA/1/7.80.0.18/780001/'
      '1/immersiveMode/modeV4PlusWhite/isFirstInstall/bbqMode/bbqModeV2/blackStyle/isPlaylet '
      'Talos/1.8.7')
HEADERS = {
    'User-Agent': UA,
    'Content-Type': 'application/x-www-form-urlencoded; charset=utf-8',
    'Cookie': 'BAIDUCUID=giHCu0azv80G8SfQ0avU8gaaH8jfiv86ju2MugiR2i8-k3a35avAa1_mA',
    'Talos-Module-Version': '1.0.71.1',
    'Talos-Module-Name': 'shortDrama',
}
API = 'https://sv.baidu.com'


class Spider(Spider):
    def init(self, extend=""):
        self.extend = extend
        return self

    def getName(self):
        return "好看短剧"

    def isVideoFormat(self, url):
        return False

    def manualVideoCheck(self):
        return False

    def _post(self, path, data):
        try:
            r = requests.post(API + path, data=data, headers=HEADERS,
                              timeout=20, verify=False)
            return r.json()
        except Exception:
            return {}

    def _extract_url(self, clarity):
        """优先 1080p，其次 sc，再取第一个。"""
        if not clarity:
            return ''
        for key in ('1080p', 'sc'):
            for c in clarity:
                if c.get('key') == key and c.get('url'):
                    return c['url']
        return clarity[0].get('url', '')

    def homeContent(self, filter=False):
        d = self._post('/haokan/ui-feed/playletShelfFeed?osbranch=a0', {'from': 'feed'})
        panel = d.get('data', {}).get('playlet_shelf_filter_panel', [])
        classes = []
        for group in panel:
            for t in group.get('tag_list', []):
                classes.append({'type_id': str(t.get('tag_id', '')),
                                'type_name': t.get('name', '')})
        return {'class': classes, 'filters': {}}

    def homeVideoContent(self):
        classes = self.homeContent(False).get('class', [])
        return self.categoryContent(classes[0]['type_id'] if classes else '3', '1', False, {})

    def categoryContent(self, tid, pg, filter=False, extend=None):
        pg = int(pg) if pg else 1
        d = self._post('/haokan/ui-feed/playletTagsFeed?osbranch=a0', {
            'tag_id': str(tid), 'rn': '9', 'pn': str(pg)
        })
        lst = d.get('data', {}).get('list', [])
        vods = [{
            'vod_id': str(x.get('playlet_id', '')),
            'vod_name': x.get('playlet_title', ''),
            'vod_pic': x.get('playlet_poster', ''),
            'vod_remarks': x.get('episodes_num_text', ''),
        } for x in lst if x.get('playlet_id')]
        return {'list': vods, 'page': pg, 'pagecount': 999,
                'limit': 9, 'total': 999 * 9}

    def detailContent(self, ids):
        vod_list = []
        for pid in ids or []:
            pid = str(pid)
            try:
                # 1) 用 playlet_id 取首集 vid
                qs = ('enable_enter_playlet=0&seek_time=0&hotspot=0'
                      '&auto_show_hot_point_panel=0&type=playlet'
                      f'&commonlist_id={int(time.time() * 1000)}'
                      '&scene=&vid=&enable_atlas=0&mark_pn=&uk=&ctime=0'
                      f'&from=playlet_new&id={pid}&rn=10&pn=1&direction=3')
                d = self._post('/appui/api?osbranch=a0', {'video/commonlist': qs})
                results = d.get('video/commonlist', {}).get('data', {}).get('results', [])
                vid = results[0]['content']['vid'] if results else ''

                # 2) 取详情 + 分集列表
                d2 = self._post('/haokan/ui-video/playlet/rec/detail?osbranch=a0',
                                {'vid': vid, 'playlet_id': pid})
                data = d2.get('data', {}) or {}
                vids = data.get('vid_list', [])
                play = '#'.join(f"第{i + 1}集${v}|||{pid}" for i, v in enumerate(vids))
                vod_list.append({
                    'vod_id': pid,
                    'vod_name': data.get('playlet_title', ''),
                    'vod_pic': data.get('playlet_poster', ''),
                    'vod_content': data.get('description', ''),
                    'vod_remarks': f"{data.get('episodes_num', '')}集",
                    'vod_play_from': '好看短剧',
                    'vod_play_url': play,
                })
            except Exception:
                vod_list.append({'vod_id': pid, 'vod_name': '加载失败', 'vod_play_url': ''})
        return {'list': vod_list}

    def searchContent(self, key, quick=False, pg="1"):
        d = self._post('/haokan/ui-interact/playlet/search/sugs?osbranch=a0',
                       {'search_word': str(key or '')})
        items = d.get('data', [])
        vods = [{
            'vod_id': str(x.get('id', '')),
            'vod_name': x.get('title', ''),
            'vod_pic': x.get('cover_url', ''),
            'vod_remarks': x.get('tag', ''),
        } for x in items if x.get('id')]
        return {'list': vods}

    def playerContent(self, flag, id, vipFlags=None):
        parts = str(id or '').split('|||')
        vid = parts[0]
        pid = parts[1] if len(parts) > 1 else ''
        qs = (f"method=post&vid={vid}&immersive_mode=v4_5&tplname=feed_small_video"
              "&tag=playlet_talos&tab=detail&external_from=&is_dp_video=0"
              f"&immersive_square_type=3&video_set_id={pid}"
              "&play_screen_type=1&play_volume_type=2&play_external_device_type=1")
        d = self._post('/appui/api?osbranch=a0', {'video/relate': qs})
        cur = d.get('video/relate', {}).get('data', {}).get('cur_video', {})
        url = self._extract_url(cur.get('clarityUrl', []))
        return {'parse': 0, 'url': url, 'header': UA}