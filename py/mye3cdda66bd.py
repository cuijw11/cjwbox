# -*- coding: utf-8 -*-
"""
旺旺影视 (vip.wwgz.cn:5200) —— OK影视 / 影视仓 Python 爬虫插件
模板：基于 base.spider.Spider（maccms v10 + wap3 移动模板）

站点特征
--------
* 仅移动端 UA 可访问（桌面 UA 被拒）
* 伪静态：/vod-detail-id-{id}.html、/vod-play-id-{id}-src-{s}-num-{n}.html
* 列表分页只有 /vod-list-id-{tid}-pg-{n}-order--by-time-class-{c}-year-{y}-letter--area-{a}-lang-.html 生效
  （/vod-type-id-{tid}-pg-{n}.html 是首屏静态页，翻页无效）
* 站内搜索模板 vod_search.html 已被站方删除 → 搜索改用 RSS/sitemap 全站索引本地匹配
* 播放页内嵌 mac_from / mac_url，直接含全部线路 + 全集真实 m3u8，无需二次解析
"""
import re
import json
import time
from urllib.parse import quote, unquote
from concurrent.futures import ThreadPoolExecutor

import requests
from requests.adapters import HTTPAdapter
from requests.packages.urllib3.util.retry import Retry

requests.packages.urllib3.disable_warnings()

# 核心：继承 OK影视内置 base.spider.Spider（必须保留）
from base.spider import Spider


# ============================ 常量配置 ============================
SITE = "https://vip.wwgz.cn:5200"

UA_MOBILE = (
    "Mozilla/5.0 (Linux; Android 12; Pixel 5 Build/SQ3A.220705.004; wv) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Version/4.0 "
    "Chrome/120.0.6099.230 Mobile Safari/537.36"
)

# 一级分类（实测有内容）：tid -> 名称
CATEGORIES = [
    ("电影", "1"),
    ("连续剧", "2"),
    ("综艺", "3"),
    ("动漫", "4"),
    ("短剧", "26"),
]
# 注：tid=20「小姐姐」分类页为空、tid=31「音乐」是独立播放器页，均已剔除

# 二级子分类（class 参数），来自分类页筛选区
SUB_CLASS = [
    ("全部", "0"), ("动作片", "5"), ("喜剧片", "6"), ("爱情片", "7"),
    ("科幻片", "8"), ("恐怖片", "9"), ("剧情片", "10"), ("战争片", "11"),
    ("惊悚片", "16"), ("奇幻片", "17"),
]

AREA_LIST = [
    ("全部", ""), ("大陆", "大陆"), ("香港", "香港"), ("台湾", "台湾"),
    ("美国", "美国"), ("韩国", "韩国"), ("日本", "日本"), ("泰国", "泰国"),
    ("英国", "英国"), ("法国", "法国"), ("其他", "其他"),
]

YEAR_LIST = [("全部", "")] + [(str(y), str(y)) for y in range(2026, 2009, -1)]

# 播放线路代号美化
FROM_MAP = {
    "xiguam3u8": "西瓜线路",
    "lzm3u8": "量子线路",
    "lzm3u8s": "量子线路",
    "xgplay": "西瓜线路",
}


# ============================ 抓取工具 ============================
def _mk_session():
    s = requests.Session()
    adapter = HTTPAdapter(
        max_retries=Retry(total=2, backoff_factor=0.4,
                          status_forcelist=[500, 502, 503, 504]),
        pool_connections=20, pool_maxsize=20,
    )
    s.mount("https://", adapter)
    s.mount("http://", adapter)
    return s


def _strip_tags(html):
    """去标签 + 去多余空白"""
    if not html:
        return ""
    html = re.sub(r"<script[\s\S]*?</script>", " ", html, flags=re.I)
    html = re.sub(r"<[^>]+>", " ", html)
    html = html.replace("&nbsp;", " ").replace("&amp;", "&")
    html = html.replace("&quot;", '"').replace("&#39;", "'")
    html = html.replace("&lt;", "<").replace("&gt;", ">")
    return re.sub(r"\s+", " ", html).strip()


def _first(pattern, text, group=1, default=""):
    """正则取第一个分组，失败返回默认值"""
    if not text:
        return default
    try:
        m = re.search(pattern, text, re.S)
    except re.error:
        return default
    if not m:
        return default
    try:
        v = m.group(group)
    except IndexError:
        return default
    return v.strip() if isinstance(v, str) else default


class Spider(Spider):
    # ============ 插件名称 ============
    def getName(self):
        return "旺旺影视"

    # ============ 初始化 ============
    def init(self, extend=""):
        try:
            super().init(extend)
        except Exception:
            pass

        self.site_url = SITE
        self.headers = {
            "User-Agent": UA_MOBILE,
            "Referer": self.site_url + "/",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
            "Cache-Control": "no-cache",
            "Pragma": "no-cache",
        }
        self.sess = _mk_session()
        self.sess.headers.update(self.headers)

        self.page_size = 30          # 列表页实测 30 条/页
        self.total = 99999           # 站点不吐总数，用大数占位

        # 搜索索引缓存：{"ts": 时间戳, "items": [(名称, id, 主演)]}
        self._idx_cache = None
        self._idx_ts = 0
        self._idx_page_cnt = 0
        # 播放页缓存（同一进程内复用）
        self._play_cache = {}

    # ============ 通用请求 ============
    def fetch(self, url, timeout=12, referer=None, allow_redirect=True):
        """
        GET 请求：统一异常处理
        站点对桌面 UA / 非常规头部会挂起或拒连，这里固定移动端头部
        """
        if not url:
            return None
        headers = dict(self.headers)
        if referer:
            headers["Referer"] = referer
        for attempt in (1, 2):
            try:
                res = self.sess.get(url, headers=headers, timeout=timeout,
                                    verify=False, allow_redirects=allow_redirect)
                if res.status_code < 400:
                    return res
                if res.status_code in (403, 404):
                    return res
            except Exception:
                if attempt == 1:
                    time.sleep(0.3)
                    continue
                return None
        return None

    def _text(self, url, timeout=12, referer=None):
        res = self.fetch(url, timeout=timeout, referer=referer)
        if res is None:
            return ""
        try:
            res.encoding = "utf-8"
            return res.text or ""
        except Exception:
            return ""

    def _pmap(self, urls, fn, workers=8, timeout=12):
        """并发抓取：保持输入顺序返回结果，任何单条失败置空"""
        out = [""] * len(urls)
        if not urls:
            return out
        workers = max(1, min(workers, len(urls)))
        with ThreadPoolExecutor(max_workers=workers) as ex:
            futs = {ex.submit(fn, u): i for i, u in enumerate(urls)}
            for f in futs:
                idx = futs[f]
                try:
                    out[idx] = f.result() or ""
                except Exception:
                    out[idx] = ""
        return out

    # ============ 列表解析（分类/搜索共用）============
    ANCHOR_RE = re.compile(r"<a\b([^>]*)>([\s\S]{0,3000}?)</a>", re.I)

    def _parse_list(self, html):
        """
        解析 wap3 列表项。结构：
        <a href="/vod-detail-id-{id}.html" title="{名称}">
            <div class="pic"><img src="{封面}" ...>
                <span class="sBottom"><span>{备注}<em>{评分}</em></span></span>
            </div>
            <span class="sTit">{名称}</span>
            <span class="sDes">主演：xxx</span>
        </a>
        """
        items = []
        if not html:
            return items
        seen = set()
        for attrs, inner in self.ANCHOR_RE.findall(html):
            m = re.search(r'href=["\']([^"\']*?vod-detail-id-(\d+)\.html[^"\']*)["\']', attrs)
            if not m:
                continue
            vod_id = m.group(2)
            if vod_id in seen:
                continue

            # 名称：title 属性 > sTit > img alt
            name = _first(r'title=["\']([^"\']*)["\']', attrs)
            if not name:
                name = _strip_tags(_first(r'<span class="sTit"[^>]*>([\s\S]*?)</span>', inner))
            if not name:
                name = _first(r'<img[^>]*\balt=["\']([^"\']*)["\']', inner)
            if not name:
                continue

            # 封面：优先 data-src，其次 src（该站 img 标签引号有畸形，取首个 http）
            pic = _first(r'<img[^>]*?\bdata-src=["\']([^"\']+)["\']', inner)
            if not pic or not pic.startswith("http"):
                pic = _first(r'<img[^>]*?\bsrc=["\']([^"\']+)["\']', inner)
            if pic and pic.startswith("//"):
                pic = "https:" + pic
            if pic and not pic.startswith(("http://", "https://")):
                pic = self.site_url + ("/" + pic.lstrip("/"))

            # 备注：sBottom 文本（"更新至05集" / "HD中字" / "34集全"），去掉评分 em
            remarks = _strip_tags(
                _first(r'<span class="sBottom"[^>]*>([\s\S]*?)</span>\s*</span>', inner)
                or _first(r'<span class="sBottom"[^>]*>([\s\S]*?)</span>', inner)
            )
            remarks = re.sub(r"\d+(?:\.\d+)?\s*$", "", remarks).strip()

            # 主演（可选，放进 remarks 兜底展示）
            actors = _strip_tags(_first(r'<span class="sDes"[^>]*>([\s\S]*?)</span>', inner))
            actors = re.sub(r"^主演[：:]\s*", "", actors)

            seen.add(vod_id)
            items.append({
                "vod_id": vod_id,
                "vod_name": name,
                "vod_pic": pic,
                "vod_remarks": remarks or ("热播" if not actors else actors[:18]),
                "vod_actor": actors,   # 供搜索按演员名匹配，列表页无副作用
                "style": {"type": "rect", "ratio": 0.75},
            })
        return items

    # ============ 首页分类 ============
    def homeContent(self, filter=False):
        classes = [{"type_name": n, "type_id": t} for n, t in CATEGORIES]

        # 筛选器：年份 + 地区 + 子类型（OK影视 / 影视仓 通用格式）
        def mk_years():
            return [{"n": n, "v": v} for n, v in YEAR_LIST]

        def mk_areas():
            return [{"n": n, "v": v} for n, v in AREA_LIST]

        def mk_classes():
            return [{"n": n, "v": v} for n, v in SUB_CLASS]

        filters = {}
        for _, tid in CATEGORIES:
            grp = []
            # 「类型」只用独立 tid 表达（本站动作片=5、剧情片=10…），仅对电影开放避免串味
            if tid == "1":
                grp.append({"key": "class", "name": "类型", "value": mk_classes()})
            grp.append({"key": "year", "name": "年份", "value": mk_years()})
            grp.append({"key": "area", "name": "地区", "value": mk_areas()})
            filters[tid] = grp

        return {"class": classes, "filters": filters}

    # ============ 分类列表 ============
    def _ext(self, extend, key):
        """兼容 extend 为 dict / json 串 / query 串三种形态"""
        if not extend:
            return ""
        if isinstance(extend, dict):
            v = extend.get(key, "")
            return str(v).strip() if v is not None else ""
        s = str(extend).strip()
        if not s:
            return ""
        if s.startswith("{"):
            try:
                d = json.loads(s)
                v = d.get(key, "")
                return str(v).strip() if v is not None else ""
            except Exception:
                pass
        m = re.search(r"(?:^|&)" + re.escape(key) + r"=([^&]*)", s)
        return unquote(m.group(1)).strip() if m else ""

    def _list_url(self, tid, pg, cls="0", year="0", area=""):
        """
        唯一有效的分页格式（实测）：
        /vod-list-id-{tid}-pg-{pg}-order--by-time-class-{cls}-year-{year}-letter--area-{area}-lang-.html
        class / year 必须给 0 占位，留空会导致服务端 000（连接被掐）
        """
        cls = cls or "0"
        year = year or "0"
        area_q = quote(area, safe="") if area else ""
        return (
            f"{self.site_url}/vod-list-id-{tid}-pg-{pg}"
            f"-order--by-time-class-{cls}-year-{year}"
            f"-letter--area-{area_q}-lang-.html"
        )

    def categoryContent(self, tid, pg=1, filter=False, extend=""):
        try:
            return self._category(tid, pg, filter, extend)
        except Exception:
            pg = int(pg) if str(pg).isdigit() and int(pg) > 0 else 1
            return {"list": [], "page": pg, "pagecount": pg,
                    "limit": self.page_size, "total": 0}

    def _category(self, tid, pg, filter, extend):
        pg = int(pg) if str(pg).isdigit() and int(pg) > 0 else 1
        tid = str(tid or "1")

        # 本站二级类型（动作片/剧情片…）是独立 tid，不是 class 参数
        # 选中类型筛选时把 tid 直接换掉，class 位保留 0
        cls = self._ext(extend, "class") or "0"
        if cls not in ("", "0") and cls.isdigit():
            tid = cls
            cls = "0"

        year = self._ext(extend, "year") or "0"
        area = self._ext(extend, "area") or ""

        url = self._list_url(tid, pg, cls, year, area)
        html = self._text(url)
        videos = self._parse_list(html)

        # vod_actor 仅供搜索索引匹配，不进列表输出（避免部分壳把它当副标题渲染）
        for v in videos:
            v.pop("vod_actor", None)

        # 空页 → 说明已到末页
        pagecount = pg + 1 if len(videos) else pg

        return {
            "list": videos,
            "page": pg,
            "pagecount": pagecount,
            "limit": self.page_size,
            "total": self.total,
        }

    # ============ 详情 ============
    def _norm_id(self, vod_id):
        """vod_id 兼容纯数字 / 详情页 URL / 播放页 URL"""
        s = str(vod_id or "")
        m = re.search(r"vod-detail-id-(\d+)", s) or re.search(r"vod-play-id-(\d+)", s) \
            or re.search(r"(\d{2,})", s)
        return m.group(1) if m else ""

    def _play_page(self, vod_id, src="1", num="1"):
        """取播放页，返回 (mac_from, mac_url)"""
        key = f"{vod_id}-{src}"
        if key in self._play_cache:
            return self._play_cache[key]

        # 批量刷新时防止缓存无限膨胀
        if len(self._play_cache) > 300:
            self._play_cache.clear()

        url = f"{self.site_url}/vod-play-id-{vod_id}-src-{src}-num-{num}.html"
        html = self._text(url, referer=f"{self.site_url}/vod-detail-id-{vod_id}.html")
        mf = _first(r"mac_from\s*=\s*'([^']*)'", html) or _first(r'mac_from\s*=\s*"([^"]*)"', html)
        mu = _first(r"mac_url\s*=\s*'([^']*)'", html) or _first(r'mac_url\s*=\s*"([^"]*)"', html)
        if not mu:
            mf, mu = "", ""
        self._play_cache[key] = (mf, mu)
        return mf, mu

    def detailContent(self, ids):
        """对外入口：任何内部异常都降级成合法返回，避免整个插件崩掉"""
        try:
            return self._detail(ids)
        except Exception as e:
            vid = self._norm_id(ids[0] if ids else "")
            return {"list": [{"vod_id": vid, "vod_name": f"详情解析异常: {e}"}]}

    def _detail(self, ids):
        vod_id = self._norm_id(ids[0] if ids else "")
        if not vod_id:
            return {"list": [{"vod_id": "", "vod_name": "无效的影片ID"}]}

        detail_url = f"{self.site_url}/vod-detail-id-{vod_id}.html"
        html = self._text(detail_url)

        name = _first(r'<h1 class="title">(?:\s*<a[^>]*>)?([^<]+)<', html)
        if not name:
            name = _first(r"<title>《([^》]+)》", html)
        if not name:
            name = f"影片 {vod_id}"

        pic = _first(r'<section class="page-hd">[\s\S]{0,400}?<img[^>]*?\bsrc="([^"]+)"', html)
        if not pic:
            pic = _first(r'<h1 class="title">[\s\S]{0,800}?<img[^>]*?\bsrc="([^"]+)"', html)
        if pic and pic.startswith("//"):
            pic = "https:" + pic

        state = _first(r"状态:&nbsp;</span>\s*(?:<font[^>]*>)?\s*([^<]+)", html)
        type_name = _first(r'<h1 class="type-title">([^<]+)</h1>', html)
        year = _first(r"年代:&nbsp;</span>\s*(?:<a[^>]*>)?\s*([0-9]{4})", html)
        if not year:
            year = _first(r"上映于([0-9]{4})年", html)
        updated = _first(r"更新日期:&nbsp;</span>\s*(?:<a[^>]*>)?\s*([^<]+)", html)

        actor_block = _first(r"主演:&nbsp;</span>([\s\S]*?)</div>", html)
        actors = _strip_tags(actor_block)
        director_block = _first(r"导演:&nbsp;</span>([\s\S]*?)</div>", html)
        directors = _strip_tags(director_block)

        # 简介
        intro = ""
        art = _first(r'<article class="detail-con">([\s\S]*?)</article>', html)
        if art:
            body = _first(r"<p>([\s\S]*?)</p>", art)
            if not body:
                body = art
            intro = _strip_tags(body)
            intro = re.sub(r"^简\s*介[：:]\s*", "", intro).strip()
        if not intro:
            intro = _first(r'<meta name="description" content="([^"]*)"', html)

        # ---- 播放线路：播放页内嵌 mac_from / mac_url 已含全部线路 + 全集 ----
        play_from, play_url = "", ""
        mf, mu = self._play_page(vod_id, "1", "1")

        if not mu:
            # 兜底：从详情页取出现的第一个 src 再试
            srcs = re.findall(rf"vod-play-id-{vod_id}-src-(\d+)-num-", html)
            for s in dict.fromkeys(srcs):
                if s == "1":
                    continue
                mf, mu = self._play_page(vod_id, s, "1")
                if mu:
                    break

        if mu:
            froms = [f for f in (mf or "").split("$$$") if f]
            segs = mu.split("$$$")
            # 线路名美化 + 对齐
            names = []
            for i in range(len(segs)):
                raw = froms[i] if i < len(froms) else f"线路{i+1}"
                names.append(FROM_MAP.get(raw, raw if raw and raw != "no" else f"线路{i+1}"))

            # 清洗每段：移除空条目、去掉尾部 $
            clean = []
            for seg in segs:
                eps = []
                for part in seg.split("#"):
                    part = part.strip()
                    if not part:
                        continue
                    if "$" not in part:
                        part = f"正片${part}"
                    ep_name, ep_url = part.split("$", 1)
                    ep_url = ep_url.strip()
                    if not ep_url.startswith(("http://", "https://")):
                        continue
                    eps.append(f"{ep_name.strip()}${ep_url}")
                if eps:
                    clean.append("#".join(eps))

            if clean:
                play_from = "$$$".join(names[:len(clean)])
                play_url = "$$$".join(clean)

        if not play_url:
            return {"list": [{
                "vod_id": vod_id,
                "vod_name": name,
                "vod_pic": pic,
                "vod_remarks": "暂无可用播放源",
            }]}

        remarks_parts = [x for x in (state, year) if x]
        info = {
            "vod_id": vod_id,
            "vod_name": name,
            "vod_pic": pic,
            "vod_year": year,
            "vod_area": "",
            "vod_remarks": " · ".join(remarks_parts) or "高清",
            "vod_actor": actors,
            "vod_director": directors,
            "type_name": type_name,
            "vod_content": intro,
            "vod_play_from": play_from,
            "vod_play_url": play_url,
        }
        return {"list": [info]}

    # ============ 播放 ============
    def playerContent(self, flag="", id="", vipFlags=None):
        """
        detailContent 已产出直链 m3u8，此处只需跟随 CDN 的 302 跳转拿最终地址。
        实测 https://svip.xgplay17.com/... → 302 → https://xgplay17.dibgrt.com/...（无需 Referer）
        """
        try:
            return self._player(flag, id)
        except Exception:
            return {"parse": 0, "url": "", "header": self.headers}

    def _player(self, flag, id):
        raw = str(id or "")
        play_url = raw.split("$", 1)[1] if "$" in raw else raw
        play_url = play_url.strip()
        if not play_url:
            return {"parse": 0, "url": "", "header": self.headers}

        final_url = play_url

        # 轻量探测：GET 只读响应头（stream），跟随 302
        if ".m3u8" in play_url:
            try:
                r = self.sess.get(play_url, headers=self.headers, timeout=5,
                                  verify=False, stream=True, allow_redirects=True)
                if r.status_code < 400 and r.url:
                    final_url = r.url
                try:
                    r.close()
                except Exception:
                    pass
            except Exception:
                final_url = play_url

        return {
            "parse": 0,
            "url": final_url,
            "header": {
                "User-Agent": UA_MOBILE,
                "Referer": self.site_url + "/",
            },
        }
    # ============ 搜索（站内搜索模板已被删除 → 自建索引本地匹配）============
    # 坑位说明：
    #   1) /map-rss-pg-N.html 只有 pg=1/2 有效，pg>=3 返回同一页 → 不能当翻页源
    #   2) /vod-list-id-{tid}-pg-{n} 分页真实有效，且自带封面+备注 → 作为主索引源
    #   3) 站内搜索 /index.php?m=vod-search 返回「缺少文件 vod_search.html」，彻底不可用

    def _collect_list_pages(self, tid, pages):
        """并发抓某分类的最近 N 页（按更新时间倒序），返回影片条目"""
        urls = [self._list_url(tid, p) for p in range(1, pages + 1)]
        htmls = self._pmap(urls, lambda u: self._text(u, timeout=15), workers=12)

        # 站点偶发 ProxyError / 掐连接，失败页补抓一轮
        bad = [i for i, h in enumerate(htmls) if "vod-detail-id" not in h]
        if bad:
            rh = self._pmap([urls[i] for i in bad],
                            lambda u: self._text(u, timeout=12), workers=6)
            for i, h in zip(bad, rh):
                if "vod-detail-id" in h:
                    htmls[i] = h

        out = []
        for h in htmls:
            out.extend(self._parse_list(h))
        return out

    @staticmethod
    def _parse_any_list(html):
        """
        从 vod-map.html / 首页 里捞 (名称, id)。
        这两页是「推荐位 + 各分类精选」，用来补最新列表覆盖不到的热门片。

        注意正则必须限制在单个标签内（[^>]*?），跨标签非贪婪 + 可选组在 50KB 首页上
        会触发灾难性回溯（实测卡 30s+ 且返回空）。
        """
        out = []
        if not html:
            return out
        seen = set()

        # 形式 A：<a ... href="/vod-detail-id-123.html" ... title="片名">
        pat_a = re.compile(r'<a\b[^>]*?vod-detail-id-(\d+)\.html[^>]*?\btitle="([^"]*)"', re.I)
        # 形式 B：<li><a href="/vod-detail-id-123.html" >片名</a>  （站点地图）
        pat_b = re.compile(r'<a\b[^>]*?vod-detail-id-(\d+)\.html[^>]*>\s*([^<>]{1,40}?)\s*</a>', re.I)

        for pat in (pat_a, pat_b):
            for vid, name in pat.findall(html):
                if vid in seen:
                    continue
                name = _strip_tags(name).strip()
                if not name or len(name) > 40 or name in ("更多", "首页", "刷新", "影片搜索"):
                    continue
                seen.add(vid)
                out.append((name, vid))
        return out

    def _get_index(self):
        """
        搜索索引 = 5 个分类各前 8 页（约 1200 部最新）
                 + 站点地图 562 条精选
                 + 首页推荐位
        去重后约 1500~1800 条，缓存 10 分钟。
        """
        now = time.time()
        if self._idx_cache and (now - self._idx_ts) < 600 and len(self._idx_cache) > 200:
            return self._idx_cache

        entries = []
        seen = set()

        # 1) 各分类最新 8 页（带封面/备注/主演，搜索可直接出图）
        for _, tid in CATEGORIES:
            for v in self._collect_list_pages(tid, 8):
                vid = v.get("vod_id")
                if not vid or vid in seen:
                    continue
                seen.add(vid)
                entries.append({
                    "id": vid,
                    "name": v.get("vod_name", ""),
                    "pic": v.get("vod_pic", ""),
                    "remarks": v.get("vod_remarks", ""),
                    "actor": v.get("vod_actor", ""),
                })

        # 2) 精选补口：站点地图 + 首页（热门/推荐片常常不在最新列表里）
        extra_htmls = self._pmap(
            [f"{self.site_url}/vod-map.html", f"{self.site_url}/"],
            lambda u: self._text(u, timeout=12), workers=2)
        for html in extra_htmls:
            for name, vid in self._parse_any_list(html):
                if vid in seen:
                    continue
                seen.add(vid)
                entries.append({"id": vid, "name": name, "pic": "",
                                "remarks": "精选", "actor": ""})

        if entries:
            self._idx_cache = entries
            self._idx_ts = now
        return entries

    def _match(self, key, entries):
        """模糊匹配：全等 > 前缀 > 包含 > 主演，标题先剥掉状态尾巴"""
        k = re.sub(r"\s+", "", str(key or "")).lower()
        if not k:
            return []

        exact, prefix, contains, by_actor = [], [], [], []
        for e in entries:
            t = re.sub(r"\s+", "", e["name"]).lower()
            core = re.sub(r"(更新至|更新到|第?\d+[集期话]|全集|完结)[\s\S]*$", "", t)
            if t == k or core == k:
                exact.append(e)
            elif t.startswith(k) or core.startswith(k):
                prefix.append(e)
            elif k in t:
                contains.append(e)
            elif e.get("actor") and k in re.sub(r"\s+", "", e["actor"]).lower():
                by_actor.append(e)

        out, seen = [], set()
        for group in (exact, prefix, contains, by_actor):
            for e in group:
                if e["id"] in seen:
                    continue
                seen.add(e["id"])
                out.append(e)
        return out

    @staticmethod
    def _clean_title(title):
        """RSS / 列表标题可能带「更新至05集」等尾巴，剥掉做兜底"""
        t = str(title or "").strip()
        t = re.sub(r"(更新至|更新到|完结|全)[\s\S]{0,12}$", "", t)
        t = re.sub(r"(第?\d+[集期话])[\s\S]{0,12}$", "", t)
        t = re.sub(r"(HD|BD|TC|TS|DVD|高清|超清|蓝光|4K|1080P|720P)[\s\S]{0,8}$", "", t, flags=re.I)
        return t.strip() or str(title or "").strip()

    def _fill_pics(self, entries):
        """索引里没封面的（来自站点地图/首页的条目），并发补抓详情页封面"""
        need = [e for e in entries if not e.get("pic")]
        if not need:
            return entries

        urls = [f"{self.site_url}/vod-detail-id-{e['id']}.html" for e in need]
        htmls = self._pmap(urls, lambda u: self._text(u, timeout=8), workers=10)
        for e, html in zip(need, htmls):
            pic = _first(r'<section class="page-hd">[\s\S]{0,400}?<img[^>]*?\bsrc="([^"]+)"', html) \
                or _first(r'<h1 class="title">[\s\S]{0,800}?<img[^>]*?\bsrc="([^"]+)"', html)
            if pic and pic.startswith("//"):
                pic = "https:" + pic
            e["pic"] = pic
            real_name = _first(r'<h1 class="title">(?:\s*<a[^>]*>)?([^<]+)<', html)
            if real_name:
                e["name"] = real_name
            state = _first(r"状态:&nbsp;</span>\s*(?:<font[^>]*>)?\s*([^<]+)", html)
            if state and e.get("remarks") == "精选":
                e["remarks"] = state
        return entries

    def searchContent(self, key, quick=False, pg=1):
        """对外入口：内部任何异常返回空列表而不是抛错"""
        try:
            return self._search(key, quick, pg)
        except Exception:
            return {"list": [], "page": 1, "pagecount": 1,
                    "limit": self.page_size, "total": 0}

    def _search(self, key, quick, pg=1):
        pg = int(pg) if str(pg).isdigit() and int(pg) > 0 else 1
        entries = self._get_index()
        matched = self._match(key, entries)
        if not matched:
            return {"list": [], "page": pg, "pagecount": pg,
                    "limit": self.page_size, "total": 0}

        # 分页切片
        start = (pg - 1) * self.page_size
        page_items = matched[start:start + self.page_size]

        # 精选条目缺封面，补抓详情页
        self._fill_pics(page_items)

        videos = []
        for e in page_items:
            name = self._clean_title(e["name"])
            videos.append({
                "vod_id": e["id"],
                "vod_name": name,
                "vod_pic": e.get("pic", ""),
                "vod_remarks": e.get("remarks") or "搜索结果",
                "style": {"type": "rect", "ratio": 0.75},
            })

        pagecount = pg + 1 if len(page_items) >= self.page_size else pg
        return {
            "list": videos,
            "page": pg,
            "pagecount": pagecount,
            "limit": self.page_size,
            "total": len(matched),
        }

    # ============ 可选：本地自检入口 ============
    def localTest(self):
        """脱离 OK影视 环境做连通性自检（仅供调试，正式插件不调用）"""
        print("== homeContent ==")
        hc = self.homeContent(False)
        print("class:", [(c["type_name"], c["type_id"]) for c in hc["class"]])
        print("filters keys:", list(hc.get("filters", {}).keys()))

        print("== categoryContent(1, pg=1) ==")
        cc = self.categoryContent("1", 1, False, {})
        print("count:", len(cc["list"]), "| first:", cc["list"][0] if cc["list"] else None)

        print("== categoryContent(1, pg=99) ==")
        cc2 = self.categoryContent("1", 99, False, {})
        print("count:", len(cc2["list"]), "| pagecount:", cc2["pagecount"])

        vid = (cc["list"][0]["vod_id"] if cc["list"] else "133103")
        print("== detailContent ==", vid)
        dc = self.detailContent([vid])
        d = dc["list"][0]
        print("name:", d.get("vod_name"), "| pic:", d.get("vod_pic"))
        print("from:", d.get("vod_play_from"))
        pu = d.get("vod_play_url", "")
        print("play_url lines:", len(pu.split("$$$")) if pu else 0,
              "| first ep:", (pu.split("#")[0] if pu else "")[:120])

        if pu:
            ep = pu.split("#")[0]
            print("== playerContent ==")
            pc = self.playerContent("", ep, None)
            print("parse:", pc["parse"], "| url:", pc["url"][:130])

        print("== searchContent ==")
        sc = self.searchContent("云初令", False, 1)
        print("count:", len(sc["list"]), "| names:",
              [v["vod_name"] for v in sc["list"][:5]])
        return True