/**
 * 听友听书 (tingyou.fm) —— MusicFree 插件（TVBox py 移植）
 * 分类 / 搜索 / 专辑章节 / 播放，走 listening-api JSON 接口，音频直链可播。
 * 静态地址：https://raw.githubusercontent.com/cuijw11/cjwbox/main/agg-music/tingyou.js
 */
'use strict';

var axios = require('axios');

var API_HOSTS = [
  'https://tingyou.fm/listening-api',
  'https://fmfm.tingyou.fm/listening-api',
  'https://appp.fdhtbz.cn/api/h5/listening'
];
var REF = 'https://tingyou.fm/';
var PROXY = 'https://raw.githubusercontent.com/cuijw11/cjwbox/main/agg-music';
var SC = '';
var UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.0.0 Mobile Safari/537.36';

var SORTS = [['popular', '播放最多'], ['updated', '最近更新'], ['new', '最新发布'], ['comprehensive', '综合排序']];

function rawRequest(url, method, body, timeout) {
  var headers = { 'User-Agent': UA, 'Referer': REF,
    'Origin': REF.replace(/\/$/, ''), 'Accept': 'application/json, text/plain, */*' };
  if (body) headers['Content-Type'] = 'application/json';
  var cfg = { method: method || 'GET', url: url, headers: headers, timeout: timeout || 10000,
    maxRedirects: 5, validateStatus: function(){ return true; },
    transformResponse: [function(d){ return d; }] };
  if (body) cfg.data = body;
  return axios(cfg)
    .then(function(r){ return typeof r.data === 'string' ? r.data : JSON.stringify(r.data == null ? '' : r.data); })
    .catch(function(){ return ''; });
}

// 依次尝试各 API 通道
async function apiGet(path, timeout) {
  for (var i = 0; i < API_HOSTS.length; i++) {
    var txt = await rawRequest(API_HOSTS[i].replace(/\/$/, '') + '/' + String(path).replace(/^\//, ''), 'GET', null, timeout);
    var t = (txt || '').trim();
    if (t && (t[0] === '{' || t[0] === '[')) {
      try { return JSON.parse(t); } catch (e) {}
    }
  }
  return null;
}

async function apiPost(path, body, timeout) {
  var payload = JSON.stringify(body || {});
  for (var i = 0; i < API_HOSTS.length; i++) {
    var txt = await rawRequest(API_HOSTS[i].replace(/\/$/, '') + '/' + String(path).replace(/^\//, ''), 'POST', payload, timeout);
    var t = (txt || '').trim();
    if (t && (t[0] === '{' || t[0] === '[')) {
      try { return JSON.parse(t); } catch (e) {}
    }
  }
  return null;
}

function remarkOf(it) {
  var r = '';
  if (it.status === 1) r = '连载中';
  else if (it.status === 0) r = '已完结';
  var cnt = Number(it.count) || 0;
  if (cnt) r = (r ? r + ' · ' : '') + cnt + '集';
  return r;
}

function fmtAlbum(it) {
  if (!it || !it.id || !it.title) return null;
  var artist = [it.author, it.teller].filter(function (x) { return x && String(x).trim(); })
    .join(' / ').replace(/_免费听书.*|免费收听.*|免费.*$/, '').slice(0, 60);
  return { id: String(it.id), title: String(it.title).slice(0, 100),
    artist: artist || '听友听书', artwork: it.cover_url || '',
    album: remarkOf(it) || '听友听书', remark: remarkOf(it),
    description: String(it.description || '').slice(0, 150) };
}

async function search(keyword, page, type) {
  var kw = String(keyword || '').trim();
  if (!kw) return { isEnd: true, data: [] };
  var pg = Math.max(1, Number(page) || 1);
  var data = await apiPost('search', { keyword: kw, page: pg }, 12000);
  if (!data) return { isEnd: true, data: [] };
  var list = (data.results || data.data || []).map(fmtAlbum).filter(Boolean);
  return { isEnd: !data.has_more, data: list };
}

async function fetchCategoryList(cat, subType, sort, page) {
  var qs = 'sort=' + (sort || 'comprehensive') + '&page=' + page;
  if (cat) qs += '&cat=' + encodeURIComponent(cat);
  if (subType) qs += '&type=' + encodeURIComponent(subType);
  var data = await apiGet('category?' + qs, 12000);
  if (!data) return { list: [], pages: 1 };
  return { list: (data.data || []).map(fmtAlbum).filter(Boolean), pages: Number(data.pages) || 1 };
}

async function getRecommendSheetTags() {
  return {
    pinned: [{ id: 'all', title: '全部' }, { id: '有声小说', title: '有声小说' }, { id: '评书', title: '评书' }],
    data: [{ id: 'all', title: '全部' }, { id: '有声小说', title: '有声小说' }, { id: '评书', title: '评书' }]
  };
}

async function getRecommendSheetsByTag(tag, page) {
  var cat = (tag && tag.id) || 'all';
  if (cat === 'all') cat = '';
  var pg = Math.max(1, Number(page) || 1);
  var r = await fetchCategoryList(cat, '', 'popular', pg);
  var sheets = r.list.map(function (a) {
    return { id: a.id, title: a.title, coverImg: a.artwork, artwork: a.artwork,
      sheetId: a.id, author: a.artist, description: a.description || a.remark || '' };
  });
  return { isEnd: pg >= r.pages, data: sheets };
}

async function getMusicSheetInfo(sheetItem, page) {
  var vid = String((sheetItem && (sheetItem.id || sheetItem.sheetId)) || '').match(/\d+/);
  if (!vid) return { isEnd: true, sheetItem: sheetItem, musicList: [] };
  vid = vid[0];
  var album = await apiGet('album/' + vid, 10000);
  if (!album || !album.id) return { isEnd: true, sheetItem: sheetItem, musicList: [] };
  var chData = await apiGet('chapters/' + vid, 15000);
  var chapters = (chData && chData.chapters) || [];
  chapters.sort(function (a, b) { return (a.index || 0) - (b.index || 0); });
  var artist = [album.author, album.teller].filter(function (x) { return x && String(x).trim(); })
    .join(' / ').slice(0, 60) || '听友听书';
  var musicList = chapters.map(function (c) {
    var idx = c.index || 0;
    var t = String(c.title || ('第' + idx + '集')).replace(/[$#\r\n\t]+/g, ' ').trim() || ('第' + idx + '集');
    return { id: vid + '_' + idx, title: t.slice(0, 200), artist: artist,
      album: album.title || (sheetItem && sheetItem.title) || '听友听书', artwork: album.cover_url || sheetItem.artwork || '' };
  });
  if (!musicList.length) {
    // 没有章节接口 → 按总数生成
    var total = Math.min(Number(album.count) || 0, 5000) || 1;
    for (var i = 1; i <= total; i++) {
      musicList.push({ id: vid + '_' + i, title: '第' + i + '集', artist: artist,
        album: album.title || '听友听书', artwork: album.cover_url || '' });
    }
  }
  return { title: album.title || (sheetItem && sheetItem.title) || '听友听书',
    artist: artist, artwork: album.cover_url || sheetItem.artwork || '',
    description: String(album.synopsis || '').slice(0, 300) || sheetItem.description || '',
    isEnd: true, sheetItem: sheetItem, musicList: musicList };
}

async function getMediaSource(musicItem, quality) {
  var item = musicItem || {};
  var raw = String(item.id || '');
  var m = raw.match(/^(\d+)_(\d+)$/);
  if (!m) {
    // 搜索/推荐返回的是专辑条目 → 自动播第 1 集
    var am = raw.match(/^(\d+)$/);
    if (am) {
      var chData = await apiGet('chapters/' + am[1], 10000);
      var chapters = (chData && chData.chapters) || [];
      chapters.sort(function (a, b) { return (a.index || 0) - (b.index || 0); });
      if (!chapters.length) return null;
      var playData = await apiPost('play', { album_id: am[1], chapter_idx: Number(chapters[0].index) || 1 }, 12000);
      var firstUrl = playData && String(playData.play_url || '').trim();
      return (firstUrl && firstUrl.indexOf('http') === 0) ? { url: firstUrl } : null;
    }
    return null;
  }
  var data = await apiPost('play', { album_id: m[1], chapter_idx: Number(m[2]) }, 12000);
  var url = data && String(data.play_url || '').trim();
  if (url && url.indexOf('http') === 0) return { url: url };
  return null;
}

async function getLyric() { return { rawLrc: '', rawTlrc: '' }; }

var plugin = {
  platform: '听友听书',
  version: '1.0.1-mf',
  srcUrl: 'https://raw.githubusercontent.com/cuijw11/cjwbox/main/agg-music/tingyou.js',
  author: '雨中工具',
  description: '听友听书（tingyou.fm）：有声小说/评书，搜索+分类+专辑章节+播放，接口全通',
  supportedSearchType: ['music'],
  search: search,
  getLyric: getLyric,
  getMediaSource: getMediaSource,
  getRecommendSheetTags: getRecommendSheetTags,
  getRecommendSheetsByTag: getRecommendSheetsByTag,
  getMusicSheetInfo: getMusicSheetInfo
};

module.exports = plugin;
