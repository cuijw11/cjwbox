/**
 * 喜马拉雅听书 —— MusicFree 插件（TVBox py 移植）
 * 官方搜索接口被风控，搜索用高频分类热门扫描兜底；分类浏览 / 专辑章节分页 / 播放。
 * 音频走 mobile.ximalaya.com 轨道 API 取 aac 直链，播放时实时取新链接（token 不过期失效）。
 * 静态地址：https://raw.githubusercontent.com/cuijw11/cjwbox/main/agg-music/ximalaya.js
 */
'use strict';

var axios = require('axios');

var MOBILE = 'http://mobile.ximalaya.com';
var M_HOST = 'https://m.ximalaya.com';
var IMG = 'http://imagev2.xmcdn.com';
var PROXY = 'https://raw.githubusercontent.com/cuijw11/cjwbox/main/agg-music';
var SC = '';
var UA = 'Mozilla/5.0 (Linux; Android 10; Mobile) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.120 Mobile Safari/537.36';

// 搜索扫描用的热门分类（有声书/儿童/广播剧/相声评书/历史/情感/脱口秀/娱乐）
var SEARCH_CATS = ['youshengshu', 'ertong', 'guangbojv', 'xiangsheng2', 'lishi', 'qinggan', 'tuokouxiu', 'yule'];

var CATEGORIES = [
  ['youshengshu', '有声书'], ['ertong', '儿童'], ['yinyue', '音乐'], ['xiangsheng', '相声'],
  ['yule', '娱乐'], ['guangbojv', '广播剧'], ['lishi', '历史'], ['waiyu', '外语'],
  ['qinggan', '情感'], ['keji', '科技'], ['caijing', '财经'], ['jiaoyu', '教育'],
  ['jiankang', '健康'], ['qiche', '汽车'], ['lvxing', '旅行'], ['youxi', '游戏'],
  ['erciyuan', '二次元'], ['toutiao', '头条'], ['dianying', '电影'], ['dianshiju', '电视剧'],
  ['3d', '3D沉浸'], ['xiuxian', '播客'], ['xiangsheng2', '相声评书'], ['tuokouxiu', '脱口秀']
];

function request(url, timeout) {
  return axios.get(url, {
    headers: { 'User-Agent': UA, 'Accept': 'application/json,text/html,*/*' },
    timeout: timeout || 12000, maxRedirects: 5,
    validateStatus: function(){ return true; },
    transformResponse: [function(d){ return d; }]
  }).then(function(r){ return typeof r.data === 'string' ? r.data : JSON.stringify(r.data == null ? '' : r.data); })
    .catch(function(){ return ''; });
}

function remarkOf(vipType) {
  if (vipType === 0) return '免费';
  if (vipType === 1) return 'VIP';
  if (vipType === 2) return '付费';
  return '';
}

function fmtAlbum(it) {
  var info = (it && it.albumInfo) || {};
  var albumId = (it && it.id) || info.id;
  if (!albumId) return null;
  return { id: String(albumId), title: (info.title || '未知专辑').slice(0, 200),
    artist: remarkOf(info.albumVipPayType), artwork: IMG + '/' + (info.cover || ''),
    album: remarkOf(info.albumVipPayType) || '喜马拉雅', description: (info.shortIntro || '').slice(0, 120) };
}

// 分类列表（分页，50/页）
async function fetchCategory(cat, page, sort) {
  var url = M_HOST + '/m-revision/page/category/queryCategoryAlbumsByPage?sort=' + (sort || 2)
    + '&pageSize=50&page=' + page + '&categoryCode=' + cat;
  var txt = await request(url);
  try {
    var j = JSON.parse(txt);
    var data = j && j.data || {};
    var list = (data.albumBriefDetailInfos || []).map(fmtAlbum).filter(Boolean);
    return { list: list, total: data.totalCount || 0 };
  } catch (e) { return { list: [], total: 0 }; }
}

// 官方搜索被风控 → 分类热门扫描
async function searchByCategory(kw) {
  var tasks = [];
  SEARCH_CATS.forEach(function (c) {
    tasks.push(fetchCategory(c, 1, 2));
    tasks.push(fetchCategory(c, 2, 2));
  });
  var pages = await Promise.all(tasks);
  var out = [], seen = {};
  var kwLow = kw.toLowerCase();
  pages.forEach(function (r) {
    r.list.forEach(function (it) {
      if (it.title.toLowerCase().indexOf(kwLow) < 0) return;
      if (seen[it.id]) return;
      seen[it.id] = 1;
      out.push(it);
    });
  });
  return out.slice(0, 60);
}

async function search(keyword, page, type) {
  var kw = String(keyword || '').trim();
  if (!kw || page > 1) return { isEnd: true, data: [] };
  var list = await searchByCategory(kw);
  // 没匹配到 → 有声书热门兜底（听书站搜歌手名正常无结果，保证有内容）
  if (!list.length) {
    var hot = await fetchCategory('youshengshu', 1, 2);
    list = hot.list.slice(0, 20);
  }
  return { isEnd: true, data: list };
}

// 轨道分页（30/页）。pageIdx 从 0 开始。
async function fetchTracks(albumId, pageIdx) {
  var url = MOBILE + '/mobile/others/ca/album/track/' + albumId + '/true/' + pageIdx + '/30?albumId=' + albumId;
  var txt = await request(url);
  try {
    var j = JSON.parse(txt);
    var t = (j && j.tracks) || {};
    var album = (j && j.album) || {};
    return { tracks: t.list || [], maxPageId: t.maxPageId || 1, total: t.totalCount || 0,
      albumTitle: album.title || '', albumCover: album.coverMiddle || album.coverSmall || album.coverOrigin || '' };
  } catch (e) { return { tracks: [], maxPageId: 1, total: 0, albumTitle: '', albumCover: '' }; }
}

function fmtTrack(t, albumId, pageIdx, albumTitle, albumCover) {
  if (!t || !t.trackId) return null;
  return { id: String(t.trackId), title: (t.title || '第' + t.orderNo + '集').slice(0, 200),
    artist: albumTitle || '喜马拉雅', album: albumTitle || '喜马拉雅',
    artwork: t.coverUrl || albumCover || '', aid: String(albumId), pg: pageIdx };
}

async function getMusicSheetInfo(sheetItem, page) {
  var albumId = String((sheetItem && (sheetItem.id || sheetItem.sheetId)) || '').match(/\d+/);
  if (!albumId) return { isEnd: true, sheetItem: sheetItem, musicList: [] };
  albumId = albumId[0];
  var pg = Math.max(1, Number(page) || 1);
  var pageIdx = pg - 1;
  var r = await fetchTracks(albumId, pageIdx);
  if (!r.tracks.length) return { isEnd: true, sheetItem: sheetItem, musicList: [] };
  var musicList = r.tracks.map(function (t) { return fmtTrack(t, albumId, pageIdx, r.albumTitle, r.albumCover); }).filter(Boolean);
  return {
    title: r.albumTitle || (sheetItem.title || '喜马拉雅专辑'),
    artist: sheetItem.artist || '喜马拉雅',
    artwork: r.albumCover || sheetItem.artwork || '',
    description: (sheetItem.description || '') + (r.total ? (' · 共' + r.total + '集') : ''),
    isEnd: pg >= r.maxPageId,
    sheetItem: sheetItem,
    musicList: musicList
  };
}

async function getMediaSource(musicItem, quality) {
  var item = musicItem || {};
  var trackId = String(item.id || '');
  if (!trackId) return null;
  var aid = String(item.aid || '');
  var pageIdx = Number(item.pg) || 0;
  var firstOnly = false;
  if (!aid) {
    // 搜索/推荐返回的是专辑条目 → 取第 1 集播
    if (!/^\d+$/.test(trackId)) return null;
    aid = trackId; pageIdx = 0; firstOnly = true;
  }
  try {
    var r = await fetchTracks(aid, pageIdx);
    if (!r.tracks.length) return null;
    if (firstOnly) {
      var t0 = r.tracks[0];
      var u0 = t0.playPathAacv164 || t0.playPathAacv2244 || t0.playPathHires || t0.playUrl64 || t0.playPath64 || '';
      return u0 ? { url: u0 } : null;
    }
    var t = null;
    var t = null;
    for (var i = 0; i < r.tracks.length; i++) {
      if (String(r.tracks[i].trackId) === trackId) { t = r.tracks[i]; break; }
    }
    // 本页没有（章节被打乱/翻页）→ 扫前后各一页
    if (!t && r.maxPageId > 1) {
      var around = [pageIdx - 1, pageIdx + 1, 0];
      for (var k = 0; k < around.length && !t; k++) {
        var pi = around[k];
        if (pi < 0 || pi >= r.maxPageId || pi === pageIdx) continue;
        var rr = await fetchTracks(aid, pi);
        for (var n = 0; n < rr.tracks.length; n++) {
          if (String(rr.tracks[n].trackId) === trackId) { t = rr.tracks[n]; break; }
        }
      }
    }
    if (!t) return null;
    var url = t.playPathAacv164 || t.playPathAacv2244 || t.playPathHires || t.playUrl64 || t.playPath64 || '';
    return url ? { url: url } : null;
  } catch (e) { return null; }
}

async function getLyric() { return { rawLrc: '', rawTlrc: '' }; }

async function getRecommendSheetTags() {
  return {
    pinned: CATEGORIES.slice(0, 4).map(function (c) { return { id: c[0], title: c[1] }; }),
    data: CATEGORIES.map(function (c) { return { id: c[0], title: c[1] }; })
  };
}

async function getRecommendSheetsByTag(tag, page) {
  var tid = (tag && tag.id) || 'youshengshu';
  var pg = Math.max(1, Number(page) || 1);
  var r = await fetchCategory(tid, pg, 2);
  var sheets = r.list.map(function (a) {
    return { id: a.id, title: a.title, coverImg: a.artwork, artwork: a.artwork,
      sheetId: a.id, author: a.artist || '喜马拉雅', description: a.description || '' };
  });
  var pagecount = r.total ? Math.ceil(r.total / 50) : pg + 1;
  return { isEnd: pg >= pagecount, data: sheets };
}

var plugin = {
  platform: '喜马拉雅听书',
  version: '1.0.1-mf',
  srcUrl: 'https://raw.githubusercontent.com/cuijw11/cjwbox/main/agg-music/ximalaya.js',
  author: '雨中工具',
  description: '喜马拉雅听书：有声书/儿童/广播剧/相声评书等 24 分类，专辑章节分页+播放（VIP/付费专辑需会员，只能试听）',
  supportedSearchType: ['music'],
  search: search,
  getLyric: getLyric,
  getMediaSource: getMediaSource,
  getRecommendSheetTags: getRecommendSheetTags,
  getRecommendSheetsByTag: getRecommendSheetsByTag,
  getMusicSheetInfo: getMusicSheetInfo
};

module.exports = plugin;
