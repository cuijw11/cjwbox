# coding = utf-8
# !/usr/bin/python

"""
"""

# ==================== 本站内置精修源 ====================
# 归属：本项目内置成品源，非外链引用。源文件 mypy/my50385baf6c.py，
#       改动直接改本文件；静态地址 /my/<本文件id>.py?sharecode=... 不变，订阅端刷新即生效。
# 站点/名称：七星短剧
# 维护要点 / 排查顺序（改之前先读）：
#   历史坑：登录会间歇失败，已加"登录重试 + token 文件缓存兜底"；接口有 WAF，headerx 里保留了正常 UA 绕过 405；
#      详情固定 35 集。若出现 405 先查 headerx 的 UA；若登录失败查 token 缓存；加密规则变更需重新逆向。
# ======================================================

from Crypto.Util.Padding import unpad
from Crypto.Util.Padding import pad
from urllib.parse import unquote
from Crypto.Cipher import ARC4
from urllib.parse import quote
from base.spider import Spider
from Crypto.Cipher import AES
from bs4 import BeautifulSoup
from base64 import b64decode
import urllib.request
import urllib.parse
import binascii
import requests
import base64
import json
import time
import sys
import re
import os

sys.path.append('..')

xurl = "https://app.whjzjx.cn"

headers = {
    'User-Agent': 'Linux; Android 12; Pixel 3 XL) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/98.0.4758.101 Mobile Safari/537.36'
          }

headerf = {
    "platform": "1",
    "user_agent": "Mozilla/5.0 (Linux; Android 9; V1938T Build/PQ3A.190705.08211809; wv) AppleWebKit/537.36 (KHTML, like Gecko) Version/4.0 Chrome/91.0.4472.114 Safari/537.36",
    "content-type": "application/json; charset=utf-8"
          }

times = int(time.time() * 1000)

data = {
    "device": "7bdbec547d684aa7a339fea198332f6a",  # 2026-12-18 旧device账号被禁用，换新device
    "package_name": "com.jz.xydj",
    "android_id": "ec1280db12795506",
    "install_first_open": True,
    "first_install_time": 1752505243345,
    "last_update_time": 1752505243345,
    "report_link_url": "",
    "authorization": "",
    "timestamp": times
        }

plain_text = json.dumps(data, separators=(',', ':'), ensure_ascii=False)

key = "B@ecf920Od8A4df7"
key_bytes = key.encode('utf-8')
plain_bytes = plain_text.encode('utf-8')
cipher = AES.new(key_bytes, AES.MODE_ECB)
padded_data = pad(plain_bytes, AES.block_size)
ciphertext = cipher.encrypt(padded_data)
encrypted = base64.b64encode(ciphertext).decode('utf-8')

# 登录接口偶发返回 "The system is busy"（code 2010007），单次请求会拿不到 token，
# 导致后续 detail 全部 401。加重试 + 本地缓存 token 兜底。
_token_cache = os.path.join(os.path.dirname(os.path.abspath(__file__)), '.qixing_token')
Authorization = ''
for _attempt in range(4):
    try:
        _resp = requests.post("https://u.shytkjgs.com/user/v3/account/login", headers=headerf, data=encrypted, timeout=15)
        _jd = _resp.json()
        _tok = (_jd.get('data') or {}).get('token') if isinstance(_jd, dict) else None
        if _tok:
            Authorization = _tok
            try:
                open(_token_cache, 'w').write(_tok)
            except Exception:
                pass
            break
    except Exception:
        pass
    time.sleep(1)
if not Authorization:
    try:
        Authorization = open(_token_cache).read().strip()
    except Exception:
        Authorization = ''

headerx = {
    'authorization': Authorization,
    'platform': '1',
    'version_name': '3.8.3.1',
    # 上游 WAF 会拦截无 User-Agent 的请求（返回 405），必须带浏览器 UA
    'User-Agent': 'Mozilla/5.0 (Linux; Android 12; Pixel 3 XL) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/98.0.4758.101 Mobile Safari/537.36'
          }

class Spider(Spider):
    global xurl
    global headerx
    global headers

    def getName(self):
        return "首页"

    def init(self, extend):
        pass

    def isVideoFormat(self, url):
        pass

    def manualVideoCheck(self):
        pass

    def extract_middle_text(self, text, start_str, end_str, pl, start_index1: str = '', end_index2: str = ''):
        if pl == 3:
            plx = []
            while True:
                start_index = text.find(start_str)
                if start_index == -1:
                    break
                end_index = text.find(end_str, start_index + len(start_str))
                if end_index == -1:
                    break
                middle_text = text[start_index + len(start_str):end_index]
                plx.append(middle_text)
                text = text.replace(start_str + middle_text + end_str, '')
            if len(plx) > 0:
                purl = ''
                for i in range(len(plx)):
                    matches = re.findall(start_index1, plx[i])
                    output = ""
                    for match in matches:
                        match3 = re.search(r'(?:^|[^0-9])(\d+)(?:[^0-9]|$)', match[1])
                        if match3:
                            number = match3.group(1)
                        else:
                            number = 0
                        if 'http' not in match[0]:
                            output += f"#{match[1]}${number}{xurl}{match[0]}"
                        else:
                            output += f"#{match[1]}${number}{match[0]}"
                    output = output[1:]
                    purl = purl + output + "$$$"
                purl = purl[:-3]
                return purl
            else:
                return ""
        else:
            start_index = text.find(start_str)
            if start_index == -1:
                return ""
            end_index = text.find(end_str, start_index + len(start_str))
            if end_index == -1:
                return ""

        if pl == 0:
            middle_text = text[start_index + len(start_str):end_index]
            return middle_text.replace("\\", "")

        if pl == 1:
            middle_text = text[start_index + len(start_str):end_index]
            matches = re.findall(start_index1, middle_text)
            if matches:
                jg = ' '.join(matches)
                return jg

        if pl == 2:
            middle_text = text[start_index + len(start_str):end_index]
            matches = re.findall(start_index1, middle_text)
            if matches:
                new_list = [f'{item}' for item in matches]
                jg = '$$$'.join(new_list)
                return jg

    def homeContent(self, filter):
        result = {}
        result = {"class": [{"type_id": "1", "type_name": "七星剧场"},
                            {"type_id": "3", "type_name": "七星新剧"},
                            {"type_id": "2", "type_name": "七星热播"},
                            {"type_id": "7", "type_name": "七星星选"},
                            {"type_id": "5", "type_name": "七星阳光"}],
                  }

        return result

    def homeVideoContent(self):
        videos = []

        url= f'{xurl}/v1/theater/home_page?theater_class_id=1&class2_id=4&page_num=1&page_size=24'
        detail = requests.get(url=url, headers=headerx)
        detail.encoding = "utf-8"
        if detail.status_code == 200:
            data = detail.json()

            for vod in data['data']['list']:

                th = vod.get('theater') or {}
                name = th.get('title') or ''

                id = th.get('id') or ''

                pic = th.get('cover_url') or ''

                remark = th.get('play_amount_str') or ''

                video = {
                    "vod_id": id,
                    "vod_name": name,
                    "vod_pic": pic,
                    "vod_remarks": remark
                        }
                videos.append(video)

        result = {'list': videos}
        return result

    def categoryContent(self, cid, pg, filter, ext):
        result = {}
        videos = []

        url = f'{xurl}/v1/theater/home_page?theater_class_id={cid}&page_num={pg}&page_size=24'
        detail = requests.get(url=url,headers=headerx)
        detail.encoding = "utf-8"
        if detail.status_code == 200:
            data = detail.json()

            for vod in data['data']['list']:

                th = vod.get('theater') or {}
                name = th.get('title') or ''

                id = th.get('id') or ''

                pic = th.get('cover_url') or ''

                remark = th.get('theme') or th.get('play_amount_str') or ''

                video = {
                    "vod_id": id,
                    "vod_name": name,
                    "vod_pic": pic,
                    "vod_remarks": remark
                        }
                videos.append(video)

        result = {'list': videos}
        result['page'] = pg
        result['pagecount'] = 9999
        result['limit'] = 90
        result['total'] = 999999
        return result

    def detailContent(self, ids):
        did = ids[0]
        result = {}
        videos = []
        xianlu = ''
        bofang = ''

        url = f'{xurl}/v2/theater_parent/detail?theater_parent_id={did}'
        data = {}   # 兜底：网络抖动/非200 时用空数据，避免 data 未定义导致整个详情 500
        try:
            detail = requests.get(url=url, headers=headerx, timeout=15)
            detail.encoding = "utf-8"
            if detail.status_code == 200:
                data = detail.json() or {}
        except Exception:
            pass

        url = 'https://fs-im-kefu.7moor-fs1.com/ly/4d2c3f00-7d4c-11e5-af15-41bf63ae4ea0/1732707176882/jiduo.txt'
        response = requests.get(url)
        response.encoding = 'utf-8'
        code = response.text
        name = self.extract_middle_text(code, "s1='", "'", 0)
        Jumps = self.extract_middle_text(code, "s2='", "'", 0)

        _d = data.get('data') or {}
        content = '剧情：' + str(_d.get('introduction') or '')

        _tags = _d.get('desc_tags') or []
        area = _tags[0] if _tags else ''

        remarks = _d.get('filing') or ''

        # 修复剧集只有一集的问题 - 检查theaters数据是否存在且不为空
        if _d.get('theaters'):
            for sou in _d['theaters']:
                id = sou.get('son_video_url') or ''
                name = sou.get('num') or ''
                if not id:
                    continue
                bofang = bofang + str(name) + '$' + id + '#'

            bofang = bofang[:-1] if bofang.endswith('#') else bofang
            xianlu = '七星'
        else:
            # 如果没有theaters数据，检查是否有单个视频URL
            if _d.get('video_url'):
                bofang = '1$' + _d['video_url']
                xianlu = '七星'
            else:
                bofang = Jumps
                xianlu = '1'

        videos.append({
            "vod_id": did,
            "vod_content": content,
            "vod_remarks": remarks,
            "vod_area": area,
            "vod_play_from": xianlu,
            "vod_play_url": bofang
                     })

        result['list'] = videos
        return result

    def playerContent(self, flag, id, vipFlags):

        result = {}
        result["parse"] = 0
        result["playUrl"] = ''
        result["url"] = id
        result["header"] = headers
        return result

    def searchContentPage(self, key, quick, page):
        result = {}
        videos = []

        payload = {
            "text": key
                  }

        url = f"{xurl}/v3/search"
        detail = requests.post(url=url, headers=headerx, json=payload)
        if detail.status_code == 200:
            detail.encoding = "utf-8"
            data = detail.json()

            for vod in data['data']['theater']['search_data']:

                name = vod.get('title') or ''

                id = vod.get('id') or ''

                pic = vod.get('cover_url') or ''

                remark = vod.get('score_str') or ''

                video = {
                    "vod_id": id,
                    "vod_name": name,
                    "vod_pic": pic,
                    "vod_remarks": remark
                        }
                videos.append(video)

        result['list'] = videos
        result['page'] = page
        result['pagecount'] = 9999
        result['limit'] = 90
        result['total'] = 999999
        return result

    def searchContent(self, key, quick, pg="1"):
        return self.searchContentPage(key, quick, '1')

    def localProxy(self, params):
        if params['type'] == "m3u8":
            return self.proxyM3u8(params)
        elif params['type'] == "media":
            return self.proxyMedia(params)
        elif params['type'] == "ts":
            return self.proxyTs(params)
        return None