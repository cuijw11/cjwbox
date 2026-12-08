/**
 * 蜻蜓FM 听书 —— MusicFree 插件（TVBox py 移植）
 * 搜索 / 分类浏览 / 频道节目分页 / 播放（播放页提取 audioUrl，302 跳转流可播）。
 * 静态地址：https://raw.githubusercontent.com/cuijw11/cjwbox/main/agg-music/qingting.js
 */
'use strict';

var axios = require('axios');

var WEBAPI = 'https://webapi.qtfm.cn';
var SEARCH_API = 'https://search.qtfm.cn';
var M_HOST = 'https://m.qingting.fm';
var PROXY = 'https://raw.githubusercontent.com/cuijw11/cjwbox/main/agg-music';
var SC = '';
var UA = 'Mozilla/5.0 (Linux; Android 12) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36';

var CATEGORIES = [
  ['521', '小说'], ['1599', '儿童故事'], ['3613', '文化'], ['529', '情感故事'],
  ['537', '教育'], ['531', '历史'], ['3251', '脱口秀'], ['3496', '评书']
];

function request(url, timeout) {
  return axios.get(url, {
    headers: { 'User-Agent': UA, 'Referer': M_HOST + '/', 'Accept': '*/*' },
    timeout: timeout || 12000, maxRedirects: 5,
    validateStatus: function(){ return true; },
    transformResponse: [function(d){ return d; }]
  }).then(function(r){ return typeof r.data === 'string' ? r.data : JSON.stringify(r.data == null ? '' : r.data); })
    .catch(function(){ return ''; });
}

function parseSsrStores(html) {
  var idx = String(html || '').indexOf('__initStores');
  if (idx < 0) return {};
  var start = String(html).indexOf('{', idx);
  var depth = 0, end = start;
  for (var i = start; i < String(html).length; i++) {
    var c = String(html)[i];
    if (c === '{') depth++;
    else if (c === '}') { depth--; if (depth === 0) { end = i + 1; break; } }
  }
  try { return JSON.parse(String(html).slice(start, end)); } catch (e) { return {}; }
}

async function fetchJson(url) {
  var txt = await request(url);
  try { return JSON.parse(txt); } catch (e) { return null; }
}

// 分类页 SSR → 频道列表
async function fetchCategoryChannels(tid) {
  var html = await request(M_HOST + '/categories/' + tid + '/');
  if (!html) return [];
  var stores = parseSsrStores(html);
  var recs = (stores.CatStore || {}).recommend || [];
  var all = [];
  recs.forEach(function (rec) {
    var d = rec && rec.data;
    if (Array.isArray(d)) all = all.concat(d);
    else if (d && Array.isArray(d.data)) all = all.concat(d.data);
  });
  var out = [], seen = {};
  all.forEach(function (ch) {
    if (!ch) return;
    var cid = '';
    var link = ch.link;
    if (link && link.content) cid = String(link.content);
    if (!cid) {
      var m = String(ch.urlScheme || '').match(/\/vchannels\/(\d+)/);
      if (m) cid = m[1];
    }
    if (!cid || seen[cid]) return;
    seen[cid] = 1;
    var img = String(ch.imgUrl || '').replace(/!\d+$/, '');
    out.push({ id: cid, title: String(ch.title || '').slice(0, 100),
      artist: '蜻蜓FM', artwork: img, album: '蜻蜓FM',
      remark: String(ch.playCnt || ch.playCount || '') });
  });
  return out;
}

async function search(keyword, page, type) {
  var kw = String(keyword || '').trim();
  if (!kw) return { isEnd: true, data: [] };
  var pg = Math.max(1, Number(page) || 1);
  var data = await fetchJson(SEARCH_API + '/v3/search?include=channel&k=' + encodeURIComponent(kw) + '&page=' + pg + '&pagesize=20');
  var list = [], seen = {};
  if (data && data.data && data.data.data) {
    var docs = data.data.data.docs || [];
    docs.forEach(function (doc) {
      var pid = String(doc.parent_id || '');
      var cid = pid || String(doc.id || '');
      if (!cid || seen[cid]) return;
      seen[cid] = 1;
      var name = String(doc.description || doc.title || '')
        .replace(/来自专辑《|》/g, '').slice(0, 100);
      if (!name) return;
      list.push({ id: cid, title: name, artist: '蜻蜓FM',
        artwork: doc.cover || '', album: '蜻蜓FM',
        remark: String(doc.playcount || '') });
    });
  }
  // 节目搜索兜底
  if (!list.length) {
    data = await fetchJson(SEARCH_API + '/v3/search?include=program&k=' + encodeURIComponent(kw) + '&page=' + pg + '&pagesize=20');
    if (data && data.data && data.data.data) {
      (data.data.data.docs || []).forEach(function (doc) {
        var pid = String(doc.parent_id || '');
        if (!pid || seen[pid]) return;
        seen[pid] = 1;
        var name = String(doc.description || doc.title || '').replace(/来自专辑《|》/g, '').slice(0, 100);
        if (!name) return;
        list.push({ id: pid, title: name, artist: '蜻蜓FM',
          artwork: doc.cover || '', album: '蜻蜓FM', remark: String(doc.playcount || '') });
      });
    }
  }
  return { isEnd: list.length < 20, data: list };
}

async function getRecommendSheetTags() {
  return {
    pinned: CATEGORIES.slice(0, 4).map(function (c) { return { id: c[0], title: c[1] }; }),
    data: CATEGORIES.map(function (c) { return { id: c[0], title: c[1] }; })
  };
}

async function getRecommendSheetsByTag(tag, page) {
  var tid = (tag && tag.id) || '521';
  var chs = await fetchCategoryChannels(tid);
  var sheets = chs.map(function (c) {
    return { id: c.id, title: c.title, coverImg: c.artwork, artwork: c.artwork,
      sheetId: c.id, author: '蜻蜓FM', description: c.remark || '蜻蜓FM' };
  });
  return { isEnd: true, data: sheets };
}

async function getMusicSheetInfo(sheetItem, page) {
  var cid = String((sheetItem && (sheetItem.id || sheetItem.sheetId)) || '').match(/\d+/);
  if (!cid) return { isEnd: true, sheetItem: sheetItem, musicList: [] };
  cid = cid[0];
  var pg = Math.max(1, Number(page) || 1);
  var chInfo = {};
  var infoData = await fetchJson(WEBAPI + '/api/mobile/channels/' + cid);
  if (infoData) chInfo = infoData.channel || infoData || {};
  var title = chInfo.title || (sheetItem && sheetItem.title) || '蜻蜓FM';
  var cover = chInfo.cover || chInfo.img || (sheetItem && sheetItem.artwork) || '';
  var data = await fetchJson(WEBAPI + '/api/mobile/player/channels/' + cid + '/pages/' + pg);
  var programs = (data && data.programs) || [];
  var total = Number(data && data.total) || 0;
  var musicList = programs.map(function (p) {
    var pid = p.programId || p.program_id;
    if (!pid) return null;
    return { id: cid + '_' + pid, title: String(p.title || '节目' + pid).slice(0, 200),
      artist: title, album: title, artwork: cover };
  }).filter(Boolean);
  var isEnd = total ? (pg * 30 >= total) : (programs.length < 30);
  return { title: title, artist: '蜻蜓FM', artwork: cover,
    description: String(chInfo.description || chInfo.desc || '').slice(0, 200),
    isEnd: isEnd, sheetItem: sheetItem, musicList: musicList };
}

async function getMediaSource(musicItem, quality) {
  var item = musicItem || {};
  var m = String(item.id || '').match(/^(\d+)_(\d+)$/);
  if (!m) {
    // 搜索/推荐返回的是频道条目 → 自动播第 1 期节目
    var cm = String(item.id || '').match(/^(\d+)$/);
    if (cm) {
      var data = await fetchJson(WEBAPI + '/api/mobile/player/channels/' + cm[1] + '/pages/1');
      var programs = (data && data.programs) || [];
      if (!programs.length) return null;
      var pid = programs[0].programId || programs[0].program_id;
      if (!pid) return null;
      return await resolveAudio(cm[1], pid);
    }
    return null;
  }
  return await resolveAudio(m[1], m[2]);
}

async function resolveAudio(cid, pid) {
  var html = await request(M_HOST + '/vchannels/' + cid + '/programs/' + pid + '/', 15000);
  if (!html) return null;
  var match = html.match(/"audioUrl":"(.*?)"/);
  if (!match) return null;
  var url = decodeURIComponent(match[1]);
  if (url && url.indexOf('http') === 0) return { url: url };
  return null;
}

async function getLyric() { return { rawLrc: '', rawTlrc: '' }; }

var plugin = {
  platform: '蜻蜓FM听书',
  version: '1.0.1-mf',
  srcUrl: 'https://raw.githubusercontent.com/cuijw11/cjwbox/main/agg-music/qingting.js',
  author: '雨中工具',
  description: '蜻蜓FM听书：小说/儿童故事/文化/情感/历史/脱口秀/评书，搜索+分类+节目列表+播放',
  supportedSearchType: ['music'],
  search: search,
  getLyric: getLyric,
  getMediaSource: getMediaSource,
  getRecommendSheetTags: getRecommendSheetTags,
  getRecommendSheetsByTag: getRecommendSheetsByTag,
  getMusicSheetInfo: getMusicSheetInfo
};

module.exports = plugin;
