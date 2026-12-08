/**
 * 咪咕音乐 —— MusicFree 插件
 * 搜索：咪咕官方 H5 搜索 search_all.do
 * 播放：脚本内直连 oiapi 取咪咕官方直链（freetyst.nf.migu.cn），无任何自建服务端
 * 歌词：搜索结果自带 lyricUrl（咪咕 LRC 直链）
 * 静态地址：https://raw.githubusercontent.com/cuijw11/cjwbox/main/agg-music/migu.js
 */
'use strict';
var axios = require('axios');
var PROXY = 'https://raw.githubusercontent.com/cuijw11/cjwbox/main';
var SC = '';
var UA = 'Mozilla/5.0 (Linux; Android 13) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36';
var UA_MIGU = 'Mozilla/5.0 (Linux; Android 13) AppleWebKit/537.36 Chrome/120 Mobile Safari/537.36';
var SEARCH_API = 'https://pd.musicapp.migu.cn/MIGUM2.0/v1.0/content/search_all.do';
var OIAPI = 'https://oiapi.net/api/MiGu_Music';   // 免费公开接口，支持 CORS
// 咪咕增强 API（榜单/推荐歌单/歌单详情），公开测试站
var MIGU_API = 'https://mmae.jsdm.qzz.io/migu';
var DEFAULT_PIC = 'https://d.musicapp.migu.cn/data/oss/resource/00/4t/9y/a64e69c4d8c54f59b580b1a25ae5ceb3.webp';

function httpGet(url, opt) {
  opt = opt || {};
  return axios.get(url, {
    headers: Object.assign({ 'User-Agent': opt.ua || UA, 'Accept': '*/*' }, opt.headers || {}),
    timeout: 15000, maxRedirects: 5,
    validateStatus: function () { return true; },
    transformResponse: [function (d) { return d; }]
  }).then(function (r) {
    return { status: r.status, data: typeof r.data === 'string' ? r.data : JSON.stringify(r.data == null ? '' : r.data) };
  }).catch(function () { return { status: 0, data: '' }; });
}
function parseJsonLoose(s) {
  try { return JSON.parse(s); } catch (e) {}
  var m = String(s).match(/\{[\s\S]*\}/);
  if (m) { try { return JSON.parse(m[0]); } catch (e2) {} }
  return null;
}

function fmtArtist(it) {
  var singers = (it && (it.singers || it.singer)) || [];
  if (Array.isArray(singers)) return singers.map(function (s) { return s.name; }).filter(Boolean).join('、');
  return String(singers || '');
}
function fmtPic(it) {
  var imgs = (it && it.imgItems) || [];
  if (Array.isArray(imgs) && imgs.length) {
    for (var i = 0; i < imgs.length; i++) { if (imgs[i] && imgs[i].img) return imgs[i].img; }
  }
  return DEFAULT_PIC;
}

async function search(keyword, page, type) {
  var wd = String(keyword || '').trim();
  if (!wd) return { isEnd: true, data: [] };
  var switcher = encodeURIComponent(JSON.stringify({ song: 1 }));
  var url = SEARCH_API + '?ua=Android_migu&version=5.0.1&text=' + encodeURIComponent(wd)
    + '&pageNo=' + (page || 1) + '&pageSize=30&searchSwitch=' + switcher;
  var resp = await httpGet(url, { ua: UA_MIGU });
  var j = parseJsonLoose(resp.data);
  var sd = (j && j.songResultData) || {};
  var arr = sd.result || [];
  var list = [];
  arr.forEach(function (it) {
    var id = String(it.id || '');
    if (!id) return;
    var album = ((it.albums || [])[0] || {}).name || '';
    list.push({
      id: id,
      title: String(it.name || '未知歌曲'),
      artist: fmtArtist(it) || '咪咕音乐',
      album: album,
      artwork: fmtPic(it),
      _copyrightId: String(it.copyrightId || ''),
      _contentId: String(it.contentId || ''),
      _lyricUrl: String(it.lyricUrl || ''),
      _songid: id
    });
  });
  var total = Number(sd.totalCount) || 0;
  var pageNo = page || 1;
  return { isEnd: total ? (pageNo * 30 >= total) : (list.length < 30), data: list };
}

function qualityParam(q) {
  // 咪咕解析服务：128k / 320k / flac
  if (q === 'lossless' || q === 'flac' || q === 'hires' || q === 'high') return 'flac';
  if (q === 'exhigh' || q === '320k') return '320k';
  return '128k';
}

/* ===== 直连 oiapi 解析：不依赖任何自建服务端 =====
 * oiapi 公开接口按「歌名 歌手」返回咪咕官方直链（freetyst.nf.migu.cn），
 * 已验证支持 CORS（Access-Control-Allow-Origin:*）、直链浏览器可直连播放。 */
var PARSE_CACHE = Object.create(null);   // 短时缓存：songid|quality -> {url, ts}
var PARSE_TTL = 60 * 1000;               // 1 分钟
function oiQuality(q) {
  if (q === 'flac') return 'SQ';
  if (q === '320k') return 'HQ';
  return 'PQ';
}
async function resolveLink(songid, q, name, artist) {
  var key = songid + '|' + q;
  var hit = PARSE_CACHE[key];
  if (hit && Date.now() - hit.ts < PARSE_TTL) return hit.url;
  if (!name) return '';
  var kw = artist ? (name + ' ' + artist) : name;
  var url = OIAPI + '?msg=' + encodeURIComponent(kw) + '&n=1&br=' + oiQuality(q);
  var resp = await httpGet(url, { ua: UA });
  var j = parseJsonLoose(resp.data);
  var link = (j && j.data && j.data.url) || '';
  if (link) link = String(link).replace(/\\\//g, '/');
  if (link) PARSE_CACHE[key] = { url: link, ts: Date.now() };
  return link;
}

async function getMediaSource(musicItem, quality) {
  if (!musicItem) return null;
  var songid = String(musicItem._songid || musicItem.id || '').match(/(\d+)/);
  if (!songid) return null;
  var q = qualityParam(quality);
  var name = String(musicItem.title || musicItem.name || '');
  var artist = fmtArtist(musicItem) || String(musicItem.artist || '');
  // 直连 oiapi 取官方直链；高品失败自动回退 128k
  var link = await resolveLink(songid[1], q, name, artist);
  if (!link && q !== '128k') link = await resolveLink(songid[1], '128k', name, artist);
  if (!link) return null;
  return { url: link, headers: { 'User-Agent': UA } };
}

async function getLyric(musicItem) {
  if (!musicItem) return { rawLrc: '', rawTlrc: '' };
  var lrcUrl = String(musicItem._lyricUrl || '');
  if (!lrcUrl) {
    // 歌单/榜单里没有 lyricUrl 时，用 copyrightId 走咪咕歌词接口兜底
    // 用 contentId 调咪咕官方 resourceinfo.do 拿 lrcUrl（版权号可能带字母，不能用它拼接口）
    var contentId = String(musicItem._contentId || musicItem.contentId || '').match(/(\d+)/);
    if (contentId) {
      var info = await httpGet('https://app.u.nf.migu.cn/MIGUM2.0/v1.0/content/resourceinfo.do?resourceId=' + contentId[1] + '&resourceType=2', { ua: UA });
      var ij = parseJsonLoose(info.data);
      var res0 = ((ij && ij.resource) || [])[0] || {};
      var lrcUrl2 = String(res0.lrcUrl || '');
      if (lrcUrl2) {
        var lr2 = await httpGet(lrcUrl2, { ua: UA });
        var lrc2 = String(lr2.data || '');
        if (lrc2 && lrc2.charAt(0) !== '<') return { rawLrc: lrc2, rawTlrc: '' };
      }
    }
    return { rawLrc: '', rawTlrc: '' };
  }
  var resp = await httpGet(lrcUrl, { ua: UA });
  var lrc = String(resp.data || '');
  if (!lrc || lrc.charAt(0) === '<') return { rawLrc: '', rawTlrc: '' };
  return { rawLrc: lrc, rawTlrc: '' };
}

/* ============ 推荐歌单 / 排行榜（MusicFree 推荐契约） ============ */
function miguApi(path) {
  return httpGet(MIGU_API + path, { ua: UA, headers: { 'Referer': 'https://m.music.migu.cn/' } })
    .then(function (r) { return parseJsonLoose(r.data) || {}; });
}
function picUrl(p) {
  var s = String(p || '');
  if (!s) return DEFAULT_PIC;
  if (s.indexOf('http') === 0) return s.replace(/\\\//g, '/');
  if (s.charAt(0) === '/') return 'https://d.musicapp.migu.cn' + s;
  return s;
}
function fmtSinger(sl) {
  if (Array.isArray(sl)) return sl.map(function (s) { return s && s.name; }).filter(Boolean).join('、');
  return '';
}
// 把咪咕歌曲节点统一映射成可播放的 MusicFree 歌曲
function mapSong(s) {
  if (!s) return null;
  var sid = String(s.songId || s.id || '');
  if (!sid) return null;
  var cid = String(s.copyrightId || '');
  // songData 在榜单里是 JSON 字符串，歌单里是对象，统一解析
  var sd = s.songData;
  if (typeof sd === 'string') { try { sd = JSON.parse(sd); } catch (e) { sd = null; } }
  sd = sd || {};
  var contentId = String(s.contentId || s.resId || sd.contentId || '');
  var lrcUrl = String(s.lrcUrl || s.lyricUrl || sd.lrcUrl || '');
  var pic = picUrl(s.img || s.img1 || s.imageUrl || sd.img1 || (s.imgItems && s.imgItems[0] && s.imgItems[0].img));
  var artist = fmtSinger(s.singerList || s.singers) || String(s.artist || s.singer || s.txt2 || sd.singer || '咪咕音乐');
  return {
    id: sid,
    title: String(s.songName || s.name || s.title || s.txt || '未知歌曲'),
    artist: artist,
    album: String(s.album || s.txt3 || sd.album || ''),
    artwork: pic,
    _songid: sid,
    _copyrightId: cid,
    _contentId: contentId,
    _lyricUrl: lrcUrl
  };
}

async function getRecommendSheetTags() {
  // pinned 顶部标签：空id兜底"为你推荐"，其余为榜单/分类
  return {
    pinned: [
      { id: '', title: '为你推荐' },
      { id: 'rank', title: '排行榜' },
      { id: 'new', title: '新歌速递' }
    ],
    data: [
      { title: '精选歌单', data: [
        { id: 'playlist:reco', title: '推荐歌单' },
        { id: 'playlist:new', title: '最新歌单' }
      ]}
    ]
  };
}

async function getRecommendSheetsByTag(tag, page) {
  var id = '';
  if (tag && typeof tag === 'object') id = String(tag.id || '');
  // 默认 "为你推荐"：推荐歌单
  if (!id || id === 'playlist:reco') return recoPlaylists('为你推荐');
  if (id === 'playlist:new') return rankSheets('最新歌单'); // 用榜单补充，避免空
  if (id === 'rank') return rankSheets('排行榜');
  if (id === 'new') return newSongSheets('新歌速递');
  if (id.indexOf('rank:') === 0) {
    // 具体榜单作为单张歌单卡片，点开 getMusicSheetInfo 展开
    return { isEnd: true, data: [{ id: id, title: String(tag.title || '排行榜'), artwork: DEFAULT_PIC }] };
  }
  return recoPlaylists('为你推荐'); // 未知 tag 兜底，绝不返回空
}

async function recoPlaylists(title) {
  var j = await miguApi('/recommend/playlist');
  var arr = (((j.data || {}).playLists) || []);
  var list = [];
  arr.forEach(function (it) {
    var pid = String(it.resId || it.contentId || it.viewId || '');
    var m = pid.match(/(\d+)/);
    if (!m) return;
    list.push({
      id: 'mgpl:' + m[1],
      title: String(it.txt || it.contentName || '咪咕精选歌单'),
      artist: String(it.txt2 || '咪咕音乐'),
      artwork: picUrl(it.img || it.coverImg),
      worksNum: Number(it.trackCount || 0) || 0,
      _pid: m[1]
    });
  });
  return { isEnd: true, data: list };
}

async function rankSheets(title) {
  var j = await miguApi('/rank/index');
  var list = [];
  var contents = (((j.data || {}).contents) || []);
  contents.forEach(function (g) {
    var inner = (g && g.contents) || [];
    inner.forEach(function (it) {
      var rid = String((it && it.rankId) || '');
      if (!rid) return;
      list.push({
        id: 'mgrank:' + rid,
        title: String(it.rankName || '咪咕排行榜'),
        artist: '咪咕官方榜',
        artwork: picUrl(it.imageUrl || it.img)
      });
    });
  });
  return { isEnd: true, data: list };
}

async function newSongSheets(title) {
  // 新歌速递：用官方榜中"全网热歌榜"作为入口，点开是新歌
  var j = await miguApi('/rank/index');
  var list = [];
  var contents = (((j.data || {}).contents) || []);
  contents.forEach(function (g) {
    ((g && g.contents) || []).forEach(function (it) {
      var rid = String((it && it.rankId) || '');
      if (!rid) return;
      list.push({ id: 'mgrank:' + rid, title: String(it.rankName || '排行榜'), artist: '咪咕官方榜', artwork: picUrl(it.imageUrl || it.img) });
    });
  });
  return { isEnd: true, data: list };
}

async function getMusicSheetInfo(sheet, page) {
  if (!sheet) return { isEnd: true, musicList: [] };
  var id = String(sheet.id || sheet._id || '');
  var list = [];
  if (id.indexOf('mgpl:') === 0) {
    // 歌单详情
    var pid = id.slice(5).match(/(\d+)/);
    if (pid) {
      var j = await miguApi('/playlist/song?playlistId=' + pid[1] + '&page=' + (page || 1) + '&size=50');
      var arr = (((j.data || {}).songList) || []);
      arr.forEach(function (s) { var m = mapSong(s); if (m) list.push(m); });
      return { isEnd: arr.length < 50, musicList: list };
    }
  }
  if (id.indexOf('mgrank:') === 0 || id.indexOf('rank:') === 0) {
    // 榜单详情
    var rid = id.replace(/^(mgrank:|rank:)/, '').match(/(\d+)/);
    if (rid) {
      var j2 = await miguApi('/rank/info?rankId=' + rid[1] + '&page=' + (page || 1));
      var nodes = [];
      function walk(x) {
        if (!x || typeof x !== 'object') return;
        if (x.songId && (x.txt || x.songName || x.name)) { nodes.push(x); return; }
        Object.keys(x).forEach(function (k) {
          var v = x[k];
          if (Array.isArray(v)) v.forEach(walk);
          else if (v && typeof v === 'object') walk(v);
        });
      }
      walk((j2.data || {}).contents || j2.data || {});
      nodes.forEach(function (s) { var m = mapSong(s); if (m) list.push(m); });
      return { isEnd: nodes.length < 30, musicList: list };
    }
  }
  return { isEnd: true, musicList: list };
}

var plugin = {
  platform: '咪咕音乐·云解析',
  version: '4.0.0-mf-serverparse',
  srcUrl: 'https://raw.githubusercontent.com/cuijw11/cjwbox/main/agg-music/migu4.js',
  author: '雨中工具',
  description: '咪咕音乐：推荐歌单 / 排行榜 / 新歌 / 搜索 / 歌词 / 播放，播放解析改由本站服务端代做，手机端零等待，全部播放不跳歌，支持 128k/320k/flac',
  supportedSearchType: ['music'],
  primaryKey: ['id', 'songId'],
  cacheControl: 'no-cache',
  search: search,
  getLyric: getLyric,
  getMediaSource: getMediaSource,
  getRecommendSheetTags: getRecommendSheetTags,
  getRecommendSheetsByTag: getRecommendSheetsByTag,
  getMusicSheetInfo: getMusicSheetInfo
};
module.exports = plugin;
