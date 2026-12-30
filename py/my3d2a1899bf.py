#coding=utf-8
#!/usr/bin/python
# -*- coding: utf-8 -*-
# 🎵 五大音乐平台聚合 —— TVBox / OK影视 原生 py 源（Spider 契约）
# 平台：网易云音乐 / 酷狗音乐 / QQ音乐 / 哔哩哔哩 / 开心汽水
# 原理：各平台签名加密(EAPI/wbi等)极复杂，Python 重写不现实；本源只做薄包装，
#       搜索/播放全部走本站 /mbridge 接口，由服务端 require 已修好的 Node 插件真实调用。
# 用法：在 OK影视「点播」里订阅本源静态地址（带 sharecode），搜歌选平台，点歌即播。
# ==================== 本站内置精修源 ====================
# 归属：本项目内置成品源，非外链引用。源文件 mypy/my3d2a1899bf.py，
#       静态地址 /my/my3d2a1899bf.py?sharecode=... 不变，订阅端刷新即生效。
# 站点/名称：🎵 听了么·酷我音乐
# 维护：坏了先取静态地址确认源码完整，再按本文件 home/category/detail/play 对应接口排查；
#       改完 python3 -m py_compile 校验语法，经 /my/ 静态地址即时生效（改文件无需重启）。
# ======================================================

import re
import sys
import json
import time
import base64
import urllib.parse
from urllib.parse import quote

# ---- requests 兼容层（部分壳不带 requests 时用标准库兜底）----
try:
    import requests as _rq
    if not hasattr(_rq, "get") or not hasattr(_rq, "Session"):
        raise ImportError("incomplete requests")
    requests = _rq
except Exception:
    import urllib.request as _uq
    import ssl as _ssl
    class _Resp:
        def __init__(self, text="", headers=None, status=200):
            self.text = text; self.content = text.encode("utf-8", "ignore")
            self.status_code = status; self.encoding = "utf-8"
            self.apparent_encoding = "utf-8"; self.headers = headers or {}
        def json(self): return json.loads(self.text)
    class _Session:
        def __init__(self): self.headers = {}
        def _do(self, url, headers=None, timeout=15, verify=True):
            h = dict(self.headers); h.update(headers or {})
            ctx = _ssl.create_default_context()
            ctx.check_hostname = False; ctx.verify_mode = _ssl.CERT_NONE
            try:
                with _uq.urlopen(_uq.Request(url, headers=h), timeout=timeout, context=ctx) as r:
                    raw = r.read(); ct = r.headers.get("Content-Type", "")
                    m = re.search(r"charset=([\w-]+)", ct, re.I); enc = m.group(1) if m else "utf-8"
                    try: txt = raw.decode(enc, "ignore")
                    except Exception: txt = raw.decode("utf-8", "ignore")
                    return _Resp(txt, dict(r.headers), r.status)
            except Exception: return _Resp("")
        def get(self, url, **kw): return self._do(url, kw.get("headers"), kw.get("timeout", 15))
        def post(self, url, **kw): return self._do(url, kw.get("headers"), kw.get("timeout", 15))
    class _Shim:
        @staticmethod
        def get(url, headers=None, timeout=15, verify=True, params=None, **kw):
            if params:
                sep = "&" if "?" in url else "?"
                url = url + sep + urllib.parse.urlencode(params)
            return _Session()._do(url, headers, timeout, verify)
        @staticmethod
        def Session(): return _Session()
    requests = _Shim()

# ---- 兼容层结束 ----
# 🎵 听了么（酷我音乐）—— TVBox / OK影视 原生 py 源（Spider 契约）
# 由洛雪 cat 脚本 tingge.js 转写；搜索/歌单/播放/歌词全部走酷我官方接口。
# 订阅地址见本站「成品 Py 源」列表。
import json as _json
import sys as _sys
from urllib.parse import quote as _quote

sys.path.append('..')
try:
    from base.spider import Spider as BaseSpider
except Exception:
    class BaseSpider(object):
        def init(self, extend=''): pass

UA = 'Mozilla/5.0 (Linux; Android 12; Mobile) AppleWebKit/537.36 Chrome/120.0.0.0 Mobile Safari/537.36'
KW_API = 'http://wapi.kuwo.cn/api/pc/classify/playlist/getRcmPlayList?loginUid=0&loginSid=0&appUid=76039576&rn=30&order={order}&pn={pg}'
PL_API = 'http://nplserver.kuwo.cn/pl.svc?op=getlistinfo&pid={pid}&pn=0&rn=200&encode=utf8&keyset=pl2012&identity=kuwo&pcmp4=1&vipver=MUSIC_9.1.1.2_BCS2&newver=1'
PLAY_API = 'http://nmobi.kuwo.cn/mobi.s?f=web&user=0&source=kwplayerhd_ar_4.3.0.8_tianbao_T1A_qirui.apk&type=convert_url_with_sign&rid={rid}&br={br}'
LRC_API = 'http://m.kuwo.cn/newh5/singles/songinfoandlrc?musicId={rid}'
SEARCH_API = 'https://search.kuwo.cn/r.s?client=kt&all={kw}&pn=0&rn=20&vipver=1&ft=music&encoding=utf8&rformat=json&mobi=1'
DEF_PIC = 'https://p1.music.126.net/SUeqMM8HOIpHv9Nhl9qt9w==/109951165647004069.jpg'


class Spider(BaseSpider):
    def init(self, extend=''):
        self.s = requests.Session()
        try: self.s.headers.update({'User-Agent': UA, 'Referer': 'http://www.kuwo.cn/'})
        except Exception: pass

    def getName(self):
        return '听了么·酷我音乐'

    def isVideoFormat(self, url):
        return bool(re.search(r'\.(m3u8|mp4|m4a|mp3|aac)(\?|$)', url or '', re.I))

    def manualVideoCheck(self):
        return False

    def destroy(self):
        try: self.s.close()
        except Exception: pass

    def _jsonp(self, text):
        # 酷我部分接口返回 jsonp：callback({...})；纯 JSON 直接解析
        # 注意：纯 JSON 内部字段值可能含括号，不能盲目 find('(')/rfind(')')
        t = (text or '').strip()
        if t.startswith('{') or t.startswith('['):
            return _json.loads(t)
        i, j = t.find('('), t.rfind(')')
        if i >= 0 and j > i:
            t = t[i + 1:j]
        return _json.loads(t)

    def _get(self, url, timeout=12):
        try:
            r = self.s.get(url, headers={'User-Agent': UA, 'Referer': 'http://www.kuwo.cn/'}, timeout=timeout)
            return self._jsonp(r.text)
        except Exception:
            return {}

    def homeContent(self, filter):
        return {'class': [{'type_id': 'hot', 'type_name': '热门歌单'},
                          {'type_id': 'new', 'type_name': '新歌推荐'}],
                'filters': {}, 'list': []}

    def homeVideoContent(self):
        return self.categoryContent('hot', '1', False, {})

    def _playlists(self, order, pg):
        try:
            j = self._get(KW_API.format(order=order, pg=pg))
            data = (j.get('data') or {})
            data = data.get('data') or data.get('list') or []
            out = []
            for it in data or []:
                out.append({
                    'vod_name': it.get('name') or it.get('title') or '未命名歌单',
                    'vod_id': str(it.get('id') or it.get('pid') or ''),
                    'vod_pic': it.get('img') or it.get('pic') or it.get('cover') or DEF_PIC,
                    'vod_remarks': it.get('info') or it.get('uname') or it.get('userName') or '',
                    'type_name': order,
                })
            return out
        except Exception:
            return []

    def categoryContent(self, tid, pg, filter, extend):
        return {'list': self._playlists(tid, pg), 'page': int(pg or 1),
                'pagecount': 999, 'limit': 30, 'total': 999}

    def searchContent(self, key, quick, pg='1'):
        url = SEARCH_API.format(kw=_quote(key))
        out = []
        try:
            j = self._get(url)
            for it in (j.get('abslist') or []):
                rid = str(it.get('MUSICRID') or '')
                if not rid:
                    continue
                mid = rid.replace('MUSIC_', '')
                name = it.get('NAME') or '未知歌曲'
                artist = it.get('ARTIST') or ''
                out.append({
                    'vod_name': name + (' - ' + artist if artist else ''),
                    'vod_id': 'song|' + mid,
                    'vod_pic': it.get('hts_MVPIC') or '',
                    'vod_remarks': '酷我音乐',
                    'type_name': 'search',
                })
        except Exception:
            pass
        return {'list': out, 'page': int(pg or 1)}

    def detailContent(self, ids):
        pid = str(ids[0]).strip()
        # 搜索结果的 vod_id 带 song| 前缀（纯歌曲 ID），直接生成单曲条目，避免当成歌单解析失败
        if pid.startswith('song|'):
            nm = '酷我单曲'
            pic = ''
            pid = pid[5:]
            try:
                j = self._get(LRC_API.format(rid=pid))
                d = (j.get('data') or {})
                nm = d.get('songName') or d.get('songname') or nm
                pic = d.get('songpic') or d.get('pic') or ''
            except Exception:
                pass
            return {'list': [{
                'vod_id': pid, 'vod_name': nm, 'vod_pic': pic or DEF_PIC,
                'vod_content': '', 'vod_play_from': '酷我音乐',
                'vod_play_url': '播放$' + pid + '&&' + pic,
            }]}
        try:
            j = self._get(PL_API.format(pid=pid))
            songs = j.get('musiclist') or []
            eps = []
            for it in songs:
                rid = str(it.get('id') or '')
                if not rid:
                    continue
                song = str(it.get('name') or it.get('SONGNAME') or it.get('displaysongname') or '')
                artist = str(it.get('artist') or it.get('ARTIST') or it.get('FARTIST') or it.get('displayartistname') or '')
                nm = (song + (' [' + artist + ']' if artist else '')).replace('#', ' ').replace('$', ' ')
                apic = it.get('albumpic') or ''
                arpic = it.get('artistPic') or ''
                eps.append(nm + '$' + rid + '&&' + apic + '&&' + arpic)
            return {'list': [{
                'vod_id': pid,
                'vod_name': j.get('name') or j.get('title') or '酷我歌单',
                'vod_pic': j.get('pic') or j.get('img') or DEF_PIC,
                'vod_content': j.get('info') or j.get('desc') or '',
                'vod_play_from': '酷我歌单',
                'vod_play_url': '#'.join(eps),
            }]}
        except Exception:
            return {'list': []}

    def _playurl(self, rid, br):
        try:
            j = self._get(PLAY_API.format(rid=rid, br=br))
            return str(((j.get('data') or {}).get('url') or '')).strip()
        except Exception:
            return ''

    def _lyric(self, rid):
        try:
            j = self._get(LRC_API.format(rid=rid))
            lines = (j.get('data') or {}).get('lrclist') or []
            res = []
            for it in lines:
                try:
                    t = float(it.get('time') or 0)
                    mm = str(int(t // 60)).zfill(2)
                    ss = str(int(t % 60)).zfill(2)
                    ms = str(int((t % 1) * 100)).zfill(2)
                    res.append('[%s:%s.%s]%s' % (mm, ss, ms, it.get('lineLyric') or ''))
                except Exception:
                    pass
            return '\n'.join(res)
        except Exception:
            return ''

    def playerContent(self, flag, id, vipFlags):
        parts = str(id).split('&&')
        first = parts[0] if parts else ''
        song_id = first.split('$')[-1] if '$' in first else first
        apic = parts[1] if len(parts) > 1 else ''
        arpic = parts[2] if len(parts) > 2 else ''
        pic = apic or arpic
        if self.isVideoFormat(song_id):
            return {'parse': 0, 'jx': 0, 'url': song_id, 'pic': pic,
                    'header': {'User-Agent': UA}}
        url = self._playurl(song_id, '320kmp3') or self._playurl(song_id, '128kmp3')
        return {'parse': 0, 'jx': 0, 'url': url, 'pic': pic,
                'cover': apic, 'lrc': self._lyric(song_id),
                'header': {'User-Agent': UA, 'Referer': 'http://www.kuwo.cn/'}}
