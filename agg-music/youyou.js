/**
 * 呦呦DJ (www.djuu.com) —— MusicFree 插件
 * 转自 2938.kstore.space/py/DJyouyou.py，DJ舞曲/车载串烧。
 * 播放地址从详情页 var music.file 提取，mp4.djuu.com 音频可直连。
 * 静态地址：https://raw.githubusercontent.com/cuijw11/cjwbox/main/agg-music/youyou.js
 */
'use strict';
// MusicFree 插件沙箱不提供 Node 内置 http/https/Buffer，统一改用注入的 axios
var axios = require('axios');
var PROXY = 'https://raw.githubusercontent.com/cuijw11/cjwbox/main/agg-music';
var SC = '';
var UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36';
// 源站图片直连常有 403/301，MusicFree artwork 统一走本站反代
function img(url) {
  if (!url || url.indexOf('http') !== 0) return '';
  return url;
}


function get(url, referer, timeout) {
  return axios.get(url, {
    headers: { 'User-Agent': UA, 'Accept': 'text/html,*/*;q=0.8', 'Referer': referer || 'https://www.djuu.com/' },
    timeout: timeout || 12000, maxRedirects: 5,
    validateStatus: function(){ return true; },
    transformResponse: [function(d){ return d; }]
  }).then(function(r){ return typeof r.data === 'string' ? r.data : JSON.stringify(r.data == null ? '' : r.data); })
    .catch(function(){ return ''; });
}

function stripTags(s) {
  return String(s || '').replace(/<[^>]+>/g, '').replace(/&amp;/g, '&').replace(/&nbsp;/g, ' ')
    .replace(/&quot;/g, '"').replace(/&#39;/g, "'").trim();
}

function parseSearch(html) {
  var out = [], seen = {};
  var re = /<a href="(\/play\/(\d+)\.html)"[^>]*title="([^"]*)"[^>]*>[\s\S]*?<img[^>]*src="([^"]*)"/g;
  var m;
  while ((m = re.exec(html || '')) !== null) {
    var id = m[2]; if (seen[id]) continue;
    seen[id] = 1;
    var title = stripTags(m[3]);
    var pic = m[4]; if (pic && pic.indexOf('//') === 0) pic = 'https:' + pic;
    out.push({ id: id, title: title.slice(0, 200), artist: '', artwork: pic, album: '', _rid: id });
  }
  if (!out.length) {
    var re2 = /href="(\/play\/(\d+)\.html)"[^>]*title="([^"]*)"/g;
    while ((m = re2.exec(html || '')) !== null) {
      var id2 = m[2]; if (seen[id2]) continue;
      seen[id2] = 1;
      out.push({ id: id2, title: stripTags(m[3]).slice(0, 200), artist: '', artwork: '', album: '', _rid: id2 });
    }
  }
  return out;
}

async function search(keyword, page, type) {
  var wd = encodeURIComponent(String(keyword || '').trim());
  if (!wd) return { isEnd: true, data: [] };
  var html = await get('https://www.djuu.com/search?musicname=' + wd + '&page=' + (page || 1), 'https://www.djuu.com/');
  return { isEnd: true, data: parseSearch(html) };
}

async function resolvePlay(musicItem) {
  var rid = String((musicItem && (musicItem.id || musicItem._rid)) || '').match(/(\d+)/);
  if (!rid) return null;
  rid = rid[1];
  var html = await get('https://www.djuu.com/play/' + rid + '.html', 'https://www.djuu.com/');
  var m = html.match(/var music\s*=\s*\{[^}]*file:\s*'([^']+)'/);
  if (!m) {
    m = html.match(/\bfile:\s*'([^']+)'/);
  }
  if (!m) return null;
  var file = m[1].trim();
  var url = /^https?:/i.test(file) ? file : ('https://mp4.djuu.com/' + file + '.m4a');
  var pic = '';
  var pm = html.match(/<img[^>]*id="mcover"[^>]*src="([^"]+)"/) || html.match(/<img[^>]*class="blur"[^>]*src="([^"]+)"/);
  if (pm) pic = pm[1];
  return { url: url, pic: pic, name: '' };
}

async function getMediaSource(musicItem, quality) {
  var r = await resolvePlay(musicItem);
  if (!r) return null;
  return { url: r.url, headers: { 'Referer': 'https://www.djuu.com/', 'User-Agent': UA } };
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
  { id: '2', title: '中文舞曲' }, { id: '1', title: '英文舞曲' },
  { id: '3', title: '车载串烧' }, { id: '4', title: '慢摇' }
];

async function getRecommendSheetTags() { return { pinned: CATS, data: CATS }; }

async function getRecommendSheetsByTag(tag, page) {
  var cid = (tag && tag.id) || '2';
  var html = await get('https://www.djuu.com/djlist/' + cid + '_' + (page || 1) + '.html', 'https://www.djuu.com/djlist/');
  return { isEnd: false, data: parseSearch(html) };
}

async function getMusicSheetInfo(sheetItem, page) {
  var it = sheetItem || {};
  var song = { id: it.id || it._rid || '', title: it.title || '未知 DJ',
    artist: it.artist || '', artwork: it.artwork || '', album: '', _rid: it._rid || '' };
  return { musicList: song.id ? [song] : [], isEnd: true };
}

var plugin = {
  platform: '呦呦DJ',
  version: '1.0.2-mf',
  srcUrl: 'https://raw.githubusercontent.com/cuijw11/cjwbox/main/agg-music/youyou.js',
  author: '雨中工具',
  description: '呦呦DJ：DJ舞曲 / 车载串烧 / 慢摇，搜索+分类+播放',
  supportedSearchType: ['music'],
  search: search,
  getLyric: getLyric,
  getMediaSource: getMediaSource,
  getRecommendSheetTags: getRecommendSheetTags,
  getRecommendSheetsByTag: getRecommendSheetsByTag,
  getMusicSheetInfo: getMusicSheetInfo
};
module.exports = plugin;
