# -*- coding: utf-8 -*-

# ==================== 本站内置精修源 ====================
# 归属：本项目内置成品源，非外链引用。源文件 mypy/myd3f86ef46c.py，
#       静态地址 /my/myd3f86ef46c.py?sharecode=... 不变，订阅端刷新即生效。
# 站点/名称：🏆 金牌影视
# 维护：坏了先取静态地址确认源码完整，再按本文件 home/category/detail/play 对应接口排查；
#       改完 python3 -m py_compile 校验语法，经 /my/ 静态地址即时生效（改文件无需重启）。
# ======================================================

import sys
import hashlib
import time
import requests
try:
    import requests as _rq
    if not hasattr(_rq, "get") or not hasattr(_rq, "Session"):
        raise ImportError("incomplete requests")
    requests = _rq
    try:
        _orig_get = requests.get
        def _get_nv(*a, **kw):
            kw.setdefault("verify", False)
            return _orig_get(*a, **kw)
        requests.get = _get_nv
    except Exception:
        pass
except Exception:
    import urllib.request as _uq
    import urllib.parse as _up
    import ssl as _ssl
    class RequestException(Exception):
        pass
    class _Resp:
        def __init__(self, text="", headers=None, status=200):
            self.text = text
            self.content = text.encode("utf-8", "ignore")
            self.status_code = status
            self.encoding = "utf-8"
            self.apparent_encoding = "utf-8"
            self.headers = headers or {}
        def json(self):
            return json.loads(self.text)
    class _RequestsShim:
        RequestException = RequestException
        @staticmethod
        def get(url, headers=None, timeout=15, verify=True, params=None, **kw):
            if params:
                sep = "&" if "?" in url else "?"
                url = url + sep + _up.urlencode(params)
            ctx = _ssl.create_default_context()
            ctx.check_hostname = False
            ctx.verify_mode = _ssl.CERT_NONE
            try:
                with _uq.urlopen(_uq.Request(url, headers=headers or {}), timeout=timeout, context=ctx) as r:
                    raw = r.read()
                    ct = r.headers.get("Content-Type", "")
                    m = re.search(r"charset=([\w-]+)", ct, re.I)
                    enc = m.group(1) if m else "utf-8"
                    try:
                        txt = raw.decode(enc, "ignore")
                    except Exception:
                        txt = raw.decode("utf-8", "ignore")
                    return _Resp(txt, dict(r.headers), r.status)
            except Exception:
                return _Resp("")
    requests = _RequestsShim()
import re
import json
sys.path.append('..')
from base.spider import Spider




class Spider(Spider):
    def getName(self):
        return "金牌"

    def init(self, extend):
        self.home_url = 'https://www.lwdys.com'
        self.ua = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
        self.error_url = "https://sf1-cdn-tos.huoshanstatic.com/obj/media-fe/xgplayer_doc_video/mp4/xgplayer-demo-720p.mp4"

    def getDependence(self):
        return []

    def isVideoFormat(self, url):
        return False

    def manualVideoCheck(self):
        return False

    def homeContent(self, filter):
        return {
            'class': [{'type_id': '1', 'type_name': '电影'},
          {'type_id': '2', 'type_name': '电视剧'},
          {'type_id': '3', 'type_name': '综艺'},
          {'type_id': '4', 'type_name': '动漫'},
          {'type_id': '88', 'type_name': '短剧'}],
            'filters': {
    '1': [
        {'key': 'type',
         'name': '类型',
         'value': [{'n': '全部', 'v': ''},
                   {'n': '喜剧', 'v': '/type/22'},
                   {'n': '动作', 'v': '/type/23'},
                   {'n': '科幻', 'v': '/type/30'},
                   {'n': '爱情', 'v': '/type/26'},
                   {'n': '悬疑', 'v': '/type/27'},
                   {'n': '奇幻', 'v': '/type/87'},
                   {'n': '剧情', 'v': '/type/37'},
                   {'n': '恐怖', 'v': '/type/36'},
                   {'n': '犯罪', 'v': '/type/35'},
                   {'n': '动画', 'v': '/type/33'},
                   {'n': '惊悚', 'v': '/type/34'},
                   {'n': '战争', 'v': '/type/25'},
                   {'n': '冒险', 'v': '/type/31'},
                   {'n': '灾难', 'v': '/type/81'},
                   {'n': '伦理', 'v': '/type/83'},
                   {'n': '其他', 'v': '/type/43'}]},
        {'key': 'area',
         'name': '地区',
         'value': [{'n': '全部', 'v': ''},
                   {'n': '中国大陆', 'v': '/area/中国大陆'},
                   {'n': '中国香港', 'v': '/area/中国香港'},
                   {'n': '中国台湾', 'v': '/area/中国台湾'},
                   {'n': '美国', 'v': '/area/美国'},
                   {'n': '日本', 'v': '/area/日本'},
                   {'n': '韩国', 'v': '/area/韩国'},
                   {'n': '印度', 'v': '/area/印度'},
                   {'n': '泰国', 'v': '/area/泰国'},
                   {'n': '其他', 'v': '/area/其他'}]},
        {'key': 'year',
         'name': '年份',
         'value': [{'n': '全部', 'v': ''},
                   {'n': '2026', 'v': '/year/2026'},
                   {'n': '2025', 'v': '/year/2025'},
                   {'n': '2024', 'v': '/year/2024'},
                   {'n': '2023', 'v': '/year/2023'},
                   {'n': '2022', 'v': '/year/2022'},
                   {'n': '2021', 'v': '/year/2021'},
                   {'n': '2020', 'v': '/year/2020'},
                   {'n': '2019', 'v': '/year/2019'},
                   {'n': '2018', 'v': '/year/2018'},
                   {'n': '2017', 'v': '/year/2017'},
                   {'n': '2016', 'v': '/year/2016'},
                   {'n': '2015', 'v': '/year/2015'},
                   {'n': '2014', 'v': '/year/2014'},
                   {'n': '2013', 'v': '/year/2013'},
                   {'n': '2012', 'v': '/year/2012'},
                   {'n': '2011', 'v': '/year/2011'},
                   {'n': '2010', 'v': '/year/2010'},
                   {'n': '2009~2000', 'v': '/year/2009~2000'}]},
        {'key': 'lang',
         'name': '语言',
         'value': [{'n': '全部', 'v': ''},
                   {'n': '国语', 'v': '/lang/国语'},
                   {'n': '英语', 'v': '/lang/英语'},
                   {'n': '粤语', 'v': '/lang/粤语'},
                   {'n': '韩语', 'v': '/lang/韩语'},
                   {'n': '日语', 'v': '/lang/日语'},
                   {'n': '其他', 'v': '/lang/其他'}]},
        {'key': 'by',
         'name': '排序',
         'value': [{'n': '上映时间', 'v': '/sortType/1/sortOrder/0'},
                   {'n': '人气高低', 'v': '/sortType/3/sortOrder/0'},
                   {'n': '评分高低', 'v': '/sortType/4/sortOrder/0'}]}
    ],
    '2': [
        {'key': 'type',
         'name': '类型',
         'value': [{'n': '全部', 'v': ''},
                   {'n': '国产剧', 'v': '/type/14'},
                   {'n': '欧美剧', 'v': '/type/15'},
                   {'n': '港台剧', 'v': '/type/16'},
                   {'n': '日韩剧', 'v': '/type/62'},
                   {'n': '其他剧', 'v': '/type/68'}]},
        {'key': 'class',
         'name': '剧情',
         'value': [{'n': '全部', 'v': ''},
                   {'n': '古装', 'v': '/class/古装'},
                   {'n': '战争', 'v': '/class/战争'},
                   {'n': '喜剧', 'v': '/class/喜剧'},
                   {'n': '家庭', 'v': '/class/家庭'},
                   {'n': '犯罪', 'v': '/class/犯罪'},
                   {'n': '动作', 'v': '/class/动作'},
                   {'n': '奇幻', 'v': '/class/奇幻'},
                   {'n': '剧情', 'v': '/class/剧情'},
                   {'n': '历史', 'v': '/class/历史'},
                   {'n': '短片', 'v': '/class/短片'}]},
        {'key': 'area',
         'name': '地区',
         'value': [{'n': '全部', 'v': ''},
                   {'n': '中国大陆', 'v': '/area/中国大陆'},
                   {'n': '中国香港', 'v': '/area/中国香港'},
                   {'n': '中国台湾', 'v': '/area/中国台湾'},
                   {'n': '日本', 'v': '/area/日本'},
                   {'n': '韩国', 'v': '/area/韩国'},
                   {'n': '美国', 'v': '/area/美国'},
                   {'n': '泰国', 'v': '/area/泰国'},
                   {'n': '其他', 'v': '/area/其他'}]},
        {'key': 'year',
         'name': '时间',
         'value': [{'n': '全部', 'v': ''},
                   {'n': '2026', 'v': '/year/2026'},
                   {'n': '2025', 'v': '/year/2025'},
                   {'n': '2024', 'v': '/year/2024'},
                   {'n': '2023', 'v': '/year/2023'},
                   {'n': '2022', 'v': '/year/2022'},
                   {'n': '2021', 'v': '/year/2021'},
                   {'n': '2020', 'v': '/year/2020'},
                   {'n': '2019', 'v': '/year/2019'},
                   {'n': '2018', 'v': '/year/2018'},
                   {'n': '2017', 'v': '/year/2017'},
                   {'n': '2016', 'v': '/year/2016'},
                   {'n': '2015', 'v': '/year/2015'},
                   {'n': '2014', 'v': '/year/2014'},
                   {'n': '2013', 'v': '/year/2013'},
                   {'n': '2012', 'v': '/year/2012'},
                   {'n': '2011', 'v': '/year/2011'},
                   {'n': '2010', 'v': '/year/2010'}]},
        {'key': 'lang',
         'name': '语言',
         'value': [{'n': '全部', 'v': ''},
                   {'n': '普通话', 'v': '/lang/普通话'},
                   {'n': '英语', 'v': '/lang/英语'},
                   {'n': '粤语', 'v': '/lang/粤语'},
                   {'n': '韩语', 'v': '/lang/韩语'},
                   {'n': '日语', 'v': '/lang/日语'},
                   {'n': '泰语', 'v': '/lang/泰语'},
                   {'n': '其他', 'v': '/lang/其他'}, ]},
        {'key': 'by',
         'name': '排序',
         'value': [{'n': '最近更新', 'v': '/sortType/1/sortOrder/0'},
                   {'n': '添加时间', 'v': '/sortType/2/sortOrder/0'},
                   {'n': '人气高低', 'v': '/sortType/3/sortOrder/0'},
                   {'n': '评分高低', 'v': '/sortType/4/sortOrder/0'}]}
    ],
    '3': [
        {'key': 'type',
         'name': '类型',
         'value': [{'n': '全部', 'v': ''},
                   {'n': '国产综艺', 'v': '/type/69'},
                   {'n': '港台综艺', 'v': '/type/70'},
                   {'n': '日韩综艺', 'v': '/type/72'},
                   {'n': '欧美综艺', 'v': '/type/73'}]},
        {'key': 'class',
         'name': '剧情',
         'value': [{'n': '全部', 'v': ''},
                   {'n': '真人秀', 'v': '/class/真人秀'},
                   {'n': '音乐', 'v': '/class/音乐'},
                   {'n': '脱口秀', 'v': '/class/脱口秀'}]},
        {'key': 'area',
         'name': '地区',
         'value': [{'n': '全部', 'v': ''},
                   {'n': '中国大陆', 'v': '/area/中国大陆'},
                   {'n': '中国香港', 'v': '/area/中国香港'},
                   {'n': '中国台湾', 'v': '/area/中国台湾'},
                   {'n': '日本', 'v': '/area/日本'},
                   {'n': '韩国', 'v': '/area/韩国'},
                   {'n': '美国', 'v': '/area/美国'},
                   {'n': '其他', 'v': '/area/其他'}]},
        {'key': 'year',
         'name': '时间',
         'value': [{'n': '全部', 'v': ''},
                   {'n': '2026', 'v': '/year/2026'},
                   {'n': '2025', 'v': '/year/2025'},
                   {'n': '2024', 'v': '/year/2024'},
                   {'n': '2023', 'v': '/year/2023'},
                   {'n': '2022', 'v': '/year/2022'},
                   {'n': '2021', 'v': '/year/2021'},
                   {'n': '2020', 'v': '/year/2020'}]},
        {'key': 'lang',
         'name': '语言',
         'value': [{'n': '全部', 'v': ''},
                   {'n': '国语', 'v': '/lang/国语'},
                   {'n': '英语', 'v': '/lang/英语'},
                   {'n': '粤语', 'v': '/lang/粤语'},
                   {'n': '韩语', 'v': '/lang/韩语'},
                   {'n': '日语', 'v': '/lang/日语'},
                   {'n': '其他', 'v': '/lang/其他'}, ]},
        {'key': 'by',
         'name': '排序',
         'value': [{'n': '最近更新', 'v': '/sortType/1/sortOrder/0'},
                   {'n': '添加时间', 'v': '/sortType/2/sortOrder/0'},
                   {'n': '人气高低', 'v': '/sortType/3/sortOrder/0'},
                   {'n': '评分高低', 'v': '/sortType/4/sortOrder/0'}]}
    ],
    '4': [
        {'key': 'type',
         'name': '类型',
         'value': [{'n': '全部', 'v': ''},
                   {'n': '国产动漫', 'v': '/type/75'},
                   {'n': '日韩动漫', 'v': '/type/76'},
                   {'n': '欧美动漫', 'v': '/type/77'}]},
        {'key': 'class',
         'name': '剧情',
         'value': [{'n': '全部', 'v': ''},
                   {'n': '喜剧', 'v': '/class/喜剧'},
                   {'n': '科幻', 'v': '/class/科幻'},
                   {'n': '热血', 'v': '/class/热血'},
                   {'n': '冒险', 'v': '/class/冒险'},
                   {'n': '动作', 'v': '/class/动作'},
                   {'n': '运动', 'v': '/class/运动'},
                   {'n': '战争', 'v': '/class/战争'},
                   {'n': '儿童', 'v': '/class/儿童'}]},
        {'key': 'area',
         'name': '地区',
         'value': [{'n': '全部', 'v': ''},
                   {'n': '中国大陆', 'v': '/area/中国大陆'},
                   {'n': '日本', 'v': '/area/日本'},
                   {'n': '美国', 'v': '/area/美国'},
                   {'n': '其他', 'v': '/area/其他'}]},
        {'key': 'year',
         'name': '时间',
         'value': [{'n': '全部', 'v': ''},
                   {'n': '2026', 'v': '/year/2026'},
                   {'n': '2025', 'v': '/year/2025'},
                   {'n': '2024', 'v': '/year/2024'},
                   {'n': '2023', 'v': '/year/2023'},
                   {'n': '2022', 'v': '/year/2022'},
                   {'n': '2021', 'v': '/year/2021'},
                   {'n': '2020', 'v': '/year/2020'},
                   {'n': '2019', 'v': '/year/2019'},
                   {'n': '2018', 'v': '/year/2018'},
                   {'n': '2017', 'v': '/year/2017'},
                   {'n': '2016', 'v': '/year/2016'},
                   {'n': '2015', 'v': '/year/2015'},
                   {'n': '2014', 'v': '/year/2014'},
                   {'n': '2013', 'v': '/year/2013'},
                   {'n': '2012', 'v': '/year/2012'},
                   {'n': '2011', 'v': '/year/2011'},
                   {'n': '2010', 'v': '/year/2010'}]},
        {'key': 'lang',
         'name': '语言',
         'value': [{'n': '全部', 'v': ''},
                   {'n': '国语', 'v': '/lang/国语'},
                   {'n': '英语', 'v': '/lang/英语'},
                   {'n': '日语', 'v': '/lang/日语'},
                   {'n': '其他', 'v': '/lang/其他'}]},
        {'key': 'by',
         'name': '排序',
         'value': [{'n': '最近更新', 'v': '/sortType/1/sortOrder/0'},
                   {'n': '添加时间', 'v': '/sortType/2/sortOrder/0'},
                   {'n': '人气高低', 'v': '/sortType/3/sortOrder/0'},
                   {'n': '评分高低', 'v': '/sortType/4/sortOrder/0'}]}
    ]
}
        }

    def homeVideoContent(self):
        video_list = []
        t = str(int(time.time() * 1000))
        # t = '1723292093234'
        data = f'key=cb808529bae6b6be45ecfab29a4889bc&t={t}'
        data_md5 = hashlib.md5(data.encode()).hexdigest()
        data_sha1 = hashlib.sha1(data_md5.encode()).hexdigest()
        h = {
            "User-Agent": self.ua,
            'referer': self.home_url, 't': t, 'sign': data_sha1}
        try:
            res = requests.get(f'{self.home_url}/api/mw-movie/anonymous/home/hotSearch', headers=h)
            data_list = res.json()['data']
            for i in data_list:
                video_list.append(
                    {
                        'vod_id': i['vodId'],
                        'vod_name': i['vodName'],
                        'vod_pic': i['vodPic'],
                        'vod_remarks': i['vodVersion'] if i['typeId1'] == 1 else i['vodRemarks']
                    }
                )
        except requests.RequestException as e:
            return {
                'list': [],
                'parse': 0,
                'jx': 0
            }

        return {
            'list': video_list,
            'parse': 0,
            'jx': 0
        }

    def categoryContent(self, cid, page, filter, ext):
        t = cid
        _type = ext.get('type') if ext.get('type') else ''
        __class = ext.get('class') if ext.get('class') else ''
        _area = ext.get('area') if ext.get('area') else ''
        _year = ext.get('year') if ext.get('year') else ''
        _lang = ext.get('lang') if ext.get('lang') else ''
        _by = ext.get('by') if ext.get('by') else ''
        video_list = []
        h = {
            "User-Agent": self.ua,
            'referer': self.home_url,
        }
        try:
            res = requests.get(
                f'{self.home_url}/vod/show/id/{t}{_type}{__class}{_area}{_year}{_lang}{_by}/page/{page}',
                headers=h)
            aa = re.findall(r'\\"list\\":(.*?)}}}]', res.text)
            if not aa:
                return {'list': [], 'parse': 0, 'jx': 0}
            raw = aa[0]
            # 部分条目简介等字段含未转义引号，整段 json.loads 会失败（电视剧/动漫更常见）
            data_list = None
            try:
                bb = raw
                while '\\"' in bb:
                    bb = bb.replace('\\"', '"')
                data_list = json.loads(bb)
            except Exception:
                data_list = None
            if data_list is not None:
                for i in data_list:
                    video_list.append(
                        {
                            'vod_id': i['vodId'],
                            'vod_name': i['vodName'],
                            'vod_pic': i['vodPic'],
                            'vod_remarks': i.get('vodVersion') if i.get('typeId1') == 1 else i.get('vodRemarks', '')
                        }
                    )
            else:
                # 兜底：字段级正则提取，跳过脏 JSON
                blob = raw.replace('\\"', '"')
                for m in re.finditer(
                    r'\{"vodId":(\d+).*?"typeId1":(\d+).*?"vodName":"(.*?)".*?"vodPic":"(.*?)"',
                    blob, re.DOTALL
                ):
                    vod_id, type_id1, vod_name, vod_pic = m.group(1), m.group(2), m.group(3), m.group(4)
                    seg = m.group(0)
                    remarks = ''
                    vm = re.search(r'"vodVersion":"(.*?)"', seg)
                    rm = re.search(r'"vodRemarks":"(.*?)"', seg)
                    if type_id1 == '1' and vm:
                        remarks = vm.group(1)
                    elif rm:
                        remarks = rm.group(1)
                    elif vm:
                        remarks = vm.group(1)
                    video_list.append(
                        {
                            'vod_id': vod_id,
                            'vod_name': vod_name,
                            'vod_pic': vod_pic,
                            'vod_remarks': remarks
                        }
                    )
        except requests.RequestException as e:
            return {'list': [], 'msg': e}
        return {'list': video_list, 'parse': 0, 'jx': 0}

    def detailContent(self, did):
        ids = did[0]
        video_list = []
        t = str(int(time.time() * 1000))
        # t = '1723292093234'
        data = f'id={ids}&key=cb808529bae6b6be45ecfab29a4889bc&t={t}'
        data_md5 = hashlib.md5(data.encode()).hexdigest()
        data_sha1 = hashlib.sha1(data_md5.encode()).hexdigest()
        h = {
            "User-Agent": self.ua,
            'referer': self.home_url,
            't': t, 'sign': data_sha1
        }
        try:
            res = requests.get(f'{self.home_url}/api/mw-movie/anonymous/video/detail?id={ids}', headers=h)
            data = res.json()['data']
            play_list = data['episodeList']
            vod_play_url = []
            for i in play_list:
                name = i['name']
                url = ids + '/' + str(i['nid'])
                vod_play_url.append(name + '$' + url)

            video_list.append(
                {
                    'type_name': data['typeName'],
                    'vod_id': ids,
                    'vod_name': data['vodName'],
                    'vod_remarks': data['vodRemarks'],
                    'vod_year': data['vodYear'],
                    'vod_area': data['vodArea'],
                    'vod_actor': data['vodActor'],
                    'vod_director': data['vodDirector'],
                    'vod_content': data['vodContent'],
                    'vod_play_from': '金牌APP',
                    'vod_play_url': '#'.join(vod_play_url)

                }
            )
        except requests.RequestException as e:
            return {'list': [], 'msg': e}
        return {"list": video_list, 'parse': 0, 'jx': 0}

    def searchContent(self, key, quick, page='1'):
        wd = key
        video_list = []
        t = str(int(time.time() * 1000))
        data = f'keyword={wd}&pageNum={page}&pageSize=12&key=cb808529bae6b6be45ecfab29a4889bc&t={t}'
        data_md5 = hashlib.md5(data.encode()).hexdigest()
        data_sha1 = hashlib.sha1(data_md5.encode()).hexdigest()
        h = {
            "User-Agent": self.ua,
            'referer': self.home_url,
            't': t, 'sign': data_sha1
        }
        try:
            response = requests.get(
                f'{self.home_url}/api/mw-movie/anonymous/video/searchByWord?keyword={wd}&pageNum={page}&pageSize=12',
                headers=h,
            )
            data_list = response.json()['data']['result']['list']
            for i in data_list:
                video_list.append(
                    {
                        'vod_id': i['vodId'],
                        'vod_name': i['vodName'],
                        'vod_pic': i['vodPic'],
                        'vod_remarks': i['vodVersion'] if i['typeId1'] == 1 else i['vodRemarks']
                    }
                )
        except requests.RequestException as e:
            return {'list': [], 'msg': e}
        return {'list': video_list, 'parse': 0, 'jx': 0}

    def playerContent(self, flag, pid, vipFlags):
        url = pid
        play_url = self.error_url
        data = url.split('/')
        _id = data[0]
        _nid = data[1]
        t = str(int(time.time() * 1000))
        # t = '1723292093234'
        data = f'id={_id}&nid={_nid}&key=cb808529bae6b6be45ecfab29a4889bc&t={t}'
        data_md5 = hashlib.md5(data.encode()).hexdigest()
        data_sha1 = hashlib.sha1(data_md5.encode()).hexdigest()
        h = {
            "User-Agent": self.ua,
            'referer': self.home_url,
            't': t, 'sign': data_sha1
        }
        h2 = {
            "User-Agent": self.ua,
        }
        try:
            res = requests.get(
                f'{self.home_url}/api/mw-movie/anonymous/v2/video/episode/url?id={_id}&nid={_nid}',
                headers=h)
            play_url = res.json()['data']['list'][0]['url']
        except requests.RequestException as e:
            return {"url": play_url, "header": h2, "parse": 0, "jx": 0}

        return {"url": play_url, "header": h2, "parse": 0, "jx": 0}

    def localProxy(self, params):
        pass

    def destroy(self):
        return 'destroy ok'

if __name__ == '__main__':
    pass
