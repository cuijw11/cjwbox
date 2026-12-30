# -*- coding: utf-8 -*-
"""星星短剧 —— 从「聚合丨短剧」jhdj.js 提取的独立 TVBox Py 源。
接口实测可用：5 个题材分类 → 详情取分集(80集) → 播放 mp4 直链。
"""
# ==================== 本站内置精修源 ====================
# 归属：本项目内置成品源，非外链引用。源文件 mypy/myxy02xingxing.py，
#       改动直接改本文件；静态地址 /my/myxy02xingxing.py?sharecode=... 不变，订阅端刷新即生效。
# 站点/名称：星星短剧（read.api.duodutek.com）
# 维护要点 / 排查顺序（改之前先读）：
#   1) 分类 5 个：甜宠1287/逆袭1288/热血1289/现代1290/古代1291（见 CATS），
#      列表接口 getResourceById，GET 带 resourceId=分类ID，固定 productId/vestId/token。
#   2) 详情 /novel-api/basedata/book/getChapterList 用 bookId，返回章节数组；
#      每集直链在 shortPlayList[0].chapterShortPlayVoList[0].shortPlayUrl。
#   3) vod_id 形如 星星@bookId@简介(urlencode)，详情靠 split('@') 取回 bookId；
#      播放为 mp4 直链，playerContent 直接返回。若播放失败先确认短链是否过期。
# ======================================================

import json
from urllib.parse import quote, unquote
import requests
from base.spider import Spider

UA = 'okhttp/4.10.0'


class Spider(Spider):
    HOST = 'http://read.api.duodutek.com'
    LIST = '/novel-api/app/pageModel/getResourceById'
    DETAIL = '/novel-api/basedata/book/getChapterList'
    PRODUCT_ID = '2a8c14d1-72e7-498b-af23-381028eb47c0'
    VEST_ID = '2be070e0-c824-4d0e-a67a-8f688890cadb'
    TOKEN = '202509271001001446030204698626'
    # 分类来源 jhdj.js filterOptions.星星，实测每类有数据
    CATS = [
        ('甜宠', '1287'), ('逆袭', '1288'), ('热血', '1289'),
        ('现代', '1290'), ('古代', '1291'),
    ]
    H = {'User-Agent': UA, 'Content-Type': 'application/x-www-form-urlencoded; charset=utf-8'}

    def init(self, extend=""):
        self.extend = extend
        return self

    def getName(self):
        return '星星短剧'

    def isVideoFormat(self, url):
        return False

    def manualVideoCheck(self):
        return False

    def _base(self):
        return {'productId': self.PRODUCT_ID, 'vestId': self.VEST_ID,
                'channel': 'oppo19', 'osType': 'android', 'version': '20', 'token': self.TOKEN}

    def _get(self, url, params, timeout=12):
        try:
            r = requests.get(url, headers=self.H, params=params, timeout=timeout, verify=False)
            return r.json()
        except Exception:
            return None

    def _vods(self, res):
        vods = []
        for v in ((res or {}).get('data') or {}).get('datalist') or []:
            if not v.get('id'):
                continue
            intro = v.get('introduction') or ''
            #  vod_id 只放短 ID（星星@bookId）。旧版把整段简介 quote 后塞进 id，
            #  长度可达 4000+ 字符，detail 请求 URL 过长会被网关/WebView 截断 → “加载失败”。
            vods.append({
                'vod_id': '星星@%s' % v['id'],
                'vod_name': v.get('name', ''),
                'vod_pic': v.get('icon', ''),
                'vod_remarks': '星星短剧｜%s万播放' % (v.get('heat') or 0),
                'vod_content': intro,
            })
        return vods

    def homeContent(self, filter):
        return {'class': [{'type_name': n, 'type_id': tid} for n, tid in self.CATS]}

    def homeVideoContent(self):
        return self.categoryContent('1287', '1', False, {})

    def categoryContent(self, tid, pg, filter=False, extend=None):
        pg = int(pg) if pg else 1
        params = self._base()
        params.update({'resourceId': tid, 'pageNum': str(pg), 'pageSize': '20'})
        vods = self._vods(self._get(self.HOST + self.LIST, params))
        return {'list': vods, 'page': pg, 'pagecount': pg + 1,
                'limit': len(vods), 'total': len(vods) * (pg + 1)}

    def detailContent(self, ids):
        vods = []
        for id in ids or []:
            try:
                parts = str(id).split('@')
                book_id = parts[1] if len(parts) > 1 else str(id)
                params = self._base()
                params['bookId'] = book_id
                res = self._get(self.HOST + self.DETAIL, params)
                chapters = (res or {}).get('data') or []
                play = []
                book_name, intro, icon = '', '', ''
                for i, ch in enumerate(chapters):
                    if not book_name:
                        book_name = ch.get('bookName') or ''
                        intro = ch.get('introduction') or ''
                        icon = ch.get('iconUrl') or ''
                    spl = (ch.get('shortPlayList') or [{}])[0]
                    cv = (spl.get('chapterShortPlayVoList') or [{}])[0]
                    u = cv.get('shortPlayUrl') or ''
                    if u:
                        play.append('第%s集$%s' % (i + 1, u))
                vods.append({
                    'vod_id': id,
                    'vod_name': book_name or '星星短剧',
                    'vod_pic': icon,
                    'vod_content': intro,
                    'vod_remarks': '共%s集' % len(play),
                    'vod_play_from': '星星短剧',
                    'vod_play_url': '#'.join(play) or '暂无播放地址$0',
                })
            except Exception as e:
                vods.append({'vod_id': id, 'vod_name': '加载失败:' + str(e)[:30], 'vod_play_url': ''})
        return {'list': vods}

    def searchContent(self, key, quick=False, pg="1"):
        # 该源列表接口以 resourceId 分类，无独立搜索；用题材 ID 遍历匹配剧名
        pg = int(pg) if pg else 1
        found = []
        for _, tid in self.CATS:
            params = self._base()
            params.update({'resourceId': tid, 'pageNum': '1', 'pageSize': '20'})
            for v in self._vods(self._get(self.HOST + self.LIST, params)):
                if key.lower() in (v.get('vod_name') or '').lower():
                    found.append(v)
        return {'list': found}

    def playerContent(self, flag, id, vipFlags=None):
        return {'parse': 0, 'playUrl': id, 'url': id, 'header': ''}
