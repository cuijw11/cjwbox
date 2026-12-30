# -*- coding: utf-8 -*-
"""星芽短剧 —— 从「聚合丨短剧」jhdj.js 提取的独立 TVBox Py 源。
接口实测可用：登录取 token → 6 个剧场分类 → 详情取分集 → 播放直链。
"""
# ==================== 本站内置精修源 ====================
# 归属：本项目内置成品源，非外链引用。源文件 mypy/myxy01xingya.py，
#       改动直接改本文件；静态地址 /my/myxy01xingya.py?sharecode=... 不变，订阅端刷新即生效。
# 站点/名称：星芽短剧（app.whjzjx.cn）
# 维护要点 / 排查顺序（改之前先读）：
#   1) init 里登录 https://u.shytkjgs.com/user/v1/account/login 取 token，带 authorization 头；
#      登录失败会退化成无 token 请求，若分类空先查登录接口是否变更。
#   2) 分类 6 个：剧场1/热播剧2/会员专享8/星选好剧7/新剧3/阳光剧场5（见 CATS），
#      列表接口 home_page，参数 theater_class_id=分类ID。
#   3) 详情 /v2/theater_parent/detail 返回 theaters[].son_video_url 即 mp4 直链，
#      playerContent 直接返回，不解密不代理；若播放失败先确认直链是否过期。
# ======================================================

import json
import requests
from base.spider import Spider

UA = 'okhttp/4.10.0'


class Spider(Spider):
    HOST = 'https://app.whjzjx.cn'
    LOGIN = 'https://u.shytkjgs.com/user/v1/account/login'
    LIST = '/cloud/v2/theater/home_page'
    DETAIL = '/v2/theater_parent/detail'
    SEARCH = '/v3/search'
    DEVICE = '59480ac0cdf344888fdd048c96f7cc45'   # 2026-12-18 旧device账号被平台禁用(FromValidate/账号已被禁用)，换新device
    # 分类来源 jhdj.js filterOptions.星芽，实测每类有数据
    CATS = [
        ('剧场', '1'), ('热播剧', '2'), ('会员专享', '8'),
        ('星选好剧', '7'), ('新剧', '3'), ('阳光剧场', '5'),
    ]
    H_JSON = {'User-Agent': UA, 'Content-Type': 'application/json'}

    def init(self, extend=""):
        self.extend = extend
        self._token = ''
        try:
            r = requests.post(self.LOGIN,
                headers={'User-Agent': UA, 'platform': '1', 'Content-Type': 'application/json'},
                json={'device': self.DEVICE}, timeout=12, verify=False)
            d = r.json() or {}
            self._token = (d.get('data') or {}).get('token') or d.get('token') or d.get('access_token') or ''
        except Exception:
            self._token = ''
        return self

    def getName(self):
        return '星芽短剧'

    def isVideoFormat(self, url):
        return False

    def manualVideoCheck(self):
        return False

    def _h(self):
        h = dict(self.H_JSON)
        if self._token:
            h['authorization'] = self._token
        return h

    def _get(self, url, params=None, timeout=12):
        try:
            r = requests.get(url, headers=self._h(), params=params, timeout=timeout, verify=False)
            return r.json()
        except Exception:
            return None

    def _vods(self, res):
        vods = []
        for it in ((res or {}).get('data') or {}).get('list') or []:
            t = it.get('theater') or {}
            if not t.get('id'):
                continue
            vods.append({
                'vod_id': '星芽@%s' % t['id'],
                'vod_name': t.get('title', ''),
                'vod_pic': t.get('cover_url', ''),
                'vod_remarks': '星芽短剧｜%s集' % t['total'] if t.get('total') else '星芽短剧',
                'vod_content': '播放量:%s' % (t.get('play_amount_str') or 0),
            })
        return vods

    def homeContent(self, filter):
        classes = [{'type_name': n, 'type_id': tid} for n, tid in self.CATS]
        return {'class': classes}

    def homeVideoContent(self):
        return self.categoryContent('1', '1', False, {})

    def categoryContent(self, tid, pg, filter=False, extend=None):
        pg = int(pg) if pg else 1
        params = {'theater_class_id': tid, 'type': 1, 'class2_ids': 0,
                  'page_num': pg, 'page_size': 24}
        vods = self._vods(self._get(self.HOST + self.LIST, params))
        return {'list': vods, 'page': pg, 'pagecount': pg + 1,
                'limit': len(vods), 'total': len(vods) * (pg + 1)}

    def detailContent(self, ids):
        vods = []
        for id in ids or []:
            try:
                did = str(id).split('@', 1)[1]
                res = self._get(self.HOST + self.DETAIL, {'theater_parent_id': did})
                d = (res or {}).get('data') or {}
                eps = d.get('theaters') or []
                play = '#'.join('第%s集$%s' % (e.get('num', i + 1), e.get('son_video_url', ''))
                                for i, e in enumerate(eps) if e.get('son_video_url'))
                vods.append({
                    'vod_id': id,
                    'vod_name': d.get('title', ''),
                    'vod_pic': d.get('cover_url', ''),
                    'vod_remarks': '连载中' if d.get('is_over') == 2 else '已完结',
                    'vod_content': d.get('introduction') or d.get('desc') or '',
                    'vod_play_from': '星芽短剧',
                    'vod_play_url': play or '暂无播放地址$0',
                })
            except Exception:
                vods.append({'vod_id': id, 'vod_name': '加载失败', 'vod_play_url': ''})
        return {'list': vods}

    def searchContent(self, key, quick=False, pg="1"):
        pg = int(pg) if pg else 1
        res = self._get(self.HOST + self.SEARCH, {'keyword': key, 'page_num': pg, 'page_size': 24})
        # 搜索接口结构可能与列表不同，兼容 data.list / data.theaters / list
        d = (res or {}).get('data') or {}
        items = d.get('list') or d.get('theaters') or (res or {}).get('list') or []
        vods = []
        for it in items:
            t = it.get('theater') or it
            if not t.get('id'):
                continue
            vods.append({'vod_id': '星芽@%s' % t['id'], 'vod_name': t.get('title', ''),
                         'vod_pic': t.get('cover_url', ''), 'vod_remarks': '星芽短剧'})
        return {'list': vods}

    def playerContent(self, flag, id, vipFlags=None):
        # 详情已给出带签名的 mp4 直链，直接返回
        return {'parse': 0, 'playUrl': id, 'url': id, 'header': ''}
