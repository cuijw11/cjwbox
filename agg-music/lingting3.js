/**
 * 聆听 —— MusicFree 插件（从「聆听 1.1.2」APK 逆向接口移植）
 * 听书(懒人 lrts) + 有声书(酷我 kuwo) 双源：
 *   首页推荐 / 榜单 / 分类 / 搜索 / 分集目录 / 播放（腾讯 m4a / 酷我 mp3 直链）
 * 自动更新：脚本每次启动读取源站 api.php 下发的配置（版本/公告/play_api），
 *          云函数基础地址、搜索/播放节点均为多候选，源站变更自动跟随。
 * 修复(v176)：官方 getBookMenu 接口全量返回 483/500，导致所有听书专辑「暂无歌曲」。
 *            改为：目录失败时用 yuan1/lrts.php?name= 搜索拿 sections 集数，生成 1..N 章节；
 *            播放链路 id=albumId*section 不受影响，实测任意集均可出 m4a 直链。
 * 静态地址：https://raw.githubusercontent.com/cuijw11/cjwbox/main/agg-music/lingting3.js
 */
'use strict';
var axios = require('axios');
var PROXY = 'https://raw.githubusercontent.com/cuijw11/cjwbox/main/agg-music';
var SC = '';
var UA = 'Mozilla/5.0 (Linux; Android 12; Mobile) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36';

// 云端函数（听书首页/搜索/榜单 + 酷我分类/搜索/榜单/播放/目录）
var FN_BASES = [
  'https://backend.appmiaoda.com/projects/supabase364143248983240704'
];
// 听书搜索/播放代理节点（yuan1/lrts.php）
var LRTS_NODES = ['http://www.tingshu8.top', 'http://sy.tingshu8.top'];
// 懒人官方目录/详情（免登录）
var LRTS_M = 'https://m.lrts.me';
// 自动更新配置入口
var CONFIG_URLS = ['http://www.tingshu8.top/api.php', 'http://sy.tingshu8.top/api.php'];
var DEFAULT_COVER = 'https://bookpic.lrts.me/default.png';
// HE-AAC/SBR 直链在部分内核解不出声：统一走本站转码反代（转 MP3，服务端缓存）
function mftrans(url, ref) {
  if (!url) return url;
  return url;
}

var _cfg = null, _cfgAt = 0, CFG_TTL = 10 * 60 * 1000;
var _fnBase = FN_BASES[0];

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
  var m = String(s).match(/[\{\[](?:[\s\S]*)[\}\]]/);
  if (m) { try { return JSON.parse(m[0]); } catch (e2) {} }
  return null;
}
function fmtCover(c) {
  var s = String(c || '');
  return s ? s.replace(/\\\//g, '/') : DEFAULT_COVER;
}

/* ===== 自动更新：读取源站配置 ===== */
async function getConfig(force) {
  if (!force && _cfg && Date.now() - _cfgAt < CFG_TTL) return _cfg;
  for (var i = 0; i < CONFIG_URLS.length; i++) {
    var r = await httpGet(CONFIG_URLS[i] + '?_=' + Date.now(), { ua: UA });
    var j = parseJson(r.data);
    var d = j && (j.data || j);
    if (d && (d.version || d.play_api || d.announcement)) {
      _cfg = { version: (d.version && d.version.version_name) || '', playApi: (d.play_api && d.play_api.url) || '', announcement: d.announcement || '' };
      _cfgAt = Date.now();
      break;
    }
  }
  return _cfg || { version: '', playApi: '', announcement: '' };
}

/* ===== 云函数调用（多基础地址自动切换） ===== */
async function fn(path, params) {
  await getConfig(false);
  var qs = [];
  Object.keys(params || {}).forEach(function (k) {
    if (params[k] != null && params[k] !== '') qs.push(encodeURIComponent(k) + '=' + encodeURIComponent(params[k]));
  });
  var suffix = '/functions/v1/' + path + (qs.length ? '?' + qs.join('&') : '');
  for (var i = 0; i < FN_BASES.length; i++) {
    var r = await httpGet(FN_BASES[i] + suffix, { ua: UA });
    var j = parseJson(r.data);
    if (j && !j.msg && !j.error) { _fnBase = FN_BASES[i]; return j; }
  }
  return null;
}

/* ===== 搜索：听书(lrts) + 酷我(kuwo) 双源 ===== */
function mapBook(b, src) {
  if (!b || !b.id) return null;
  var prefix = src === 'lrts' ? 'lrts:' : 'kw:';
  return {
    id: prefix + b.id,
    title: String(b.title || '有声书'),
    artist: String(b.narrator || b.author || (src === 'lrts' ? '懒人听书' : '酷我听书')),
    album: String(b.title || ''),
    artwork: fmtCover(b.cover || b.imgUrl),
    description: String(b.description || b.subtitle || '').slice(0, 120),
    _src: src,
    _bookId: String(b.id),
    remark: String(b.playCnt || b.listeners || '')
  };
}
async function search(keyword, page, type) {
  var kw = String(keyword || '').trim();
  if (!kw) return { isEnd: true, data: [] };
  var pg = Math.max(1, Number(page) || 1);
  // 听书用 offset 分页，酷我用 page 分页
  var results = await Promise.all([
    fn('lrts-search', { name: kw, offset: (pg - 1) * 20 }).catch(function () { return null; }),
    fn('kuwo-search', { keyword: kw, page: pg }).catch(function () { return null; })
  ]);
  var list = [];
  var lr = (results[0] && results[0].books) || [];
  var kr = (results[1] && results[1].books) || [];
  lr.forEach(function (b) { var x = mapBook(b, 'lrts'); if (x) list.push(x); });
  kr.forEach(function (b) { var x = mapBook(b, 'kw'); if (x) list.push(x); });
  var lrTotal = Number(results[0] && results[0].total) || 0;
  var kwTotal = Number(results[1] && results[1].total) || 0;
  // 两源独立分页：只有两源都取完才 isEnd
  var lrEnd = lrTotal ? (pg * 20 >= lrTotal) : (lr.length < 20);
  var kwEnd = kwTotal ? (pg * 20 >= kwTotal) : (kr.length < 20);
  return { isEnd: lrEnd && kwEnd, data: list };
}

/* ===== 推荐标签：懒人榜单 + 酷我分类 ===== */
async function getRecommendSheetTags() {
  var pinned = [
    { id: 'home', title: '听友推荐' },
    { id: 'lrank:75', title: '热播榜' },
    { id: 'lrank:738', title: '新书榜' },
    { id: 'lrank:77', title: '热搜榜' },
    { id: 'krank', title: '酷我热榜' }
  ];
  var data = [];
  var cls = await fn('kuwo-classify', {}).catch(function () { return null; });
  var sections = (cls && cls.sections) || [];
  sections.forEach(function (s) {
    var child = s.child || [];
    child.forEach(function (c) {
      if (c.classifyId) data.push({ id: 'kclass:' + c.classifyId, title: c.name || s.name });
    });
  });
  return { pinned: pinned, data: data.slice(0, 40) };
}

async function getRecommendSheetsByTag(tag, page) {
  var id = (tag && typeof tag === 'object' && tag.id) || 'home';
  var pg = Math.max(1, Number(page) || 1);
  var books = [];
  if (id === 'home') {
    var h = await fn('lrts-home', {}).catch(function () { return null; });
    books = (h && h.books) || [];
  } else if (id.indexOf('lrank:') === 0) {
    var rankId = id.split(':')[1];
    var r = await fn('lrts-rank', { rankId: rankId }).catch(function () { return null; });
    books = (r && r.books) || [];
  } else if (id === 'krank') {
    var k = await fn('kuwo-rank-data', {}).catch(function () { return null; });
    books = (k && k.list) || [];
  } else if (id.indexOf('kclass:') === 0) {
    var cid = id.split(':')[1];
    var a = await fn('kuwo-albums', { classifyId: cid, page: pg }).catch(function () { return null; });
    books = (a && a.books) || (a && a.list) || [];
  }
  var list = [];
  books.forEach(function (b) {
    var isKw = id === 'krank' || id.indexOf('kclass:') === 0;
    // 榜单字段 songNum/playCnt，分类字段 chapters，统一走 mapBook
    var x = mapBook(b, isKw ? 'kw' : 'lrts');
    if (x) list.push(x);
  });
  return { isEnd: true, data: list };
}

/* ===== 专辑详情 → 分集列表 ===== */
async function albumDetail(item, page) {
  var src = item._src || (String(item.id || '').indexOf('kw:') === 0 ? 'kw' : 'lrts');
  var bookId = String(item._bookId || String(item.id || '').replace(/^(lrts:|kw:)/, ''));
  var title = String(item.title || item.album || '有声书');
  var cover = fmtCover(item.artwork || item.cover);
  var artist = String(item.artist || (src === 'lrts' ? '懒人听书' : '酷我听书'));
  var list = [];

  if (src === 'kw') {
    // 酷我：云函数 kuwo-episodes 出 chapters（id 即播放 rid）
    var kr = await fn('kuwo-episodes', { albumId: bookId }).catch(function () { return null; });
    var chapters = (kr && (kr.chapters || kr.list)) || [];
    chapters.forEach(function (c, i) {
      var rid = String(c.id || c.rid || '');
      if (!rid) return;
      list.push({
        id: 'kwplay:' + rid,
        title: String(c.title || c.name || ('第' + (i + 1) + '集')),
        artist: artist, album: title, artwork: cover,
        _src: 'kw', _rid: rid, _bookId: bookId,
        _duration: Number(c.duration) || 0, _paid: !!c.paid
      });
    });
    return { title: title, artist: artist, artwork: cover, description: String(item.description || '').slice(0, 200), isEnd: true, musicList: list };
  }

  // 听书目录：官方 getBookMenu 现已全量 483/500，改用搜索代理拿 sections 集数生成章节
  var realNames = {};
  var r = await httpGet(LRTS_M + '/ajax/getBookMenu?bookId=' + encodeURIComponent(bookId), { ua: UA });
  var j = parseJson(r.data);
  var sections = (j && j.list) || [];
  sections.forEach(function (s) {
    var sec = Number(s.section || s.id || 0);
    if (!sec) return;
    realNames[sec] = String(s.name || ('第' + sec + '集'));
  });

  // 通过搜索代理拿总集数 + 真实 albumId（封面/作者也可能更准）
  var total = Number(j && j.sections) || 0;
  var hitBook = null;
  if (!total || !sections.length) {
    for (var ni = 0; ni < LRTS_NODES.length; ni++) {
      var sr = await httpGet(LRTS_NODES[ni] + '/yuan1/lrts.php?name=' + encodeURIComponent(title), { ua: UA, ref: 'https://m.lrts.me/', timeout: 15000 });
      var sj = parseJson(sr.data);
      var slist = (sj && sj.data && sj.data.list) || [];
      hitBook = slist.find(function (b) { return String(b.albumId) === String(bookId); }) || slist[0] || null;
      if (hitBook) { total = Number(hitBook.sections) || total; break; }
    }
  }
  // albumId 纠正：搜索命中的 id 为准（官方目录挂了时 bookId 来自榜单/搜索，通常一致）
  var playId = (hitBook && String(hitBook.albumId)) || bookId;

  // 生成章节：优先真实章节名，否则用「第N集」。听书官方目录无分页，一次给全量（最多 3000 集保护）
  var MAX_SEC = 3000;
  var cap = Math.min(total || 0, MAX_SEC);
  for (var n = 1; n <= cap; n++) {
    list.push({
      id: 'lrts:' + playId + '*' + n,
      title: realNames[n] || ('第' + n + '集'),
      artist: artist, album: title, artwork: cover,
      _src: 'lrts', _bookId: playId, _section: n,
      _duration: 0
    });
  }
  // 终极兜底：连 sections 都拿不到 → 酷我同名书 episodes
  if (!list.length && title) {
    var kr2 = await fn('kuwo-search', { keyword: title, page: 1 }).catch(function () { return null; });
    var kh = (kr2 && kr2.books || [])[0];
    if (kh) {
      var ep = await fn('kuwo-episodes', { albumId: kh.id }).catch(function () { return null; });
      var chs = (ep && (ep.chapters || ep.list)) || [];
      chs.forEach(function (c, i) {
        var rid = String(c.id || c.rid || '');
        if (!rid) return;
        list.push({ id: 'kwplay:' + rid, title: String(c.title || c.name || ('第' + (i + 1) + '集')), artist: String(kh.narrator || kh.author || '酷我听书'), album: title, artwork: fmtCover(kh.cover || kh.imgUrl), _src: 'kw', _rid: rid, _bookId: String(kh.id), _duration: Number(c.duration) || 0, _paid: !!c.paid });
      });
    }
  }
  return { title: title, artist: artist, artwork: cover, description: String(item.description || '').slice(0, 200), isEnd: true, musicList: list };
}

async function getMusicSheetInfo(sheet, page) {
  if (!sheet) return { isEnd: true, musicList: [] };
  return await albumDetail(sheet, page);
}

/* ===== 播放：酷我 kuwo-play / 听书 yuan1/lrts.php ===== */
async function getMediaSource(musicItem, quality) {
  if (!musicItem) return null;
  var id = String(musicItem.id || musicItem._id || '');
  var src = musicItem._src || (id.indexOf('kwplay:') === 0 || id.indexOf('kw:') === 0 ? 'kw' : 'lrts');

  if (src === 'kw') {
    var rid = String(musicItem._rid || (id.match(/^kwplay:(\d+)/) || [])[1] || '');
    if (!rid) {
      // 直接点酷我专辑 → 取目录第 1 集
      var d = await albumDetail(musicItem, 1);
      if (!d.musicList.length) return null;
      rid = d.musicList[0]._rid;
    }
    var kr = await fn('kuwo-play', { rid: rid }).catch(function () { return null; });
    var url = (kr && kr.url) || '';
    if (url) {
      url = String(url).replace(/\\\//g, '/');
      return { url: mftrans(url, 'https://www.kuwo.cn/'), headers: { 'User-Agent': UA, 'Referer': 'https://m.lrts.me/' } };
    }
    return null;
  }

  // 听书：albumId*section
  var m = id.match(/(\d+)\*(\d+)/);
  var albumId, section;
  if (m) { albumId = m[1]; section = m[2]; }
  else {
    var aid = String(musicItem._bookId || id).match(/(\d+)/);
    if (!aid) return null;
    albumId = aid[1];
    var dd = await albumDetail(musicItem, 1);
    if (!dd.musicList.length) return null;
    section = dd.musicList[0]._section;
  }
  for (var i = 0; i < LRTS_NODES.length; i++) {
    var r = await httpGet(LRTS_NODES[i] + '/yuan1/lrts.php?id=' + encodeURIComponent(albumId + '*' + section), { ua: UA, ref: 'https://m.lrts.me/', timeout: 12000 });
    var j = parseJson(r.data);
    var u = (j && j.data && j.data.url) || '';
    if (u) {
      u = String(u).replace(/\\\//g, '/');
      return { url: mftrans(u, 'https://m.lrts.me/'), headers: { 'User-Agent': UA, 'Referer': 'https://m.lrts.me/' } };
    }
  }
  return null;
}

async function getLyric(musicItem) {
  if (!musicItem) return { rawLrc: '', rawTlrc: '' };
  var id = String(musicItem.id || '');
  var rid = String(musicItem._rid || (id.match(/^kwplay:(\d+)/) || [])[1] || '');
  if (!rid) return { rawLrc: '', rawTlrc: '' };
  var kr = await fn('kuwo-play', { rid: rid }).catch(function () { return null; });
  return { rawLrc: String((kr && kr.lyric) || ''), rawTlrc: '' };
}

var plugin = {
  platform: '聆听',
  version: '3.0.0-auto',
  srcUrl: 'https://raw.githubusercontent.com/cuijw11/cjwbox/main/agg-music/lingting3.js',
  author: '雨中工具',
  description: '聆听（聆听1.1.2 APK 接口移植）：听书+酷我双源，首页推荐/榜单/分类/搜索/分集目录/播放，自动跟随源站配置',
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
