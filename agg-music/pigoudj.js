/**
 * 皮狗DJ站 (wap.pgdjz.com) —— MusicFree 插件
 * 搜索（音乐+视频双频道）/ 分类 / 推荐 / 播放；播放走 /ajax/danceplayer，音频走本站反代（自签名证书）。
 * 静态地址：https://raw.githubusercontent.com/cuijw11/cjwbox/main/agg-music/pigoudj.js
 */
'use strict';

// MusicFree 插件沙箱不提供 Node 内置 http/https/Buffer，统一改用注入的 axios
var axios = require('axios');

var HOST = 'wap.pgdjz.com';
var SITE = 'https://' + HOST;
var PROXY = 'https://raw.githubusercontent.com/cuijw11/cjwbox/main/agg-music';
var SC = '';
var UA = 'Mozilla/5.0 (Linux; Android 13; SM-S9080) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36';
// 源站图片直连常有 403/301，MusicFree artwork 统一走本站反代
function img(url) {
  if (!url || url.indexOf('http') !== 0) return '';
  return url;
}


function request(url, referer, method, body, timeout) {
  var headers = {
    'User-Agent': UA, 'Referer': referer || (SITE + '/'),
    'Accept': 'text/html,application/xhtml+xml,application/json,*/*;q=0.8',
    'Accept-Language': 'zh-CN,zh;q=0.9'
  };
  var payload = null;
  if (body) {
    payload = typeof body === 'string' ? body : JSON.stringify(body);
    headers['Content-Type'] = typeof body === 'string' ? 'application/x-www-form-urlencoded' : 'application/json';
  }
  var cfg = { method: method || 'GET', url: url, headers: headers, timeout: timeout || 12000,
    maxRedirects: 5, validateStatus: function(){ return true; },
    transformResponse: [function(d){ return d; }] };
  if (payload != null) cfg.data = payload;
  return axios(cfg).then(function(r){ return typeof r.data === 'string' ? r.data : JSON.stringify(r.data == null ? '' : r.data); })
    .catch(function(){ return ''; });
}

function unescape(s) {
  return String(s || '').replace(/&amp;/g,'&').replace(/&quot;/g,'"').replace(/&#39;/g,"'")
    .replace(/&lt;/g,'<').replace(/&gt;/g,'>').replace(/&nbsp;/g,' ');
}

function parseItems(html) {
  var out = [], seen = {};
  String(html || '').replace(/<(script|style)[\s\S]*?<\/\1>/g, '').split('<li>').slice(1).forEach(function(block) {
    var hm = block.match(/<a[^>]+href="([^"]*?\/dance\/(\d+)\.html[^"]*)"/);
    if (!hm) return;
    var vid = hm[2]; if (seen[vid]) return;
    var nm = block.match(/<div class="name">([\s\S]*?)<\/div>/);
    if (!nm) return;
    var title = unescape(nm[1].replace(/<span[^>]*>[\s\S]*?<\/span>/g, '').replace(/<[^>]+>/g, '')).replace(/\s+/g,' ').trim();
    if (!title) return;
    seen[vid] = 1;
    var im = block.match(/<img[^>]+src="([^"]+)"/);
    var pic = im ? im[1] : '';
    if (pic && pic.indexOf('//') === 0) pic = 'https:' + pic;
    var remarks = (block.match(/<div class="piece">([^<]+)<\/div>/) || [])[1] || '';
    out.push({ id: vid, title: title.slice(0, 200), artist: remarks.trim().slice(0, 80),
      artwork: img(pic), album: '', _pic: img(pic), _vid: vid });
  });
  return out;
}

async function search(keyword, page, type) {
  var q = encodeURIComponent(String(keyword || '').trim());
  if (!q) return { isEnd: true, data: [] };
  var out = [], seen = {};
  for (var i = 0; i < 2; i++) {
    var kind = i === 0 ? 'dance' : 'video';
    var html = await request(SITE + '/' + kind + '/search.html?key=' + q + '&page=' + (page || 1), SITE + '/');
    parseItems(html).forEach(function(x) {
      if (seen[x.id]) return;
      seen[x.id] = 1; out.push(x);
    });
  }
  return { isEnd: true, data: out };
}

async function resolvePlay(musicItem) {
  var vid = String((musicItem && (musicItem.id || musicItem._vid)) || '').match(/(\d+)/);
  if (!vid) return null;
  vid = vid[1];
  var detailUrl = SITE + '/dance/' + vid + '.html';
  var raw = await request(SITE + '/ajax/danceplayer', detailUrl, 'POST', 'id=' + vid + '&ids=' + vid);
  var playurl = '';
  try {
    var j = JSON.parse(raw);
    playurl = String(j.playurl || j.url || '').trim();
  } catch (e) {
    var m = String(raw).match(/https?:\/\/[^"\'\s<>]+\.(?:mp3|m4a|mp4|m3u8)/);
    if (m) playurl = m[0];
  }
  if (!playurl) {
    var html = await request(detailUrl, SITE + '/');
    var m2 = html.match(/https?:\/\/[^"\'\s<>]+\.(?:mp3|m4a|mp4|m3u8)/);
    if (m2) playurl = m2[0];
  }
  if (!playurl) return null;
  return { url: playurl, ref: detailUrl };
}

async function getMediaSource(musicItem, quality) {
  var r = await resolvePlay(musicItem);
  if (!r) return null;
  var url = r.url;
  return { url: url, headers: { 'Referer': r.ref } };
}

// 歌词：本站 id 是视频 id，用歌名去酷我搜 musicId，逐条取歌词直到拿到真实 LRC（注入的 axios）
async function getLyric(musicItem) {
  var title = String((musicItem && (musicItem.title || musicItem.name || musicItem.song)) || '').trim();
  if (!title) return { rawLrc: '', rawTlrc: '' };
  try {
    var KUA = 'Mozilla/5.0 (Linux; Android 13) AppleWebKit/537.36 Chrome/120 Mobile Safari/537.36';
    // 清洗：去【独家】/括号后缀，取 "歌手 - 歌名" 里的歌名主体
    var q = title.replace(/[（(【\[].*?[)）】\]]/g, '').trim();
    var parts = q.split(/\s+[-–—]\s+/);
    q = (parts.length > 1 ? parts[parts.length - 1] : q).trim();
    q = q.replace(/\s*(DJ|dj|remix|Remix|车载|串烧|版|Rmx|RMX)\b.*$/g, '').trim() || q;
    if (!q) return { rawLrc: '', rawTlrc: '' };
    var sr = await axios.get('http://search.kuwo.cn/r.s', {
      params: { all: q, rformat: 'json', encoding: 'utf8', ft: 'music', rn: 8, pn: 0,
        itemset: 'web_2013', client: 'kt', pcjson: 1 },
      headers: { 'User-Agent': KUA }, timeout: 12000,
      validateStatus: function(){ return true; }, transformResponse: [function(d){ return d; }]
    });
    var st = typeof sr.data === 'string' ? sr.data : JSON.stringify(sr.data || '');
    var sm = st.match(/\{[\s\S]*\}/);
    if (!sm) return { rawLrc: '', rawTlrc: '' };
    var sj = JSON.parse(sm[0]);
    var abs = sj.abslist || [];
    if (!abs.length) return { rawLrc: '', rawTlrc: '' };
    // 候选排序：歌名完全等于 q 的优先，其次包含 q 的，其余殿后；跳过明显伴奏/纯音乐
    abs.sort(function(a, b){
      var score = function(x){
        var n = String(x.NAME || '');
        var s = 0;
        if (n === q) s += 100;
        else if (n.indexOf(q) >= 0) s += 50;
        if (/伴奏|纯音乐|instrumental|dj版/i.test(n)) s -= 40;
        return s;
      };
      return score(b) - score(a);
    });
    // 逐条尝试：伴奏/翻唱可能无歌词，取到第一条有内容的
    for (var i = 0; i < Math.min(abs.length, 6); i++) {
      var mid = String(abs[i].MUSICRID || '').match(/\d+/);
      if (!mid) continue;
      try {
        var lr = await axios.get('https://wapi.kuwo.cn/openapi/v1/www/lyric/getlyric', {
          params: { musicId: mid[0] }, headers: { 'User-Agent': KUA, 'Referer': 'https://kuwo.cn/' },
          timeout: 10000, validateStatus: function(){ return true; }
        });
        var d = lr.data && lr.data.data || {};
        var lines = d.lrclist || [];
        if (!lines.length) continue;
        var lrc = lines.map(function(it){
          var t = Number(it.time) || 0;
          var mm = String(Math.floor(t / 60)).padStart(2, '0');
          var ss = String(Math.floor(t % 60)).padStart(2, '0');
          var cs = String(Math.floor((t % 1) * 100)).padStart(2, '0');
          return '[' + mm + ':' + ss + '.' + cs + ']' + (it.lineLyric || '');
        }).join('\n');
        var tl = (d.translation || d.tlrc || []);
        var tlrc = tl.length ? tl.map(function(it){
          var t = Number(it.time) || 0;
          var mm = String(Math.floor(t / 60)).padStart(2, '0');
          var ss = String(Math.floor(t % 60)).padStart(2, '0');
          return '[' + mm + ':' + ss + '.00]' + (it.lineLyric || it.tran || '');
        }).join('\n') : '';
        return { rawLrc: lrc, rawTlrc: tlrc };
      } catch (e) { /* 换下一条候选 */ }
    }
    return { rawLrc: '', rawTlrc: '' };
  } catch (e) { return { rawLrc: '', rawTlrc: '' }; }
}
var CATS = [
  { id: 'd_all', title: '最新音乐' }, { id: 'd_reco', title: '推荐音乐' },
  { id: 'd_hits', title: '热门音乐' }, { id: 'd_down', title: '音乐下载榜' },
  { id: 'v_all', title: '最新视频' }, { id: 'v_hits', title: '热门视频' }
];

function listUrl(tid, page) {
  var kind = tid.charAt(0) === 'v' ? 'video' : 'dance';
  var sort = tid.indexOf('reco') >= 0 ? 'reco' : (tid.indexOf('hits') >= 0 ? 'hits' : (tid.indexOf('down') >= 0 ? 'down' : ''));
  var p = page || 1;
  if (sort) return SITE + '/' + kind + '/lists/' + sort + (p <= 1 ? '.html' : '/' + p + '.html');
  if (p <= 1) return SITE + '/' + kind + '/lists.html';
  return SITE + '/' + kind + '/lists/all/' + p + '.html';
}

async function getRecommendSheetTags() {
  return { pinned: CATS.slice(0, 4), data: CATS };
}

async function getRecommendSheetsByTag(tag, page) {
  var tid = (tag && tag.id) || 'd_all';
  var html = await request(listUrl(tid, page || 1), SITE + '/');
  var list = parseItems(html);
  return { isEnd: list.length === 0, data: list.map(function(x){
    return { id: x.id, title: x.title, coverImg: x.artwork, artwork: x.artwork,
      sheetId: x.id, author: x.artist, description: x.artist, _vid: x._vid };
  }) };
}

async function getMusicSheetInfo(sheetItem, page) {
  // 本站每个「歌单」其实是一首 DJ 单曲，返回自身即可在详情里播放
  var it = sheetItem || {};
  var song = {
    id: it.id || it.sheetId || '',
    title: it.title || '未知 DJ',
    artist: it.author || '',
    artwork: it.artwork || it.coverImg || '',
    album: '', _vid: it._vid || ''
  };
  return { musicList: song.id ? [song] : [], isEnd: true };
}

var plugin = {
  platform: '皮狗DJ',
  version: '1.0.2-mf',
  srcUrl: 'https://raw.githubusercontent.com/cuijw11/cjwbox/main/agg-music/pigoudj.js',
  author: '雨中工具',
  description: '皮狗DJ站：DJ舞曲 / 车载串烧 / 最新音乐，搜索+分类+播放',
  supportedSearchType: ['music'],
  search: search,
  getLyric: getLyric,
  getMediaSource: getMediaSource,
  getRecommendSheetTags: getRecommendSheetTags,
  getRecommendSheetsByTag: getRecommendSheetsByTag,
  getMusicSheetInfo: getMusicSheetInfo
};

module.exports = plugin;
