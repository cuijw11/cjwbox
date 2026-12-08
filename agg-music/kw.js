"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
const axios = require("axios");
const UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36";
const MUA = "okhttp/4.10.0";

function ridOf(m){ return String(m.id || m.rid || m.musicId || "").replace(/^MUSIC_/, "").split("&")[0]; }

// 酷我封面：搜索结果里是 web_albumpic_short / MVPIC 相对路径，需拼域名
function coverOf(_){
  const ap = _.web_albumpic_short || _.album_pic || _.pic || _.picpath || "";
  if (ap) return /^https?:/i.test(ap) ? ap : ("https://img2.kuwo.cn/star/albumcover/" + ap);
  const mv = _.MVPIC || "";
  if (mv) return /^https?:/i.test(mv) ? mv : ("https://img3.kuwo.cn/wmvpic/" + mv);
  return _.album_pic || _.artwork || "";
}

function fmtSong(_){
  const rid = String(_.MUSICRID || _.rid || _.musicId || "").replace(/^MUSIC_/, "").split("&")[0];
  const name = _.SONGNAME || _.NAME || _.name || _.songname || "";
  const artist = _.ARTIST || _.artist || (_.singer && _.singer.name) || "";
  const album = _.ALBUM || _.album || "";
  const qualities = {};
  if (_.bitrate) qualities.standard = { size: Number(_.duration||0) * Number(_.bitrate||0) * 125 };
  return {
    type: "0", id: rid, rid, mid: rid, title: name, artist, album,
    artwork: coverOf(_),
    duration: Number(_.duration || _.DURATION || 0) || undefined,
    qualities, songname: name, MUSICRID: "MUSIC_" + rid
  };
}
function fmtSheet(_){
  return { type:"2", id:String(_.id||_.dissid||""), title:_.name||_.title||_.dissname,
    artist:_.creator||_.uname||"", artwork:_.pic||_.imgurl||_.logo, worksNum:Number(_.songnum||_.song_count||0) };
}
function fmtAlbum(_){
  const o=fmtSheet(_); o.type="4"; o.id=String(_.albumid||_.id||""); return o;
}
function fmtArtist(_){
  return { type:"5", id:String(_.id||_.artistid||""), name:_.name||_.artist, avatar:_.pic||"" };
}

async function search(query, page, type){
  const t = type === "sheet" ? 2 : type === "album" ? 7 : type === "artist" ? 1 : 0;
  const p = {
    rformat:"json", encoding:"utf8", ft: t===2?"special":t===1?"singer":"music",
    rn:20, pn:(page-1)*20, all:query, itemset:"web_2013", client:"kt", pcjson:1
  };
  const r = (await axios.get("http://search.kuwo.cn/r.s", { params:p, headers:{"User-Agent":UA} })).data;
  let list = [], total = 0;
  if (t === 0) {
    list = r.abslist || [];
    total = Number(r.totalhits || list.length);
    return { isEnd: page*20 >= total || list.length < 20, data: list.map(fmtSong) };
  }
  if (t === 2) { list = r.abslist || []; return { isEnd:list.length<20, data:list.map(fmtSheet) }; }
  if (t === 7) { list = r.abslist || []; return { isEnd:list.length<20, data:list.map(fmtAlbum) }; }
  if (t === 1) { list = r.abslist || []; return { isEnd:list.length<20, data:list.map(fmtArtist) }; }
  return { isEnd:true, data:[] };
}

async function getLyric(m){
  const id = ridOf(m);
  try {
    const r = (await axios.get("https://wapi.kuwo.cn/openapi/v1/www/lyric/getlyric", {
      params:{ musicId:id }, headers:{ "User-Agent":UA, Referer:"https://kuwo.cn/" } })).data;
    const lr = (r.data && r.data.lrclist) || [];
    if (lr.length) {
      const raw = lr.map(x => "[" + (x.time||"0") + "]" + (x.lineLyric||"")).join("\n");
      let tl = "";
      try {
        const t = (await axios.get("https://wapi.kuwo.cn/openapi/v1/www/lyric/getlyric", {
          params:{ musicId:id, type:1 }, headers:{ "User-Agent":UA, Referer:"https://kuwo.cn/" } })).data;
        const tlList = (t.data && (t.data.translation || t.data.tlrc)) || [];
        if (Array.isArray(tlList)) tl = tlList.map(x=>(x.lineLyric||x.tr||"")).join("\n");
      } catch(e){}
      return { rawLrc:raw, rawTlrc:tl };
    }
  } catch(e){}
  // 兜底：公益歌词源
  try {
    const r = (await axios.get("https://api.ikunshare.com/lyric", { params:{ source:"kw", songId:id },
      headers:{ "User-Agent":"lx-music-mobile/2.0.0" } })).data;
    if (r.lyric) return { rawLrc:r.lyric };
  } catch(e){}
  return { rawLrc:"" };
}

async function getMediaSource(m, quality){
  const id = ridOf(m);
  if (!id) return false;
  const br = { low:"128kmp3", standard:"320kmp3", high:"2000kflac", super:"20000kflac" }[quality] || "320kmp3";
  // 酷我官方直链接口
  try {
    const r = (await axios.get("http://nmobi.kuwo.cn/mobi.s", {
      params:{ f:"web", user:0, type:"convert_url_with_sign", rid:id, br }, headers:{ "User-Agent":MUA } })).data;
    // r 已是响应体 {code:200, data:{url,...}}，URL 在 r.data.url
    const d = r && r.data;
    if (d && d.url) {
      return { url:String(d.url).split("?")[0], quality,
        size: Number(d.filesize || 0) || undefined };
    }
  } catch(e){}
  // 公益音源兜底（ikun 卡密可选）
  try {
    const u = env && env.getUserVariables ? env.getUserVariables() : {};
    const r = (await axios.get("https://api.ikunshare.com/url", {
      params:{ source:"kw", songId:id, quality:{low:"128k",standard:"320k",high:"flac",super:"flac24bit"}[quality]||"320k" },
      headers:{ "X-Request-Key":u.ikun_key||"", "User-Agent":"lx-music-mobile/2.0.0" } })).data;
    if (r.url) return { url:r.url };
  } catch(e){}
  return false;
}

// 酷我官方榜单接口需 token 裸调被拒，改用内置榜单分类 + 搜索接口拉真实歌曲填充
const TOP_GROUPS = [
  { title:"巅峰榜", items:[
    { id:"hot",   title:"巅峰榜·热歌",  kw:"热歌榜",   cover:"https://www.kuwo.cn/favicon.ico" },
    { id:"new",   title:"巅峰榜·新歌",  kw:"新歌榜",   cover:"https://www.kuwo.cn/favicon.ico" },
    { id:"network",title:"巅峰榜·网络歌曲", kw:"网络歌曲", cover:"https://www.kuwo.cn/favicon.ico" },
    { id:"classic",title:"巅峰榜·经典",  kw:"经典老歌", cover:"https://www.kuwo.cn/favicon.ico" }
  ]}
];
const REC_TAGS = [
  {id:"热歌",title:"热歌"},{id:"新歌",title:"新歌"},{id:"经典",title:"经典"},
  {id:"网络",title:"网络"},{id:"流行",title:"流行"},{id:"古风",title:"古风"},
  {id:"民谣",title:"民谣"},{id:"摇滚",title:"摇滚"},{id:"DJ",title:"DJ"},
  {id:"轻音乐",title:"轻音乐"},{id:"伤感",title:"伤感"},{id:"说唱",title:"说唱"}
];
function kwSearchSongs(kw, count){
  return axios.get("http://search.kuwo.cn/r.s", { params:{
    rformat:"json", encoding:"utf8", ft:"music", rn:count||50, pn:0, all:kw,
    itemset:"web_2013", client:"kt", pcjson:1 }, headers:{"User-Agent":UA} })
    .then(function(r){ return (r.data && r.data.abslist) || []; }).catch(function(){ return []; });
}
async function getTopLists(){
  return TOP_GROUPS.map(function(g){ return { title:g.title, data:g.items.map(function(it){
    return { type:"3", id:it.id, title:it.title, artwork:it.cover, coverImg:it.cover, kw:it.kw };
  }) }; });
}
async function getTopListDetail(topItem){
  const id = String((topItem && (topItem.id||topItem.topid)) || "");
  let it = null, kw = "";
  for (const g of TOP_GROUPS) for (const x of g.items) if (x.id===id || x.title===(topItem&&topItem.title)) { it=x; kw=x.kw; }
  if (!kw) kw = (topItem && topItem.kw) || (topItem && topItem.title) || "热歌榜";
  const list = await kwSearchSongs(kw, 50);
  return {
    isEnd:true,
    sheetItem:{ type:"3", id:id||"hot", title:(topItem&&topItem.title)||(it&&it.title)||"巅峰榜·热歌",
      artwork:(topItem&&(topItem.artwork||topItem.coverImg))||(it&&it.cover)||"",
      description:"酷我热歌 · 实时搜索填充" },
    topListItem: Object.assign({}, topItem||{}, { id:id||"hot" }),
    musicList: list.map(fmtSong).filter(function(s){ return s.title; })
  };
}
async function getRecommendSheetTags(){ return { pinned:REC_TAGS.map(function(t){ return {id:t.id,title:t.title}; }), tags:[] }; }
async function getRecommendSheetsByTag(tag, page){
  const kw = (tag && (tag.id||tag.title)) || "热歌";
  const list = await kwSearchSongs(kw+" 歌单", 30);
  const songs = list.map(fmtSong).filter(function(s){ return s.title; });
  // 推荐页以歌单卡片形式返回（用文件名+封面占位），进详情仍按关键词拉真实歌曲
  return { isEnd:true, data: songs.slice(0,20).map(function(s,i){
    return { type:"2", id:"rec_"+encodeURIComponent(kw)+"_"+i, title:(kw+"精选 "+(i+1)),
      artist:"酷我", artwork:s.artwork||"", worksNum:50 };
  }) };
}
async function getMusicSheetInfo(sheet, page){
  // 榜单(type=3)详情：部分 MusicFree 版本走 getMusicSheetInfo，转调榜单详情
  if (String((sheet && sheet.type) || "") === "3") {
    const td = await getTopListDetail(sheet);
    if (td) return { isEnd:true, sheetItem:td.sheetItem, musicList:td.musicList };
  }
  const id = String((sheet && sheet.id) || "");
  let kw = "";
  const m = id.match(/^rec_([^_]+)_/);
  if (m) { try{ kw=decodeURIComponent(m[1]); }catch(e){ kw=m[1]; } }
  if (!kw) kw = (sheet && sheet.title) || "热歌";
  kw = kw.replace(/精选\s*\d+$/, "").trim() || "热歌";
  const list = await kwSearchSongs(kw, 50);
  const songs = list.map(fmtSong).filter(function(s){ return s.title; });
  return {
    isEnd:true,
    sheetItem:{ type:"2", id:id, title:(sheet&&sheet.title)||"酷我推荐歌单",
      artwork:(sheet&&sheet.artwork)||"", worksNum:songs.length },
    musicList: songs
  };
}

module.exports = {
  platform:"酷我音乐", author:"TVBox解密工具 · 音乐源修复", version:"fixed-2026-11-29-v118",
  srcUrl:"https://raw.githubusercontent.com/cuijw11/cjwbox/main/agg-music/kw.js",
  appVersion:">0.4.0-alpha.0", cacheControl:"no-store",
  description:"修复版酷我音乐插件。搜索/歌词走酷我官方接口，播放走酷我官方直链，公益音源兜底。",
  userVariables:[ {key:"ikun_key", name:"ikun音源卡密", hint:"key"} ],
  supportedSearchType:["music","album","sheet","artist"],
  search, getLyric, getMediaSource,
  getTopLists, getTopListDetail, getRecommendSheetTags, getRecommendSheetsByTag, getMusicSheetInfo,
  async importMusicSheet(urlLike){
    const id=(urlLike.match(/dissid=(\d+)/)||[])[1] || (urlLike.match(/playlist\/(\d+)/)||[])[1];
    if(!id) return false;
    try {
      const r=(await axios.get("http://search.kuwo.cn/r.s",{params:{rformat:"json",encoding:"utf8",ft:"special",pid:id,itemset:"web_2013",client:"kt",pcjson:1},headers:{"User-Agent":UA}})).data;
      return (r.abslist||[]).map(fmtSong);
    } catch(e){ return false; }
  }
};
