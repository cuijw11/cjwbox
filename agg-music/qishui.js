"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
const axios = require("axios");
const UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36";
const APPUA = "com.luna.music/100159040 (Linux; U; Android 11; zh_CN)";
const SEARCH_API = "https://api-vehicle.volcengine.com/v2/search/type";
const CONTENT_API = "https://api-vehicle.volcengine.com/v2/custom/contents";
const SEO_API = "https://beta-luna.douyin.com/luna/h5/seo_track";
const APP_BASE = "https://api5-lq.qishui.com";
const APP_HEADERS = {
  "User-Agent": APPUA,
  "Accept": "application/json",
  "Content-Type": "application/json"
};

// ---------- 工具函数 ----------
function idOf(m){ return String(m && (m.id || m.item_id || m.songId || m.mid || m.trackId) || ""); }
function coverUrl(uc){
  if (!uc) return "";
  const uri = uc.uri || "";
  const urls = uc.urls || [];
  // 字节图片服务：模板需用 -resize 后缀 + png 格式，直接用 template_prefix:0:360.image 会 HTTP 400
  const tpl = (uc.template_prefix || "tplv-b829550vbb") + "-resize";
  const base = urls[0] || "https://p3-luna.douyinpic.com/img/";
  return uri ? (base + uri + "~" + tpl + ":360:360.png") : "";
}
function artistName(artists){
  if (Array.isArray(artists) && artists.length) return artists.map(a=>a.name||a.simple_display_name||"").filter(Boolean).join("、");
  return "";
}
// App 体系歌曲（榜单/歌单/歌手/专辑里的 track）转 MusicFree 格式
function fmtAppTrack(t){
  if (!t) return null;
  const al = t.album || {};
  return {
    type: "0",
    id: String(t.id || ""),
    title: t.name || "",
    artist: artistName(t.artists) || "",
    album: al.name || "",
    artwork: coverUrl(al.url_cover),
    duration: Number(t.duration || 0) ? Math.round(Number(t.duration)/1000) : undefined
  };
}

// ---------- 搜索 ----------
function fmtSong(it){
  const au = it.author_info || {};
  const q = it.qishui_label_info || {};
  return {
    type: "0",
    id: String(it.item_id || it.id || ""),
    title: String(it.title || "").replace(/\s*[（(].*$/, "").trim() || it.title || "",
    subtitle: it.sub_title || "",
    artist: au.name || it.artist || "",
    album: it.collection_name || "",
    artwork: it.cover_url || "",
    duration: Number(it.duration || 0) || undefined,
    vip: !!q.only_vip_playable
  };
}
async function search(query, page, type){
  if (type && type !== "music") return { isEnd:true, data:[] };
  const p = { keyword: query, search_type: "music", limit: 20,
    real_offset: (Number(page||1)-1)*20, search_source: "qishui" };
  try {
    const r = (await axios.get(SEARCH_API, { params:p, headers:{ "User-Agent":UA } })).data;
    const list = (r && r.data && r.data.list) || [];
    return { isEnd: list.length < 20, data: list.map(fmtSong) };
  } catch(e){ return { isEnd:true, data:[] }; }
}

// ---------- 详情 / 歌词 ----------
async function getContent(id){
  const r = (await axios.get(CONTENT_API, {
    params:{ sources:"qishui", need_author:true, need_album:true, need_ugc:true, need_stat:true, item_ids:id },
    headers:{ "User-Agent":UA }
  })).data;
  const list = (r && r.data && r.data.list) || [];
  return list[0] || null;
}
async function getLyric(m){
  const id = idOf(m);
  if (!id) return { rawLrc:"" };
  try {
    const it = await getContent(id);
    if (it) {
      const li = it.lyric_info || {};
      const raw = typeof li.lyric_text === "string" ? li.lyric_text : "";
      if (raw) return { rawLrc: raw };
      const tr = typeof li.translation_text === "string" ? li.translation_text : "";
      if (tr) return { rawLrc: "", rawTlrc: tr };
    }
  } catch(e){}
  try {
    const r = (await axios.get(SEO_API, { params:{ track_id:id, device_platform:"web" }, headers:{ "User-Agent":UA } })).data;
    const lc = r && r.lyric && r.lyric.content;
    if (lc) return { rawLrc: parseSeoLrc(lc) };
  } catch(e){}
  return { rawLrc:"" };
}
// seo_track 逐字歌词 [time,dur]<t,dur,0>字 → LRC
function parseSeoLrc(content){
  if (!content) return "";
  return String(content).split("\n").map(line=>{
    const m = line.match(/^\[(\d+),/);
    if (!m) return "";
    const t = Number(m[1])/1000;
    const mm = String(Math.floor(t/60)).padStart(2,"0");
    const ss = String(Math.floor(t%60)).padStart(2,"0");
    const cs = String(Math.floor((t%1)*100)).padStart(2,"0");
    const words = (line.replace(/^\[[^\]]*\]\s*/, "").match(/<[^>]*>([^<]*)/g) || [])
      .map(w => w.replace(/<[^>]*>/, ""));
    return "[" + mm + ":" + ss + "." + cs + "]" + words.join("");
  }).filter(Boolean).join("\n");
}

// ---------- 播放 ----------
async function getMediaSource(m, quality){
  const id = idOf(m);
  if (!id) return false;
  try {
    const s = (await axios.get(SEO_API, { params:{ track_id:id, device_platform:"web" }, headers:{ "User-Agent":UA } })).data;
    const playUrl = s && s.track_player && s.track_player.url_player_info;
    if (!playUrl) return false;
    const pi = (await axios.get(playUrl, { headers:{ "User-Agent":UA, "Referer":"https://www.douyin.com/" } })).data;
    const list = (pi && pi.Result && pi.Result.Data && pi.Result.Data.PlayInfoList) || [];
    if (!list.length) return false;
    const best = list.slice().sort((a,b)=>Number(b.Bitrate||0)-Number(a.Bitrate||0))[0];
    const url = String(best.MainPlayUrl || "").replace(/audio_mp4/g, "audio_mp3");
    if (!url) return false;
    return { url, quality: quality || "standard", size: Number(best.Size || 0) || undefined };
  } catch(e){ return false; }
}

// ---------- 榜单 ----------
const TOP_LISTS = [
  { id:"7036274230471712007", title:"热歌榜", description:"汽水音乐每周热度最高的50首歌，每周四更新",
    coverImg:"https://p3-luna.douyinpic.com/img/tos-cn-i-b829550vbb/d0d8d48461a62748e84689cdf049b19a.png~tplv-b829550vbb-resize:960:960.png" },
  { id:"7060812597884869927", title:"新歌榜", description:"近期发行的热度最高的50首新歌，每周四更新",
    coverImg:"https://p3-luna.douyinpic.com/img/tos-cn-i-b829550vbb/f12f7eb5b54d0899c7c724df009668a8.png~tplv-b829550vbb-resize:960:960.png" },
  { id:"7061475546400005410", title:"欧美榜", description:"汽水音乐每周热度最高的50首外文歌曲，每周四更新",
    coverImg:"https://p3-luna.douyinpic.com/img/tos-cn-i-b829550vbb/33747550ed5499b58feda42a21748637.png~tplv-b829550vbb-resize:960:960.png" },
  { id:"7415959718721494311", title:"音乐人歌曲榜", description:"抖音音乐人开放平台上传歌曲，综合每周站内热度排序",
    coverImg:"https://p3-luna.douyinpic.com/img/tos-cn-v-2774c002/o8FQKiQQBxHWa2hzsBNAgYOX6iEHEAibADAbfB~tplv-b829550vbb-resize:960:960.png" }
];
async function getTopLists(){
  return [{ title:"汽水排行榜", data: TOP_LISTS.map(x=>({
    id: x.id, title: x.title, description: x.description, coverImg: x.coverImg
  })) }];
}
async function getTopListDetail(topListItem){
  const id = String((topListItem && (topListItem.id || topListItem.listId)) || "");
  if (!id) return null;
  try {
    const r = (await axios.get(APP_BASE + "/luna/charts/" + id + "?charge=0", { headers: APP_HEADERS })).data;
    const chart = r && r.chart || {};
    const ranks = chart.track_ranks || [];
    const musicList = ranks.map(x => fmtAppTrack(x.track)).filter(Boolean);
    const topItem = {
      ...topListItem,
      title: chart.title || (topListItem && topListItem.title) || "",
      coverImg: (topListItem && topListItem.coverImg) || ""
    };
    return {
      isEnd: true,
      sheetItem: topItem,
      topListItem: topItem,
      musicList
    };
  } catch(e){ return { isEnd:true, sheetItem:topListItem, topListItem, musicList:[] }; }
}

// ---------- 推荐歌单 ----------
const SHEET_TAGS = [
  { id:0, title:"每日推荐" }, { id:14, title:"流行" }, { id:8, title:"华语" },
  { id:9, title:"欧美" }, { id:20, title:"国风" }, { id:18, title:"民谣" },
  { id:15, title:"摇滚" }, { id:38, title:"说唱" }, { id:16, title:"电子" },
  { id:19, title:"R&B" }, { id:69, title:"治愈" }, { id:45, title:"睡前" }, { id:40, title:"学习" }
];
async function getRecommendSheetTags(){
  return { data: [], pinned: SHEET_TAGS.map(t=>({ ...t })) };
}
function fmtSheet(pl){
  if (!pl) return null;
  return {
    type: "2",
    id: String(pl.id || ""),
    title: pl.title || pl.public_title || "",
    description: pl.desc || "",
    artist: "",
    artwork: coverUrl(pl.url_cover),
    worksNum: Number(pl.count_tracks || pl.resource_cnt || 0) || 0
  };
}
async function getRecommendSheetsByTag(tag, page){
  const sub = tag && tag.id !== undefined ? Number(tag.id) : 0;
  try {
    const r = (await axios.post(APP_BASE + "/luna/discover/mix?charge=0", {
      block_type: "discover_playlist_mix",
      feed_discover_extra: {},
      latest_douyin_liked_playlist_show_ts: 0,
      sub_channel_id: sub
    }, { headers: APP_HEADERS })).data;
    const blocks = (r && r.inner_block) || [];
    const list = [];
    for (const b of blocks) {
      for (const res of (b.resources || [])) {
        const pl = res.entity && res.entity.playlist;
        const s = fmtSheet(pl);
        if (s) list.push(s);
      }
    }
    return { isEnd: !r.has_more, data: list };
  } catch(e){ return { isEnd:true, data:[] }; }
}
async function getMusicSheetInfo(sheet, page){
  const id = String((sheet && (sheet.id || sheet.item_id)) || "");
  if (!id) return { isEnd:true, sheetItem:sheet, musicList:[] };
  try {
    const r = (await axios.post(APP_BASE + "/luna/playlist/detail?charge=0",
      { playlist_id: id }, { headers: APP_HEADERS })).data;
    const pl = r.playlist || (r.data && r.data.playlist) || {};
    const mr = r.media_resources || (r.data && r.data.media_resources) || [];
    const musicList = mr.map(x => fmtAppTrack(x.entity && x.entity.track_wrapper && x.entity.track_wrapper.track)).filter(Boolean);
    // MusicFree 契约：sheetItem + musicList（不是 list/worksNum）
    const sheetItem = fmtSheet(pl) || fmtSheet(sheet);
    return {
      isEnd: true,
      sheetItem: sheetItem,
      musicList: musicList
    };
  } catch(e){ return { isEnd:true, sheetItem:sheet, musicList:[] }; }
}
async function importMusicSheet(urlLike){
  const s = String(urlLike || "");
  const id = (s.match(/playlist\/(\d{6,})/) || [])[1]
    || (s.match(/playlist_id=(\d{6,})/) || [])[1]
    || (s.match(/(\d{15,})/) || [])[1];
  if (!id) return false;
  try {
    const info = await getMusicSheetInfo({ id });
    return info && info.musicList ? info.musicList : false;
  } catch(e){ return false; }
}

module.exports = {
  platform: "开心汽水", author: "TVBox解密工具 · 音乐源修复", version: "fixed-2026-11-29-v113",
  appVersion: ">0.4.0-alpha.0", cacheControl: "no-store",
  srcUrl: "https://raw.githubusercontent.com/cuijw11/cjwbox/main/agg-music/qishui.js",
  description: "修复版开心汽水（抖音）插件。搜索/歌词/播放 + 推荐歌单 / 榜单 / 歌单导入全部实测可用。",
  supportedSearchType: ["music"],
  search, getLyric, getMediaSource,
  getTopLists, getTopListDetail,
  getRecommendSheetTags, getRecommendSheetsByTag, getMusicSheetInfo,
  importMusicSheet
};
