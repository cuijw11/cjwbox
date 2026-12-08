/**
 * 听歌（酷我音源）—— MusicFree 插件
 * 转自 drpy JS（2938.kstore.space/js/tingge.js），接口走酷我公开 API。
 * 搜索 / 歌词 / 播放全通；播放为酷我公链无需 Referer，直接返回。
 * 静态地址：https://raw.githubusercontent.com/cuijw11/cjwbox/main/agg-music/tingge.js
 */
'use strict';
// MusicFree 插件沙箱不提供 Node 内置 http/https/Buffer，统一改用注入的 axios
var axios = require('axios');
var PROXY = 'https://raw.githubusercontent.com/cuijw11/cjwbox/main/agg-music';
var SC = '';
var UA = 'Mozilla/5.0 (iPhone; CPU iPhone OS 15_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/15.0 Mobile/15E148 Safari/604.1';
var UA_WEB = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36';
var DEFAULT_PIC = 'https://p1.music.126.net/SUeqMM8HOIpHv9Nhl9qt9w==/109951165647004069.jpg';

function get(url, ua) {
  return axios.get(url, {
    headers: { 'User-Agent': ua || UA_WEB, 'Accept': '*/*', 'Referer': 'http://m.kuwo.cn/' },
    timeout: 12000, maxRedirects: 5,
    validateStatus: function(){ return true; },
    transformResponse: [function(d){ return d; }]
  }).then(function(r){ return typeof r.data === 'string' ? r.data : JSON.stringify(r.data == null ? '' : r.data); })
    .catch(function(){ return ''; });
}

function parseJsonLoose(s) {
  try { return JSON.parse(s); } catch (e) {}
  var m = String(s).match(/\{[\s\S]*\}/);
  if (m) { try { return JSON.parse(m[0]); } catch (e2) {} }
  return null;
}

async function search(keyword, page, type) {
  var wd = encodeURIComponent(String(keyword || '').trim());
  if (!wd) return { isEnd: true, data: [] };
  var raw = await get('https://search.kuwo.cn/r.s?client=kt&all=' + wd + '&pn=0&rn=20&vipver=1&ft=music&encoding=utf8&rformat=json&mobi=1');
  var j = parseJsonLoose(raw);
  var list = [];
  var abs = (j && j.abslist) || [];
  abs.forEach(function(it) {
    var rid = String(it.MUSICRID || '').replace('MUSIC_', '');
    if (!rid) return;
    list.push({ id: rid, title: String(it.NAME || '未知歌曲'),
      artist: String(it.ARTIST || ''),
      artwork: it.hts_MVPIC || DEFAULT_PIC,
      album: '', _rid: rid });
  });
  return { isEnd: true, data: list };
}

async function getLyric(musicItem) {
  // 老接口 m.kuwo.cn/newh5/singles/songinfoandlrc 已失效(status 301)，改用 wapi 新接口
  var rid = String((musicItem && (musicItem.id || musicItem._rid)) || '').match(/(\d+)/);
  if (!rid) return { rawLrc: '', rawTlrc: '' };
  try {
    var r = await axios.get('https://wapi.kuwo.cn/openapi/v1/www/lyric/getlyric', {
      params: { musicId: rid[1] }, headers: { 'User-Agent': UA, 'Referer': 'https://kuwo.cn/' },
      timeout: 12000, validateStatus: function(){ return true; }
    });
    var d = r.data && r.data.data || {};
    var lines = d.lrclist || [];
    if (!lines.length) return { rawLrc: '', rawTlrc: '' };
    var lrc = lines.map(function(item) {
      var t = Number(item.time) || 0;
      var mm = String(Math.floor(t / 60)).padStart(2, '0');
      var ss = String(Math.floor(t % 60)).padStart(2, '0');
      var cs = String(Math.floor((t % 1) * 100)).padStart(2, '0');
      return '[' + mm + ':' + ss + '.' + cs + ']' + (item.lineLyric || '');
    }).join('\n');
    var tl = (d.translation || d.tlrc || []);
    var tlrc = tl.length ? tl.map(function(item){
      var t = Number(item.time) || 0;
      var mm = String(Math.floor(t / 60)).padStart(2, '0');
      var ss = String(Math.floor(t % 60)).padStart(2, '0');
      return '[' + mm + ':' + ss + '.00]' + (item.lineLyric || item.tran || '');
    }).join('\n') : '';
    return { rawLrc: lrc, rawTlrc: tlrc };
  } catch (e) { return { rawLrc: '', rawTlrc: '' }; }
}

async function getMediaSource(musicItem, quality) {
  var rid = String((musicItem && (musicItem.id || musicItem._rid)) || '').match(/(\d+)/);
  if (!rid) return null;
  rid = rid[1];
  var br = quality === 'high' || quality === 'lossless' ? '320kmp3' : '320kmp3';
  var raw = await get('http://nmobi.kuwo.cn/mobi.s?f=web&user=0&source=kwplayerhd_ar_4.3.0.8_tianbao_T1A_qirui.apk&type=convert_url_with_sign&rid=' + rid + '&br=' + br);
  var j = parseJsonLoose(raw);
  var url = (j && j.data && j.data.url || '').trim();
  if (!url) {
    raw = await get('http://nmobi.kuwo.cn/mobi.s?f=web&user=0&source=kwplayerhd_ar_4.3.0.8_tianbao_T1A_qirui.apk&type=convert_url_with_sign&rid=' + rid + '&br=128kmp3');
    j = parseJsonLoose(raw); url = (j && j.data && j.data.url || '').trim();
  }
  if (!url) return null;
  return { url: url, headers: { 'User-Agent': UA_WEB } };
}

var CATS = [ { id: 'hot', title: '热门歌单' }, { id: 'new', title: '新歌推荐' } ];

async function getRecommendSheetTags() { return { pinned: CATS, data: CATS }; }

async function getRecommendSheetsByTag(tag, page) {
  var order = (tag && tag.id) || 'hot';
  var raw = await get('http://wapi.kuwo.cn/api/pc/classify/playlist/getRcmPlayList?loginUid=0&loginSid=0&appUid=76039576&rn=30&order=' + order + '&pn=' + (page || 1));
  var j = parseJsonLoose(raw);
  var data = (j && (j.data && j.data.data || j.data)) || [];
  return { isEnd: true, data: data.map(function(it) {
    var id = String(it.id || it.pid || '');
    var pic = it.img || it.pic || it.cover || DEFAULT_PIC;
    return { id: id, title: it.name || it.title || '未命名歌单', coverImg: pic, artwork: pic,
      sheetId: id, author: it.uname || it.userName || '', description: it.info || '' };
  }) };
}

async function getMusicSheetInfo(sheetItem, page) {
  var id = String((sheetItem && (sheetItem.id || sheetItem.sheetId)) || '').match(/(\d+)/);
  if (!id) return { musicList: [], isEnd: true };
  var raw = await get('http://nplserver.kuwo.cn/pl.svc?op=getlistinfo&pid=' + id[1] + '&pn=0&rn=200&encode=utf8&keyset=pl2012&identity=kuwo&pcmp4=1&vipver=MUSIC_9.1.1.2_BCS2&newver=1');
  var j = parseJsonLoose(raw);
  var list = (j && j.musiclist) || [];
  return { isEnd: true, musicList: list.map(function(it) {
    var rid = String(it.id || '');
    var song = String(it.name || it.SONGNAME || it.displaysongname || '');
    var artist = String(it.artist || it.ARTIST || it.displayartistname || '');
    return { id: rid, title: song, artist: artist, artwork: it.albumpic || DEFAULT_PIC, album: '', _rid: rid };
  }) };
}

var plugin = {
  platform: '听歌·酷我',
  version: '1.0.1-mf',
  srcUrl: 'https://raw.githubusercontent.com/cuijw11/cjwbox/main/agg-music/tingge.js',
  author: '雨中工具',
  description: '听歌（酷我音源）：搜索 / 歌词 / 歌单 / 播放，酷我公开接口',
  supportedSearchType: ['music'],
  search: search,
  getLyric: getLyric,
  getMediaSource: getMediaSource,
  getRecommendSheetTags: getRecommendSheetTags,
  getRecommendSheetsByTag: getRecommendSheetsByTag,
  getMusicSheetInfo: getMusicSheetInfo
};
module.exports = plugin;
