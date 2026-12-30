# -*- coding: utf-8 -*-
# 围观短剧 (ShortWeiguan / api.drama.9ddm.com) Py 源
# 逆向自 sun.json 内置 spider APK -> classes.dex :: Lcom/github/catvod/spider/ShortWeiguan;
# ==================== 本站内置精修源 ====================
# 归属：本项目内置成品源，非外链引用。源文件 mypy/my43f9cb5c78.py，
#       改动直接改本文件；静态地址 /my/<本文件id>.py?sharecode=... 不变，订阅端刷新即生效。
# 站点/名称：围观短剧
# 维护要点 / 排查顺序（改之前先读）：
#   播放为 mp4 直链。若全部失效：先抓 /api/play 看返回的直链是否 302 / 加了防盗链；
#   站点接口路径或签名变更时，改本文件 categoryContent / detailContent / playerContent 对应的 API 常量。
# ======================================================

import sys, json, base64, hashlib, random, string, urllib.parse

sys.path.append('..')
try:
    from base.spider import Spider as A
except Exception:
    try:
        from base.spider import BaseSpider as A
    except Exception:
        class A(object):
            def __init__(self): self.extend = ''
            def getDependence(self): return []
            def homeVideoContent(self): return {}
            def isVideoFormat(self, url): return False
            def manualVideoCheck(self): return False
            def action(self, action): return {}
            def destroy(self): pass

try:
    import requests
    _HAS_REQ = True
except Exception:
    _HAS_REQ = False
    import urllib.request

API = 'https://api.drama.9ddm.com/drama/home'
UA = 'okhttp/5.1.0'

def device_query():
    # 原版：device_name=Build.MODEL, device_owning_firm=Build.BRAND,
    # clientInfo=md5(10位随机字母数字)。服务端不校验具体值，用固定值即可。
    ci = hashlib.md5('weiguanpy001'.encode('utf-8')).hexdigest()
    return ('?version_code=1600&version_name=1.6.0&device_name=Pixel'
            '&device_type=phone&is_first_day=true&is_first_24h=true'
            '&app_launch_way=icon&default_homepage=homepage_interaction'
            '&device_owning_firm=Google&font_scale=default&os_type=1'
            '&clientInfo=' + ci)

HEADERS = {'User-Agent': UA, 'Content-Type': 'application/json; charset=utf-8'}

def http_get(url, timeout=15):
    if _HAS_REQ:
        r = requests.get(url, headers=HEADERS, timeout=timeout)
        r.raise_for_status()
        return r.text
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode('utf-8', 'ignore')

def http_post(url, obj, timeout=15):
    body = json.dumps(obj, ensure_ascii=False).encode('utf-8')
    if _HAS_REQ:
        r = requests.post(url, data=body, headers=HEADERS, timeout=timeout)
        r.raise_for_status()
        return r.text
    req = urllib.request.Request(url, data=body, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode('utf-8', 'ignore')

def b64e(s):
    return base64.b64encode(s.encode('utf-8')).decode('ascii')

def b64d(s):
    return base64.b64decode(s).decode('utf-8', 'ignore')

def vitem(book):
    oid = book.get('oneId', '')
    if not oid:
        return None
    return {
        'vod_id': str(oid),
        'vod_name': book.get('title', ''),
        'vod_pic': book.get('horzPoster', '') or '',
        'vod_remarks': ('%s集' % book.get('episodeCount', '')).strip() if book.get('episodeCount') else '',
    }

def parse_list(data):
    arr = (data or {}).get('data') or []
    out = []
    for b in arr:
        it = vitem(b)
        if it:
            out.append(it)
    return out

class Spider(A):
    def __init__(self):
        super(Spider, self).__init__()
        self.name = '围观短剧'

    def getName(self):
        return '围观短剧'

    def init(self, extend=''):
        self.extend = extend or ''
        return

    def isVideoFormat(self, url):
        return any(x in (url or '').lower() for x in ('.mp4', '.m3u8', '.mkv', '.avi', '.flv'))

    def manualVideoCheck(self):
        return False

    def homeVideoContent(self):
        # 首页用第一个分类(都市)的内容
        try:
            return self.categoryContent('都市', '1', False, {})
        except Exception:
            return {'list': []}

    def homeContent(self, filter):
        result = {'class': [], 'list': []}
        try:
            j = json.loads(http_get(API + '/shortVideoTags' + device_query()))
            tags = j.get('tags') or []
            result['class'] = [{'type_name': t, 'type_id': t} for t in tags]
            result['list'] = self.categoryContent(tags[0], '1', False, {})['list'] if tags else []
        except Exception:
            pass
        return result

    def categoryContent(self, tid, pg, filter, extend):
        result = {'list': [], 'page': pg, 'pagecount': 1, 'limit': 30, 'total': 0}
        try:
            body = {'audience': '全部', 'order': '最新', 'page': int(pg),
                    'pageSize': 30, 'searchWord': '', 'subject': tid or ''}
            j = json.loads(http_post(API + '/search' + device_query(), body))
            result['list'] = parse_list(j)
            result['pagecount'] = 999
            result['total'] = 999999
        except Exception:
            pass
        return result

    def searchContent(self, key, quick, pg=1):
        result = {'list': [], 'page': pg, 'pagecount': 1, 'limit': 30, 'total': 0}
        try:
            body = {'audience': '', 'order': '', 'page': int(pg),
                    'pageSize': 30, 'searchWord': str(key).strip(), 'subject': ''}
            j = json.loads(http_post(API + '/search' + device_query(), body))
            result['list'] = parse_list(j)
        except Exception:
            pass
        return result

    def detailContent(self, ids):
        if not ids:
            return {'list': []}
        oid = str(ids[0])
        try:
            url = (API + '/shortVideoDetail' + device_query() +
                   '&oneId=' + urllib.parse.quote(oid) +
                   '&page=1&pageSize=1000&userId=0&queryAll=true')
            j = json.loads(http_get(url))
        except Exception:
            return {'list': []}
        vod = {
            'vod_id': oid,
            'vod_name': j.get('title', ''),
            'vod_pic': j.get('vertPoster', '') or '',
            'type_name': '短剧',
            'vod_content': j.get('description', '') or '',
            'vod_play_from': '围观剧场',
            'vod_play_url': '',
        }
        eps = []
        for ch in (j.get('data') or []):
            order = ch.get('playOrder', '')
            vcl = ch.get('videoClarityList') or []
            if not order or not vcl:
                continue
            # 原版做法：把清晰度数组 JSON 整体 base64 作为集地址
            eps.append('%s$%s' % (order, b64e(json.dumps(vcl, ensure_ascii=False))))
        if eps:
            vod['vod_play_url'] = '#'.join(eps)
        return {'list': [vod]}

    def playerContent(self, flag, id, vipFlags):
        u = ''
        sid = str(id)
        # id 可能是 base64，也可能带「集名$base64」前缀
        if 'http' in sid and ('.mp4' in sid or '.m3u8' in sid):
            u = sid
        else:
            b = sid
            if '$' in sid:
                b = sid.split('$', -1)[-1]
            try:
                arr = json.loads(b64d(b))
                if isinstance(arr, list):
                    # 取第一个可用 url（通常 1080P）
                    for it in arr:
                        url = it.get('url', '') if isinstance(it, dict) else ''
                        if url and ('http' in url):
                            u = url
                            break
            except Exception:
                pass
        # 严格只返回 playUrl 单字段：OK影视 会把 url+playUrl 拼接，多设 url 会导致地址重复 0KB/s
        return {'parse': 0, 'playUrl': u, 'header': ''}

    def localProxy(self, param):
        return None

    def destroy(self):
        pass
