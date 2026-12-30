# -*- coding: utf-8 -*-
# ==================== 本站内置成品源 ====================
# 归属：本项目内置成品源（用户提供的 堇夏有声 源码），已纳入本站托管。
#       静态地址 /my/myfb970e0a4a.py?sharecode=... 不变，订阅端刷新即生效。
# 站点/名称：堇夏有声
# 说明：堇夏有声/听书（csp_TingBookJinXia），9 分类实测可用；采集/解析逻辑沿用原源、本站仅托管与分发。上游改版失效时改对应接口常量。
# 体检：2026-12-13 实测通过（homeContent + 分类/首页均能出数据）。
# ======================================================
import base64
import gzip
import hashlib
import hmac
import json
import os
import re
import secrets
import socket
import ssl
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
import zlib

try:
    from base.spider import Spider as _BaseSpider
except Exception:
    _BaseSpider = object

UA_WEB = ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
          '(KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36')
UA_ANDROID = ('Mozilla/5.0 (Linux; Android 13; SM-S9080) AppleWebKit/537.36 '
              '(KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36')

NL = '\n'
_SEP = '\x1f'


# ============================================================================
# 基础工具
# ============================================================================

def text(value):
    return '' if value is None else str(value).strip()


def as_list(value):
    return value if isinstance(value, list) else []


def as_dict(value):
    return value if isinstance(value, dict) else {}


def loads(value):
    """宽松 JSON 解析：容忍前后缀、非 JSON 内容。"""
    try:
        if not value:
            return {}
        if isinstance(value, (bytes, bytearray)):
            value = value.decode('utf-8', 'replace')
        value = str(value).strip()
        if value[:1] not in ('{', '['):
            m = re.search(r'[\{\[].*[\}\]]', value, re.S)
            if not m:
                return {}
            value = m.group(0)
        return json.loads(value)
    except Exception:
        return {}


def page_of(value):
    m = re.match(r'\s*[+-]?\d+', '' if value is None else str(value))
    n = int(m.group(0)) if m else 0
    return max(1, n) if n else 1


def clean_name(value):
    """线路/标题清洗：去掉 $ # | 以及多余空白，避免破坏 TVBox 分隔符。"""
    s = text(value)
    for ch in ('$', '#', '$$$', '|'):
        s = s.replace(ch, ' ')
    return re.sub(r'\s+', ' ', s).strip()


def norm_title(value):
    s = text(value).lower()
    s = re.sub(r'[\s\-_:：·,，.。!！?？"“”\'’()（）\[\]【】]+', '', s)
    s = re.sub(r'(第[一二三四五六七八九十\d]+季|season\s*\d+|s\d{1,2})$', '', s)
    return s


def sim(a, b):
    """标题相似度（0~1），够用即可：完全一致/包含/字符级 Jaccard。"""
    x, y = norm_title(a), norm_title(b)
    if not x or not y:
        return 0.0
    if x == y:
        return 1.0
    if x in y or y in x:
        return 0.82
    sx, sy = set(x), set(y)
    inter = len(sx & sy)
    if not inter:
        return 0.0
    return inter / float(len(sx | sy))


def best_match(title, items, floor=0.62):
    best, score = None, 0.0
    for it in as_list(items):
        if not isinstance(it, dict):
            continue
        s = sim(title, it.get('vod_name') or it.get('name') or '')
        if s > score:
            best, score = it, s
    return best if score >= floor else None


_SEASON_SIMPLE = re.compile(
    r'(第[一二三四五六七八九十\d]+季|season\s*\d+|s\d{1,2})', re.I)
_QUALITY_NOISE = re.compile(
    r'(4k|8k|2160p?|1080p?|720p?|uhd|hdr\d*|蓝光|高清|超清|'
    r'国语|粤语|中字|字幕|完整版|未删减|合集|正片|bd|hd|dvd|web|remux)', re.I)


def strict_match(title, items):
    """详情页跨源补线路：只认「同一部片」，禁止片名包含式扩展匹配。

    旧 best_match 把「熊出没」⊂「熊出没之雪岭熊风」判成 0.82 分，
    于是剧集《熊出没》详情里挂进了电影版线路。这里要求核心片名完全
    一致，只允许剥掉画质/版本/年份后缀；季数标记不同一律不匹配。
    """
    import difflib

    def core(s):
        t = norm_title(str(s or ''))
        t = re.sub(r'[（(][^）)]*[）)]', '', t)
        t = _QUALITY_NOISE.sub('', t)
        t = re.sub(r'(19|20)\d{2}$', '', t)
        t = re.sub(r'第[一二三四五六七八九十\d]+[季部篇]$', '', t)
        return t.strip()

    want = core(title)
    if not want:
        return None
    wm = _SEASON_SIMPLE.search(str(title or ''))
    wtag = wm.group(0).lower() if wm else ''
    exact, near = [], []
    for it in as_list(items):
        if not isinstance(it, dict):
            continue
        name = str(it.get('vod_name') or it.get('name') or '')
        cm = _SEASON_SIMPLE.search(name)
        ctag = cm.group(0).lower() if cm else ''
        if wtag and ctag and wtag != ctag:
            continue
        got = core(name)
        if not got:
            continue
        if got == want:
            exact.append(it)
        elif (abs(len(got) - len(want)) <= 2
              and difflib.SequenceMatcher(None, got, want).ratio() >= 0.97):
            near.append(it)
    return (exact or near or [None])[0]


# ============================================================================
# 缓存
# ============================================================================

_CACHE = {}
_CACHE_LOCK = threading.Lock()
_TITLE_MEMO = {}          # vod_id -> 片名：个别源详情只回数字 id，补线路要靠它
_DETAIL_MEMO = {}         # 详情 id -> (时间, [(线路名, [(集名, 播放码)])])


def _memo_detail(cid, lines):
    """记住本次详情拼出的全部线路，播放失败时用它同集换源。"""
    if not cid or not lines:
        return
    now = time.time()
    if len(_DETAIL_MEMO) > 200:
        for k in [k for k, v in list(_DETAIL_MEMO.items())
                  if now - v[0] > 1800]:
            _DETAIL_MEMO.pop(k, None)
        if len(_DETAIL_MEMO) > 200:
            _DETAIL_MEMO.clear()
    _DETAIL_MEMO[str(cid)] = (now, lines)


def _unpack_lines(vod):
    """把 _pack 后的 vod_play_from/url 反解成 [(线路名, [(集名, 播放码)])]。"""
    froms = str(vod.get('vod_play_from') or '').split('$$$')
    urls = str(vod.get('vod_play_url') or '').split('$$$')
    out = []
    for i, name in enumerate(froms):
        name = str(name or '').strip()
        if not name:
            continue
        seg = urls[i] if i < len(urls) else ''
        eps = []
        for part in str(seg).split('#'):
            part = part.strip()
            if not part:
                continue
            nm, sep, pid = part.partition('$')
            if not sep:
                nm, pid = '', part
            eps.append((nm, pid))
        if eps:
            out.append((name, eps))
    return out


def _memo_title(code, name):
    """记下列表/搜索里看到的真实片名，供详情缺片名时兜底。"""
    t = str(name or '').strip()
    if not code or len(t) < 2 or t.isdigit():
        return
    if len(_TITLE_MEMO) > 4000:
        _TITLE_MEMO.clear()
    _TITLE_MEMO[str(code)] = t


def cache_get(key):
    with _CACHE_LOCK:
        hit = _CACHE.get(key)
        if not hit:
            return None
        if hit[0] < time.time():
            _CACHE.pop(key, None)
            return None
        return hit[1]


def cache_put(key, value, ttl):
    with _CACHE_LOCK:
        if len(_CACHE) > 800:
            now = time.time()
            dead = [k for k, v in _CACHE.items() if v[0] < now]
            for k in dead[:300]:
                _CACHE.pop(k, None)
            if len(_CACHE) > 1000:
                _CACHE.clear()
        _CACHE[key] = (time.time() + ttl, value)


# ============================================================================
# HTTP（统一层：gzip、连接复用靠 keep-alive 由 urllib 自行管理、瞬时错误重试）
# ============================================================================

_CTX = [None, False]


def ssl_ctx():
    if _CTX[1] is False:
        try:
            c = ssl.create_default_context()
            c.check_hostname = False
            c.verify_mode = ssl.CERT_NONE
            _CTX[0] = c
        except Exception:
            _CTX[0] = None
        _CTX[1] = True
    return _CTX[0]


def http(url, method='GET', headers=None, data=None, timeout=8.0,
         retries=2, backoff=0.35):
    """返回 (status, body_bytes)。网络/瞬时错误自动重试，绝不抛异常。"""
    url = safe_url(url)
    hdr = {'User-Agent': UA_WEB, 'Accept': '*/*', 'Accept-Encoding': 'gzip'}
    if headers:
        hdr.update(headers)
    tries = max(1, int(retries))
    last = (0, b'')
    for i in range(tries):
        if i:
            time.sleep(backoff * i)
        try:
            req = urllib.request.Request(url, data=data, headers=hdr, method=method)
            kw = {'timeout': timeout}
            ctx = ssl_ctx()
            if ctx is not None:
                kw['context'] = ctx
            with urllib.request.urlopen(req, **kw) as rsp:
                body = rsp.read()
                enc = (rsp.headers.get('Content-Encoding') or '').lower()
                if 'gzip' in enc:
                    try:
                        body = gzip.decompress(body)
                    except Exception:
                        pass
                elif 'deflate' in enc:
                    try:
                        body = zlib.decompress(body)
                    except Exception:
                        try:
                            body = zlib.decompress(body, -zlib.MAX_WBITS)
                        except Exception:
                            pass
                status = rsp.getcode()
                if status in (429, 500, 502, 503, 504) and i < tries - 1:
                    last = (status, body)
                    continue
                return (status, body)
        except urllib.error.HTTPError as exc:
            try:
                body = exc.read()
            except Exception:
                body = b''
            last = (exc.code, body)
            if exc.code in (429, 500, 502, 503, 504) and i < tries - 1:
                continue
            return last
        except (socket.timeout, ssl.SSLError, urllib.error.URLError, OSError):
            last = (0, b'')
            continue
        except Exception:
            last = (0, b'')
            continue
    return last


def http_text(url, method='GET', headers=None, data=None, timeout=8.0,
              retries=2, charset='utf-8'):
    st, body = http(url, method, headers, data, timeout, retries)
    if not body:
        return st, ''
    try:
        return st, body.decode(charset, 'replace')
    except Exception:
        return st, body.decode('utf-8', 'replace')


def http_json(url, method='GET', headers=None, data=None, timeout=8.0, retries=2):
    st, txt = http_text(url, method, headers, data, timeout, retries)
    if not txt:
        return {}
    return loads(txt)


def http_cached(key, ttl, fn):
    hit = cache_get(key)
    if hit is not None:
        return hit
    value = fn()
    if value:
        cache_put(key, value, ttl)
    return value


def is_url(value):
    try:
        p = urllib.parse.urlparse(text(value))
        return p.scheme in ('http', 'https') and bool(p.netloc)
    except Exception:
        return False


_URL_SAFE = ":/?#[]@!$&'()*+,;=%~"


def safe_url(value):
    """urllib 不接受 URL 里的非 ASCII（中文文件名很常见）→ 百分号编码掉。"""
    u = text(value).strip()
    try:
        u.encode('ascii')
        return u
    except Exception:
        try:
            return urllib.parse.quote(u, safe=_URL_SAFE)
        except Exception:
            return u


_STREAM_RE = re.compile(r'\.(?:m3u8|mpd)$', re.I)
_MEDIA_RE = re.compile(r'\.(?:mp4|m3u8|mpd|flv|avi|mkv|ts|mov|wmv|webm|m4v)$', re.I)


def is_stream_url(url):
    if not is_url(url):
        return False
    return bool(_STREAM_RE.search(urllib.parse.urlparse(text(url)).path))


def is_media_url(url):
    if not is_url(url):
        return False
    return bool(_MEDIA_RE.search(urllib.parse.urlparse(text(url)).path))


# ============================================================================


# ============================================================================
# 堇夏有声/听书 (csp_TingBookJinXia) - 还原自 aidaox jar / TingBookJinXia.java
# 站点: https://m.ting15.com  2026-12-13 实测全通
# 纯HTML抓取 + POST /?s=api-getneoplay 取音频直链
# ============================================================================
from bs4 import BeautifulSoup as _BS

_JX_HOST = 'https://m.ting15.com'
_JX_UA = ('Mozilla/5.0 (Linux; Android 12; Pixel 5) '
          'AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36')
_JX_CLASSES = [
    ('wuxiaxuanhuan', '武侠玄幻'), ('kongbulingyi', '恐怖灵异'),
    ('tuilixuanyi', '推理悬疑'), ('dushiyanqing', '都市言情'),
    ('jiatinglunli', '家庭伦理'), ('wenxuemingzhu', '文学名著'),
    ('jingdianpingshu', '经典评书'), ('quyixiqu', '曲艺戏曲'),
    ('xiangshengxiaopin', '相声小品'),
]
_JX_REF_PIC = ('@Referer=' + _JX_HOST + '/@User-Agent=' + _JX_UA)


def _jx_hdr(referer=None):
    h = {'User-Agent': _JX_UA,
         'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
         'Referer': referer or (_JX_HOST + '/')}
    return h


def _jx_get(path):
    if not path:
        url = _JX_HOST + '/'
    elif path.startswith('http'):
        url = path
    elif path.startswith('/'):
        url = _JX_HOST + path
    else:
        url = _JX_HOST + '/' + path
    try:
        st, txt = http(url, headers=_jx_hdr(url), timeout=20, retries=2)
        html = txt.decode('utf-8', 'ignore') if isinstance(txt, bytes) else (txt or '')
        return _BS(html, 'html.parser'), url
    except Exception:
        return None, url


def _jx_pic(src):
    src = text(src)
    if not src:
        return ''
    if src.startswith('//'):
        src = 'https:' + src
    if src.startswith('/'):
        src = _JX_HOST + src
    if src.startswith('http') and '@Referer=' not in src:
        src += _JX_REF_PIC
    return src


def _jx_parse(soup):
    """解析书籍卡片"""
    out = []
    if soup is None:
        return out
    links = [a for a in soup.select('section a')
             if (a.get('href') or '').endswith('.html') and a.select_one('h3')]
    if not links:
        links = [a for a in soup.select('.clist > a[href]')]
    for a in links:
        href = text(a.get('href')).strip()
        if not href or href.startswith('http') or href.startswith('javascript:'):
            continue
        h3 = a.select_one('h3')
        name = text(h3.get_text(strip=True)) if h3 else ''
        name = re.sub(r'^\[[^\]]*\]\s*', '', name)
        if not name:
            name = text(a.get_text(strip=True))[:40]
        if not name:
            continue
        img = a.select_one('dt img') or a.select_one('img')
        pic = _jx_pic(img.get('src')) if img else ''
        remark = ''
        for p in a.select('dd p'):
            t = p.get_text(strip=True)
            if t.startswith('连载') or t.startswith('状态'):
                remark = t.replace('状态：', '').replace('状态:', '').strip()
                remark = remark.replace('连载：', '').replace('连载:', '').strip()
                break
        out.append({'vod_id': href, 'vod_name': name, 'vod_pic': pic,
                    'vod_remarks': remark, 'vod_tag': ''})
    return out


class Spider(_BaseSpider):
    NAME = '堇夏有声'

    def getName(self):
        return self.NAME

    def init(self, extend=''):
        return None

    def isVideoFormat(self, url):
        return True

    def manualVideoCheck(self):
        return False

    def destroy(self):
        return None

    def homeContent(self, filter=True):
        classes = [{'type_id': t, 'type_name': n} for t, n in _JX_CLASSES]
        soup, _ = _jx_get('/')
        items = _jx_parse(soup)
        filters = {}
        if filter:
            f = [{'key': 'order', 'name': '排序',
                  'value': [{'v': '', 'n': '全部'}, {'v': 'hits', 'n': '热门'},
                            {'v': 'addtime', 'n': '最新'}]}]
            for t, _n in _JX_CLASSES:
                filters[t] = f
        return {'class': classes, 'filters': filters, 'list': items}

    def homeVideoContent(self):
        soup, _ = _jx_get('/')
        return {'list': _jx_parse(soup)}

    def categoryContent(self, tid, pg='1', filter=True, extend=None):
        try:
            pg_i = max(int(pg), 1)
        except Exception:
            pg_i = 1
        order = ''
        if isinstance(extend, dict):
            order = text(extend.get('order'))
        if order:
            path = '/%s/index%d-order-%s.html' % (tid, pg_i, order)
        elif pg_i <= 1:
            path = '/%s/' % tid
        else:
            path = '/%s/index%d.html' % (tid, pg_i)
        soup, _ = _jx_get(path)
        items = _jx_parse(soup)
        pagecount = pg_i
        if soup is not None:
            spans = soup.select('.cpage span')
            if spans:
                t = spans[-1].get_text(strip=True)
                if '/' in t:
                    try:
                        pagecount = max(int(t.split('/')[1].strip()), pg_i)
                    except Exception:
                        pass
        return {'list': items, 'page': pg_i, 'pagecount': pagecount,
                'limit': len(items) or 20, 'total': pagecount * (len(items) or 20)}

    def searchContent(self, key, quick=False, pg='1'):
        q = urllib.parse.quote(str(key or ''))
        path = '/?s=ting-search-wd-' + q
        soup, _ = _jx_get(path)
        return {'list': _jx_parse(soup)}

    def detailContent(self, ids):
        if not ids:
            return {'list': []}
        path = text(ids[0])
        soup, _ = _jx_get(path)
        if soup is None:
            return {'list': []}
        h1 = soup.select_one('.binfo h1')
        name = text(h1.get_text(strip=True)) if h1 else ''
        img = soup.select_one('.bimg img')
        pic = _jx_pic(img.get('src')) if img else ''

        def binfo(prefix):
            for p in soup.select('.binfo p'):
                t = p.get_text(strip=True)
                if t.startswith(prefix) and len(t) > len(prefix):
                    return t[len(prefix):].strip()
            return ''
        author = binfo('作者')
        btype = binfo('类型')
        status = binfo('状态')
        narrator = binfo('播音')
        intro = ''
        for p in soup.select('.intro p'):
            t = p.get_text(strip=True)
            if t and '看APP' not in t and len(t) > 20:
                intro = t
                break
        lines = []
        for a in soup.select('.plist a.f'):
            href = text(a.get('href')).strip()
            label = text(a.get_text(strip=True)).strip()
            if href and label:
                lines.append(label + '$' + href)
        return {'list': [{
            'vod_id': path, 'vod_name': name, 'vod_pic': pic,
            'vod_content': intro, 'vod_actor': author,
            'vod_type': btype, 'vod_remarks': status,
            'vod_director': narrator,
            'vod_play_from': '堇夏', 'vod_play_url': '#'.join(lines),
        }]}

    def playerContent(self, flag, id, vipFlags=None):
        path = text(id)
        if '$' in path:
            path = path[path.index('$') + 1:]
        if not path:
            return {'parse': 0, 'url': '', 'header': {}}
        if not path.startswith('/'):
            path = '/' + path
        soup, url = _jx_get(path)
        if soup is None:
            return {'parse': 0, 'url': '', 'header': {}}

        def meta(name):
            m = soup.find('meta', attrs={'name': name})
            return text(m.get('content')) if m else ''
        book_id, is_pay, page, xt = meta('_b'), meta('_p'), meta('_cp'), meta('_c')
        play_url = ''
        if book_id and is_pay:
            post = {'bookId': book_id, 'isPay': is_pay,
                    'page': page or '1'}
            if xt:
                post['xt'] = xt
            try:
                hdr = _jx_hdr(url)
                hdr['Content-Type'] = 'application/x-www-form-urlencoded'
                st, txt = http(_JX_HOST + '/?s=api-getneoplay',
                               method='POST',
                               data=urllib.parse.urlencode(post).encode('utf-8'),
                               headers=hdr, timeout=20, retries=2)
                body = txt.decode('utf-8-sig', 'ignore') if isinstance(txt, bytes) else (txt or '')
                j = loads(body)
                if as_dict(j).get('status') == 1 or text(j.get('status')) == '1':
                    play_url = text(j.get('url')) or text(j.get('ourl'))
            except Exception:
                pass
        if not play_url:
            aud = soup.select_one('audio#player')
            if aud:
                play_url = text(aud.get('src'))
        if not play_url:
            play_url = url
        return {'parse': 0, 'jx': 0, 'url': play_url, 'header': _jx_hdr(url)}
