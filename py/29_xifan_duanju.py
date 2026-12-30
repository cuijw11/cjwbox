# -*- coding: utf-8 -*-
"""西饭短剧 —— 从「短剧聚合2」中提取的独立影视仓/TVBox py 源。

接口实测可用：分类/搜索复用 search 接口，详情取剧集列表，播放跟随 302 得直链。
"""
# ==================== 本站内置精修源 ====================
# 归属：本项目内置成品源，非外链引用。源文件 mypy/my937fadf380.py，
#       改动直接改本文件；静态地址 /my/<本文件id>.py?sharecode=... 不变，订阅端刷新即生效。
# 站点/名称：稀饭短剧
# 维护要点 / 排查顺序（改之前先读）：
#   分类/搜索复用 search 接口，详情取剧集列表，播放跟随 302 得直链（见本文件 HOST / SEARCH / DETAIL 常量）。
#   播放失败先跟 302 看最终直链是否可访问；接口变更改本文件 HOST / 路径常量。
# ======================================================

import json
import ssl
import requests
import urllib.request
from urllib.parse import quote
from base.spider import Spider


class Spider(Spider):
    HOST = 'https://xifan-api-cn.youlishipin.com'
    SEARCH = '/xifan/search/getSearchList'
    DETAIL = '/xifan/drama/getDuanjuInfo'
    HEADERS = {
        'User-Agent': 'okhttp/3.12.11',
        'content-type': 'application/json; charset=utf-8'
    }
    # 首页可见分类 tab（影视仓只读 class，不读 filters 作为首页标签）
    # 每个词均实测搜索有结果；offset 无效故每类固定 10 条
    CATS = ['都市', '甜宠', '逆袭', '战神', '古装', '穿越', '萌宝',
            '重生', '复仇', '总裁', '玄幻', '家庭', '职场', '乡村', '大女主']

    def init(self, extend=""):
        self.extend = extend
        return self

    def getName(self):
        return "西饭短剧"

    def isVideoFormat(self, url):
        return False

    def manualVideoCheck(self):
        return False

    def _request(self, url, timeout=10000):
        try:
            r = requests.get(url, headers=self.HEADERS,
                             timeout=timeout / 1000, verify=False)
            return r.json()
        except Exception:
            return None

    def _search(self, keyword, offset=0):
        return self._request(
            f"{self.HOST}{self.SEARCH}?reqType=search&offset={offset}"
            f"&keyword={quote(keyword or '')}&quickEngineVersion=-1&scene="
        )

    def _vods(self, res, area='', with_cat=False):
        vods = []
        if not res:
            return vods
        elements = res.get('result', {}).get('elements', [])
        for block in elements:
            contents = [block] if block.get('duanjuVo') else block.get('contents', [])
            for item in contents:
                dj = item.get('duanjuVo') or {}
                if not dj.get('duanjuId'):
                    continue
                cats = dj.get('categories', [])
                if area and area not in cats:
                    continue
                vod = {
                    'vod_id': f"西饭@{dj['duanjuId']}#{dj['source']}",
                    'vod_name': dj.get('title', ''),
                    'vod_pic': dj.get('coverImageUrl', ''),
                    'vod_remarks': f"西饭短剧｜{dj.get('total', '')}集",
                    'vod_content': ' '.join(cats) if with_cat else ''
                }
                vods.append(vod)
        return vods

    def homeContent(self, filter):
        classes = [{'type_name': '推荐', 'type_id': '西饭'}]
        classes += [{'type_name': c, 'type_id': c} for c in self.CATS]
        return {'class': classes}

    def homeVideoContent(self):
        return self.categoryContent('西饭', '1', False, {})

    def categoryContent(self, tid, pg, filter=False, extend=None):
        pg = int(pg) if pg else 1
        keyword = '短剧' if tid == '西饭' else tid
        res = self._search(keyword)
        # 上游搜索接口 offset 无效（每页固定 10 条），故不支持翻页
        if pg > 1:
            return {'list': [], 'page': pg, 'pagecount': 1, 'limit': 10, 'total': 10}
        vods = self._vods(res)
        return {'list': vods, 'page': 1, 'pagecount': 1,
                'limit': len(vods), 'total': len(vods)}

    def detailContent(self, ids):
        vods = []
        for id in ids or []:
            try:
                duanju_id, source = str(id).split('@', 1)[1].split('#', 1)
                url = f"{self.HOST}{self.DETAIL}?duanjuId={duanju_id}&source={source}"
                res = self._request(url)
                d = (res or {}).get('result') or {}
                eps = d.get('episodeList', [])
                play_url = '#'.join(f"{e['index']}${e['playUrl']}" for e in eps)
                status = '已完结' if d.get('updateStatus') == 'over' \
                    else f"更新{d.get('total', '')}集"
                vods.append({
                    'vod_id': id,
                    'vod_name': d.get('title', ''),
                    'vod_pic': d.get('coverImageUrl', ''),
                    'vod_remarks': f"{d.get('total', '')}集 {status}",
                    'vod_content': d.get('intro', ''),
                    'vod_play_from': '西饭短剧',
                    'vod_play_url': play_url
                })
            except Exception:
                vods.append({'vod_id': id, 'vod_name': '加载失败', 'vod_play_url': ''})
        return {'list': vods}

    def searchContent(self, key, quick=False, pg="1"):
        pg = int(pg) if pg else 1
        res = self._search(key, offset=(pg - 1) * 30)
        return {'list': self._vods(res, with_cat=True)}

    def _resolve(self, url):
        """跟随 302 拿到真实播放直链。优先 urllib（影视仓内置），requests 兜底。"""
        if not url:
            return url
        try:
            ctx = ssl.create_default_context()
            ctx.check_hostname = False
            ctx.verify_mode = ssl.CERT_NONE
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req, timeout=15, context=ctx) as resp:
                return resp.geturl() or url
        except Exception:
            pass
        try:
            r = requests.get(url, headers={'User-Agent': 'Mozilla/5.0'},
                             timeout=15, verify=False, allow_redirects=True)
            return r.url or url
        except Exception:
            return url

    def playerContent(self, flag, id, vipFlags=None):
        real = self._resolve(id)
        # playUrl/url 双写 + 空 header，兼容不同影视仓版本对字段的读取差异
        return {'parse': 0, 'playUrl': real, 'url': real, 'header': ''}