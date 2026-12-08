/**
 * 好听轻音乐网 (www.htqyy.com) —— MusicFree 插件
 * 分类浏览 / 搜索 / 播放；音频需 Referer，getMediaSource 走本站反代。
 * 静态地址：https://raw.githubusercontent.com/cuijw11/cjwbox/main/agg-music/qingyinyue.js
 */
'use strict';

// MusicFree 插件沙箱不提供 Node 内置 http/https/Buffer，统一改用注入的 axios
var axios = require('axios');

var HOST = 'www.htqyy.com';
var AUDIO = 's1.htqyy.com';
var IMG = 'i.htqyy.com';
var PROXY = 'https://raw.githubusercontent.com/cuijw11/cjwbox/main/agg-music';
var SC = '';
var UA = 'Mozilla/5.0 (Linux; Android 11; Mobile) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.0.0 Mobile Safari/537.36';
var DEFAULT_PIC = 'https://pic.rmb.bdstatic.com/bjh/user/default.png';

var GENRES = [
  ['1','纯音乐'],['2','新世纪'],['3','钢琴曲'],['4','减压放松'],
  ['5','中国音乐'],['6','天籁之音'],['7','影视原声'],['8','电子乐'],
  ['9','背景音乐'],['10','手机铃声'],['12','胎教音乐'],['13','佛乐']
];

// 源站图片需 Referer 才能取到，MusicFree 里 artwork 走本站反代
function img(url) {
  if (!url || url.indexOf('http') !== 0) return DEFAULT_PIC;
  return url;
}

// 解析「热门专辑」列表页 -> 歌单
function parseAlbums(html) {
  var out = [], seen = {};
  var re = /<li><a href="\/album\/(\d+)"[^>]*>\s*<img src="([^"]+)"[^>]*>\s*<\/a>\s*<h4[^>]*>\s*<a[^>]*>\s*([^<]+?)\s*<\/a>/g;
  var m;
  while ((m = re.exec(String(html || ''))) !== null) {
    var id = m[1]; if (seen[id]) continue; seen[id] = 1;
    var title = m[3].replace(/\s+/g, ' ').trim();
    if (!title) continue;
    var pic = img(m[2]);
    out.push({ id: id, title: title.slice(0, 200), artwork: pic, coverImg: pic,
      sheetId: id, description: '好听轻音乐 · 专辑' });
  }
  return out;
}

// 解析专辑详情页里的歌曲列表（/m/album/{id}）
function parseAlbumSongs(html) {
  var out = [], seen = {};
  var re = /<div class="play" data-id="(\d+)"[^>]*data-title="([^"]*)"[^>]*data-artist="([^"]*)"[^>]*data-pic="([^"]*)"/g;
  var m;
  while ((m = re.exec(String(html || ''))) !== null) {
    var id = m[1]; if (seen[id]) continue; seen[id] = 1;
    var pic = img(m[4]);
    out.push({ id: id, title: m[2].slice(0, 200), artist: m[3].slice(0, 80),
      artwork: pic, album: '', _pic: pic });
  }
  return out;
}

function request(url, referer, timeout) {
  return axios.get(url, {
    headers: {
      'User-Agent': UA,
      'Referer': referer || ('http://' + HOST + '/'),
      'Accept': 'text/html,application/xhtml+xml,*/*;q=0.8',
      'Accept-Language': 'zh-CN,zh;q=0.9'
    },
    timeout: timeout || 12000,
    maxRedirects: 5,
    validateStatus: function(){ return true; },
    transformResponse: [function(d){ return d; }]
  }).then(function(r){ return typeof r.data === 'string' ? r.data : JSON.stringify(r.data == null ? '' : r.data); })
    .catch(function(){ return ''; });
}

function parseList(html) {
  var out = [], seen = {};
  String(html || '').split('<li class="mItem">').slice(1).forEach(function(box) {
    var idM = box.match(/value="(\d+)"/); if (!idM) return;
    var sid = idM[1]; if (seen[sid]) return;
    var name = '';
    var t = box.match(/<a href="\/play\/\d+"[^>]*title="([^"]*)"/);
    if (t) name = t[1].trim();
    if (!name) { t = box.match(/<a href="\/play\/\d+"[^>]*>([^<]+)<\/a>/); if (t) name = t[1].trim(); }
    if (!name) return;
    seen[sid] = 1;
    var artist = '';
    t = box.match(/<a href="\/artist\/\d+"[^>]*title="([^"]*)"/); if (t) artist = t[1].trim();
    var albumId = '';
    t = box.match(/<a href="\/album\/(\d+)"/); if (t) albumId = t[1];
    var pic = albumId ? img('http://' + IMG + '/img8/ZJ/' + albumId + '.jpg') : DEFAULT_PIC;
    out.push({ id: sid, title: name.slice(0, 200), artist: artist.slice(0, 80),
      artwork: pic, album: artist, _pic: pic });
  });
  return out;
}

function parseSearch(html) {
  var out = [], seen = {};
  String(html || '').split('<li>').slice(1).forEach(function(li) {
    if (li.indexOf('data-id=') < 0 && li.indexOf('/m/play/') < 0) return;
    var sid = '', m = li.match(/data-id="(\d+)"/);
    if (m) sid = m[1];
    else { m = li.match(/<a href="\/m\/play\/(\d+)"/); if (m) sid = m[1]; }
    if (!sid || seen[sid]) return;
    var name = ''; m = li.match(/<a href="\/m\/play\/\d+">([^<]+)<\/a>/); if (m) name = m[1].trim();
    if (!name) return;
    seen[sid] = 1;
    var artist = ''; m = li.match(/<em>([^<]*)<\/em>/); if (m) artist = m[1].trim();
    var pic = DEFAULT_PIC;
    m = li.match(/data-pic="([^"]+)"/) || li.match(/<img src="([^"]+)"/);
    if (m) { var p = m[1].split('?')[0].trim(); if (p.indexOf('http') === 0) pic = img(p); }
    out.push({ id: sid, title: name.slice(0, 200), artist: artist.slice(0, 80),
      artwork: pic, album: artist, _pic: pic });
  });
  return out;
}

async function search(keyword, page, type) {
  var kw = String(keyword || '').trim();
  if (!kw) return { isEnd: true, data: [] };
  var html = await request('http://' + HOST + '/m/searchResult?id=' + kw, 'http://' + HOST + '/m/search');
  var list = parseSearch(html);
  if (!list.length) {
    html = await request('http://' + HOST + '/search.html?key=' + kw, 'http://' + HOST + '/');
    list = parseList(html);
  }
  return { isEnd: true, data: list };
}

async function getMediaSource(musicItem, quality) {
  var sid = String((musicItem && (musicItem.id || musicItem.songId)) || '').match(/(\d+)/);
  if (!sid) return null;
  sid = sid[1];
  var direct = 'http://' + AUDIO + '/play9/' + sid + '/mp3/1';
  var ref = 'http://' + HOST + '/m/play/' + sid;
  var url = direct;
  return { url: url, headers: { 'Referer': ref } };
}

async function getLyric() { return { rawLrc: '', rawTlrc: '' }; }

async function getRecommendSheetTags() {
  // 站点没有按流派分组的专辑列表，统一用「热门专辑」一个标签，避免点进去空列表
  return { pinned: [{ id: 'hot', title: '热门专辑' }], data: [{ id: 'hot', title: '热门专辑' }] };
}

async function getRecommendSheetsByTag(tag, page) {
  var html = await request('http://' + HOST + '/album', 'http://' + HOST + '/');
  var list = parseAlbums(html);
  if (!list.length) html = await request('https://' + HOST + '/album', 'https://' + HOST + '/'), list = parseAlbums(html);
  return { isEnd: true, data: list };
}

async function getMusicSheetInfo(sheetItem, page) {
  var id = String((sheetItem && (sheetItem.id || sheetItem.sheetId)) || '').match(/(\d+)/);
  if (!id) return { musicList: [], isEnd: true };
  var html = await request('http://' + HOST + '/m/album/' + id[1], 'http://' + HOST + '/');
  var songs = parseAlbumSongs(html);
  if (!songs.length) {
    html = await request('http://' + HOST + '/album/' + id[1], 'http://' + HOST + '/');
    songs = parseAlbumSongs(html);
  }
  return { musicList: songs, isEnd: true };
}

var plugin = {
  platform: '好听轻音乐',
  version: '1.0.2-mf',
  srcUrl: 'https://raw.githubusercontent.com/cuijw11/cjwbox/main/agg-music/qingyinyue.js',
  author: '雨中工具',
  description: '好听轻音乐网：纯音乐 / 新世纪 / 钢琴曲 / 减压 / 影视原声，搜索+分类+播放',
  supportedSearchType: ['music'],
  search: search,
  getLyric: getLyric,
  getMediaSource: getMediaSource,
  getRecommendSheetTags: getRecommendSheetTags,
  getRecommendSheetsByTag: getRecommendSheetsByTag,
  getMusicSheetInfo: getMusicSheetInfo
};

module.exports = plugin;
