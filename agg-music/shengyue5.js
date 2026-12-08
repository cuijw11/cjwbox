/**
 * 声阅听书 —— MusicFree 插件（从「声阅 1.1.2」APK 逆向接口移植）
 * 搜索 / 榜单推荐 / 分集目录 / 播放（懒人听书源 → 腾讯 m4a 直链）
 * 自动更新：每次启动读取源站 api.php 下发的配置（play_api / 版本 / 公告），
 *          播放地址优先用配置里的 play_api，失败自动回退 yuan1/lrts.php；
 *          源站更换接口/域名时脚本自动跟随，无需改脚本。
 * 修复(v177)：官方 getBookMenu/getBookInfo 全量 483/500 且串行重试极慢，导致榜单书「只有一集/一直转圈」。
 *            改为搜索代理拿 sections 集数生成章节、分页每页 300 集（避免一次渲染 4000+ 条卡顿）、
 *            并行取数去掉串行等待；播放链路 id=albumId*section 不变。
 * 静态地址：https://raw.githubusercontent.com/cuijw11/cjwbox/main/agg-music/shengyue5.js
 */
'use strict';
var axios = require('axios');
var PROXY = 'https://raw.githubusercontent.com/cuijw11/cjwbox/main/agg-music';
var SC = '';
var UA = 'Mozilla/5.0 (Linux; Android 12; Mobile) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36';

// 源站配置入口（自动更新的关键）：从这里拿最新 API 域名/播放服务
var CONFIG_URLS = [
  'http://sy.tingshu8.top/api.php',
  'http://www.tingshu8.top/api.php'
];
// 搜索/播放代理（yuan1/lrts.php）候选节点
var LRTS_NODES = [
  'http://www.tingshu8.top',
  'http://sy.tingshu8.top'
];
// 懒人官方目录/详情（免登录）
var LRTS_M = 'https://m.lrts.me';
var DEFAULT_COVER = 'https://bookpic.lrts.me/default.png';
// HE-AAC/SBR 直链在部分内核解不出声：统一走本站转码反代（转 MP3，服务端缓存）
function mftrans(url, ref) {
  if (!url) return url;
  return url;
}
// 云端聚合接口（首页/榜单/分类，数据比代理接口丰富）
var FN_BASE = 'https://backend.appmiaoda.com/projects/supabase364143248983240704';

var _cfg = null;          // 缓存的配置
var _cfgAt = 0;
var CFG_TTL = 10 * 60 * 1000;

function httpGet(url, opt) {
  opt = opt || {};
  return axios.get(url, {
    headers: Object.assign({ 'User-Agent': opt.ua || UA, 'Accept': '*/*', 'Referer': opt.ref || 'https://m.lrts.me/' }, opt.headers || {}),
    timeout: opt.timeout || 12000, maxRedirects: 5,
    validateStatus: function () { return true; },
    transformResponse: [function (d) { return d; }]
  }).then(function (r) {
    return { status: r.status, data: typeof r.data === 'string' ? r.data : JSON.stringify(r.data == null ? '' : r.data) };
  }).catch(function () { return { status: 0, data: '' }; });
}
function parseJson(s) {
  if (!s) return null;
  try { return JSON.parse(s); } catch (e) {}
  var m = String(s).match(/\{[\s\S]*\}/);
  if (m) { try { return JSON.parse(m[0]); } catch (e2) {} }
  return null;
}

/* ===== 自动更新：读取源站配置 ===== */
async function getConfig(force) {
  if (!force && _cfg && Date.now() - _cfgAt < CFG_TTL) return _cfg;
  for (var i = 0; i < CONFIG_URLS.length; i++) {
    var r = await httpGet(CONFIG_URLS[i] + (CONFIG_URLS[i].indexOf('?') >= 0 ? '&' : '?') + '_=' + Date.now(), { ua: UA });
    var j = parseJson(r.data);
    var d = j && (j.data || j);
    if (d && (d.play_api || d.version)) {
      _cfg = {
        playApi: (d.play_api && d.play_api.enabled && d.play_api.url) || '',
        version: (d.version && d.version.version_name) || '',
        announcement: d.announcement || ''
      };
      // 源站下发的 play_api 域名加入播放候选（置顶）
      _cfgAt = Date.now();
      return _cfg;
    }
  }
  return _cfg || { playApi: '', version: '', announcement: '' };
}

// 依次尝试多个 lrts 节点请求，任一成功即返回
async function lrts(params) {
  await getConfig(false);
  var qs = [];
  Object.keys(params || {}).forEach(function (k) {
    if (params[k] != null && params[k] !== '') qs.push(encodeURIComponent(k) + '=' + encodeURIComponent(params[k]));
  });
  var suffix = '/yuan1/lrts.php?' + qs.join('&');
  for (var i = 0; i < LRTS_NODES.length; i++) {
    var r = await httpGet(LRTS_NODES[i] + suffix, { ua: UA, ref: 'https://m.lrts.me/' });
    var j = parseJson(r.data);
    if (j && (j.success || j.code === 200) && j.data) return j;
  }
  return null;
}

function fmtCover(c) {
  var s = String(c || '');
  return s ? s.replace(/\\\//g, '/') : DEFAULT_COVER;
}

/* ===== 搜索 ===== */
async function search(keyword, page, type) {
  var kw = String(keyword || '').trim();
  if (!kw) return { isEnd: true, data: [] };
  var pg = Math.max(1, Number(page) || 1);
  var j = await lrts({ name: kw, page: pg });
  var list = [];
  var arr = (j && j.data && j.data.list) || [];
  arr.forEach(function (it) {
    var aid = String(it.albumId || '');
    if (!aid) return;
    list.push({
      id: aid,
      title: String(it.title || '未知有声书'),
      artist: String(it.anchor || it.author || '声阅听书'),
      album: String(it.title || ''),
      artwork: fmtCover(it.cover),
      _albumId: aid,
      _sections: Number(it.sections) || 0,
      _payLabel: String(it.payLabel || ''),
      remark: String(it.intro || '').slice(0, 100)
    });
  });
  var total = Number(j && j.data && j.data.total) || 0;
  return { isEnd: total ? (pg * 20 >= total) : (arr.length < 20), data: list };
}

/* ===== 推荐 / 榜单（云端真实数据 + 代理兜底） ===== */
async function getRecommendSheetTags() {
  return {
    pinned: [
      { id: 'hot', title: '热门有声书' },
      { id: 'novel', title: '有声小说' },
      { id: 'child', title: '儿童' }
    ],
    data: []
  };
}
// 云函数调用
async function fn(path, params) {
  var qs = [];
  Object.keys(params || {}).forEach(function (k) {
    if (params[k] != null && params[k] !== '') qs.push(encodeURIComponent(k) + '=' + encodeURIComponent(params[k]));
  });
  var r = await httpGet(FN_BASE + '/functions/v1/' + path + (qs.length ? '?' + qs.join('&') : ''), { ua: UA, timeout: 15000 });
  return parseJson(r.data);
}
// 把云端 book 转成可点开的专辑卡（保留 _kw 兜底）
function bookToSheet(b) {
  if (!b || !b.id) return null;
  return {
    id: String(b.id),
    title: String(b.title || '有声书'),
    artist: String(b.narrator || b.author || '懒人听书'),
    artwork: fmtCover(b.cover || b.imgUrl),
    description: String(b.description || b.subtitle || '').slice(0, 100),
    _bookId: String(b.id),
    _kw: String(b.title || '').split('|')[0]
  };
}
// 云端取真实榜单，失败回退热搜词卡
async function cloudSheets(kind, page) {
  var pg = Math.max(1, Number(page) || 1);
  var books = [];
  try {
    if (kind === 'hot') {
      var h = await fn('lrts-rank', { rankId: 75 });
      books = (h && h.books) || [];
    } else if (kind === 'novel') {
      var n = await fn('lrts-rank', { rankId: 738 });
      books = (n && n.books) || [];
    } else if (kind === 'child') {
      var c = await fn('lrts-search', { name: '儿童', offset: (pg - 1) * 20 });
      books = (c && c.books) || [];
    }
  } catch (e) {}
  var list = [];
  books.forEach(function (b) { var x = bookToSheet(b); if (x) list.push(x); });
  if (list.length >= 20) return list;
  // 兜底：热搜词卡（封面用搜索首本真实图）
  var words = {
    hot: ['三体', '斗破苍穹', '庆余年', '诡秘之主', '平凡的世界', '活着'],
    novel: ['斗破苍穹', '遮天', '完美世界', '大宗师', '雪中悍刀行', '三国演义'],
    child: ['西游记', '睡前故事', '格林童话', '三字经', '成语故事', '唐诗三百首']
  }[kind] || [];
  var fallback = await Promise.all(words.map(async function (w) {
    var cv = DEFAULT_COVER;
    try { var sr = await search(w, 1); cv = fmtCover(sr.data && sr.data[0] && sr.data[0].artwork); } catch (e) {}
    return { id: 'sys:' + w, title: w, artist: '声阅热搜', artwork: cv, _kw: w };
  }));
  return list.concat(fallback);
}
async function getRecommendSheetsByTag(tag, page) {
  var id = (tag && typeof tag === 'object' && tag.id) || 'hot';
  var list = await cloudSheets(id, page);
  return { isEnd: true, data: list };
}
async function getMusicSheetInfo(sheet, page) {
  if (!sheet) return { isEnd: true, musicList: [] };
  var id = String(sheet.id || sheet._id || '');
  var kw = String(sheet._kw || '');
  // 热搜卡：直接用关键词搜索出专辑列表
  if (id.indexOf('sys:') === 0 && kw) {
    var sr = await search(kw, 1);
    return { title: kw, artist: '声阅热搜', isEnd: true, musicList: sr.data };
  }
  // 专辑卡：拉分集目录
  var aid = id.match(/(\d+)/);
  if (!aid) return { isEnd: true, musicList: [] };
  return await albumDetail(aid[1], sheet, page);
}

// 专辑详情 → 分集列表（分页：每页 300 集，避免一次渲染 4000+ 条卡顿）
var PAGE_SIZE = 300;
// 搜索代理拿 albumId 对应的总集数 + 真实信息（多节点，先到先用）
async function lookupBook(query) {
  if (!query) return null;
  var qs = '/yuan1/lrts.php?name=' + encodeURIComponent(query);
  // 两节点并发，谁先返回有效 sections 用谁
  var tries = LRTS_NODES.map(function (n) {
    return httpGet(n + qs, { ua: UA, ref: 'https://m.lrts.me/', timeout: 12000 }).then(function (r) {
      var j = parseJson(r.data);
      var arr = (j && j.data && j.data.list) || [];
      return arr.length ? arr : null;
    }).catch(function () { return null; });
  });
  var done = await Promise.race(tries.map(function (p) {
    return p.then(function (v) { return v ? v : new Promise(function () {}); });
  })).catch(function () { return null; });
  if (done) return done;
  // 并发都没在首个拿到有效值，退而求其次等全部
  var all = await Promise.all(tries.map(function (p) { return p.catch(function () { return null; }); }));
  for (var i = 0; i < all.length; i++) if (all[i] && all[i].length) return all[i];
  return null;
}

async function albumDetail(albumId, sheet, page) {
  var pg = Math.max(1, Number(page) || 1);
  var title = String((sheet && sheet.title) || '有声书').split('|')[0];
  var cover = fmtCover(sheet && sheet.artwork);
  var artist = String((sheet && sheet.artist) || '声阅听书');

  // 官方 getBookMenu/getBookInfo 已全量 483/500，不再串行等待；直接用搜索代理拿 sections
  var arr = await lookupBook(sheet && sheet._kw ? sheet._kw : title);
  var playId = String(albumId);
  var total = 0;
  if (arr && arr.length) {
    var hit = arr.find(function (b) { return String(b.albumId) === String(albumId); }) || arr[0];
    playId = String(hit.albumId || albumId);
    total = Number(hit.sections) || 0;
    // 搜索里的封面/演播者更准，补上
    if (hit.cover) cover = fmtCover(hit.cover);
    if (hit.anchor || hit.author) artist = String(hit.anchor || hit.author);
    if (hit.title) title = String(hit.title).split('|')[0];
  }

  var list = [];
  var start = (pg - 1) * PAGE_SIZE;
  var cap = Math.min(total || 0, 5000);
  for (var n = start + 1; n <= Math.min(start + PAGE_SIZE, cap); n++) {
    list.push({
      id: playId + '*' + n,
      title: '第' + n + '集',
      artist: artist, album: title, artwork: cover,
      _albumId: playId, _section: n, _duration: 0
    });
  }
  return {
    title: title,
    artist: artist,
    artwork: cover,
    description: String((sheet && sheet.description) || '').slice(0, 200),
    isEnd: !total || (pg * PAGE_SIZE >= cap),
    musicList: list
  };
}

/* ===== 播放：自动跟随源站配置 ===== */
async function getMediaSource(musicItem, quality) {
  if (!musicItem) return null;
  // 酷我源兜底卡（榜单书无懒人目录）：直接走 kuwo-play
  if (musicItem._src === 'kw' && musicItem._rid) {
    try {
      var kp = await fn('kuwo-play', { rid: musicItem._rid });
      if (kp && kp.url) {
        var ku = String(kp.url).replace(/\\\//g, '/');
        return { url: mftrans(ku, 'https://www.kuwo.cn/'), headers: { 'User-Agent': UA, 'Referer': 'https://m.lrts.me/' } };
      }
    } catch (e) {}
    return null;
  }
  var m = String(musicItem.id || musicItem._id || '').match(/(\d+)\*(\d+)/);
  var albumId, section;
  if (m) {
    albumId = m[1]; section = m[2];
  } else {
    // 直接点搜索结果的专辑 → 取目录第 1 集
    var aid = String(musicItem._albumId || musicItem.id || '').match(/(\d+)/);
    if (!aid) return null;
    albumId = aid[1];
    var d = await albumDetail(albumId, musicItem, 1);
    if (!d.musicList.length) return null;
    section = d.musicList[0]._section;
  }
  // 播放走稳定的 yuan1/lrts.php 节点（多节点自动切换）。
  // 源站配置里的 play_api 仅作记录/备查：实测该 IP 直连返回 File not found，
  // 不作为首选以免每次播放先浪费一次超时。若源站将来修好该服务，可在配置里启用。
  await getConfig(false);
  var candidates = [];
  LRTS_NODES.forEach(function (n) {
    candidates.push(n + '/yuan1/lrts.php?id=' + encodeURIComponent(albumId + '*' + section));
  });
  for (var i = 0; i < candidates.length; i++) {
    var r = await httpGet(candidates[i], { ua: UA, ref: 'https://m.lrts.me/', timeout: 12000 });
    var j = parseJson(r.data);
    var url = (j && j.data && j.data.url) || '';
    if (url) {
      url = String(url).replace(/\\\//g, '/');
      // 直链带 vkey 签名（ttl 24h），腾讯 CDN 无 IP 绑定，手机可直连；返回标准反代备胎
      return { url: mftrans(url, 'https://m.lrts.me/'), headers: { 'User-Agent': UA, 'Referer': 'https://m.lrts.me/' } };
    }
  }
  return null;
}

async function getLyric() { return { rawLrc: '', rawTlrc: '' }; }

var plugin = {
  platform: '声阅听书·全',
  version: '5.0.0-auto',
  srcUrl: 'https://raw.githubusercontent.com/cuijw11/cjwbox/main/agg-music/shengyue5.js',
  author: '雨中工具',
  description: '声阅听书（声阅1.1.2 APK 接口移植）：搜索 / 热搜推荐 / 分集目录 / 播放，自动跟随源站最新配置',
  supportedSearchType: ['music'],
  cacheControl: 'no-cache',
  search: search,
  getLyric: getLyric,
  getMediaSource: getMediaSource,
  getRecommendSheetTags: getRecommendSheetTags,
  getRecommendSheetsByTag: getRecommendSheetsByTag,
  getMusicSheetInfo: getMusicSheetInfo
};
module.exports = plugin;
