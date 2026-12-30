# -*- coding: utf-8 -*-
# 剧迷 TVBox Python 源（由本地包 jvmi.json + kanketv.min.js 协议转写）
# 协议：COS 引导 -> RC4 解出 pgKey/yryKey -> AES-256-CBC 还原 pgUrl/yryUrl
# 仅用于个人学习爬虫技术，所有内容来自源站。

import base64
import hashlib
import json
import re
import time
from urllib.parse import quote, unquote

try:
    import requests

    HAS_REQUESTS = True
except Exception:
    HAS_REQUESTS = False

try:
    from Crypto.Cipher import AES, ARC4
    from Crypto.Util.Padding import unpad

    HAS_CRYPTO = True
except Exception:
    HAS_CRYPTO = False

try:
    from base.spider import Spider as _BaseSpider
except Exception:

    class _BaseSpider(object):
        def log(self, msg):
            pass


DEFAULT_COS = "http://2025-1329689796.cos.ap-guangzhou.myqcloud.com/jumi1.0/app1.json"
APP_ID = "10000"
UA = "Dalvik/2.1.0"
TIMEOUT = 12
BROWSER_HOST_RE = re.compile(
    r"(?:www\.iqiyi|v\.qq|v\.youku|www\.mgtv|www\.bilibili)\.com", re.I
)


def _md5(text):
    return hashlib.md5(str(text).encode("utf-8")).hexdigest()


def _b64e(text):
    return base64.b64encode(str(text).encode("utf-8")).decode("ascii")


def _b64d(text):
    return base64.b64decode(str(text)).decode("utf-8", "ignore")


def _unwrap(text):
    """去掉前 16 个字符后连续两次 base64 解码。"""
    raw = str(text or "")[16:]
    for _ in range(2):
        raw = base64.b64decode(raw)
    return raw.decode("utf-8", "ignore")


def _now():
    return str(int(time.time()))


class _JumiProtocol(object):
    def __init__(self, spider, ext=None):
        self.spider = spider
        self.cos_url = DEFAULT_COS
        self.app_name = "xiaomi"
        self.model = "xiaomi"
        self.user = ""
        self.pwd = ""
        self.markcode = ""
        self.auth = ""
        self.pg_url = ""
        self.yry_url = ""
        self.base_path = ""
        self.client = ""
        self.pg_key = ""
        self.yry_key = ""
        self.token = ""
        self.login_mode = 4
        self.client_mode = 1
        self.max_client = 2
        self._apply_ext(ext)

    def _apply_ext(self, ext):
        if not isinstance(ext, dict):
            return
        self.user = str(ext.get("username") or "")
        self.pwd = str(ext.get("password") or "")
        self.markcode = str(ext.get("markcode") or "")
        self.app_name = str(ext.get("app_name") or "xiaomi")
        self.model = str(ext.get("model") or "xiaomi")
        self.cos_url = str(ext.get("CosUrl") or DEFAULT_COS)

    # ---------------- HTTP ----------------
    def _headers(self):
        headers = {"User-Agent": UA, "Connection": "Keep-Alive"}
        if self.auth:
            headers["Authorization"] = self.auth
        return headers

    def _get(self, url, headers=None):
        if HAS_REQUESTS:
            resp = requests.get(url, headers=headers or self._headers(), timeout=TIMEOUT)
            return resp.text
        import urllib.request

        req = urllib.request.Request(url, headers=headers or self._headers())
        return urllib.request.urlopen(req, timeout=TIMEOUT).read().decode("utf-8", "ignore")

    def _post(self, url, form, headers=None):
        if HAS_REQUESTS:
            resp = requests.post(url, data=form, headers=headers or self._headers(), timeout=TIMEOUT)
            return resp.text
        import urllib.parse
        import urllib.request

        body = urllib.parse.urlencode(form).encode("utf-8")
        req = urllib.request.Request(url, data=body, headers=headers or self._headers())
        return urllib.request.urlopen(req, timeout=TIMEOUT).read().decode("utf-8", "ignore")

    # ---------------- 加解密 ----------------
    def _rc4_enc(self, text, key):
        return ARC4.new(str(key).encode("utf-8")).encrypt(str(text).encode("utf-8")).hex()

    def _rc4_dec(self, hex_text, key):
        data = bytes.fromhex(str(hex_text))
        return ARC4.new(str(key).encode("utf-8")).decrypt(data).decode("utf-8", "ignore")

    def _aes_dec(self, cipher_b64, key, iv):
        raw = base64.b64decode(cipher_b64)
        kb = key.encode("utf-8")
        vb = iv.encode("utf-8")
        if len(kb) not in (16, 24, 32):
            kb = (kb + b"\x00" * 32)[:32]
        if len(vb) != 16:
            vb = (vb + b" " * 16)[:16]
        plain = unpad(AES.new(kb, AES.MODE_CBC, vb).decrypt(raw), AES.block_size)
        return plain.decode("utf-8", "ignore")

    def _sig(self):
        stamp = _now()
        return "key=" + self._rc4_enc(stamp, stamp) + "&tt=" + stamp

    def _decode(self, content):
        """响应可能是 RC4(pgKey) 的十六进制串，也可能是明文 JSON。"""
        try:
            return json.loads(self._rc4_dec(content, self.pg_key))
        except Exception:
            return json.loads(content)

    # ---------------- 引导 ----------------
    def bootstrap(self):
        if not HAS_CRYPTO:
            raise RuntimeError("缺少 Crypto 模块（pycryptodome），无法解密剧迷协议")
        seed = "No00000"
        k1 = _md5(seed)
        k2 = _md5(seed + "SmtEk1")

        notice = json.loads(self._get(self.cos_url, {"User-Agent": UA, "Connection": "Keep-Alive"}))["msg"]["notice"]
        boot_url = _unwrap(notice.get("content"))
        self.auth = _unwrap(notice.get("type"))

        payload = {"t": _now(), "key": self._rc4_enc(k1, k2)}
        data = json.loads(self._post(boot_url + "?app=" + APP_ID, payload))["data"]

        main_key = self._rc4_dec(data["Maink"], k2)
        self.pg_key = self._rc4_dec(data["pg"], main_key)
        self.yry_key = self._rc4_dec(data["yry"], main_key)

        stamp_u = self._rc4_dec(data["MT"], main_key)
        pg_raw = data["pgUrl"]
        yry_raw = data["yryUrl"]

        aes_key = _b64e(stamp_u + pg_raw[:14])
        aes_iv = _b64e(stamp_u + yry_raw[:2])
        while len(aes_iv) < 16:
            aes_iv += " "

        self.pg_url = self._aes_dec(_b64d(pg_raw[32:]), aes_key, aes_iv)
        self.yry_url = self._aes_dec(_b64d(yry_raw[16:]), aes_key, aes_iv)
        self.base_path = self._rc4_dec(data["HOST"], main_key)
        self.client = self._rc4_dec(data["newClient"], main_key)
        self.login_mode = int(data.get("Login") or 4)
        self.token = ""
        return bool(self.pg_url)

    def ensure(self):
        if not self.pg_url:
            self.bootstrap()
        return bool(self.pg_url)

    def _reset(self):
        self.pg_url = ""
        self.token = ""

    # ---------------- 登录 ----------------
    def _make_account(self):
        if self.login_mode == 2:
            return "".join("0123456789abcdef"[int(16 * __import__("random").random())] for _ in range(16))
        if self.login_mode == 3:
            raw = [int(256 * __import__("random").random()) for _ in range(6)]
            return "".join(("%02X" % item) for item in raw)
        raw = [int(256 * __import__("random").random()) for _ in range(16)]
        return "".join(str(item % 10) for item in raw[:9])

    def _register(self, user, pwd, mark):
        try:
            ip = str(self._get(self.yry_url + "/ip.json")).strip()
            plain = "user=%s&password=%s&markcode=%s&t=%s&name=%s&phone=%s" % (
                user, pwd, mark, _now(), self.app_name, self.model
            )
            self._post(
                "http://" + ip + "/api.php?app=" + APP_ID + "&act=user_reg",
                {"data": self._rc4_enc(plain, self.yry_key), "sign": _md5(plain + "&" + self.pg_key)},
            )
        except Exception:
            pass

    def login(self):
        if self.token:
            return True
        if not (self.user and self.pwd and self.markcode):
            account = self._make_account()
            self.user = self.pwd = self.markcode = account
            self._register(self.user, self.pwd, self.markcode)

        plain = "account=%s&password=%s&markcode=%s&t=%s" % (
            self.user, self.pwd, self.markcode, _now()
        )
        resp = self._post(
            self.yry_url + "/api.php?app=" + APP_ID + "&act=user_logon",
            {"data": self._rc4_enc(plain, self.yry_key), "sign": _md5(plain + "&" + self.pg_key)},
        )
        msg = json.loads(resp).get("msg")
        try:
            info = json.loads(self._rc4_dec(msg, self.yry_key))
        except Exception:
            info = json.loads(msg)
        self.token = info.get("token") or ""
        return bool(self.token)

    def motion(self):
        plain = "token=" + self.token + "&t=" + _now()
        resp = self._post(
            self.yry_url + "/api.php?app=" + APP_ID + "&act=motion",
            {"data": self._rc4_enc(plain, self.yry_key), "sign": _md5(plain + "&" + self.pg_key)},
        )
        return json.loads(resp).get("msg") or {}


class Spider(_BaseSpider):
    def __init__(self):
        self.ext = ""
        self.protocol = None
        self.last_error = ""

    def getName(self):
        return "剧迷"

    def getDependence(self):
        return []

    def setExtendInfo(self, extend):
        self.ext = extend or ""

    def homeLayout(self):
        return 0

    def init(self, extend=""):
        self.ext = extend or getattr(self, "ext", "") or ""
        ext = self._parse_ext(self.ext)
        self.protocol = _JumiProtocol(self, ext)
        self.last_error = ""
        try:
            self.protocol.bootstrap()
        except Exception as error:
            self.last_error = "%s: %s" % (type(error).__name__, error)
            self.log("[剧迷] init " + self.last_error)

    def _parse_ext(self, ext):
        if isinstance(ext, dict):
            return ext
        text = str(ext or "").strip()
        if text.startswith("{"):
            try:
                return json.loads(text)
            except Exception:
                return {}
        return {}

    def _ensure(self):
        if self.protocol is None:
            self.init("")
        try:
            if not self.protocol.ensure():
                self.protocol.bootstrap()
            return True
        except Exception as error:
            self.last_error = "%s: %s" % (type(error).__name__, error)
            return False

    # ---------------- 列表映射 ----------------
    @staticmethod
    def _map_items(items):
        output = []
        for item in items or []:
            if not isinstance(item, dict):
                continue
            pubtime = str(item.get("pubtime") or "")
            year = 0
            if len(pubtime) >= 4 and pubtime[:4].isdigit():
                year = int(pubtime[:4])
            output.append({
                "vod_id": item.get("tjurl") or item.get("nextlink") or "",
                "vod_name": item.get("tjinfo") or item.get("title") or "",
                "vod_pic": item.get("tjpicurl") or item.get("pic") or "",
                "vod_remarks": item.get("state") or "",
                "vod_year": year,
            })
        return output

    @staticmethod
    def _join(value):
        if isinstance(value, list):
            return ",".join(str(item) for item in value)
        return str(value or "")

    # ---------------- 分类 ----------------
    def homeContent(self, filter=False):
        classes = []
        if self._ensure():
            try:
                url = "%s/api.php/%s/Category?%s" % (
                    self.protocol.pg_url, self.protocol.base_path, self.protocol._sig()
                )
                for item in self.protocol._decode(self.protocol._get(url)) or []:
                    if not isinstance(item, dict):
                        continue
                    if str(item.get("type_status")) == "1":
                        classes.append({
                            "type_id": item.get("type_en") or "",
                            "type_name": item.get("type_name") or "",
                        })
            except Exception as error:
                self.last_error = str(error)
        classes.insert(0, {"type_id": "home", "type_name": "首页"})
        result = {"class": classes, "filters": {}}
        if self.last_error and not classes[1:]:
            result["msg"] = "初始化失败: " + self.last_error
        return result

    def homeVideoContent(self):
        videos = []
        if self._ensure():
            try:
                url = "%s/api.php/%s/top?%s" % (
                    self.protocol.pg_url, self.protocol.base_path, self.protocol._sig()
                )
                videos = self._map_items(self.protocol._decode(self.protocol._get(url)).get("data"))
            except Exception as error:
                self.last_error = str(error)
        return {"list": videos}

    def categoryContent(self, tid, pg, filter, extend):
        try:
            page = max(1, int(pg))
        except (TypeError, ValueError):
            page = 1

        if str(tid) == "home":
            return {"list": self.homeVideoContent().get("list", []),
                    "page": 1, "pagecount": 1, "limit": 20, "total": 0}

        videos, pagecount = [], 1
        if self._ensure():
            try:
                url = "%s/api.php/%s/vod/?ac=list&class=%s&page=%d&%s" % (
                    self.protocol.pg_url, self.protocol.base_path, quote(str(tid), safe=""),
                    page, self.protocol._sig()
                )
                data = self.protocol._decode(self.protocol._get(url))
                videos = self._map_items(data.get("data"))
                pagecount = int(data.get("totalpage") or 1)
            except Exception as error:
                self.last_error = str(error)
        if not videos:
            pagecount = page
        return {"list": videos, "page": page, "pagecount": pagecount,
                "limit": 20, "total": len(videos)}

    def searchContent(self, key, quick, pg="1"):
        try:
            page = max(1, int(pg))
        except (TypeError, ValueError):
            page = 1
        videos, totalpage = [], 0
        if self._ensure():
            try:
                url = "%s/api.php/%s/So/?ac=list&zm=%s&page=%d&%s" % (
                    self.protocol.pg_url, self.protocol.base_path,
                    quote(str(key), safe=""), page, self.protocol._sig()
                )
                data = self.protocol._decode(self.protocol._get(url))
                videos = self._map_items(data.get("data"))
                totalpage = int(data.get("totalpage") or 0)
            except Exception as error:
                self.last_error = str(error)
        pagecount = totalpage or (page + 1 if len(videos) >= 10 else page)
        return {"list": videos, "page": page, "pagecount": pagecount}

    # ---------------- 详情 ----------------
    def _pick_id(self, ids):
        value = ids
        if isinstance(value, (list, tuple)):
            value = value[0] if value else ""
        if isinstance(value, dict):
            value = value.get("vod_id") or value.get("id") or ""
        text = str(value or "").strip()
        if text[:1] in "[{":
            try:
                return self._pick_id(json.loads(text))
            except Exception:
                pass
        return text

    def detailContent(self, ids):
        vod_id = self._pick_id(ids)
        if not vod_id:
            return {"list": [], "msg": "无效的视频ID"}
        if not self._ensure():
            return {"list": [], "msg": "初始化失败: " + self.last_error}

        for _ in range(2):
            try:
                self.protocol.client_mode = 0
                if not self.protocol.token:
                    self.protocol.login()
                info = self.protocol.motion()
                self.protocol.client_mode = int(info.get("Clientmode") or 0)
                if self.protocol.client_mode == 0 and str(info.get("Try")) != "1":
                    return {"list": [], "msg": "当前账号无法观看（受限）"}

                url = "%s/api.php/%s/vod/%s&%s" % (
                    self.protocol.pg_url, self.protocol.base_path,
                    vod_id, self.protocol._sig()
                )
                data = self.protocol._decode(self.protocol._get(url))
                break
            except Exception:
                self.protocol.token = ""
        else:
            return {"list": [], "msg": "获取详情失败"}

        player_list = []
        try:
            player_list = json.loads(self.protocol._rc4_dec(data.get("player"), self.protocol.pg_key))
        except Exception:
            try:
                player_list = json.loads(data.get("player") or "[]")
            except Exception:
                player_list = []

        name = data.get("title") or ""
        videolist = data.get("videolist") or {}
        play_from, play_url = [], []

        for code, episodes in videolist.items():
            show = ""
            for player in player_list or []:
                if isinstance(player, dict) and player.get("from") == code and player.get("from") != player.get("show"):
                    show = player.get("show") or ""
                    break
            entries = []
            for episode in episodes or []:
                if not isinstance(episode, dict):
                    continue
                title = re.sub(r"[$#]", "", str(episode.get("title") or ""))
                series = quote(name + "-" + title, safe="").replace("%20", "+")
                entries.append(title + "$" + series + "@" + str(episode.get("url") or ""))
            if entries:
                play_url.append("#".join(entries))
                play_from.append((show + " (" + code + ")") if show else str(code))

        if not play_url:
            return {"list": [], "msg": "该视频没有可播放线路"}

        pubtime = str(data.get("pubtime") or "")
        year = int(pubtime[:4]) if len(pubtime) >= 4 and pubtime[:4].isdigit() else 0
        vod = {
            "vod_id": vod_id,
            "vod_name": name,
            "vod_pic": data.get("img_url") or "",
            "vod_remarks": data.get("trunk") or "",
            "vod_year": year,
            "vod_area": self._join(data.get("area")),
            "vod_actor": self._join(data.get("actor")),
            "vod_director": self._join(data.get("director")),
            "vod_content": data.get("intro") or "",
            "type_name": self._join(data.get("type")),
            "vod_play_from": "$$$".join(play_from),
            "vod_play_url": "$$$".join(play_url),
        }
        # 神话线（线路QS+/pptv）指向的 shenhua7 源站已停服，置底避免误点卡住。
        # froms/plays 按 $$$ 切分一一对应，只挪目标组、不改名，其余相对顺序不变。
        try:
            _fs = str(vod.get("vod_play_from", "") or "").split("$$$")
            _ps = str(vod.get("vod_play_url", "") or "").split("$$$")
            if len(_fs) == len(_ps) and len(_fs) >= 2:
                _moved, _rest = [], []
                for _f, _p in zip(_fs, _ps):
                    if "线路QS" in _f or "pptv" in _f.lower():
                        _moved.append((_f, _p))
                    else:
                        _rest.append((_f, _p))
                if _moved:
                    _ordered = _rest + _moved
                    vod["vod_play_from"] = "$$$".join(x[0] for x in _ordered)
                    vod["vod_play_url"] = "$$$".join(x[1] for x in _ordered)
        except Exception:
            pass
        return {"list": [vod]}

    # ---------------- 播放 ----------------
    def playerContent(self, flag, pid, vipFlags):
        if not self._ensure():
            return {"parse": 0, "url": "", "header": {"User-Agent": UA}, "msg": "初始化失败"}

        raw = str(pid or "")
        index = raw.find("@")
        series = raw[:index] if index > -1 else ""
        target = raw[index + 1:] if index > -1 else raw

        self.protocol.client_mode = 1
        param = "&account=%s&password=%s&series=%s&edition=1.0" % (
            self.protocol.user, self.protocol.pwd, series
        )

        url, jx = "", 0
        if self.protocol.client.startswith("http"):
            tried = 0
            for attempt in range(1, 4):
                if tried > self.protocol.max_client:
                    break
                endpoint = self.protocol.client + "/?url=" + target
                if attempt > 1:
                    endpoint = self.protocol.client + str(attempt) + "/?url=" + target
                try:
                    if self.protocol.client_mode == 1:
                        text = self.protocol._post(endpoint, {"app": APP_ID, "key": self.protocol._rc4_enc(param, self.protocol.yry_key)})
                    else:
                        text = self.protocol._post(endpoint + "&app=" + APP_ID + param, {})
                    data = self.protocol._decode(text)
                    self.protocol.max_client = int(data.get("maxClient") or self.protocol.max_client)
                    candidate = str(data.get("url") or "")
                    if candidate.startswith("http"):
                        url = candidate
                        break
                except Exception:
                    url = ""
                tried += 1

        if not url:
            try:
                plain = self.protocol._rc4_dec(target, self.protocol.pg_key)
                if BROWSER_HOST_RE.search(plain):
                    jx, url = 1, plain
            except Exception:
                pass

        if not url:
            return {"parse": 0, "url": "", "header": {"User-Agent": UA},
                    "msg": "解析失败，请更换线路重试"}

        return {"parse": jx, "url": url, "header": json.dumps({"User-Agent": UA if jx == 0 else "Windows"})}

    def isVideoFormat(self, url):
        return bool(re.search(r"\.(m3u8|mp4|mkv|flv|ts)(\?|$)", str(url or ""), re.I))

    def manualVideoCheck(self):
        return False

    def proxy(self, params):
        pass

    def localProxy(self, params):
        pass
