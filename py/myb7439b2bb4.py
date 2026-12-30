#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
4kvm.top - 4k影视 Spider（预加载前10页版）
站点: https://4kvm.top
"""
import sys, re, json, time, html as html_mod, base64, hmac, hashlib
from urllib.parse import quote, unquote, urljoin
from concurrent.futures import ThreadPoolExecutor, as_completed

try:
    import requests
    import urllib3
    urllib3.disable_warnings()
except ImportError:
    requests = None

try:
    from base.spider import Spider as BaseSpider
except ImportError:
    class BaseSpider:
        def init(self, extend=""): self.extend = extend
        def homeContent(self, filter): return {"class": [], "filters": {}}
        def homeVideoContent(self): return {"list": []}
        def categoryContent(self, tid, pg, filter, extend):
            return {"list": [], "page": 1, "pagecount": 1, "limit": 30, "total": 0}
        def detailContent(self, ids): return {"list": []}
        def playerContent(self, flag, id, vipFlags=None):
            return {"parse": 0, "playUrl": "", "url": "", "header": {}}
        def searchContent(self, key, quick, pg="1"):
            return {"list": [], "page": 1, "pagecount": 1, "limit": 30, "total": 0}
        def isVideoFormat(self, url): return False
        def manualVideoCheck(self): return False
        def localProxy(self, param): return [404, "text/plain", b""]


# ==================== 工具函数 ====================

def _to_int(v, default=1):
    try:
        n = int(str(v or "").strip())
        return n if n > 0 else default
    except Exception:
        return default


def _page(pg):
    return _to_int(pg, 1)


def _norm_extend(extend):
    if extend is None:
        return {}
    if isinstance(extend, dict):
        return dict(extend)
    if isinstance(extend, str):
        s = extend.strip()
        if not s:
            return {}
        try:
            obj = json.loads(s)
            if isinstance(obj, dict):
                return obj
        except Exception:
            pass
        out = {}
        for part in s.split("&"):
            if "=" in part:
                k, _, v = part.partition("=")
                out[k.strip()] = unquote(v.strip())
        return out
    return {}


def fix_url(url, host):
    if not url:
        return ""
    if url.startswith("//"):
        return "https:" + url
    if url.startswith("/"):
        return urljoin(host, url) if host else url
    if url.startswith("http"):
        return url
    return urljoin(host, url) if host else url


def extract_real_pic(pic_url):
    if not pic_url:
        return ""
    pic_url = html_mod.unescape(str(pic_url)).strip()
    if "gimg" in pic_url and "src=" in pic_url:
        m = re.search(r'[?&]src=([^&]+)', pic_url)
        if m:
            real = m.group(1).strip()
            if real.startswith("//"):
                return "https:" + real
            if not real.startswith("http"):
                real = "https://" + real
            return real
    return pic_url


# ==================== 列表解析 ====================

VODID_PAT = re.compile(r'data-vod-id="([a-zA-Z0-9_-]+)"', re.S)
LINK_PAT = re.compile(r'<a\s+href="/play/([a-zA-Z0-9_-]+)"[^>]*>', re.S)


def _pick_name(block):
    nm = re.search(r'<h3[^>]*>([^<]+)</h3>', block)
    if nm:
        return html_mod.unescape(nm.group(1).strip())
    nm = re.search(r'<img[^>]*?alt="([^"]+)"', block)
    if nm:
        return html_mod.unescape(nm.group(1).strip())
    return ""


def _pick_pic(block):
    pm = re.search(r'<img[^>]*?data-src="([^"]+)"', block)
    if pm:
        return pm.group(1)
    pm = re.search(r'<img[^>]*?src="([^"]+)"', block)
    if pm:
        return pm.group(1)
    return ""


def _pick_remark(block):
    rm = re.search(r'text-yellow-500[^>]*>\s*([^<]+?)\s*</span>', block)
    if rm:
        return rm.group(1).strip()
    rm = re.search(r'(全\d+集|更新至\d+[集话]|第\d+[集话])', block)
    if rm:
        return rm.group(1).strip()
    return ""


def _parse_cards_generic(html, anchor_pat):
    results = []
    if not html:
        return results
    matches = list(anchor_pat.finditer(html))
    if not matches:
        return results

    seen = set()
    for idx, m in enumerate(matches):
        vid = m.group(1)
        if vid in seen:
            continue
        start = m.start()
        end = matches[idx + 1].start() if idx + 1 < len(matches) else min(len(html), start + 12000)
        block = html[start:end]

        name = _pick_name(block)
        if not name:
            continue
        seen.add(vid)

        results.append({
            "vod_id": vid,
            "vod_name": name,
            "vod_pic": fix_url(extract_real_pic(_pick_pic(block)), ""),
            "vod_remarks": _pick_remark(block),
        })
    return results


def parse_cards(html):
    if not html:
        return []
    r = _parse_cards_generic(html, VODID_PAT)
    if r:
        return r
    return _parse_cards_generic(html, LINK_PAT)


def parse_pagecount(html, current_page):
    pagecount = 0
    total = 0
    if not html:
        return 1, 0

    m = re.search(r'第\s*(\d+)\s*页\s*/\s*共\s*(\d+)\s*页', html)
    if m:
        pagecount = _to_int(m.group(2), 0)

    if pagecount <= 1:
        html_u = html_mod.unescape(html)
        nums = re.findall(r'(?:[?&]|&amp;)page=(\d+)', html_u)
        if nums:
            pagecount = max(_to_int(n, 1) for n in nums)

    if pagecount <= current_page:
        html_u = html_mod.unescape(html)
        if '下一页' in html or ('page=' + str(current_page + 1)) in html_u:
            pagecount = current_page + 1

    has_cards = ('data-vod-id' in html) or ('/play/' in html)
    if pagecount <= current_page and has_cards:
        pagecount = current_page + 1

    m2 = re.search(r'共\s*(\d+)\s*个(?:结果)?', html)
    if not m2:
        m2 = re.search(r'total\s*[:=]\s*(\d+)', html)
    if m2:
        total = _to_int(m2.group(1), 0)

    return pagecount, total


# ==================== 筛选常量 ====================
# 注：分类维度（classify）已删除——一级导航已承担，filters 重复会二次渲染分类行

AREA_OPTS = [
    {"n": "全部", "v": ""},
    {"n": "美国", "v": "5"}, {"n": "法国", "v": "6"}, {"n": "中国", "v": "7"},
    {"n": "日本", "v": "11"}, {"n": "韩国", "v": "12"}, {"n": "中国香港", "v": "14"},
    {"n": "俄罗斯", "v": "16"}, {"n": "德国", "v": "18"}, {"n": "意大利", "v": "19"},
    {"n": "中国台湾", "v": "21"}, {"n": "澳大利亚", "v": "22"}, {"n": "西班牙", "v": "24"},
    {"n": "英国", "v": "30"}, {"n": "加拿大", "v": "32"}, {"n": "泰国", "v": "33"},
    {"n": "印度", "v": "34"}, {"n": "中国大陆", "v": "52"}, {"n": "马来西亚", "v": "65"},
    {"n": "其他", "v": "78"},
]

TYPE_OPTS = [
    {"n": "全部", "v": ""},
    {"n": "剧情", "v": "1"}, {"n": "悬疑", "v": "2"}, {"n": "恐怖", "v": "3"},
    {"n": "惊悚", "v": "4"}, {"n": "喜剧", "v": "5"}, {"n": "爱情", "v": "6"},
    {"n": "犯罪", "v": "9"}, {"n": "动作", "v": "10"}, {"n": "动画", "v": "11"},
    {"n": "奇幻", "v": "12"}, {"n": "音乐", "v": "13"}, {"n": "科幻", "v": "14"},
    {"n": "历史", "v": "15"}, {"n": "战争", "v": "16"}, {"n": "冒险", "v": "18"},
    {"n": "家庭", "v": "19"}, {"n": "纪录", "v": "20"}, {"n": "真人秀", "v": "26"},
    {"n": "古装", "v": "27"}, {"n": "运动", "v": "30"}, {"n": "武侠", "v": "31"},
    {"n": "纪录片", "v": "33"}, {"n": "短片", "v": "35"},
]

YEAR_OPTS = [
    {"n": "全部", "v": ""},
    {"n": "2027", "v": "78"}, {"n": "2026", "v": "1"}, {"n": "2025", "v": "3"},
    {"n": "2024", "v": "4"}, {"n": "2023", "v": "56"}, {"n": "2022", "v": "13"},
    {"n": "2021", "v": "2"}, {"n": "2020", "v": "6"}, {"n": "2019", "v": "8"},
    {"n": "2018", "v": "9"}, {"n": "2017", "v": "12"}, {"n": "2016", "v": "11"},
    {"n": "2015", "v": "14"}, {"n": "2010-2014", "v": "22"}, {"n": "更早", "v": "36"},
]

TAG_OPTS = [
    {"n": "全部", "v": ""}, {"n": "4K", "v": "1"},
    {"n": "院线", "v": "36"}, {"n": "TC", "v": "37"},
]

SORT_OPTS = [
    {"n": "最新上映", "v": "update_time"},
    {"n": "最受欢迎", "v": "hits"},
    {"n": "评分最高", "v": "score"},
]


class Spider(BaseSpider):
    # 预加载页数
    PRELOAD_PAGES = 10

    def __init__(self):
        super().__init__()
        self.host = "https://www.4kvms.com"
        self.name = "4kvm"
        self.sourceKey = "4kvm"
        self.s = requests.Session() if requests else None
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
            "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
            "Referer": self.host + "/",
        }
        if self.s:
            self.s.headers.update(self.headers)
            self.s.verify = False
        self.timeout = 15

    def setExtendInfo(self, extend):
        cfg = _norm_extend(extend)
        host = cfg.get("host") or cfg.get("HOST") or ""
        if host:
            self.host = host.rstrip("/")
        ua = cfg.get("userAgent") or cfg.get("User-Agent") or cfg.get("ua") or ""
        if ua:
            self.headers["User-Agent"] = ua
        cookie = cfg.get("cookie") or cfg.get("Cookie") or ""
        if cookie:
            self.headers["Cookie"] = cookie
        referer = cfg.get("referer") or cfg.get("Referer") or ""
        self.headers["Referer"] = referer if referer.startswith(("http://", "https://")) else self.host + "/"
        self.timeout = max(3, _to_int(cfg.get("timeout"), self.timeout))
        if self.s:
            self.s.headers.update(self.headers)

    def init(self, extend=""):
        if extend:
            self.setExtendInfo(extend)

    def getName(self):
        return self.name

    def getDependence(self):
        return []

    def homeLayout(self):
        return 0

    def getHomeContent(self, filter=False):
        return self.homeContent(filter)

    def destroy(self):
        try:
            if self.s:
                self.s.close()
        except Exception:
            pass

    def isVideoFormat(self, url):
        if not url:
            return False
        path = str(url).lower()
        return any(x in path for x in [".m3u8", ".mp4", ".m4v", ".flv", ".webm", ".ts"])

    def manualVideoCheck(self):
        return False

    def localProxy(self, param):
        return [404, "text/plain", b""]

    def _fetch(self, url, ref=None):
        if not self.s:
            return ""
        headers = dict(self.headers)
        if ref:
            headers["Referer"] = ref
        try:
            r = self.s.get(url, headers=headers, timeout=self.timeout)
            if r.status_code == 200:
                content = r.content
                try:
                    return content.decode("utf-8")
                except UnicodeDecodeError:
                    pass
                try:
                    return content.decode("gbk")
                except UnicodeDecodeError:
                    pass
                try:
                    r.encoding = r.apparent_encoding or "utf-8"
                    return r.text
                except Exception:
                    return content.decode("utf-8", errors="replace")
        except Exception:
            pass
        return ""

    # ---------- 首页分类 ----------
    def homeContent(self, filter):
        classes = [
            {"type_id": "1", "type_name": "电影"},
            {"type_id": "2", "type_name": "电视剧"},
            {"type_id": "3", "type_name": "动漫"},
            {"type_id": "4", "type_name": "综艺"},
        ]
        filters = {}
        for tid in ("1", "2", "3", "4"):
            # 注意：不放 classify（分类）维度——一级导航已有 电影/电视剧/动漫/综艺，
            # filters 里再放一遍会在二级界面重复渲染同一行分类（踩坑 #1）
            filters[tid] = [
                {"key": "areas", "name": "地区", "value": AREA_OPTS},
                {"key": "types", "name": "类型", "value": TYPE_OPTS},
                {"key": "years", "name": "年份", "value": YEAR_OPTS},
                {"key": "tags", "name": "标签", "value": TAG_OPTS},
                {"key": "sort_by", "name": "排序", "value": SORT_OPTS},
            ]
        return {"class": classes, "filters": filters}

    def homeVideoContent(self):
        return self.categoryContent("1", "1", False, {})

    # ---------- 构造筛选 URL ----------
    def _build_query(self, tid, extend, page):
        ext = _norm_extend(extend)
        params = []

        classify = ext.get("classify")
        if classify is None or str(classify).strip() == "":
            tid_s = str(tid or "").strip()
            if tid_s:
                classify = tid_s
        if classify is not None and str(classify).strip() != "":
            params.append(f"classify={quote(str(classify))}")

        for k in ("areas", "types", "years", "tags"):
            v = ext.get(k)
            if v is not None and str(v).strip() != "":
                params.append(f"{k}={quote(str(v))}")

        sort_by = ext.get("sort_by")
        if sort_by is not None and str(sort_by).strip() != "":
            params.append(f"sort_by={quote(str(sort_by))}")
            order = ext.get("order") or "desc"
            params.append(f"order={quote(str(order))}")

        if page > 1:
            params.append(f"page={page}")

        if params:
            return f"{self.host}/filter?" + "&".join(params)
        return f"{self.host}/filter"

    # ---------- 分类页（预加载前10页） ----------
    def categoryContent(self, tid, pg, filter, extend):
        page = _page(pg)
        result = {"list": [], "page": page, "pagecount": 1, "limit": 30, "total": 0}

        # 第一页：并发抓前 N 页合并
        if page == 1:
            urls = [self._build_query(tid, extend, p) for p in range(1, self.PRELOAD_PAGES + 1)]

            merged = []
            seen = set()

            def _task(u):
                h = self._fetch(u)
                return u, h

            try:
                with ThreadPoolExecutor(max_workers=5) as ex:
                    futures = [ex.submit(_task, u) for u in urls]
                    for fut in as_completed(futures):
                        try:
                            u, h = fut.result()
                        except Exception:
                            continue
                        if not h:
                            continue
                        for item in parse_cards(h):
                            vid = item.get("vod_id")
                            if not vid or vid in seen:
                                continue
                            seen.add(vid)
                            merged.append(item)
            except Exception:
                # 并发失败退化串行
                for u in urls:
                    h = self._fetch(u)
                    if not h:
                        continue
                    for item in parse_cards(h):
                        vid = item.get("vod_id")
                        if not vid or vid in seen:
                            continue
                        seen.add(vid)
                        merged.append(item)

            result["list"] = merged
            result["pagecount"] = 1  # 关键：告诉 TVBox 只有一页，不需要翻页
            result["total"] = len(merged)
            return result

        # 非第一页：返回单页（理论上不会走到这，因为 pagecount=1）
        url = self._build_query(tid, extend, page)
        html = self._fetch(url)
        if not html:
            return result
        result["list"] = parse_cards(html)
        result["pagecount"] = page
        result["total"] = len(result["list"])
        return result

    # ---------- 详情页 ----------
    def detailContent(self, ids):
        raw_ids = ids if isinstance(ids, (list, tuple)) else [ids]
        vid = str(raw_ids[0] if raw_ids else "").strip()
        if not vid:
            return {"list": []}
        result = {"list": []}
        html = self._fetch(f"{self.host}/play/{vid}")
        if not html:
            return result

        title = ""
        tm = re.search(r'<h1[^>]*>([^<]+)</h1>', html)
        if tm:
            title = html_mod.unescape(tm.group(1).strip())
        if not title:
            tm = re.search(r'<title>([^<]+)</title>', html)
            if tm:
                t = html_mod.unescape(tm.group(1).strip())
                t = re.split(r'\s*-\s*第\s*\d+\s*集', t)[0].strip()
                t = re.sub(r'\s*[-|_]\s*4k影视.*$', '', t).strip()
                title = t

        pic = ""
        pm = re.search(r'property="og:image"[^>]*content="([^"]+)"', html)
        if not pm:
            pm = re.search(r'<img[^>]*data-src="([^"]+)"', html)
        if pm:
            pic = fix_url(extract_real_pic(pm.group(1)), self.host)

        play_from_list = []
        play_url_list = []
        all_links = re.compile(r'<a\s+href="/play/([a-zA-Z0-9_-]+)"([^>]*)>', re.S)

        lines = {}
        for m in all_links.finditer(html):
            ep_slug = m.group(1)
            attrs = m.group(2) or ""
            ep_m = re.search(r'data-episode="(\d+)"', attrs)
            if not ep_m:
                continue
            ep_num = int(ep_m.group(1))
            line_m = re.search(r'data-line="(\d+)"', attrs)
            line_id = line_m.group(1) if line_m else "1"
            lines.setdefault(line_id, []).append((ep_num, ep_slug))

        if lines:
            line_keys = sorted(lines.keys(), key=lambda x: int(x) if str(x).isdigit() else 0)
            for line_id in line_keys:
                eps = lines[line_id]
                seen_eps = set()
                unique = []
                for ep_num, ep_slug in eps:
                    if ep_num in seen_eps:
                        continue
                    seen_eps.add(ep_num)
                    unique.append((ep_num, ep_slug))
                unique.sort(key=lambda x: x[0])
                line_name = f"线路{line_id}" if len(lines) > 1 else "默认"
                play_from_list.append(line_name)
                play_url_list.append("#".join(f"第{n}集${s}" for n, s in unique))

        if not play_url_list:
            slugs = []
            seen = set()
            for m in all_links.finditer(html):
                s = m.group(1)
                if s == vid or s in seen:
                    continue
                seen.add(s)
                slugs.append(s)
            if slugs:
                play_from_list.append("默认")
                play_url_list.append("#".join(f"第{i}集${s}" for i, s in enumerate(slugs, 1)))

        if not play_url_list:
            play_from_list = ["默认"]
            play_url_list = [f"正片${vid}"]

        vod = {
            "vod_id": vid,
            "vod_name": title,
            "vod_pic": pic,
            "vod_play_from": "$$$".join(play_from_list),
            "vod_play_url": "$$$".join(play_url_list),
        }
        result["list"].append(vod)
        return result
    # ---------- 播放（直链优先：逆向 /video/play 签名 API） ----------
    WASM_SIGN_KEY = "nbmovie2024secretkey"

    def _xor_token(self, userlink):
        """复刻 wasm：base64(userlink_bytes XOR 循环密钥)；'0' 原样返回。"""
        if not userlink or userlink == "0":
            return "0" if userlink == "0" else ""
        key = self.WASM_SIGN_KEY.encode("utf-8")
        raw = userlink.encode("utf-8")
        enc = bytes(raw[i] ^ key[i % len(key)] for i in range(len(raw)))
        try:
            return base64.b64encode(enc).decode("ascii")
        except Exception:
            return ""

    def _play_sign(self, dataid, t, secret_key):
        """复刻 wasm build_play_url 的签名：HMAC-SHA256(key=secret, msg='dataid:t:secret')[:32]"""
        raw = f"{dataid}:{t}:{secret_key}"
        try:
            return hmac.new(secret_key.encode("utf-8"), raw.encode("utf-8"), hashlib.sha256).hexdigest()[:32]
        except Exception:
            return ""

    def _quality_to_wasm(self, q):
        """wasm 内 e()：4k/2160000->'1'；其余保留（1080/720/480）。"""
        s = str(q or "").strip().lower()
        if s in ("4k", "2160000", "2160"):
            return "1"
        if s in ("1080", "1080p"):
            return "1080"
        if s in ("720", "720p"):
            return "720"
        if s in ("480", "480p"):
            return "480"
        return s or "1080"

    def _pick_direct_url(self, data_obj):
        """从 /video/play 返回的 data 里挑真实媒体直链（只认媒体后缀）。"""
        if not isinstance(data_obj, dict):
            return "", ""
        qus = data_obj.get("quality_urls")
        picked = ""
        title = ""
        cands = []
        if isinstance(qus, list):
            cands = [x for x in qus if isinstance(x, dict)]
        elif isinstance(qus, dict):
            cands = list(qus.values())
        # 优先命中媒体后缀的
        for item in cands:
            u = ""
            for kk in ("url", "play_url", "link", "src"):
                v = item.get(kk)
                if isinstance(v, str) and v.strip():
                    u = v.strip()
                    break
            if not u:
                continue
            u = u.replace("\\/", "/")
            if self.isVideoFormat(u):
                picked = u
                title = str(item.get("title") or item.get("description") or "")
                break
        if not picked and cands:
            # 没有明确后缀，退回第一个 http 地址（交前端也可能有包装）
            for item in cands:
                for kk in ("url", "play_url", "link", "src"):
                    v = item.get(kk)
                    if isinstance(v, str) and v.strip().startswith("http"):
                        picked = v.strip().replace("\\/", "/")
                        title = str(item.get("title") or item.get("description") or "")
                        break
                if picked:
                    break
        return picked, title

    def playerContent(self, flag, id, vipFlags=None):
        result = {"parse": 0, "playUrl": "", "url": "", "header": {}}
        pid = str(id or "").strip()
        if not pid:
            return result

        # 已经是媒体直链 -> 直接返回
        if self.isVideoFormat(pid):
            result["url"] = pid
            result["header"] = {"User-Agent": self.headers.get("User-Agent", "")}
            return result

        # pid 形如 slug（每集 slug 或影片 slug）。播放页 URL：
        play_slug = pid
        if pid.startswith("http"):
            m = re.search(r"/play/([^/?#]+)", pid)
            if m:
                play_slug = m.group(1)
            else:
                result["url"] = pid
                result["header"] = {"User-Agent": self.headers.get("User-Agent", "")}
                return result
        play_url = f"{self.host}/play/{play_slug}"

        # ① 抓播放页，提取 dataid / secret_key / userlink（全部动态）
        page = self._fetch(play_url, ref=self.host + "/")
        dataid = ""
        secret_key = play_slug
        userlink = ""
        if page:
            # dataid：选集链接 a[href=/play/xxx][dataid="..."]，优先取当前 slug 对应的
            dm = re.search(r'href="/play/' + re.escape(play_slug) + r'"[^>]*dataid="(\d+)"', page)
            if not dm:
                dm = re.search(r'dataid="(\d+)"[^>]*href="/play/' + re.escape(play_slug) + r'"', page)
            if not dm:
                # 任意 dataid 兜底（电影通常只有一个）
                dm = re.search(r'dataid="(\d+)"', page)
            if dm:
                dataid = dm.group(1)
            # secret_key = 当前集的 slug，即 wasm 里 href.split('/play/')[1] = play_slug 本身
            # 注意：var vodid='xxx' 是「影片 ID」不是签名 key，切勿用它覆盖！
            secret_key = play_slug
            # userlink：userlink:'xxx'
            um = re.search(r"userlink\s*:\s*'([^']+)'", page)
            if um:
                userlink = um.group(1)
            # 页面上若直接有媒体直链，先取（极少）
            mm = re.search(r'https?://[^\s"\'<>]+?\.(?:m3u8|mp4|m4v|flv|webm|ts)(?:[?#][^\s"\'<>]*)?', page, re.I)
            if mm and self.isVideoFormat(mm.group(0)):
                result["url"] = mm.group(0)
                result["header"] = {"User-Agent": self.headers.get("User-Agent", ""), "Referer": play_url}
                return result

        if not dataid:
            # 拿不到 dataid，交壳嗅探播放页
            result["parse"] = 1
            result["url"] = play_url
            result["header"] = {"User-Agent": self.headers.get("User-Agent", ""), "Referer": self.host + "/"}
            return result

        # ② 构造签名 API 请求（token 用 userlink；无 userlink 时用 '0'）
        token = self._xor_token(userlink) if userlink else "0"
        t = str(int(time.time() * 1000))
        s = self._play_sign(dataid, t, secret_key)
        q = self._quality_to_wasm(flag)
        api = f"{self.host}/video/play?p={dataid}&v={secret_key}&q={q}&s={s}&t={t}&k={quote(token)}"
        api_headers = dict(self.headers)
        api_headers["Referer"] = play_url
        api_headers["Accept"] = "application/json, text/plain, */*"
        body = self._fetch(api, ref=play_url)
        if body:
            try:
                obj = json.loads(body)
            except Exception:
                obj = None
            if isinstance(obj, dict):
                data = obj.get("data")
                direct, _ = self._pick_direct_url(data)
                if direct and self.isVideoFormat(direct):
                    result["parse"] = 0
                    result["url"] = direct
                    result["header"] = {"User-Agent": self.headers.get("User-Agent", ""), "Referer": play_url}
                    return result

        # ③ 兜底：交壳嗅探播放页
        result["parse"] = 1
        result["url"] = play_url
        result["header"] = {"User-Agent": self.headers.get("User-Agent", ""), "Referer": self.host + "/"}
        return result


    # ---------- 搜索（同样预加载前10页） ----------
    def searchContent(self, key, quick, pg="1"):
        page = _page(pg)
        result = {"list": [], "page": page, "pagecount": 1, "limit": 30, "total": 0}

        if page == 1:
            urls = []
            for p in range(1, self.PRELOAD_PAGES + 1):
                u = f"{self.host}/search?q={quote(key)}"
                if p > 1:
                    u += f"&page={p}"
                urls.append(u)

            merged = []
            seen = set()

            def _task(u):
                h = self._fetch(u)
                return u, h

            try:
                with ThreadPoolExecutor(max_workers=5) as ex:
                    futures = [ex.submit(_task, u) for u in urls]
                    for fut in as_completed(futures):
                        try:
                            u, h = fut.result()
                        except Exception:
                            continue
                        if not h:
                            continue
                        for item in parse_cards(h):
                            vid = item.get("vod_id")
                            if not vid or vid in seen:
                                continue
                            seen.add(vid)
                            merged.append(item)
            except Exception:
                for u in urls:
                    h = self._fetch(u)
                    if not h:
                        continue
                    for item in parse_cards(h):
                        vid = item.get("vod_id")
                        if not vid or vid in seen:
                            continue
                        seen.add(vid)
                        merged.append(item)

            result["list"] = merged
            result["pagecount"] = 1
            result["total"] = len(merged)
            return result

        url = f"{self.host}/search?q={quote(key)}&page={page}"
        html = self._fetch(url)
        if not html:
            return result
        result["list"] = parse_cards(html)
        result["pagecount"] = page
        result["total"] = len(result["list"])
        return result