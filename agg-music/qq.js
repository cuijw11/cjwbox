"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
const axios = require("axios");
const CryptoJs = require("crypto-js");
const pageSize = 20;

function MD5(s){ return CryptoJs.MD5(s).toString(CryptoJs.enc.Hex); }
function fmtSong(_){
  const singer = (_.singer || [{}]).map(x=>x.name).join('&');
  const album = _.album || {};
  const mid = _.songmid || _.mid;
  const qualities = {};
  if (_.file) {
    if (_.file.size_128) qualities.low = { size: _.file.size_128 };
    if (_.file.size_320) qualities.standard = { size: _.file.size_320 };
    if (_.file.size_flac) qualities.high = { size: _.file.size_flac };
    if (_.file.size_hires) qualities.super = { size: _.file.size_hires };
  }
  return {
    type: (_.file && _.file.privilege) ? "0" : "1",
    id: String(mid || ""), mid: String(mid || ""), title: _.songname || _.name,
    artist: singer, album: album.name || _.albumname,
    artwork: ("https://y.qq.com/music/photo_new/T002R800x800M000" + (album.mid || _.albummid) + ".jpg"),
    duration: _.interval, qualities,
    albumId: album.mid || _.albummid,
    songmid: mid, strMediaMid: _.strMediaMid || (_.file && _.file.media_mid),
    type_: _.type
  };
}
function fmtSheet(_){
  return { type:"2", id: String(_.dissid || _.id || ""), title: _.dissname || _.title,
    artist: (_.creator && _.creator.nick) || _.nick, artwork: _.imgurl || _.logo,
    description: _.desc, worksNum: _.song_count || _.listnum };
}
function fmtTop(_){
  const o = fmtSheet(_); o.type = "3"; o.id = String(_.topid || _.id || "");
  o.title = _.topTitle || _.listname || _.title || o.title;
  o.coverImg = o.artwork = _.picUrl || _.coverImg || _.artwork || o.artwork;
  return o;
}
function fmtAlbum(_){
  const o = fmtSheet(_); o.type = "4"; o.id = String(_.albummid || _.mid || "");
  return o;
}
function fmtArtist(_){
  return { type:"5", id: String(_.singer_mid || _.mid || ""), name: _.singer_name || _.name,
    avatar: "https://y.qq.com/music/photo_new/T001R800x800M000" + (_.singer_mid || _.mid) + ".jpg" };
}
function fmtComment(_){
  return { id: String(_.commentid || ""), nickName: _.nick, avatar: _.usericonurl || _.face,
    comment: _.content, like: _.like, createAt: _.time, replies: [], type:"6" };
}
const UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36";
async function search(query, page, type){
  const S = {
    music:{t:0,f:fmtSong}, lyric:{t:0,f:fmtSong},
    sheet:{t:2,f:fmtSheet}, album:{t:7,f:fmtAlbum}, artist:{t:1,f:fmtArtist}
  }[type] || {t:0,f:fmtSong};
  const url = "https://c.y.qq.com/soso/fcgi-bin/search_for_qq_cp";
  const r = (await axios.get(url, { params:{
    g_tk:5381, uin:0, format:"json", inCharset:"utf-8", outCharset:"utf-8", notice:0,
    platform:"h5", needNewCode:1, w:query, zhidaqu:1, catZhida:1, t:S.t, flag:1, ie:"utf-8",
    sem:1, aggr:0, perpage:pageSize, n:pageSize, p:page, remoteplace:"txt.mqq.all"
  }, headers:{ "User-Agent":UA, Referer:"https://y.qq.com/" } })).data;
  const d = r.data || {};
  let list = [];
  if (S.t === 2) list = d.sheet ? d.sheet.list : (d.songlist || []);
  else if (S.t === 7) list = (d.album && d.album.list) || [];
  else if (S.t === 1) list = (d.singer && d.singer.list) || [];
  else list = (d.song && d.song.list) || [];
  const total = (d.song && d.song.totalnum) || (d.sheet && d.sheet.totalnum) || (d.album && d.album.totalnum) || (d.singer && d.singer.totalnum);
  return { isEnd: total ? (page*pageSize >= total) : list.length < pageSize, data: list.map(S.f) };
}
async function getLyric(m){
  const mid = m.mid || m.songmid || m.id;
  const r = (await axios.get("https://c.y.qq.com/lyric/fcgi-bin/fcg_query_lyric_new.fcg", {
    params:{ songmid:mid, g_tk:5381, format:"json", nobase64:1 },
    headers:{ "User-Agent":UA, Referer:"https://y.qq.com/" } })).data;
  return { rawLrc: r.lyric || "" };
}
// QQ 官方 vkey 直链（游客 guid，部分歌曲可用；最稳的第一优先）
async function qqVkey(mid, quality){
  const fnameMap = { low:['M500','.mp3'], standard:['M500','.mp3'], high:['M800','.flac'], super:['M800','.flac'] };
  for (const q of [quality, 'standard', 'low']) {
    const [pre, ext] = fnameMap[q] || ['M500','.mp3'];
    const fname = pre + mid + ext;
    try {
      const payload = { req:{ module:"vkey.GetVkeyServer", method:"CgiGetVkey",
        param:{ guid:"10000", songmid:[mid], filename:[fname], songtype:[0], uin:"0", loginflag:0, platform:"20" } } };
      const r = (await axios.post("https://u.y.qq.com/cgi-bin/musicu.fcg", payload,
        { headers:{ "User-Agent":UA, Referer:"https://y.qq.com/" } })).data;
      const d = r && r.req && r.req.data;
      if (!d) continue;
      const info = (d.midurlinfo||[])[0];
      if (info && info.vkey && d.sip && d.sip.length) {
        return { url: d.sip[0] + info.purl || (d.sip[0] + info.filename + '?vkey=' + info.vkey + '&guid=10000&uin=0&fromtag=0'), quality:q };
      }
    } catch(e){}
  }
  return false;
}
async function getMediaSource(m, quality){
  const mid = m.mid || m.songmid || m.id;
  const u = env && env.getUserVariables ? env.getUserVariables() : {};
  // 1) QQ 官方 vkey 直链（游客态，会员/独家歌曲会返回空自动跳过）
  if (mid) {
    const vk = await qqVkey(mid, quality);
    if (vk) return vk;
  }
  // 2) ikun 公益音源（可选卡密）
  let sources = [];
  if (u.ikun_key) sources.push({source:"qq",key:u.ikun_key});
  sources.push({source:"kg"});
  for (const s of sources) {
    try {
      const r = (await axios.get("https://api.ikunshare.com/url", { params:{
        source:s.source, songId:mid, quality:{low:"128k",standard:"320k",high:"flac",super:"flac24bit"}[quality] || "128k"
      }, headers:{ "X-Request-Key":s.key || "", "User-Agent":"lx-music-mobile/2.0.0" } })).data;
      if (r.url) return { url:r.url };
    } catch(e){}
  }
  // 3) 酷我兜底：按「歌名 歌手」精确匹配，取第一个非片段结果，修正 nmobi 字段层级
  try {
    const artist = (m.artist||'').split('&')[0];
    const q = (m.title||'') + (artist ? ' ' + artist : '');
    const s = (await axios.get("http://search.kuwo.cn/r.s", { params:{
      rformat:"json", encoding:"utf8", ft:"music", rn:30, pn:0, all:q, itemset:"web_2013", client:"kt", pcjson:1 }, headers:{"User-Agent":UA} })).data;
    let sid = "";
    for (const x of (s.abslist||[])) { if (!/片段/.test(x.SONGNAME||"")) { sid = String(x.MUSICRID).split('_')[1].split('&')[0]; break; } }
    if (sid) {
      const r = (await axios.get("http://nmobi.kuwo.cn/mobi.s", { params:{
        f:"web", user:0, type:"convert_url_with_sign", rid:sid,
        br:{low:"128kmp3",standard:"320kmp3",high:"2000kflac",super:"20000kflac"}[quality] || "320kmp3"
      }, headers:{ "User-Agent":"okhttp/4.10.0" } })).data;
      const d = r && r.data;
      if (d && d.url) return { url:String(d.url).split("?")[0], quality };
    }
  } catch(e){}
  return false;
}
// 榜单列表（QQ 官方 fcg_myqq_toplist，裸调可用）
async function getTopLists(){
  try {
    const r = (await axios.get("https://c.y.qq.com/v8/fcg-bin/fcg_myqq_toplist.fcg", {
      params:{ format:"json" }, headers:{ "User-Agent":UA, Referer:"https://y.qq.com/" } })).data;
    const groups = ((r.data||{}).topList)||[];
    const list = groups.map(fmtTop).filter(x=>x.id);
    return [ { title:"巅峰榜", data:list } ];
  } catch(e){ return [ { title:"巅峰榜", data:[] } ]; }
}
// 榜单详情（QQ 官方 fcg_v8_toplist_cp，songlist[].data 为歌曲）
async function getTopListDetail(topItem){
  // 兼容直接传字符串 id / topid 的情况
  if (typeof topItem === 'string' || typeof topItem === 'number') topItem = { id: String(topItem) };
  const id = String((topItem&&(topItem.id||topItem.topid))||"");
  if(!id) return null;
  try {
    const r = (await axios.get("https://c.y.qq.com/v8/fcg-bin/fcg_v8_toplist_cp.fcg", {
      params:{ topid:id, format:"json", page:1, type:"top" },
      headers:{ "User-Agent":UA, Referer:"https://y.qq.com/" } })).data;
    const rows = r.songlist||[];
    const musicList = rows.map(x=>fmtSong(x.data||x)).filter(s=>s.title);
    const ti = r.topinfo||{};
    return {
      isEnd:true,
      sheetItem:{ type:"3", id, title:ti.ListName||ti.listname||(topItem&&topItem.title)||"榜单",
        artwork:ti.picUrl||(topItem&&topItem.coverImg)||"", description:ti.info||"" },
      topListItem: Object.assign({}, topItem, { id }),
      musicList
    };
  } catch(e){ return { isEnd:true, sheetItem:topItem||{}, topListItem:topItem||{}, musicList:[] }; }
}
// 推荐歌单标签：QQ 官方裸调接口已失效，用搜索热词做固定标签，保证推荐页有分类
const REC_TAGS = [
  {id:"流行",title:"流行"},{id:"华语",title:"华语"},{id:"说唱",title:"说唱"},
  {id:"古风",title:"古风"},{id:"民谣",title:"民谣"},{id:"摇滚",title:"摇滚"},
  {id:"电子",title:"电子"},{id:"治愈",title:"治愈"},{id:"伤感",title:"伤感"},
  {id:"网络歌曲",title:"网络歌曲"},{id:"轻音乐",title:"轻音乐"},{id:"DJ",title:"DJ"}
];
async function getRecommendSheetTags(){ return { pinned:REC_TAGS.map(t=>({id:t.id,title:t.title})), tags:[] }; }
async function getRecommendSheetsByTag(tag, page){
  // QQ 官方 sheet 搜索裸调已失效，改返回榜单作为歌单卡片（榜单接口稳定可用）
  try {
    const groups = await getTopLists();
    const all = (groups[0]&&groups[0].data)||[];
    return { isEnd:true, data:all.slice(0, 12) };
  } catch(e){ return { isEnd:true, data:[] }; }
}
async function getMusicSheetInfo(sheet, page){
  // 榜单(type=3)详情：部分 MusicFree 版本走 getMusicSheetInfo 而非 getTopListDetail，
  // 此时 id 是 topid，不能用歌单接口查，转调榜单详情
  const _type = String((sheet && sheet.type) || "");
  if (_type === "3" || (sheet && sheet.topid)) {
    const td = await getTopListDetail(sheet);
    if (td) return { isEnd:true, sheetItem:td.sheetItem, topListItem:td.topListItem, musicList:td.musicList };
  }
  const id = String((sheet&&(sheet.id||sheet.dissid))||"");
  if(!id) return { isEnd:true, sheetItem:sheet||{}, musicList:[] };
  try {
    const r = (await axios.get("https://c.y.qq.com/qzone/fcg-bin/fcg_ucc_getcdinfo_byids_cp.fcg", {
      params:{ type:1, utf8:1, disstid:id, loginUin:0 },
      headers:{ "User-Agent":UA, Referer:"https://y.qq.com/" } })).data;
    const cd = (r.songlist||[]);
    const info = (r.cdlist&&r.cdlist[0])||{};
    return {
      isEnd:true,
      sheetItem:{ type:"2", id, title:info.dissname||(sheet&&sheet.title)||"歌单",
        artist:(info.creator&&info.creator.nick)||"", artwork:info.imgurl||(sheet&&sheet.artwork)||"",
        description:info.desc||"", worksNum:cd.length },
      musicList:cd.map(fmtSong).filter(s=>s.title)
    };
  } catch(e){ return { isEnd:true, sheetItem:sheet||{}, musicList:[] }; }
}

module.exports = {
  platform:"QQ音乐", version:"fixed-2026-11-29-v118", author:"TVBox解密工具 · 音乐源修复",
  srcUrl:"https://raw.githubusercontent.com/cuijw11/cjwbox/main/agg-music/qq.js",
  appVersion:">0.4.0-alpha.0", cacheControl:"no-store",
  supportedSearchType:["music","album","sheet","artist","lyric"],
  userVariables:[
    {key:"ikun_key",name:"ikun音源卡密",hint:"key"},
    {key:"source",name:"酷我渠道",hint:"source"}
  ],
  search, getLyric, getMediaSource,
  getTopLists, getTopListDetail, getRecommendSheetTags, getRecommendSheetsByTag, getMusicSheetInfo,
  async importMusicSheet(urlLike){
    const id=(urlLike.match(/(?:dissid=|playlist\/)(\d+)/)||[])[1];
    if(!id) return false;
    try {
      const r=(await axios.get("https://c.y.qq.com/qzone/fcg-bin/fcg_ucc_getcdinfo_byids_cp.fcg",{
        params:{type:1,utf8:1,disstid:id,loginUin:0},headers:{"User-Agent":UA,Referer:"https://y.qq.com/"}})).data;
      return (r.songlist||[]).map(fmtSong);
    } catch(e){ return false; }
  }
};
