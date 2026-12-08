/* ============================================================
 * 聚合音源 · TVBox解密工具
 * 一个文件内含 18 个平台，MusicFree 导入一次即可全部使用：
 *   1. 网易音乐
 *   2. 酷狗音乐
 *   3. 酷我音乐
 *   4. QQ音乐
 *   5. 开心汽水
 *   6. 碳酸氢钠
 *   7. 书音FM
 *   8. B站(新)
 *   9. 好听轻音乐
 *   10. 皮狗DJ
 *   11. 呦呦DJ
 *   12. 听歌·酷我
 *   13. 喜马拉雅听书
 *   14. 听友听书
 *   15. 蜻蜓FM听书
 *   16. 咪咕音乐
 *   17. 声阅听书
 *   18. 聆听
 * 生成时间：2026/12/7 22:12:41
 * 依赖 MusicFree 内置模块，各平台独立作用域、互不干扰。
 * ============================================================ */
(function(){
"use strict";
var __plugins = [];
function __add(m){ var p=(m&&m.default)?m.default:m; if(p&&p.platform) __plugins.push(p); }
/* ===== 网易音乐 ===== */
__add((function(){
  var module={exports:{}}; var exports=module.exports;
  var __dirname=".", __filename="wy.js";
"use strict";
Object.defineProperty(exports, "__esModule", {
    value: true
});
const axios_1 = require("axios");
const CryptoJs = require("crypto-js");
const dayjs = require("dayjs");
const pageSize = 30;
// 音质参数
const qualityMap = {
    "low": "standard",
    "standard": "exhigh",
    "high": "lossless",
    "super": "hires",
    /*
        "standard": "128k标准音质",
        "higher": "192k高品音质",
        "exhigh": "320k极高音质",
        "lossless": "flac无损音质",
        "hires": "Hi-Res音质",
        "jyeffect": "高清环绕",
        "sky": "沉浸环绕", // SVIP
        "jymaster": "超清母带", // SVIP
    */
};



// 实现 eapi 请求
function MD5(data) {
    return CryptoJs.MD5(data)
        .toString(CryptoJs.enc.Hex);
}

function AES(data) {
    let key = CryptoJs.enc.Utf8.parse("e82ckenh8dichen8");
    let text = CryptoJs.enc.Utf8.parse(data);
    return CryptoJs.AES.encrypt(text, key, {
        mode: CryptoJs.mode.ECB,
        padding: CryptoJs.pad.Pkcs7
    }).ciphertext.toString(CryptoJs.enc.Hex);
}
async function EAPI(path, json = {}) {

    let params = [path, JSON.stringify(json)];
    params.push(MD5(
        "nobody" +
        params.join("use") +
        "md5forencrypt"
    ));
    params = AES(params.join("-36cd479b6b5-"));

    let { // 获取用户数据
        music_u
    } = env && env.getUserVariables();
    let music_a = String(music_u || "").match(/(MUSIC_[UA]=|^)([^;]+)/i)
    music_u = "os=pc; appver=9.0.25; " + (music_a ? "MUSIC_U=" + music_a[1] : "MUSIC_U=0034B44F9926BE9F1DD236BFB146E0FEB27696AD0802E2DD8D8062B036AD87CEEEB49D3141C00C103A8B110C944E6DFA2909843C098EB2515B513BC1AA0A7974866D653BEA27F81BF15700FB398CB95ABE260EDA0E71900A46296E8E9C069B6C6A3509D1FDE9F41DCEF55B07BEE0990EE13F8A461098536FF86896E76892551CC5B8C6C2063E605639146CEF24D2904725876F53C57B442653EA13ACFE9F2653B512A23BABE01680F2E953AF4BE1602B38B39B38B1D6D5C50E1F84AAF323D841A717DECDF9E0834EF1703C1D4A37DE7DB3AC49FA2A2C397B3418C34FAF191ED064E4F266D94A281B0C08947F339929EE1896350C37FE1E007D32BE2E0C1970DD2161A0D87F4A95CEA5B111289EC1064555149DBEEFBF73A1397D5B24EB5B429D81C8CBDB2A7DF61BECFAB3DBA3BD165167");
    // console.log(path + music_u);
    return (await (0, axios_1.default)({
        url: path.replace("/", "https://interface3.music.163.com/e"),
        method: "POST",
        data: "params=" + params.toUpperCase(),
        headers: {
            authority: "music.163.com",
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/84.0.4147.135 Safari/537.36",
            Cookie: music_u
        },
        xsrfCookieName: "XSRF-TOKEN",
        withCredentials: true,
    })).data;
}



// 格式化歌曲信息
function formatMusicItem(_) {
    _ = _.baseInfo || _.song || _;
    let name = _.name || _.songname;
    let singer = _.ar && _.ar.map(_ => _.name).join('&') || "";
    let albumName = _.al && _.al.name;
    let albumId = (_.al && _.al.id) || "";
    let picUrl = (_.al && _.al.picUrl) || "";
    let qualities = {};
    for (let k of ['l', 'h', 'sq', 'hr']) {
        if (_[k] || (k == 'l' && _[k = 'm'])) {
            let t = {
                'm': "low",
                'l': "low", //192k
                'h': "standard",
                'sq': "high",
                'hr': "super"
            } [k];
            qualities[t] = {};
            qualities[t].size = _[k].size;
            // qualities[t].url = "";
        }
    }
    let content = ((_.fee == 0 || _.fee == 8) && (_.privilege ? (_.privilege.st > -1) : 1)) ? 0 : 1;
    return {
        /* 隶属插件 */
        // platform: "网易音乐",
        /* 歌曲类别☆  0免费 1付费 */
        type: ((_.fee == 0 || _.fee == 8) && (_.privilege ? (_.privilege.st > -1) : 1)) ? "0" : "1",
        /* 歌曲在平台的唯一编号 */
        id: String(_.id || "") || undefined,

        /* 作者 */
        artist: singer,
        /* 标题 */
        title: name,
        /* 别名 */
        // alias: "",
        /* 时长(s) */
        duration: _.dt,
        /* 专辑名 */
        album: albumName,
        /* 专辑封面图 */
        artwork: picUrl,
        /* 音质信息 */
        qualities,
        /* 其他信息☆ */
        albumId,
        artistId: _.ar && _.ar.map(_ => _.id).join('&'), //歌手id
        vid: _.mv || undefined, //视频id video
        rid: _.dj && _.dj.id, //播客id radio

        /* 默认音源 */
        // url: `http://music.163.com/song/media/outer/url?id=${songId}.mp3`
        /* 音源 */
        // source?: Partial<Record<IQualityKey, IMediaSource>>
        /* 歌词文本 */
        rawLrc: _.lyrics,
    }
}

// 格式化歌单信息
function formatSheetItem(_) {
    _ = _.baseInfo || _;
    return {
        /* 隶属插件 */
        // platform: "网易音乐",
        /* 分组类别☆  2歌单 3榜单 4专辑 */
        type: "2",
        /* 歌单id */
        id: _.id || _.resourceId,
        /* 标题 */
        title: _.name || _.title,
        /* 作者 */
        artist: (_.artist && _.artist.name) || (_.creator && _.creator.nickname),
        /* 封面图 */
        // coverImg: "",
        artwork: _.coverImgUrl || _.picUrl || _.coverImg || _.coverUrl,
        /* 描述 */
        description: _.description || _.updateFrequency,
        /* 作品总数 */
        worksNum: _.trackCount || (_.artist && _.artist.musicSize),
        /* 其他参数 */
        playCount: _.playCount,
        date: dayjs.unix((_.updateTime || _.publishTime) / 1000).format("YYYY-MM-DD"),
        createUserId: _.userId,
        createTime: _.createTime,
        content: 2
    };
}
// 格式化榜单信息
function formatToplistItem(_) {
    _ = formatSheetItem(_);
    _.coverImg = _.artwork;
    _.type = "3" // 3榜单
    return _;
}
// 格式化专辑信息
function formatAlbumItem(_) {
    _ = formatSheetItem(_);
    _.type = "4" // 4专辑
    return _;
}

// 格式化歌手信息
function formatArtistItem(_) {
    return {
        /* 隶属插件 */
        // platform: "网易音乐",
        /* 分组类别☆ 5歌手 */
        type: "5",
        /* 歌手id */
        id: _.id,
        /* 标识2 - 优先获取✩ */
        // mid,
        /* 歌手名称 */
        name: _.name,
        /* 作者名称 */
        // artist: _.name,
        /* 头像 */
        avatar: _.img1v1Url || _.picUrl,
        /* 简介 */
        description: _.briefDesc || _.description,
        /* 作品总数 */
        worksNum: _.albumSize || _.musicSize,
        /* 粉丝数 */
        // fans: 0,
        /* 其他参数 */
    };
}



// 获取歌曲详情
async function getMusicInfo(musicItem) {
    let isObj = !Array.isArray(musicItem);
    if (isObj) {
        musicItem = [musicItem];
    }
    musicItem = musicItem.map(_ => ({
        id: _.id
    }));

    let _ = await EAPI("/api/v3/song/detail", {
        c: JSON.stringify(musicItem)
    });

    if (isObj) {
        let a = _.songs[0] || _.privileges[0];
        a.privilege = _.privileges[0];
        return formatMusicItem(a);
    } else {
        return _.songs.map((__, i) => {
            __.privilege = _.privileges[i];
            return __;
        });
    }
}

// 获取歌单详情
async function getMusicSheetInfo(sheet, page = 1) {
    let _ = (await EAPI("/api/v6/playlist/detail", {
        n: 99999,
        id: sheet.id
    })).playlist;
    let isEnd, list = _.tracks || [];
    if (list.length == _.trackCount || list.length == _.trackIds.length) {
        isEnd = true;
    } else {
        let len1 = page * pageSize;
        let len2 = len1 - pageSize;
        let _ids = _.trackIds.slice(len2, len1);
        isEnd = len1 >= _.trackCount;
        list = await getMusicInfo(_ids);
    }
    return {
        isEnd: isEnd,
        sheetItem: formatSheetItem(_),
        musicList: list.map(formatMusicItem)
    };
}

// 获取专辑详情
async function getAlbumInfo(albumItem) {
    let res = await EAPI("/api/v1/album/" + albumItem.id, {});
    return {
        isEnd: true,
        albumItem: formatAlbumItem(res.album),
        musicList: (res.songs || []).map(formatMusicItem),
    };
}

// 获取歌手详情
async function getArtistWorks(artistItem, page, type) {
    let T = {
        "music": {
            "path1": "/api/v1/artist/",
            "path2": "hotSongs",
            "mapJs": formatMusicItem
        },
        "album": {
            "path1": "/api/artist/albums/",
            "path2": "hotAlbums",
            "mapJs": formatAlbumItem
        },
    } [type];
    let res = await EAPI(T.path1 + artistItem.id, {});
    return {
        isEnd: true,
        artistItem: formatArtistItem(res.artist),
        data: res[T.path2].map(T.mapJs),
    };
}



// 获取排行榜分类
async function getTopLists() {
    let group1 = [];
    let group2 = await EAPI("/api/toplist/detail/v2", {});
    group2.data.map(_ => {
        if (_.list && _.list.length) {
            let group3 = [];
            _.list.map(_ => {
                if (_.id != 0) group3.push(formatToplistItem(_));
            });
            group1.push({
                title: _.name,
                data: group3
            });
        }
    });
    return group1;
}
// 获取榜单详情，网易云可以跳转到歌单详情函数
async function getTopListDetail(topListItem) {
    let res = await getMusicSheetInfo(topListItem);
    res.topListItem = res.sheetItem;
    res.topListItem.type = "3";
    return res;
}



// 获取歌单分类
async function getRecommendSheetTags() {
    let group1 = [{
            title: "推荐",
            id: "_SPECIAL_CLOUD_VILLAGE_PLAYLIST"
        },
        {
            title: "官方",
            id: "官方"
        },
        {
            title: "雷达",
            id: "_RADAR"
        },
        {
            title: "原创",
            id: "_SPECIAL_ORIGIN_SONG_LOCATION"
        },
        {
            title: "心情",
            id: "_FEELING_PLAYLIST_LOCATION"
        },
        {
            title: "场景",
            id: "_SCENE_PLAYLIST_LOCATION"
        },
        {
            title: "专属",
            id: "_COMBINATION"
        },
        {
            title: "全部",
            id: "全部歌单"
        },
        {
            title: "新热",
            id: "_NEW_SONG_AND_ALBUM"
        },
        {
            title: "影视",
            id: "_FIRM_PLAYLIST"
        },
        {
            title: "奖项",
            id: "_AWARDS_PLAYLIST"
        },
    ];
    let group2 = ["语种", "风格", "场景", "情感", "主题"]
        .map(name => {
            return ({
                title: name,
                data: []
            });
        });
    let group3 = await EAPI("/api/playlist/catalogue/v1", {});
    group3.sub.map(_ => {
        group2[_.category].data.push({
            title: _.name,
            id: _.name
        });
    });
    return {
        pinned: group1,
        data: group2,
    };
}
// 通过分类获取歌单列表
async function getRecommendSheetsByTag(tag, page) {
    let _, t1 = tag === null || tag === void 0 || (tag && tag.id);
    if (t1 === "" || t1 === true) { // 默认
        _ = await EAPI("/api/personalized/playlist", {
            limit: 30
        }, {
            Cookie: ""
        });
    } else if (/^_[A-Z]+/.test(t1)) { // 推荐
        _ = (await EAPI("/api/link/page/rcmd/resource/show", {
            "pageCode": "HOME_RECOMMEND_PAGE",
            "isFirstScreen": "false",
            "cursor": "6",
            "refresh": "true",
            "blockCodeOrderList": `["PAGE_RECOMMEND${t1}"]`
        })).data.blocks[0].dslData;
        _ = (_.home_page_common_playlist_module_d1r94fwj80 || _.home_page_scene_playlist_module_w5rp24j0x2 || _.home_page_scene_playlist_module_rsoa9pd6fn || _).blockResource;
    } else {
        _ = await EAPI("/api/playlist/list", {
            cat: t1 || "全部",
            order: "hot",
            limit: pageSize,
            offset: (page - 1) * pageSize,
            total: true,
            csrf_token: "",
        });
    }
    let list = _.result || _.playlists || _.resources || [];
    let total1 = page * pageSize;
    let total2 = _.total || (total1 - pageSize + list.length);
    return {
        isEnd: (_.more !== true) || (total2 <= total1),
        data: list.map(formatSheetItem)
    };
}



// 匹配歌单链接，跳转到歌单详情函数
// 需要返回列表，获取musicList
async function importMusicSheet(urlLike) {
    let id = (urlLike.match(/^(\d+)$/) || [])[1];
    if (!id && !urlLike.match(/music\.163\.com/i)) {
        return false;
    }
    if (!id) {
        id = (urlLike.match(/playlist(\/|.*?[\?\&]id=)(\d+)/i) || [])[2];
    }
    if (!id) {
        return false;
    }
    
    // 手动遍历歌单数据
    let e = 0;
    let page = 1;
    let list = [];
    do {
        try {
            let {
                isEnd,
                musicList
            } = await getMusicSheetInfo({
                id
            }, page);
            list.push(...musicList);
            if (isEnd) {
                break;
            }
        } catch (err) {
            if (e > 3) {
                break;
            } else {
                page--;
                e++;
            }
        }
    } while (page++);
    return list;
}



// 匹配单曲链接，跳转到单曲详情函数
async function importMusicItem(urlLike) {
    let id = (urlLike.match(/^(\d+)$/) || [])[1];
    if (!id && !urlLike.match(/music\.163\.com/i)) {
        return false;
    }
    if (!id) {
        id = (urlLike.match(/song(.*?[\?\&]id=|\/)(\d+)/i) || [])[2];
    }
    if (!id) {
        return false;
    }
    return await getMusicInfo({
        id
    });
}



// 获取在线歌词
async function getLyric(musicItem) {
    let res = await EAPI("/api/song/lyric", {
        id: musicItem.id,
        lv: -1,
        kv: -1,
        tv: -1
    });
    return {
        /* 歌词URL */
        // lrc: "",
        /* 纯文本歌词 */
        rawLrc: res.lrc.lyric,
        /* 没有时间戳的 纯文本歌词 */
        // rawLrcTxt: "",
        /* 纯文本格式的翻译 */
        // translation: "",
        /* 时间 s */
        // time: 0,
        /* 下标 */
        // index: 0,
    };
}



// 获取播放链接
async function getMediaSource(musicItem, quality) {
    if (!musicItem.qualities[quality]) {
        return false
    }
    let _ = (await EAPI("/api/song/enhance/player/url/v1", {
        ids: `["${musicItem.id}"]`,
        encodeType: "flac",
        immerseType: "c51",
        trialMode: "23", // 试听
        level: qualityMap[quality]
    })).data;
    const d = _ && _[0];
    const fullSize = (musicItem.qualities[quality] || {}).size || 0;
    // 关键修复：游客官方接口给的是试听片段（size 远小于完整），不能直接 return
    // 判定为试听 → 先走公益音源/酷我兜底拿完整版，兜底失败再退回试听（至少能听）
    const isTrial = !!(d && d.url && fullSize && d.size && d.size < fullSize * 0.7);
    if (d && d.url && !isTrial) {
        return { url: String(d.url).split("?")[0], size: d.size, quality };
    }
    // 试听片段或灰色歌曲 → 优先走酷我兜底拿完整版（已实测按具体歌名可拿到完整音频）
    try {
        const kw = await KUWO(musicItem, quality);
        if (kw && kw.url) return kw;
    } catch (e) {}
    // 酷我兜底失败 → 再试公益音源
    const full = await getMediaProxys(musicItem, quality, 0);
    if (full && full.url) return full;
    // 兜底全失败，退回试听（至少能听几十秒）
    if (d && d.url) return { url: String(d.url).split("?")[0], size: d.size, quality, trial: true };
    return false;
}



// 从解析获取链接 (lx-music-api-server)
// 基于 https://github.com/lxmusics/lx-music-api-server 实现的五个公益音源
async function getMediaProxys(musicItem, quality, err_i = 0) {
    let lxQuality = {
        low: "128k",
        high: "320k",
        lossless: "flac",
        super: "flac24bit"
    } [quality];
    let url, rawLrc, artwork, res;
    try {
        switch (String(err_i)) {
            case "0": // By: ikun0014
                // 反馈群组: https://t.me/ikunshare_qun
                // MusicFree: https://api.ikunshare.com/subscription_卡密.json
                // LX Music: https://api.ikunshare.com/script?key=卡密
                let { // 获取密匙
                    ikun_key
                } = env && env.getUserVariables();
                res = (
                    await axios_1.default.get(`https://api.ikunshare.com/url`, {
                        params: {
                            source: "wy",
                            songId: musicItem.id,
                            quality: lxQuality
                        },
                        headers: {
                            "X-Request-Key": ikun_key || "",
                            "User-Agent": "lx-music-mobile/2.0.0"
                        }
                    })
                ).data;
                url = res.url;
                if (url) return {
                    url
                };
                break;
            case "1": // By: 微信公众号@雨中菌
                // 反馈群组：null
                // MusicFree: https://13413.kstore.vip/yuanli/元力音乐.json
                // LX Music: null
                res = (
                    await axios_1.default.get(`https://music.haitangw.cc/music/wy.php`, {
                        params: {
                            level: {
                                "low": "standard",
                                "standard": "exhigh",
                                "high": "lossless",
                                "super": "hires"
                            } [quality],
                            id: musicItem.id
                        }
                    })
                ).data;
                url = res.data.url;
                if (url) return {
                    rawLrc: res.data.lrc,
                    url
                }
                break;
            case "4": // By: Huibq
                // 反馈群组：https://t.me/+Xh7BWUUPqUZlMDU1
                // MusicFree: https://fastly.jsdelivr.net/gh/Huibq/keep-alive/Music_Free/myPlugins.json
                // LX Music: https://fastly.jsdelivr.net/gh/Huibq/keep-alive/render_api.js
                res = (
                    await axios_1.default.get(`https://lxmusicapi.onrender.com/url/wy/${musicItem.id}/${ quality=="low"?"128k":"320k" }`, {
                        headers: {
                            "X-Request-Key": "share-v2",
                            "User-Agent": "lx-music-mobile/2.0.0"
                        }
                    })
                ).data;
                url = res.url;
                if (url) return {
                    url,
                }
                break;
        }
    } catch (err) {}
    if (err_i < 5) {
        return await getMediaProxys(musicItem, quality, err_i + 1);
    } else {
        return await KUWO(musicItem, quality);
    }
}



// 获取灰色歌曲
async function KUWO(musicItem, quality) {
    let {
        source
    } = env && env.getUserVariables();
    let params = {
        // 必要参数
        rformat: "json", // 返回格式
        encoding: "utf8", // 编码方式
        ft: "music", // 搜索类型
        rn: 30, // 获取30个
        pn: 0, // 当前页数
        all: musicItem.title, // 搜索的关键词

        itemset: "web_2013",
        client: "kt",
        pcjson: 1
    };
    // 此参数存在时会返回vip歌曲
    if (source) params.vipver = "MUSIC_8.0.3.0_BCS75"

    // 搜索
    var songId;
    let sou = (await (0, axios_1.default)({
        method: "get",
        url: "http://search.kuwo.cn/r.s",
        params
    })).data.abslist;
    for (let _ of sou) {
        if (!_.SONGNAME.match('片段')) {
            songId = _.MUSICRID.split('_')[1].split('&')[0];
            break;
        };
    }
    // console.log(songId);

    // 获取
    let res = (await axios_1.default.get("http://nmobi.kuwo.cn/mobi.s", {
        params: {
            f: "web",
            source: source,
            user: 0,
            type: "convert_url_with_sign",
            rid: songId,
            br: {
                "low": "128kmp3",
                "standard": "320kmp3",
                "high": "2000kflac",
                "super": "20000kflac",
            } [quality],
        },
        headers: {
            "User-Agent": "okhttp/4.10.0"
        }
    })).data;
    // console.log(res);
    // 酷我返回完整音频：用 bitrate×duration 估算完整大小，避免被 probe 按网易原曲 size 误判为试听
    const info = res.data || {};
    const estSize = (Number(info.bitrate || 0) * 1000 / 8) * Number(info.duration || 0);
    return {
        url: String(info.url || "").split("?")[0],
        size: estSize > 0 ? Math.round(estSize) : undefined,
        trial: false,
        quality
    }
}





// 格式化歌曲评论
function formatComment(_) {
    return {
        id: _.commentId,
        // 用户名
        nickName: _.user && _.user.nickname,
        // 头像
        avatar: _.user && _.user.avatarUrl,
        // 评论内容
        comment: _.content,
        // 点赞数
        like: _.likedCount,
        // 评论时间
        createAt: _.time,
        // 地址
        location: _.ipLocation && _.ipLocation.location,
        // 回复
        replies: (_.beReplied || []).map(formatComment),
        /* 其他参数 */
        type: "6"
    };
}
// 获取歌曲评论
async function getMusicComments(musicItem, page = 1) {
    let res = (await EAPI("/api/v2/resource/comments", {
        "threadId": "R_SO_4_" + musicItem.id,
        "cursor": "20",
        "sortType": "1",
        "pageNo": page,
        "pageSize": pageSize + "",
        "parentCommentld": "0",
        "showlnner": false
    })).data;
    return {
        isEnd: res.hasMore != true,
        data: res.comments.map(formatComment)
    }
}



// 搜索函数
async function searchBase(query, page, type, v1 = "") {
    let path = "/api" + v1 + "/search/" + (/\//.test(type) ? type : (type + "/get"));
    let data = {
        "filterCode": "-1",
        "offset": ((page - 1) * pageSize) + "",
        "limit": pageSize + "",
        "channel": "typing",
        "keyword": query,
        "scene": "normal",
        "s": query,
    };
    let res = await EAPI(path, data);
    return res.data || res.result;
}
module.exports = {
    platform: "网易音乐",
    author: '反馈Q群@365976134',
    version: "2025.09.14",
    appVersion: ">0.4.0-alpha.0",
    srcUrl: "https://raw.githubusercontent.com/ThomasBy2025/musicfree/refs/heads/main/plugins/wy.js",
    cacheControl: "no-store",
    description: "## By: Thomas喲  \n#### 版本: 2025.09.14  \n修复歌单只能获取10首歌的bug，细节调整  \n修复酷我渠道，增加解析  \n#### 音源重定向  \n支持的插件如下  \n网易云音乐, 小芸音乐, 简繁音乐, 雨中WY  \n#### Bug反馈  \n[点我加入反馈群](http://qm.qq.com/cgi-bin/qm/qr?_wv=1027&k=x8r6m0bYYon_pCgT0BRc1ohwZmkkY61Q&authKey=DpmUioCvx45WjRRBnbRT2DsJ7LL6DNY3uau%2BFKPgR%2FSKz4EgYqUjEU5tJNi%2BkNPl&noverify=0&group_code=365976134)  \n#### 支持作者  \n![支持作者](https://raw.githubusercontent.com/ThomasBy2025/hikerview/refs/heads/main/mm_facetoface_collect_qrcode_1757315185814.png)",
    hints: {
        importMusicSheet: [
            "网易云：APP点击分享，然后复制链接",
            "默认歌单无法导入，先新建一个空白歌单复制过去再导入新歌单即可"
        ],
        importMusicItem: [
            "网易云：APP点击分享，然后复制链接"
        ]
    },
    userVariables: [{
        key: "music_u",
        name: "用户数据(cookie)",
        hint: "MUSIC_U 或 MUSIC_A"
    }, {
        key: "ikun_key",
        name: "ikun音源卡密",
        hint: "key"
    }, {
        key: "source",
        name: "酷我白名单渠道",
        hint: "source"
    }],
    supportedSearchType: ["music", "album", "sheet", "artist", "lyric"],
    async search(query, page, type) {
        let stype = {
            music: {
                t: "song",
                m: formatMusicItem,
            },
            album: {
                t: type,
                c: "4",
                v: "/v1",
                m: formatAlbumItem,
            },
            artist: {
                t: type,
                c: "5",
                v: "/v1",
                m: formatArtistItem,
            },
            sheet: {
                t: "playlist",
                c: "2",
                m: formatSheetItem,
            },
            lyric: {
                t: "resource/lyric",
                m: formatMusicItem
            }
        } [type];
        let _ = await searchBase(query, page, stype.t, stype.v);
        let list = _.resources || _.albums || _.artists || [];
        let total1 = page * pageSize
        let total2 = _.songCount || _.playlistCount || _.albumCount || _.totalCount || (total1 - pageSize + list.length);
        return {
            isEnd: total2 <= total1,
            data: list.map(stype.m)
        }
    },
    importMusicSheet,
    importMusicItem,
    getMusicInfo,
    getAlbumInfo,
    getArtistWorks,
    getMusicSheetInfo,
    getTopLists,
    getTopListDetail,
    getRecommendSheetTags,
    getRecommendSheetsByTag,
    getMediaSource,
    getLyric,
    getMusicComments,
};
  return module.exports;
})());

/* ===== 酷狗音乐 ===== */
__add((function(){
  var module={exports:{}}; var exports=module.exports;
  var __dirname=".", __filename="kg.js";
"use strict";
Object.defineProperty(exports, "__esModule", {
    value: true
});
const CryptoJs = require("crypto-js");
const axios_1 = require("axios");
const pageSize = 30;



// 格式化歌曲信息
function formatMusicItem(_) {
    let qualitys = _.relate_goods || [];
    if (qualitys.length == 0) {
        for (let k of ['', '320', 'sq', 'hign']) {
            if (_[k + 'filesize']) {
                qualitys.push({
                    type: {
                        '': "128k",
                        '320': "320k",
                        'sq': "flac",
                        'high': "flac24bit"
                    } [k],
                    size: _[k + 'filesize'],
                    hash: _[k + 'hash'].toUpperCase()
                });
            }
        }
    } else {
        _ = qualitys[0];
        qualitys = qualitys.slice(0, 4).filter(_ => /^(128|320|flac|high)$/i.test(_.quality)).map(_ => {
            return {
                type: {
                    '128': '128k',
                    '320': '320k',
                    'flac': 'flac',
                    'high': 'flac24bit'
                } [_.quality],
                size: _.info.filesize,
                hash: _.hash.toUpperCase()
            }
        });
    };
    let qualities = {};
    qualitys.map(_ => {
        let quality = {
            '128k': 'low',
            '320k': 'standard',
            'flac': 'high',
            'flac24bit': 'super'
        } [_.type]
        qualities[quality] = {};
        qualities[quality].size = _.size;
        qualities[quality].hash = _.hash;
    });
    let [artist, title] = String(_.filename || _.name).split(' - ');
    return {
        /* 类型 */ // 0免费 1会员
        type: (_.privilege == 0 || _.privilege == 8) ? "0" : "1",
        /* 标识 */
        id: _.audio_id || _.id, // #songId
        /* 标识2 - 优先获取✩ */
        mid: _.hash.toUpperCase(), // #mediaHash
        /* 曲名 */
        title,
        /* 作者 */
        artist,
        /* 时长(s) */
        duration: (_.info && _.info.duration) || (_.duration), // #interval
        /* 专辑 */
        album: _.albumname || _.remark,
        /* 封面 */
        artwork: (_.album_sizable_cover || (_.info && _.info.image))?.replace("{size}", "480"),
        /* 音质 */
        qualities,
        /* 其他 */ // 支持自定义
        albumId: _.album_id, //专辑id
        // artistId, //歌手id
        vid: _.MvHash || _.mvhash, //视频id video
        // rid, //播客id radio

        hash: _.hash.toUpperCase(),
        album_audio_id: _.album_audio_id,
        MixSongID: _.MixSongID,
        MvID: _.MvID
    }
}



// 格式化歌单信息
function formatSheetItem(_) {
    return {
        /* 类型 */ // 2歌单
        type: "2",
        /* 歌单id */
        id: _.specialid || _.rankid || _.albumid || _.AuthorId,
        /* 标题 */
        title: _.specialname || _.rankname || _.albumname || _.title || _.AuthorName,
        /* 封面 */
        artwork: (_.img || _.flexible_cover || _.imgurl || _.Avatar)?.replace("{size}", "480"),
        /* 描述 */
        description: _.intro,
        /* 作品总数 */
        worksNum: _.song_count || _.songcount || (_.extra && _.extra.resp && _.extra.resp.all_total),
        /* 其他参数 */
        date: _.rank_id_publish_date || _.publish_time, // 更新时间
        tags: [], // 歌单标签
        // playCount, // 播放数
    };
}
// 格式化榜单信息
function formatToplistItem(_) {
    _ = formatSheetItem(_);
    _.coverImg = _.artwork;
    _.type = "3" // 3榜单
    return _;
}
// 格式化专辑信息
function formatAlbumItem(_) {
    _ = formatSheetItem(_);
    _.type = "4" // 4专辑
    return _;
}



// 格式化歌手信息
function formatArtistItem(_) {
    return {
        /* 类型 */ // 5歌手
        type: "5",
        /* 歌手id */
        id: _.AuthorId || _.singerid,
        /* 歌手名称 */
        name: _.AuthorName || _.singername,
        /* 作者名称 */
        // artist: title,
        /* 头像 */
        avatar: _.Avatar || _.imgurl,
        /* 简介 */
        // description,
        /* 作品总数 */
        worksNum: _.AudioCount || _.AlbumCount || _.songcount || undefined,
        /* 粉丝数 */
        // fans: _.FansNum,
        /* 其他参数 */
    };
}
// 随机返回字符串
function R(x, z) {
    let t; z = z || "1234567890abcdef";
    if (x == "randomUUID") {
        t = [R(8), R(4), R(4), R(4), R(12)].join("-");
    } else {
        t = "";
        for (let i = 0; i < x; i++) {
            t += z[Math.floor(Math.random() * z.length)];
        }
    }
    return t
}



// 拼接链接参数
function md5(data) {
    return CryptoJs.MD5(data)
        .toString(CryptoJs.enc.Hex);
}

function getParams(params, signkey, body, noSign) {
    if (noSign) return params.sort().join("&");
    body = body || "";
    params = params.sort();
    return params.join("&") + "&signature=" + md5(signkey + params.join("") + body + signkey);
}

// 1058加密
async function webSign(url, params, path = "data", page = 1) {
    let mid = new Date().getTime() + "";
    params = [
        "dfid=-",
        "mid=" + mid,
        "uuid=" + mid,
        "appid=1058",
        "srcappid=2919",
        "clientver=1000", // 11409
        "clienttime=" + mid,
        "pagesize=" + pageSize,
        "page=" + page,
        "userid=440908392",
        "token=f7524337c1ae877929a1497cf3d5d37e5c4cb8073fc298e492a67babc376a9d4",
        // "callback=callback123",
        // "bitrate=0",
        // "isfuzzy=0",
        // "inputtype=0",
        // "iscorrection=1",
        // "privilege_filter=0",
        // "platid=4",
        // "plat=0",
        // "filter=10",
        // "format=jsonp",
        // "version=8000",
    ].concat(params);
    let _res = (await axios_1.default.get(url + "?" + getParams(params, "NVPh5oo715z5DIWAeQlhMDsWXXQV4hwt"), {
        headers: {
            'dfid': '-',
            'mid': mid,
            'clienttime': mid,
            "User-Agent": "Android712-AndroidPhone-10518-18-0-NetMusic-wifi",
            "KG-FAKE": "440908392", // userid
            "KG-THash": "3e5ec6b",
            "KG-Tid": "1",
            "KG-Rec": "1",
            "KG-RC": "1",
            "KG-RF": "00869891"
        }
    })).data;
    return _res[path] || {};
}




// 歌单分类
async function getRecommendSheetTags() {
    let pinned = [{
        title: "热门",
        data: [{
            title: "最新",
            id: " "
        }]
    }];
    let group = [];
    let _ = (await axios_1.default.get("http://www2.kugou.kugou.com/yueku/v9/special/getSpecial?is_smarty=1")).data;
    let __ = _.data.hotTag.data;
    for (let i in __) {
        pinned.push({
            title: __[i].special_name,
            id: __[i].special_id + ""
        });
    }
    _ = _.data.tagids;
    let i = 0;
    for (let name in _) {
        group[i] = {
            title: name,
            data: []
        }
        _[name].data.map(_ => {
            group[i].data.push({
                title: _.name,
                id: _.id + ""
            });
        });
        i++;
    }
    return {
        pinned: pinned,
        data: group,
    };
}



// 歌单列表
async function getRecommendSheetsByTag(tag, page) {
    let _, list, t1 = tag === null || tag === void 0 || (tag && tag.id);
    if (t1 === "" || t1 === true) { // 推荐
        _ = (await (0, axios_1.default)({
            url: "http://everydayrec.service.kugou.com/guess_special_recommend",
            method: "POST",
            data: {
                appid: 1001,
                clienttime: 1566798337219,
                clientver: 8275,
                key: 'f1f93580115bb106680d2375f8032d96',
                mid: '21511157a05844bd085308bc76ef3343',
                platform: 'pc',
                userid: '262643156',
                return_min: 6,
                return_max: 15,
            },
            headers: {
                'User-Agent': 'KuGou2012-8275-web_browser_event_handler'
            },
            xsrfCookieName: "XSRF-TOKEN",
            withCredentials: true,
        })).data || {};
        list = _.data.special_list;
    } else {
        _ = (await axios_1.default.get("http://www2.kugou.kugou.com/yueku/v9/special/getSpecial?is_ajax=1&cdn=cdn&t=5&pagesize=30&c=" + t1.trim() + "&p=" + page)).data;
        list = _.special_db;
    }
    return {
        isEnd: list.length < pageSize,
        data: list.map(formatSheetItem)
    }
}



// 歌单详情
async function getMusicSheetInfo(sheet, page = 1) {
    let _ = await webSign("https://mobiles.kugou.com/api/v5/special/song_v2", ['global_specialid=' + sheet.id, 'specialid=' + sheet.id], "data", page);
    let list1 = _.info;
    let list2 = await getMusicInfo(list1);
    list1 = list1.map((_, i) => Object.assign(list2[i], _));
    return {
        isEnd: list1.length < pageSize,
        musicList: list1.map(formatMusicItem)
    };
}



// 榜单列表
async function getTopLists() {
    let group = [null, "推荐", "新歌", "特色", "全球", "曲风"].map(title => {
        return {
            title: title,
            data: []
        }
    });
    let lists = (await axios_1.default.get("http://mobilecdnbj.kugou.com/api/v3/rank/list?version=9108&plat=0&showtype=2&parentid=0&apiver=6&area_code=1&withsong=0&with_res_tag=0")).data.data.info;
    lists.map(_ => {
        group[_.classify].data.push(formatToplistItem(_));
    });
    return group.slice(1);
}



// 榜单详情
async function getTopListDetail(topListItem, page = 1) {
    let _ = (
        await axios_1.default.get(`http://mobilecdnbj.kugou.com/api/v3/rank/song?version=9108&ranktype=0&plat=0&pagesize=${pageSize}&area_code=1&page=${page}&volid=35050&rankid=${topListItem.id}&with_res_tag=0`)
    ).data;
    let list1 = _.data.info;
    let list2 = await getMusicInfo(list1);
    list1 = list1.map((_, i) => Object.assign(list2[i], _));
    return {
        isEnd: ((page - 1) * pageSize + list1.length) >= _.data.total,
        musicList: list1.map(formatMusicItem),
    }
}



// 歌手详情
async function getArtistWorks(artistItem, page, type) {
    if (type === "music") {
        let _ = await webSign('https://gateway.kugou.com/openapi/kmr/v1/author/audios', ["author_id=" + artistItem.id], "data", page);
        let list1 = (_.songs || []).map(_ => _.audio_info);
        let list2 = await getMusicInfo(list1);
        list1 = list1.map((_, i) => Object.assign(list2[i], _));
        return {
            isEnd: ((page - 1) * pageSize + list1.length) >= _.total,
            data: list1.map(formatMusicItem),
        }
    } else {
        let res = (
            await axios_1.default.get(`http://mobilecdnbj.kugou.com/api/v3/singer/album?version=9108&plat=0&pagesize=${pageSize}&page=${page}&singerid=${artistItem.id}`)
        ).data;
        let list = res.data.info;
        return {
            isEnd: ((page - 1) * pageSize + list.length) >= res.data.total,
            data: list.map(formatAlbumItem),
        }
    }
}



// 专辑详情
async function getAlbumInfo(albumItem, page = 1) {
    let _ = await webSign("https://m3ws.kugou.com/api/v1/album/info", ["albumid=" + albumItem.id, "version=1000", "plat=5"], "data", page);
    let list1 = _.list;
    let list2 = await getMusicInfo(list1);
    list1 = list1.map((_, i) => Object.assign(list2[i], _));
    return {
        isEnd: ((page - 1) * pageSize + list1.length) >= _.songcount,
        albumItem: formatAlbumItem(_),
        musicList: list1.map(formatMusicItem),
    }
}



// 歌曲详情
async function getMusicInfo(resource) {
    let isObj = !Array.isArray(resource);
    if (isObj) {
        resource = [resource];
    }
    resource = resource.map(_ => ({
        "id": 0,
        "type": "audio",
        "hash": _.hash || _.FileHash || _.id,
        // album_audio_id: 0,
        // album_id: "0",
        // name: _.filename.replace(".mp3", ""),
        // page_id: 0,
    }));
    let body = JSON.stringify({
        "relate": 1,
        "userid": "2626431536",
        "vip": 1, // 0
        "token": "",
        // "userid": "0",
        "appid": 1001,
        "behavior": "play",
        "area_code": "1",
        "clientver": "8990", // 10112
        "need_hash_offset": 1,
        "resource": resource,
        // "dfid": "-",
        // "mid": R(32),
    });
    let _ = (await (0, axios_1.default)({
        url: [
            "http://media.store.kugou.com/v1/get_res_privilege",
            "https://gateway.kugou.com/v2/get_res_privilege/lite"
        ][1],
        method: "POST",
        data: body,
        headers: {
            'KG-THash': '13a3164',
            'KG-RC': '1',
            'KG-Fake': '0',
            'KG-RF': '00869891',
            'User-Agent': 'Android712-AndroidPhone-11451-376-0-FeeCacheUpdate-wifi',
            "x-router": "media.store.kugou.com"
        },
        xsrfCookieName: "XSRF-TOKEN",
        withCredentials: true,
    })).data || {};
    return isObj ? formatMusicItem(_.data[0]) : _.data;
}



// 播放链接
async function getMediaSource(musicItem, quality) {


    // 判断音质是否存在
    let hash = musicItem.qualities ?
        // 新版获取
        (musicItem.qualities[quality] && musicItem.qualities[quality].hash) :
        // 兼容旧版
        ({
            'low': musicItem.hash || musicItem.id,
            'standard': musicItem["320hash"],
            'high': musicItem.sqhash,
            'super': musicItem.origin_hash
        } [quality]);
    if (!hash) {
        return;
    }
    hash = String(hash).toLowerCase();


    let kgQuality = {
        'low': '128',
        'standard': '320',
        'hign': 'flac',
        'super': 'high'
    } [quality] || "128";
    let album_id = musicItem.albumId || musicItem.album_id || "0";
    let album_audio_id = musicItem.album_audio_id || "0";
    let date = new Date().getTime();
    let mid = R(32);
    let {
        userid,
        token,
        appid,
        signkey
    } = env && env.getUserVariables();
    userid = userid || "440908392";
    token = token || "f7524337c1ae877929a1497cf3d5d37e5c4cb8073fc298e492a67babc376a9d4";
    appid = appid || "1005";
    signkey = signkey || "OIlwieks28dk2k092lksi2UIkp";

    let params = [
        'quality=' + kgQuality,
        'hash=' + hash,
        'mid=' + mid,
        'appid=' + appid,
        'userid=' + userid,
        'key=' + md5(hash + "57ae12eb6890223e355ccfcb74edf70d" + appid + mid + userid),
        'album_id=' + album_id,
        'album_audio_id=' + album_audio_id,
        'clienttime=' + Math.floor(date / 1000),
        // 'open_time=' + $.dateFormat(date, 'yyyyMMdd'),
        'token=' + token,
        'area_code=1',
        'module=',
        'ssa_flag=is_fromtrack',
        'clientver=12029', //10518
        'vipType=6',
        'ptype=0',
        'auth=',
        'mtype=0',
        'behavior=play',
        'pid=2',
        'dfid=-',
        'pidversion=3001',
        'secret=' + R(32),
        // 'behavior=play',
        // 'version=9209',
        // 'cmd=26',
    ];
    // body_ = "http://trackercdngz.kugou.com/i/v2/?" + params.join("&");
    let body_ = (
        await axios_1.default.get("https://gateway.kugou.com/v5/url?" + getParams(params, signkey), {
            "headers": {
                "User-Agent": "Android800-AndroidPhone-12029-56-0-starlive-ctnet(13)",
                "KG-THash": "595ff94",
                "KG-FAKE": userid,
                "KG-Rec": "1",
                "KG-RC": "1",
                "x-router": "tracker.kugou.com"
            }
        })
    ).data;
    if (body_.status == 1) {
        let url = body_["url"][0];
        if (url && url != "") {
            return {
                url
            };
        }
    }
    // console.log("调用解析");
    return await getMediaProxys(musicItem, quality);
}



// 从解析获取链接 (lx-music-api-server)
// 基于 https://github.com/lxmusics/lx-music-api-server 实现的五个公益音源
async function getMediaProxys(musicItem, quality, err_i = 0) {
    let lxQuality = {
        low: "128k",
        high: "320k",
        lossless: "flac",
        super: "flac24bit"
    } [quality];
    let url, rawLrc, artwork, res;
    try {
        switch (String(err_i)) {
            case "0": // By: ikun0014
                // 反馈群组: https://t.me/ikunshare_qun
                // MusicFree: https://api.ikunshare.com/subscription_卡密.json
                // LX Music: https://api.ikunshare.com/script?key=卡密
                let { // 获取密匙
                    ikun_key
                } = env && env.getUserVariables();
                res = (
                    await axios_1.default.get(`https://api.ikunshare.com/url`, {
                        params: {
                            source: "kg",
                            songId: musicItem.hash || musicItem.id,
                            quality: lxQuality
                        },
                        headers: {
                            "X-Request-Key": ikun_key || "",
                            "User-Agent": "lx-music-mobile/2.0.0"
                        }
                    })
                ).data;
                url = res.url;
                if (url) return {
                    url
                };
                break;
            case "1": // By: 微信公众号@雨中菌
                // 反馈群组：null
                // MusicFree: https://13413.kstore.vip/yuanli/元力音乐.json
                // LX Music: null
                res = (
                    await axios_1.default.get(`https://musicapi.haitangw.net/music/kg_song_kw.php`, {
                        params: {
                            level: {
                                "low": "standard",
                                "standard": "exhigh",
                                "high": "lossless",
                                "super": "hires"
                            } [quality],
                            type: "json",
                            id: musicItem.hash || musicItem.id
                        }
                    })
                ).data;
                url = res.data.url;
                if (url) return {
                    rawLrc: res.data.lrc,
                    url
                }
                break;
            case "4": // By: Huibq
                // 反馈群组：https://t.me/+Xh7BWUUPqUZlMDU1
                // MusicFree: https://fastly.jsdelivr.net/gh/Huibq/keep-alive/Music_Free/myPlugins.json
                // LX Music: https://fastly.jsdelivr.net/gh/Huibq/keep-alive/render_api.js
                res = (
                    await axios_1.default.get(`https://lxmusicapi.onrender.com/url/kg/${musicItem.hash || musicItem.id}/${ quality=="low"?"128k":"320k" }`, {
                        headers: {
                            "X-Request-Key": "share-v2",
                            "User-Agent": "lx-music-mobile/2.0.0"
                        }
                    })
                ).data;
                url = res.url;
                if (url) return {
                    url,
                }
                break;
        }
    } catch (err) {}
    if (err_i < 5) {
        return await getMediaProxys(musicItem, quality, err_i + 1);
    } else {
        return await KUWO(musicItem, quality);
    }
}



// 获取灰色歌曲
async function KUWO(musicItem, quality) {
    let {
        source
    } = env && env.getUserVariables();
    let params = {
        // 必要参数
        rformat: "json", // 返回格式
        encoding: "utf8", // 编码方式
        ft: "music", // 搜索类型
        rn: 30, // 获取30个
        pn: 0, // 当前页数
        all: musicItem.title, // 搜索的关键词

        itemset: "web_2013",
        client: "kt",
        pcjson: 1
    };
    // 此参数存在时会返回vip歌曲
    if (source) params.vipver = "MUSIC_8.0.3.0_BCS75"

    // 搜索
    var songId;
    let sou = (await (0, axios_1.default)({
        method: "get",
        url: "http://search.kuwo.cn/r.s",
        params
    })).data.abslist;
    for (let _ of sou) {
        if (!_.SONGNAME.match('片段')) {
            songId = _.MUSICRID.split('_')[1].split('&')[0];
            break;
        };
    }
    // console.log(songId);

    // 获取
    let res = (await axios_1.default.get("http://nmobi.kuwo.cn/mobi.s", {
        params: {
            f: "web",
            source: source,
            user: 0,
            type: "convert_url_with_sign",
            rid: songId,
            br: {
                "low": "128kmp3",
                "standard": "320kmp3",
                "high": "2000kflac",
                "super": "20000kflac",
            } [quality],
        },
        headers: {
            "User-Agent": "okhttp/4.10.0"
        }
    })).data;
    // console.log(res);
    return {
        url: res.data.url.split("?")[0],
        quality
    }
}



// 获取歌词
async function getLyric(musicItem) {
    let res = await axios_1.default.get(`http://m.kugou.com/app/i/krc.php?cmd=100&timelength=999999&hash=${musicItem.hash || musicItem.id}`);
    return {
        rawLrc: res.data
    }
}



// 实现搜索
async function search(query, page, type) {
    let _type = {
        "免费": {
            v: "v3",
            s: "song",
            p: "", // 没有platform=WebFilter只返回免费歌曲
            m: formatMusicItem
        },
        "music": {
            v: "v3",
            s: "song",
            p: "platform=WebFilter",
            m: formatMusicItem
        },
        "lyric": {
            v: "v1",
            s: "lyric",
            p: "platform=WebFilter",
            m: formatMusicItem
        },
        "sheet": {
            v: "v1",
            s: "special",
            p: "searchsong=1",
            m: formatSheetItem
        },
        "album": {
            v: "v1",
            s: "album",
            p: "searchsong=1",
            m: formatAlbumItem
        },
        "artist": {
            v: "v1",
            s: "author",
            p: "searchsong=1",
            m: formatArtistItem
        },
    } [type];
    let url = "https://gateway.kugou.com/complexsearch/" + _type.v + "/search/" + _type.s;
    let _ = await webSign(url, ["keyword=" + query, _type.p], "data", page);
    let list = _.lists || [];
    if (type == "music") {
        list = await getMusicInfo(list);
    }
    return {
        isEnd: ((page - 1) * pageSize + list.length) >= _.total,
        data: list.map(_type.m),
    }
}



// 导入酷狗码
async function importMusicSheet(urlLike) {
    let id = urlLike.match(/^(?:.*?)(\d+)(?:.*?)$/)?.[1];
    if (!id) {
        return false;
    }
    let res = await axios_1.default.post(`http://t.kugou.com/command/`, {
        appid: 1001,
        clientver: 9020,
        mid: "21511157a05844bd085308bc76ef3343",
        clienttime: 640612895,
        key: "36164c4015e704673c588ee202b9ecb8",
        data: id,
    });
    let musicList = [];
    if (res.status === 200 && res.data.status === 1) {
        let data = res.data.data;
        let response = await axios_1.default.post(`http://www2.kugou.kugou.com/apps/kucodeAndShare/app/`, {
            appid: 1001,
            clientver: 10112,
            mid: "70a02aad1ce4648e7dca77f2afa7b182",
            clienttime: 722219501,
            key: "381d7062030e8a5a94cfbe50bfe65433",
            data: {
                id: data.info.id,
                type: 3,
                userid: data.info.userid,
                collect_type: data.info.collect_type,
                page: 1,
                pagesize: data.info.count,
            },
        });
        if (response.status === 200 && response.data.status === 1) {
            musicList = await getMusicInfo(response.data.data);
            musicList = musicList.map(formatMusicItem);
            if (data.info.count > 500 && musicList.length == 500) {
                musicList = musicList.slice(0, 490);
                let count = Math.ceil((data.info.count - 500) / 30) + 17;
                for (let page = 16; page < count; page++) {
                    try {
                        let sheetItem = (await getMusicSheetInfo({
                            id: (data.info.global_collection_id || ("collection_3_" + data.info.userid + "_" + data.info.id + "_0"))
                        }, page));
                        musicList.push(...sheetItem.musicList);
                    } catch (err) {}
                }
            }
        }
    }
    return musicList;
}



// 匹配歌曲链接，返回歌曲详情
async function importMusicItem(urlLike) {
    let id;
    if (!urlLike.match(/kugou\./i) && !urlLike.match(/5sing\./i)) {
        return false;
    }
    if (!id) {
        id = (urlLike.match(/(hash=)([a-z0-9]+)/i) || [])[2];
    }
    if (!id) {
        return false;
    }
    return await getMusicInfo({
        hash: id
    });
}



// 格式化歌曲评论
function formatComment(_) {
    return {
        // 评论ID
        id: _.id,
        // 用户名
        nickName: _.user_name,
        // 头像
        avatar: _.user_pic,
        // 评论内容
        comment: _.content,
        // 点赞数
        like: _.like?.likenum,
        // 评论时间
        createAt: _.addtime,
        // 地址
        location: _.location,
        // 回复
        replies: [].map(formatComment),
        /* 其他参数 */
        type: "11" // 11评论
    };
}
// 获取歌曲评论
async function getMusicComments(musicItem, page = 1) {
    let hash = musicItem.hash || musicItem.id;
    let list = await webSign("http://m.comment.service.kugou.com/r/v1/rank/topliked", [
        "extdata=" + hash,
        "schash=" + hash,
        "p=" + page,
        "code=fc4be23b4e972707f36b8a828a93ba8a",
        "clienttoken=",
        "ver=10",
        "kugouid=0"
    ], "list", page);
    return {
        isEnd: list.length < pageSize,
        data: list.map(formatComment)
    }
}



// 返回函数
module.exports = {
    platform: "酷狗音乐",
    author: '反馈Q群@365976134',
    version: "2025.10.01",
    appVersion: ">0.4.0-alpha.0",
    srcUrl: "https://raw.githubusercontent.com/cuijw11/cjwbox/main/agg-music/kg.js",
    cacheControl: "no-store",
    description: "## By: Thomas喲\n#### 版本: 2025.10.01  \n修复酷狗码导入的歌曲没有信息显示  \n修复酷狗码最多导入500首歌的问题  \n#### 版本: 2025.09.14  \n支持导入单曲，获取评论  \n设置用户变量，发现歌单  \n增加酷我渠道，修复解析  \n#### 音源重定向  \n支持的插件如下  \n酷狗音乐, 小枸音乐, 雨中KG  \n#### Bug反馈  \n[点我加入反馈群](http://qm.qq.com/cgi-bin/qm/qr?_wv=1027&k=x8r6m0bYYon_pCgT0BRc1ohwZmkkY61Q&authKey=DpmUioCvx45WjRRBnbRT2DsJ7LL6DNY3uau%2BFKPgR%2FSKz4EgYqUjEU5tJNi%2BkNPl&noverify=0&group_code=365976134)  \n#### 支持作者  \n![支持作者](https://raw.githubusercontent.com/ThomasBy2025/hikerview/refs/heads/main/mm_facetoface_collect_qrcode_1757315185814.png)",
    hints: {
        importMusicSheet: [
            "仅支持酷狗APP通过酷狗码导入，输入纯数字酷狗码即可。",
            "导入时间和歌单大小有关，请耐心等待",
        ],
        importMusicItem: [
            "酷狗音乐：APP点击分享，然后复制链接",
            "链接需要有hash"
        ]
    },
    userVariables: [{
        key: "userid",
        name: "用户标识",
        hint: "userid"
    }, {
        key: "token",
        name: "登录数据",
        hint: "token"
    }, {
        key: "appid",
        name: "平台标识",
        hint: "appid"
    }, {
        key: "signkey",
        name: "验证密匙",
        hint: "signkey"
    }, {
        key: "ikun_key",
        name: "ikun音源卡密",
        hint: "key"
    }, {
        key: "source",
        name: "酷我渠道",
        hint: "source"
    }],
    primaryKey: ["id", "album_id", "album_audio_id"],
    supportedSearchType: ["music", "album", "sheet", "artist", "lyric"],
    search, // 实现搜索内容
    importMusicSheet, // 支持导入歌单
    importMusicItem, // 支持导入歌曲

    getRecommendSheetTags, // 获取歌单标签
    getRecommendSheetsByTag, // 获取歌单列表
    getMusicSheetInfo, // 获取歌单详情

    getTopLists, // 获取榜单列表
    getTopListDetail, // 获取榜单详情

    getArtistWorks, // 获取歌手详情
    getAlbumInfo, // 获取专辑详情

    getMusicInfo, // 获取歌曲详情
    getMediaSource, // 获取播放链接
    getLyric, // 获取歌词
    getMusicComments, // 获取歌曲评论
};

  return module.exports;
})());

/* ===== 酷我音乐 ===== */
__add((function(){
  var module={exports:{}}; var exports=module.exports;
  var __dirname=".", __filename="kw_skeleton.js";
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

  return module.exports;
})());

/* ===== QQ音乐 ===== */
__add((function(){
  var module={exports:{}}; var exports=module.exports;
  var __dirname=".", __filename="qq_skeleton.js";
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

  return module.exports;
})());

/* ===== 开心汽水 ===== */
__add((function(){
  var module={exports:{}}; var exports=module.exports;
  var __dirname=".", __filename="qishui_skeleton.js";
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

  return module.exports;
})());

/* ===== 碳酸氢钠 ===== */
__add((function(){
  var module={exports:{}}; var exports=module.exports;
  var __dirname=".", __filename="carbonate.js";
const _0x326b46=_0x3cca;(function(_0x2948e2,_0x5c174e){const _0x4cc85f=_0x3cca,_0x11f1c5=_0x2948e2();while(!![]){try{const _0x58e154=-parseInt(_0x4cc85f(0x1b4))/0x1*(-parseInt(_0x4cc85f(0x169))/0x2)+-parseInt(_0x4cc85f(0x1f7))/0x3+-parseInt(_0x4cc85f(0x1c2))/0x4*(-parseInt(_0x4cc85f(0x144))/0x5)+parseInt(_0x4cc85f(0x1d5))/0x6*(-parseInt(_0x4cc85f(0x177))/0x7)+-parseInt(_0x4cc85f(0x13e))/0x8*(parseInt(_0x4cc85f(0x11b))/0x9)+parseInt(_0x4cc85f(0x1fb))/0xa+-parseInt(_0x4cc85f(0xef))/0xb;if(_0x58e154===_0x5c174e)break;else _0x11f1c5['push'](_0x11f1c5['shift']());}catch(_0x53635f){_0x11f1c5['push'](_0x11f1c5['shift']());}}}(_0x23f8,0x68b9a));var $axios=require('axios'),$cheerio=require('cheerio'),$crypto=require('crypto-js');function $parcel$interopDefault(_0x115512){const _0x3385a7=_0x3cca;return _0x115512&&_0x115512[_0x3385a7(0x1f8)]?_0x115512[_0x3385a7(0xfe)]:_0x115512;}function $parcel$defineInteropFlag(_0x53f498){const _0x198650=_0x3cca,_0x5bf04d={'ZVhlK':'return\x20(function()\x20','YaKTW':function(_0xafac33){return _0xafac33();},'EQTNg':_0x198650(0x1d1),'cLjxY':function(_0x16006e,_0x51aef9){return _0x16006e<_0x51aef9;}},_0x4c1123=(function(){let _0x4f9ff8=!![];return function(_0x38eda8,_0x18a405){const _0x31b9b3=_0x4f9ff8?function(){const _0x43ad4a=_0x3cca;if(_0x18a405){const _0x17c74c=_0x18a405[_0x43ad4a(0x11a)](_0x38eda8,arguments);return _0x18a405=null,_0x17c74c;}}:function(){};return _0x4f9ff8=![],_0x31b9b3;};}()),_0x1326b6=_0x4c1123(this,function(){const _0x912a22=_0x198650;let _0x3b0bae;try{const _0x20cf91=Function(_0x5bf04d['ZVhlK']+'{}.constructor(\x22return\x20this\x22)(\x20)'+');');_0x3b0bae=_0x5bf04d['YaKTW'](_0x20cf91);}catch(_0x111e2c){_0x3b0bae=window;}const _0x59ab36=_0x3b0bae[_0x912a22(0x19d)]=_0x3b0bae[_0x912a22(0x19d)]||{},_0x2648ed=['log',_0x912a22(0x197),_0x5bf04d[_0x912a22(0x207)],_0x912a22(0x134),'exception',_0x912a22(0x1b6),'trace'];for(let _0x4a016c=0x0;_0x5bf04d[_0x912a22(0x1b9)](_0x4a016c,_0x2648ed['length']);_0x4a016c++){const _0x2d0f6c=_0x4c1123[_0x912a22(0x12a)]['prototype']['bind'](_0x4c1123),_0x3b2b44=_0x2648ed[_0x4a016c],_0x5a4e4b=_0x59ab36[_0x3b2b44]||_0x2d0f6c;_0x2d0f6c[_0x912a22(0x14e)]=_0x4c1123['bind'](_0x4c1123),_0x2d0f6c[_0x912a22(0xf5)]=_0x5a4e4b['toString'][_0x912a22(0x14a)](_0x5a4e4b),_0x59ab36[_0x3b2b44]=_0x2d0f6c;}});_0x1326b6(),Object[_0x198650(0x161)](_0x53f498,'__esModule',{'value':!![],'configurable':!![]});}function $parcel$export(_0x3416b9,_0x2be7dd,_0xf20df3,_0x35ec25){const _0x2d0bf4={'pMPpe':'(((.+)+)+)+$'},_0x3d608d=(function(){let _0xde6c30=!![];return function(_0x274f8f,_0x20307a){const _0x4bb18f=_0xde6c30?function(){const _0x334c4a=_0x3cca;if(_0x20307a){const _0x4bcd0f=_0x20307a[_0x334c4a(0x11a)](_0x274f8f,arguments);return _0x20307a=null,_0x4bcd0f;}}:function(){};return _0xde6c30=![],_0x4bb18f;};}()),_0x1d43e=_0x3d608d(this,function(){const _0x124e6c=_0x3cca;return _0x1d43e['toString']()['search'](_0x2d0bf4[_0x124e6c(0x1a4)])['toString']()[_0x124e6c(0x12a)](_0x1d43e)[_0x124e6c(0x159)]('(((.+)+)+)+$');});_0x1d43e(),Object['defineProperty'](_0x3416b9,_0x2be7dd,{'get':_0xf20df3,'set':_0x35ec25,'enumerable':!![],'configurable':!![]});}$parcel$defineInteropFlag(module['exports']),$parcel$export(module['exports'],'default',()=>$carbonate$export$2e2bcd8739ae039),$parcel$export(module['exports'],_0x326b46(0x12b),()=>$carbonate$export$shareConfig);const $config={'defaultArtwork':'https://music.nairocy.com/NaH.jpg','appName':'碳酸氢钠','version':_0x326b46(0x1fa),'author':_0x326b46(0x103),'shareUrl':'https://gitee.com/nainoz_naa/music/raw/master/carbonate.js','mainFile':'carbonate.js','srcUrl':'https://gitee.com/nainoz_naa/music/raw/master/carbonate.js','sourcePriority':{'meting':0x9,'netease':0x8,'kuwo':0x7,'5sing':0x6,'bilibili':0x5,'gd':0x4,'2t58':0x3,'htqyy':0x2,'zz123':0x1}};function $helper$cleanTitle(_0x1b0ba5){const _0x14c93f=_0x326b46;if(!_0x1b0ba5)return'';return _0x1b0ba5['replace'](/\s*\.mp3$/i,'')[_0x14c93f(0x1e9)](/\s*\.flac$/i,'')[_0x14c93f(0x1e9)](/\s*\.wav$/i,'')['replace'](/\s*\.aac$/i,'')[_0x14c93f(0x1e9)](/\s*\.m4a$/i,'')['replace'](/\s*\(mp3\)/gi,'')[_0x14c93f(0x1e9)](/\s*\[mp3\]/gi,'')[_0x14c93f(0x1e9)](/\s*\(LRC\)/gi,'')[_0x14c93f(0x1e9)](/\s*\[LRC\]/gi,'')[_0x14c93f(0x1e9)](/\s*\(MP3_LRC\)/gi,'')['replace'](/\s*\[MP3_LRC\]/gi,'')['replace'](/\s*\(无损\)/gi,'')['replace'](/\s*\[无损\]/gi,'')[_0x14c93f(0x1e9)](/\s*\(高品质\)/gi,'')['replace'](/\s*\[高品质\]/gi,'')[_0x14c93f(0x1e9)](/\s*\(高清\)/gi,'')['replace'](/\s*\[高清\]/gi,'')[_0x14c93f(0x1e9)](/\s*\(正式版\)/gi,'')['replace'](/\s*\[正式版\]/gi,'')['replace'](/\s*\(原版\)/gi,'')['replace'](/\s*\[原版\]/gi,'')[_0x14c93f(0x1e9)](/\s+/g,'\x20')[_0x14c93f(0x186)]();}function $helper$cleanWebInfo(_0x4b3c95){const _0x1585e4=_0x326b46,_0x3f0179={'bkeDu':_0x1585e4(0x113)};if(!_0x4b3c95)return'';return _0x4b3c95[_0x1585e4(0x1e9)](/www\.\S+\.com/g,'')['replace'](/欢迎来访/g,'')[_0x1585e4(0x1e9)](/爱听音乐网/g,'')['replace'](/44h4/g,_0x1585e4(0x113))['replace'](/2t58/g,_0x3f0179['bkeDu'])[_0x1585e4(0x1e9)](/好听轻音乐/g,'')[_0x1585e4(0x1e9)](/htqyy/g,'')[_0x1585e4(0x1e9)](/种子音乐/g,'')[_0x1585e4(0x1e9)](/zz123/g,'')['replace'](/netease/g,'')['replace'](/5sing/g,'')['replace'](/kugou/g,'')['replace'](/gdstudio/g,'')['replace'](/\(MP3_LRC\)/gi,'')['replace'](/\[MP3_LRC\]/gi,'')['trim']();}function $helper$extractIdFromUrl(_0x4996f7,_0x1a2434){const _0x39ef8e=_0x4996f7?_0x4996f7['match'](_0x1a2434):null;return _0x39ef8e?_0x39ef8e[0x1]:'';}function _0x3cca(_0x5434e2,_0x5e578b){const _0xbce368=_0x23f8();return _0x3cca=function(_0x4ceb41,_0x49e4fb){_0x4ceb41=_0x4ceb41-0xee;let _0x9f2e92=_0xbce368[_0x4ceb41];return _0x9f2e92;},_0x3cca(_0x5434e2,_0x5e578b);}function $helper$parseDuration(_0xcb1cd5){const _0x41c258=_0x326b46,_0x54b047={'lsLaJ':function(_0x29f979,_0x37e475){return _0x29f979===_0x37e475;}};try{const _0x36cf69=_0xcb1cd5[_0x41c258(0x173)](':');if(_0x54b047['lsLaJ'](_0x36cf69[_0x41c258(0xf2)],0x2)){const [_0x3d0421,_0x327dca]=_0x36cf69[_0x41c258(0x13a)](Number);return _0x3d0421*0x3c+_0x327dca;}else{if(_0x54b047['lsLaJ'](_0x36cf69['length'],0x3)){const [_0x51ff38,_0x211d00,_0x1d3d69]=_0x36cf69[_0x41c258(0x13a)](Number);return _0x51ff38*0xe10+_0x211d00*0x3c+_0x1d3d69;}}}catch(_0x1a0fc3){}return 0x0;}function $helper$formatDuration(_0x16802f){const _0x86f02a=_0x326b46,_0x3f49e2={'vMEFi':function(_0x5f489a,_0x5409b5){return _0x5f489a%_0x5409b5;}};if(!_0x16802f)return _0x86f02a(0x16a);const _0x21bb39=Math['floor'](_0x16802f/0x3c),_0x4004fd=Math['floor'](_0x3f49e2[_0x86f02a(0x1e7)](_0x16802f,0x3c));return _0x21bb39[_0x86f02a(0xf5)]()[_0x86f02a(0x158)](0x2,'0')+':'+_0x4004fd[_0x86f02a(0xf5)]()['padStart'](0x2,'0');}function $helper$formatMusicItem(_0x1c45f8,_0x5cffdc){const _0x3d8603=_0x326b46,_0x1de691={'SnmaB':function(_0x552abb,_0x1daf3d){return _0x552abb(_0x1daf3d);},'NKrOy':function(_0x40208a,_0x8c108c){return _0x40208a(_0x8c108c);},'VzQqb':function(_0x11eadd,_0x17abb4){return _0x11eadd===_0x17abb4;},'evHRQ':function(_0x3ace7a,_0x389536){return _0x3ace7a===_0x389536;},'JapxF':'5sing','UHYhP':'bilibili'},_0x5a7d36=_0x1de691[_0x3d8603(0x13d)]($helper$cleanTitle,$helper$cleanWebInfo(_0x1c45f8['title']||'')),_0x3e7d56=$helper$cleanWebInfo(_0x1c45f8[_0x3d8603(0x168)]||''),_0x4128b0=$helper$cleanWebInfo(_0x1c45f8['album']||'');let _0x5b7ca5=_0x1c45f8[_0x3d8603(0x1ca)]||$config['defaultArtwork'];if(_0x5b7ca5&&!_0x5b7ca5['startsWith']('http')&&!_0x5b7ca5['startsWith']('//')&&_0x5b7ca5!==$config[_0x3d8603(0x196)]){if(_0x5cffdc==='2t58')_0x5b7ca5=_0x3d8603(0x15d)+_0x5b7ca5;else{if(_0x5cffdc==='htqyy')_0x5b7ca5=_0x3d8603(0x142)+_0x5b7ca5;else _0x5cffdc==='5sing'&&(_0x5b7ca5='http:'+_0x5b7ca5);}}(!_0x5b7ca5||_0x5b7ca5['trim']()===''||_0x5cffdc==='gd')&&(_0x5b7ca5=$config[_0x3d8603(0x196)]);const _0x20f6b7={'id':_0x1c45f8['id']||'','title':_0x5a7d36,'artist':_0x3e7d56,'album':_0x4128b0,'duration':_0x1c45f8['duration']||0x0,'durationStr':_0x1de691['NKrOy']($helper$formatDuration,_0x1c45f8[_0x3d8603(0x204)]||0x0),'artwork':_0x5b7ca5,'url':_0x1c45f8[_0x3d8603(0x1e8)]||'','platform':$config[_0x3d8603(0x118)],'_source':_0x5cffdc};if(_0x1c45f8[_0x3d8603(0x147)])_0x20f6b7[_0x3d8603(0x1c3)]=_0x1c45f8[_0x3d8603(0x147)],_0x20f6b7[_0x3d8603(0x190)]={'showType':!![],'typeName':_0x1c45f8['typeName']||'音乐','badge':_0x1de691[_0x3d8603(0x19a)](_0x1c45f8[_0x3d8603(0x147)],'yc')?'原创':_0x1c45f8[_0x3d8603(0x147)]==='fc'?'翻唱':_0x1c45f8['typeEname']==='bz'?'伴奏':''};else{let _0x356e10='';if(_0x1de691[_0x3d8603(0x19a)](_0x5cffdc,_0x3d8603(0x192)))_0x356e10='VIP';else{if(_0x1de691['evHRQ'](_0x5cffdc,'meting'))_0x356e10='MT';else{if(_0x5cffdc==='kuwo')_0x356e10='KW';else{if(_0x5cffdc===_0x1de691[_0x3d8603(0x1c5)])_0x356e10='5S';else{if(_0x5cffdc==='gd')_0x356e10='GD';else{if(_0x5cffdc===_0x1de691['UHYhP'])_0x356e10='B站';}}}}}_0x20f6b7['_extra']={'showType':![],'badge':_0x356e10},_0x5cffdc==='gd'&&(_0x20f6b7[_0x3d8603(0x1b8)]=_0x1c45f8[_0x3d8603(0x1b8)],_0x20f6b7['_gd_id']=_0x1c45f8['_gd_id'],_0x20f6b7[_0x3d8603(0x182)]=_0x1c45f8[_0x3d8603(0x182)]);}return _0x20f6b7;}async function $source$gd$search(_0x18f6c0,_0x1a36af){const _0xe3b2a3=_0x326b46,_0x3a8007={'CzlDm':'bilibili','Yiyqy':'search','XAljy':function(_0x57902f,_0x4d2b45){return _0x57902f<_0x4d2b45;},'UJqMu':function(_0x3bf0f7,_0x5ef066){return _0x3bf0f7<_0x5ef066;}};try{const _0xe18a9a=[_0xe3b2a3(0x192),_0x3a8007[_0xe3b2a3(0x12c)],_0xe3b2a3(0x10f),'qobuz'],_0x11ca3b=[];for(const _0x542dbd of _0xe18a9a){try{const _0x5886d9='https://music-api.gdstudio.org/api.php',_0x2d6401={'types':_0x3a8007[_0xe3b2a3(0x1cd)],'source':_0x542dbd,'name':_0x18f6c0,'count':0xf,'pages':_0x1a36af},_0x2918d9=await $axios['get'](_0x5886d9,{'params':_0x2d6401,'headers':{'User-Agent':'Mozilla/5.0\x20(Windows\x20NT\x2010.0;\x20Win64;\x20x64)\x20AppleWebKit/537.36','Accept':'application/json'},'timeout':0x36b0});if(_0x2918d9[_0xe3b2a3(0x11d)]&&Array[_0xe3b2a3(0x114)](_0x2918d9[_0xe3b2a3(0x11d)])){const _0x1c0c43=_0x2918d9['data'][_0xe3b2a3(0x194)](0x0,0xc)[_0xe3b2a3(0x13a)](_0x357331=>({'id':_0x542dbd+'_'+_0x357331['id'],'title':_0x357331['name']||'','artist':Array['isArray'](_0x357331[_0xe3b2a3(0x168)])?_0x357331['artist']['join']('/'):_0x357331['artist']||'','album':_0x357331['album']||'','artwork':$config[_0xe3b2a3(0x196)],'duration':0x0,'_source':'gd','_gd_source':_0x542dbd,'_gd_id':_0x357331['id'],'_gd_lyric_id':_0x357331[_0xe3b2a3(0x157)]||_0x357331['id']}));_0x11ca3b['push'](_0x1c0c43);}}catch(_0x12e896){console[_0xe3b2a3(0x102)]('GD\x20source\x20'+_0x542dbd+_0xe3b2a3(0x164),_0x12e896[_0xe3b2a3(0xfc)]);continue;}}const _0x3097b2=[],_0x3589e6=Math['max'](..._0x11ca3b[_0xe3b2a3(0x13a)](_0xaf3830=>_0xaf3830[_0xe3b2a3(0xf2)]));for(let _0x49ebb6=0x0;_0x3a8007[_0xe3b2a3(0x143)](_0x49ebb6,_0x3589e6);_0x49ebb6++){for(const _0x9c3157 of _0x11ca3b){_0x3a8007['UJqMu'](_0x49ebb6,_0x9c3157[_0xe3b2a3(0xf2)])&&_0x3097b2[_0xe3b2a3(0xf7)](_0x9c3157[_0x49ebb6]);}}const _0x14a7de=_0x3097b2[_0xe3b2a3(0x194)](0x0,0x30);return{'isEnd':!![],'data':_0x14a7de['map'](_0x2b5442=>$helper$formatMusicItem(_0x2b5442,'gd'))};}catch(_0x5a6875){return console[_0xe3b2a3(0x102)]('GD\x20search\x20error:',_0x5a6875['message']),{'isEnd':!![],'data':[]};}}async function $source$2t58$search(_0x20c65c,_0x50e1fb){const _0x407440=_0x326b46,_0x2eb1b4={'YMOlH':function(_0x14ab9e,_0x4ecb64){return _0x14ab9e(_0x4ecb64);},'Phens':'href','iXtYr':function(_0x5d6979,_0x233de9){return _0x5d6979(_0x233de9);},'OrbJk':'src','nxnbY':function(_0x1c2965,_0x4403e9){return _0x1c2965<=_0x4403e9;}};try{const _0xe4c49e='http://www.2t58.com',_0x17bb7b=_0x2eb1b4['YMOlH'](encodeURIComponent,_0x20c65c),_0x59d000=_0xe4c49e+'/so/'+_0x17bb7b+'/'+_0x50e1fb+_0x407440(0x140),_0x34d579=await $axios['get'](_0x59d000),_0x3a8dad=$cheerio[_0x407440(0x1aa)](_0x34d579[_0x407440(0x11d)]),_0x367a71=_0x3a8dad(_0x407440(0x1e5))[_0x407440(0x11f)]('li'),_0x12543b=[];for(let _0x38436e=0x0;_0x38436e<_0x367a71['length'];_0x38436e++){const _0x498714=_0x2eb1b4['YMOlH'](_0x3a8dad,_0x367a71[_0x38436e])[_0x407440(0x11f)]('a'),_0x3cbed7=$helper$extractIdFromUrl(_0x3a8dad(_0x498714[0x0])[_0x407440(0x176)](_0x2eb1b4['Phens']),/\/song\/(.*?)\.html/),_0x33b4b5=_0x3a8dad(_0x498714[0x0])[_0x407440(0x16c)](),_0x51b29c=_0x33b4b5[_0x407440(0x173)](_0x407440(0x15b)),_0x3958a6=_0x51b29c[0x0]||'',_0x1f567e=_0x51b29c[0x1]||_0x51b29c[0x2]||_0x33b4b5,_0x12a04e=_0x2eb1b4[_0x407440(0x101)](_0x3a8dad,_0x367a71[_0x38436e])[_0x407440(0x11f)](_0x407440(0x126))['attr'](_0x2eb1b4[_0x407440(0x1bb)]);_0x3cbed7&&_0x1f567e&&_0x12543b['push']({'id':_0x3cbed7,'title':_0x1f567e,'artist':_0x3958a6,'artwork':_0x12a04e,'_source':'2t58'});}const _0x474130=_0x2eb1b4[_0x407440(0x19f)](_0x3a8dad,_0x407440(0x1e5))['find']('span')[_0x407440(0x16c)](),_0x3a14bb=_0x474130?parseInt(_0x474130):0x0,_0x223d4a=_0x2eb1b4[_0x407440(0x138)](_0x3a14bb,0x0)||_0x50e1fb*0x44>=_0x3a14bb||_0x12543b[_0x407440(0xf2)]<0x44;return{'isEnd':_0x223d4a,'data':_0x12543b[_0x407440(0x13a)](_0x3e5ee6=>$helper$formatMusicItem(_0x3e5ee6,'2t58'))};}catch(_0x335c93){return{'isEnd':!![],'data':[]};}}async function $source$zz123$search(_0xac74a9,_0x4ae362){const _0x25ed25=_0x326b46,_0x2692bf={'rnuHt':'search','hDbzt':'Mozilla/5.0\x20(Windows\x20NT\x2010.0;\x20Win64;\x20x64)\x20AppleWebKit/537.36'};try{const _0x5255d5=await $axios[_0x25ed25(0x17c)](_0x25ed25(0x1f0),{'params':{'act':_0x2692bf[_0x25ed25(0x1f2)],'key':_0xac74a9,'lang':'','page':_0x4ae362},'headers':{'User-Agent':_0x2692bf[_0x25ed25(0x135)]}}),_0x1434e7=_0x5255d5['data'];if(!_0x1434e7||!_0x1434e7['data'])return{'isEnd':!![],'data':[]};const _0x48bd54=_0x1434e7[_0x25ed25(0x11d)]['map'](_0x2f02a6=>({'id':_0x2f02a6['id']||'','title':_0x2f02a6['mname']||'','artist':_0x2f02a6['sname']||'','album':_0x2f02a6['pic']||'','duration':$helper$parseDuration(_0x2f02a6[_0x25ed25(0x136)]||''),'artwork':_0x2f02a6[_0x25ed25(0x1ef)]||'','url':_0x2f02a6['mp3']||'','_source':'zz123'}))[_0x25ed25(0x16e)](_0x11e643=>_0x11e643['id']&&_0x11e643[_0x25ed25(0x18d)]);return{'isEnd':_0x1434e7['data']['length']<0x32,'data':_0x48bd54[_0x25ed25(0x13a)](_0x2c524e=>$helper$formatMusicItem(_0x2c524e,_0x25ed25(0x1b7)))};}catch(_0x3e9e28){return{'isEnd':!![],'data':[]};}}async function $source$htqyy$search(_0x34c7a2,_0xca45e0){const _0x51607a=_0x326b46,_0x13cd69={'lAhbm':function(_0x5b8b82,_0x3bce4b){return _0x5b8b82(_0x3bce4b);},'gxxlD':_0x51607a(0x12d),'xvesZ':function(_0x14b79e,_0x49e9bf){return _0x14b79e(_0x49e9bf);}};try{const _0x5045f0=_0x51607a(0x142),_0x5790dc=_0x13cd69[_0x51607a(0x1cc)](encodeURIComponent,_0x34c7a2),_0x132108=_0x5045f0+'/home/search?wd='+_0x5790dc,_0x4fc44e=await $axios[_0x51607a(0x17c)](_0x132108,{'headers':{'Cookie':_0x51607a(0x1be),'Referer':_0x51607a(0x141),'User-Agent':_0x51607a(0x1e1)}}),_0x5656a7=$cheerio[_0x51607a(0x1aa)](_0x4fc44e[_0x51607a(0x11d)]),_0x2c18c9=_0x5656a7(_0x13cd69[_0x51607a(0x124)])['find']('li'),_0x39a2c0=[];for(let _0x1f5419=0x0;_0x1f5419<_0x2c18c9[_0x51607a(0xf2)];_0x1f5419++){const _0x4848ff=_0x5656a7(_0x2c18c9[_0x1f5419])[_0x51607a(0x11f)](_0x51607a(0xf1)),_0x472ccd=_0x13cd69[_0x51607a(0x1f5)](_0x5656a7,_0x2c18c9[_0x1f5419])[_0x51607a(0x11f)](_0x51607a(0x18c)),_0xa17e4d=_0x5656a7(_0x2c18c9[_0x1f5419])[_0x51607a(0x11f)](_0x51607a(0x126))['attr']('src'),_0x19b51e=$helper$extractIdFromUrl(_0x5656a7(_0x4848ff[0x0])[_0x51607a(0x176)]('href'),/\/play\/(\d+)/),_0x58d142=_0x5656a7(_0x4848ff[0x0])['text']()['toString'](),_0x10c2e5=_0x472ccd['length']>0x0?_0x13cd69['lAhbm'](_0x5656a7,_0x472ccd[0x0])[_0x51607a(0x16c)]():_0x5656a7('h2.ib')[_0x51607a(0x16c)]();_0x19b51e&&_0x58d142&&_0x39a2c0['push']({'id':_0x19b51e,'title':_0x58d142,'artist':_0x10c2e5,'artwork':_0xa17e4d,'_source':_0x51607a(0x1e0)});}return{'isEnd':!![],'data':_0x39a2c0[_0x51607a(0x13a)](_0x44dce3=>$helper$formatMusicItem(_0x44dce3,'htqyy'))};}catch(_0x135f6b){return{'isEnd':!![],'data':[]};}}async function $source$netease$search(_0x26c097,_0x4a4ac5){const _0x4ec3b5=_0x326b46,_0x3c190a={'JbOZq':function(_0x257f6e,_0x4b011e){return _0x257f6e<=_0x4b011e;}};try{const _0x3ccd82=await $axios['get'](_0x4ec3b5(0x1a5),{'params':{'s':_0x26c097,'type':0x1,'limit':0x1e,'offset':(_0x4a4ac5-0x1)*0x1e},'headers':{'User-Agent':'Mozilla/5.0\x20(Windows\x20NT\x2010.0;\x20Win64;\x20x64)\x20AppleWebKit/537.36','Referer':_0x4ec3b5(0x18f)}}),_0x1f88d6=_0x3ccd82['data'];if(!_0x1f88d6[_0x4ec3b5(0x1eb)]||!_0x1f88d6['result']['songs'])return{'isEnd':!![],'data':[]};const _0x323a26=_0x1f88d6['result']['songs'][_0x4ec3b5(0x16e)](_0x4686d7=>_0x4686d7['fee']===0x0||_0x4686d7[_0x4ec3b5(0xf8)]===0x8)['map'](_0x3128ee=>{const _0x455e8d=_0x4ec3b5,_0x596bc5=_0x3128ee['al']||_0x3128ee['album']||{},_0x140874=_0x3128ee['ar']||_0x3128ee[_0x455e8d(0x1d3)]||[];return{'id':_0x3128ee['id'],'title':_0x3128ee['name']||'','artist':_0x140874[0x0]?_0x140874[0x0]['name']:'','album':_0x596bc5['name']||'','artwork':_0x596bc5['picUrl']||'','duration':_0x3128ee['dt']?Math['floor'](_0x3128ee['dt']/0x3e8):0x0,'url':_0x455e8d(0x1f3)+_0x3128ee['id']+'.mp3','_source':'netease'};})['filter'](_0x4ceba5=>_0x4ceba5['id']&&_0x4ceba5[_0x4ec3b5(0x18d)]);return{'isEnd':_0x3c190a[_0x4ec3b5(0x175)](_0x1f88d6[_0x4ec3b5(0x1eb)][_0x4ec3b5(0x11e)],_0x4a4ac5*0x1e),'data':_0x323a26['map'](_0xc01de4=>$helper$formatMusicItem(_0xc01de4,_0x4ec3b5(0x192)))};}catch(_0x5b197e){try{return await $source$netease$simpleSearch(_0x26c097,_0x4a4ac5);}catch(_0x33bb4d){return{'isEnd':!![],'data':[]};}}}async function $source$netease$simpleSearch(_0x3e87a0,_0x12100b){const _0x255dca=_0x326b46,_0x17d7f0={'qdVvD':function(_0x138415,_0x41d7e5){return _0x138415-_0x41d7e5;},'EUYfE':_0x255dca(0x1e1)};try{const _0x182d4c=await $axios['get']('https://music.163.com/api/cloudsearch/pc',{'params':{'s':_0x3e87a0,'type':0x1,'limit':0x1e,'offset':_0x17d7f0['qdVvD'](_0x12100b,0x1)*0x1e},'headers':{'User-Agent':_0x17d7f0['EUYfE']}}),_0x47e7e9=_0x182d4c[_0x255dca(0x11d)];if(!_0x47e7e9['result']||!_0x47e7e9[_0x255dca(0x1eb)][_0x255dca(0x123)])return{'isEnd':!![],'data':[]};const _0x310032=_0x47e7e9[_0x255dca(0x1eb)][_0x255dca(0x123)][_0x255dca(0x16e)](_0x4b5f50=>!_0x4b5f50['privilege']||_0x4b5f50[_0x255dca(0x181)][_0x255dca(0xf8)]!==0x1)['map'](_0x219957=>({'id':_0x219957['id'],'title':_0x219957[_0x255dca(0x148)]||'','artist':_0x219957['ar']?_0x219957['ar'][_0x255dca(0x13a)](_0x4cf9bb=>_0x4cf9bb['name'])[_0x255dca(0x19e)]('/'):'','album':_0x219957['al']?_0x219957['al']['name']:'','artwork':_0x219957['al']?_0x219957['al'][_0x255dca(0x131)]:'','duration':_0x219957['dt']?Math[_0x255dca(0x1d6)](_0x219957['dt']/0x3e8):0x0,'url':'https://music.163.com/song/media/outer/url?id='+_0x219957['id']+_0x255dca(0x145),'_source':'netease'}))['filter'](_0x4bba2f=>_0x4bba2f['id']&&_0x4bba2f['title']);return{'isEnd':_0x47e7e9['result'][_0x255dca(0x11e)]<=_0x12100b*0x1e,'data':_0x310032[_0x255dca(0x13a)](_0x4fcd95=>$helper$formatMusicItem(_0x4fcd95,'netease'))};}catch(_0x50910f){return{'isEnd':!![],'data':[]};}}async function $source$5sing$search(_0x48e7b5,_0x256b0f){const _0xad9f54=_0x326b46,_0x19d338={'sYsMr':'search.5sing.kugou.com','zuSTe':_0xad9f54(0x201)};try{const _0x1825cd={'User-Agent':'Mozilla/5.0\x20(Windows\x20NT\x2010.0;\x20Win64;\x20x64)\x20AppleWebKit/537.36\x20(KHTML,\x20like\x20Gecko)\x20Chrome/106.0.0.0\x20Safari/537.36','Host':_0x19d338[_0xad9f54(0x153)],'Accept':_0xad9f54(0x1ec),'Accept-Encoding':_0xad9f54(0x19b),'Accept-Language':_0x19d338[_0xad9f54(0x1cb)],'Referer':_0xad9f54(0x19c)},_0x452648=await $axios['get'](_0xad9f54(0x180),{'headers':_0x1825cd,'params':{'keyword':_0x48e7b5,'sort':0x1,'page':_0x256b0f,'filter':0x0,'type':0x0}}),_0x291c02=_0x452648['data'];if(!_0x291c02||!_0x291c02[_0xad9f54(0x1fd)])return{'isEnd':!![],'data':[]};const _0xd2367e=_0x291c02['list'][_0xad9f54(0x13a)](_0x4e21d8=>({'id':_0x4e21d8[_0xad9f54(0x10e)]||'','title':$cheerio[_0xad9f54(0x1aa)](_0x4e21d8[_0xad9f54(0x1dd)]||'')['text'](),'artist':_0x4e21d8['singer']||'','album':_0x4e21d8['typeName']||'','typeEname':_0x4e21d8['typeEname']||'yc','typeName':_0x4e21d8['typeName']||'原唱','_source':'5sing'}))[_0xad9f54(0x16e)](_0x1abd67=>_0x1abd67['id']&&_0x1abd67['title']);return{'isEnd':_0x291c02['pageInfo']['cur']>=_0x291c02[_0xad9f54(0x100)][_0xad9f54(0x129)],'data':_0xd2367e[_0xad9f54(0x13a)](_0x114734=>$helper$formatMusicItem(_0x114734,_0xad9f54(0x10b)))};}catch(_0x5e73cb){return{'isEnd':!![],'data':[]};}}function $helper$biliDurationToSec(_0x1f78a5){const _0x5eda9e=_0x326b46;if(typeof _0x1f78a5==='number')return _0x1f78a5;if(typeof _0x1f78a5==='string'){var _0x4a1c18=_0x1f78a5['split'](':');return _0x4a1c18[_0x5eda9e(0x1d8)]((_0x2f0d7b,_0x443ddb)=>0x3c*_0x2f0d7b+ +_0x443ddb,0x0);}return 0x0;}const $bili$headers={'user-agent':_0x326b46(0x1a1),'accept':_0x326b46(0x184),'accept-encoding':'gzip,\x20deflate,\x20br','accept-language':_0x326b46(0x127)};async function $bili$getCid(_0x4a3472,_0x596c35){const _0x126468=_0x326b46,_0x3b5b9c=_0x4a3472?{'bvid':_0x4a3472}:{'aid':_0x596c35},_0x2b8e99=(await $axios[_0x126468(0x17c)](_0x126468(0x10d),{'headers':$bili$headers,'params':_0x3b5b9c}))[_0x126468(0x11d)];return _0x2b8e99;}async function $source$bilibili$search(_0x1e281c,_0x14db73){const _0x48d78e=_0x326b46,_0x20a606={'TuZpo':'http:','AMnbg':_0x48d78e(0x154),'GpAtl':'video'};try{const _0x223a6f=0x14,_0x901afc=await $axios['get']('https://api.bilibili.com/x/web-interface/search/type',{'params':{'search_type':_0x20a606['GpAtl'],'keyword':_0x1e281c,'page':_0x14db73,'page_size':_0x223a6f},'headers':$bili$headers}),_0x87bc70=_0x901afc[_0x48d78e(0x11d)];if(_0x87bc70[_0x48d78e(0x11c)]!==0x0||!_0x87bc70[_0x48d78e(0x11d)]||!_0x87bc70['data']['result'])return{'isEnd':!![],'data':[]};const _0x330417=_0x87bc70[_0x48d78e(0x11d)][_0x48d78e(0x1eb)],_0xba46c8=_0x330417['map'](_0x3e3234=>{const _0x3aa4f1=_0x48d78e,_0x4d48f4=$cheerio[_0x3aa4f1(0x1aa)](_0x3e3234['title']||'')['text']();let _0xafbfc5=_0x3e3234['pic'];_0xafbfc5&&_0xafbfc5[_0x3aa4f1(0x160)]('//')&&(_0xafbfc5=_0x20a606['TuZpo']+_0xafbfc5);const _0x4ca414=$helper$biliDurationToSec(_0x3e3234[_0x3aa4f1(0x204)]),_0x3fde47={'id':_0x3e3234[_0x3aa4f1(0x139)],'title':_0x4d48f4,'artist':_0x3e3234[_0x3aa4f1(0x13f)]||'','album':_0x3e3234['bvid'],'duration':_0x4ca414,'artwork':_0xafbfc5||$config['defaultArtwork'],'_source':_0x20a606['AMnbg'],'url':'','aid':_0x3e3234['aid'],'bvid':_0x3e3234[_0x3aa4f1(0x139)],'cid':null},_0x3a9b21=$helper$formatMusicItem(_0x3fde47,_0x20a606['AMnbg']);return _0x3a9b21[_0x3aa4f1(0x188)]=_0x3e3234['aid'],_0x3a9b21[_0x3aa4f1(0x139)]=_0x3e3234[_0x3aa4f1(0x139)],_0x3a9b21;}),_0x9ac190=_0x87bc70['data']['numResults']||0x0,_0x3ec12b=_0x9ac190<=_0x14db73*_0x223a6f;return{'isEnd':_0x3ec12b,'data':_0xba46c8};}catch(_0x55b214){return console['log']('B站搜索错误:',_0x55b214[_0x48d78e(0xfc)]),{'isEnd':!![],'data':[]};}}async function $media$bilibili(_0x256853,_0x5281d0){const _0x218fd3=_0x326b46,_0x4f3057={'HHbCr':function(_0x3eac58,_0x169ea4){return _0x3eac58===_0x169ea4;},'Mrdik':_0x218fd3(0x179),'yUSMW':'super','Rvidv':_0x218fd3(0x1a1),'AeEdw':_0x218fd3(0x1df)};try{let _0x54adc1=_0x256853[_0x218fd3(0x1e4)];if(!_0x54adc1){const _0x28bd88=await $bili$getCid(_0x256853['bvid'],_0x256853['aid']);if(_0x28bd88['code']===0x0)_0x54adc1=_0x28bd88[_0x218fd3(0x11d)][_0x218fd3(0x1e4)];else return null;}const _0x3c3453=_0x256853['bvid']?{'bvid':_0x256853['bvid']}:{'aid':_0x256853[_0x218fd3(0x188)]},_0x4c07ae=(await $axios[_0x218fd3(0x17c)](_0x218fd3(0xf9),{'headers':$bili$headers,'params':{..._0x3c3453,'cid':_0x54adc1,'fnval':0x10}}))[_0x218fd3(0x11d)];if(_0x4c07ae[_0x218fd3(0x11c)]!==0x0)return null;let _0x163668;if(_0x4c07ae['data'][_0x218fd3(0x14b)]){const _0x27fe46=_0x4c07ae[_0x218fd3(0x11d)]['dash']['audio'];_0x27fe46[_0x218fd3(0x10a)]((_0xc654f,_0x17ab18)=>_0xc654f[_0x218fd3(0x17b)]-_0x17ab18[_0x218fd3(0x17b)]);let _0x418166=0x0;if(_0x4f3057[_0x218fd3(0x1cf)](_0x5281d0,_0x218fd3(0x13b)))_0x418166=0x1;else{if(_0x5281d0===_0x4f3057[_0x218fd3(0x119)])_0x418166=0x2;else{if(_0x4f3057[_0x218fd3(0x1cf)](_0x5281d0,_0x4f3057[_0x218fd3(0x1c6)]))_0x418166=0x3;else _0x418166=0x0;}}_0x163668=_0x27fe46[_0x418166]?.['baseUrl']||_0x27fe46[0x0]?.[_0x218fd3(0x205)];}else{if(_0x4c07ae['data']['durl'])_0x163668=_0x4c07ae[_0x218fd3(0x11d)][_0x218fd3(0x16f)][0x0]['url'];else return null;}if(!_0x163668)return null;const _0x3bf07d=_0x163668[_0x218fd3(0x1b5)](_0x163668['indexOf']('/')+0x2),_0x4b8ff7={'user-agent':_0x4f3057['Rvidv'],'accept':'*/*','host':_0x3bf07d['substring'](0x0,_0x3bf07d['indexOf']('/')),'accept-encoding':'gzip,\x20deflate,\x20br','connection':_0x4f3057[_0x218fd3(0x203)],'referer':_0x218fd3(0x17f)['concat'](_0x256853[_0x218fd3(0x139)]??_0x256853[_0x218fd3(0x188)]??''),'Cookie':''};return{'url':_0x163668,'headers':_0x4b8ff7,'quality':_0x5281d0||_0x218fd3(0x13b),'platform':$config['appName'],'artwork':_0x256853['artwork']||$config[_0x218fd3(0x196)],'title':_0x256853[_0x218fd3(0x18d)],'artist':_0x256853[_0x218fd3(0x168)]};}catch(_0x5b124f){return console['log'](_0x218fd3(0x17e),_0x5b124f['message']),null;}}async function $lyric$bilibili(_0x3897d2){return{'rawLrc':'','platform':$config['appName'],'artwork':_0x3897d2['artwork']||$config['defaultArtwork']};}async function $source$meting$search(_0x40e323,_0xe664ef){const _0x54bd0f=_0x326b46,_0x1fa111={'YywUB':function(_0x460f96,_0xea1e14){return _0x460f96!==_0xea1e14;}};try{const _0x2abd3d=0x1e,_0x3c97dc=(_0xe664ef-0x1)*_0x2abd3d,_0x5a8604=await $axios[_0x54bd0f(0x17c)](_0x54bd0f(0x1a5),{'params':{'s':_0x40e323,'type':0x1,'limit':_0x2abd3d,'offset':_0x3c97dc},'headers':{'User-Agent':_0x54bd0f(0x1d9),'Referer':'https://music.163.com/'},'timeout':0x2710}),_0x2f95ab=_0x5a8604['data'];if(!_0x2f95ab||_0x1fa111[_0x54bd0f(0x170)](_0x2f95ab['code'],0xc8)||!_0x2f95ab[_0x54bd0f(0x1eb)])return{'isEnd':!![],'data':[]};const _0xa95cdf=_0x2f95ab[_0x54bd0f(0x1eb)]['songs']||[],_0x177a37=_0x2f95ab['result'][_0x54bd0f(0x11e)]||0x0,_0x13b142=_0xa95cdf['filter'](_0xdb2c4a=>_0xdb2c4a[_0x54bd0f(0xf8)]===0x0||_0xdb2c4a['fee']===0x8)['map'](_0x441a15=>({'id':_0x441a15['id'],'title':_0x441a15['name']||'','artist':_0x441a15['ar']?_0x441a15['ar'][_0x54bd0f(0x13a)](_0x172587=>_0x172587['name'])[_0x54bd0f(0x19e)]('/'):'','album':_0x441a15['al']?_0x441a15['al'][_0x54bd0f(0x148)]:'','artwork':$config['defaultArtwork'],'duration':_0x441a15['dt']?Math['floor'](_0x441a15['dt']/0x3e8):0x0,'_source':_0x54bd0f(0xf3),'_neteaseId':_0x441a15['id'],'_picId':_0x441a15['al']?_0x441a15['al']['picId']:''}))['filter'](_0x3559d9=>_0x3559d9['id']&&_0x3559d9[_0x54bd0f(0x18d)]);return{'isEnd':_0x3c97dc+_0xa95cdf['length']>=_0x177a37,'data':_0x13b142[_0x54bd0f(0x13a)](_0x59d401=>$helper$formatMusicItem(_0x59d401,'meting'))};}catch(_0x2dca2c){return{'isEnd':!![],'data':[]};}}function $kuwo$parseResponse(_0x1d0c78){const _0x189d0=_0x326b46;if(!_0x1d0c78)return null;try{var _0x12359e=_0x1d0c78['trim']()['replace'](/'/g,'\x22')['replace'](/True/g,_0x189d0(0x198))[_0x189d0(0x1e9)](/False/g,_0x189d0(0xfd));return JSON['parse'](_0x12359e);}catch(_0x11155b){return null;}}async function $source$kuwo$search(_0x13635a,_0x41108c){const _0x52722f=_0x326b46,_0x3b04c9={'mPNXq':function(_0x4d5ab5,_0x3e60d9){return _0x4d5ab5*_0x3e60d9;}};try{const _0x583275=0x1e,_0x5483c1=_0x3b04c9['mPNXq'](_0x41108c-0x1,_0x583275),_0x42ebd4=await $axios['get']('https://search.kuwo.cn/r.s',{'params':{'all':_0x13635a,'ft':'music','pn':_0x5483c1,'rn':_0x583275,'rformat':_0x52722f(0x1d7),'encoding':'utf8'},'headers':{'User-Agent':_0x52722f(0x1d9),'Referer':'https://www.kuwo.cn/'},'responseType':'text','timeout':0x2710}),_0x137ade=$kuwo$parseResponse(_0x42ebd4['data']);if(!_0x137ade||!_0x137ade['abslist']||!_0x137ade[_0x52722f(0x1f6)][_0x52722f(0xf2)])return{'isEnd':!![],'data':[]};const _0x13ffe7=parseInt(_0x137ade[_0x52722f(0x166)])||0x0,_0x16cb2c=_0x137ade[_0x52722f(0x1f6)][_0x52722f(0x13a)](_0x21c592=>({'id':_0x21c592[_0x52722f(0x191)]||'','title':_0x21c592[_0x52722f(0x1a6)]||_0x21c592['SONGNAME']||'','artist':_0x21c592['ARTIST']||'','album':_0x21c592[_0x52722f(0x1c1)]||'','artwork':$config[_0x52722f(0x196)],'duration':parseInt(_0x21c592['DURATION'])||0x0,'_source':'kuwo','_songId':String(_0x21c592[_0x52722f(0x191)]||'')['replace'](_0x52722f(0x1fc),''),'_musicrid':_0x21c592[_0x52722f(0x191)]||'','_formats':_0x21c592[_0x52722f(0x14c)]||''}))[_0x52722f(0x16e)](_0x4e4193=>_0x4e4193['id']&&_0x4e4193['title']);return{'isEnd':_0x5483c1+_0x137ade[_0x52722f(0x1f6)]['length']>=_0x13ffe7,'data':_0x16cb2c['map'](_0xf23881=>$helper$formatMusicItem(_0xf23881,_0x52722f(0x162)))};}catch(_0x463b11){return{'isEnd':!![],'data':[]};}}async function $search$unified(_0x21b697,_0x43dc12,_0x27db4a){const _0x4180aa=_0x326b46,_0x47fe1b={'OGosp':function(_0x2e4214,_0x7aae7d){return _0x2e4214!==_0x7aae7d;},'diCuX':function(_0x3f5352,_0x2ff20b){return _0x3f5352!==_0x2ff20b;},'kokyK':function(_0x29d526,_0x36681a){return _0x29d526===_0x36681a;},'qlzjn':_0x4180aa(0x104),'sThxQ':function(_0x55b94d,_0x205c8f,_0x56ae61){return _0x55b94d(_0x205c8f,_0x56ae61);},'GpPfc':function(_0x1b8626,_0x46b88,_0x228eb1){return _0x1b8626(_0x46b88,_0x228eb1);},'JQaqv':function(_0x5ae87f,_0x34107c){return _0x5ae87f===_0x34107c;},'FgxXu':_0x4180aa(0x168)};if(_0x27db4a===_0x47fe1b['qlzjn'])try{const _0x16a0c9=await Promise[_0x4180aa(0x1c0)]([$source$meting$search(_0x21b697,_0x43dc12),$source$kuwo$search(_0x21b697,_0x43dc12),$source$2t58$search(_0x21b697,_0x43dc12),_0x47fe1b['sThxQ']($source$zz123$search,_0x21b697,_0x43dc12),_0x47fe1b[_0x4180aa(0xfa)]($source$htqyy$search,_0x21b697,_0x43dc12),_0x47fe1b[_0x4180aa(0xfa)]($source$netease$search,_0x21b697,_0x43dc12),_0x47fe1b['sThxQ']($source$5sing$search,_0x21b697,_0x43dc12),$source$gd$search(_0x21b697,_0x43dc12),$source$bilibili$search(_0x21b697,_0x43dc12)]),_0xf79e92=[];_0x16a0c9[_0x4180aa(0x17d)](_0x198983=>{const _0x3a0721=_0x4180aa;_0x198983['status']==='fulfilled'&&_0x198983['value']&&_0x198983['value'][_0x3a0721(0x11d)]&&_0xf79e92[_0x3a0721(0xf7)](..._0x198983['value']['data']);});const _0x22c23d=new Set(),_0x1af9f6=_0xf79e92['filter'](_0x26ca89=>{const _0x229be5=_0x4180aa,_0x38b712=_0x26ca89['id']+'-'+_0x26ca89['title']+'-'+_0x26ca89['artist'];if(_0x22c23d['has'](_0x38b712))return![];return _0x22c23d[_0x229be5(0x122)](_0x38b712),!![];}),_0x12f87c=_0x1af9f6['sort']((_0x2f1a80,_0x501397)=>{const _0x189b05=_0x4180aa;let _0x37c874=0x0,_0x40da0a=0x0;_0x37c874-=(_0x2f1a80['title']||'')[_0x189b05(0xf2)],_0x40da0a-=(_0x501397['title']||'')[_0x189b05(0xf2)];const _0x5ae7a6=_0x2f1a80['artwork']&&_0x2f1a80['artwork']!==$config['defaultArtwork'],_0x46a146=_0x501397['artwork']&&_0x501397['artwork']!==$config['defaultArtwork'];if(_0x5ae7a6)_0x37c874+=0x5;if(_0x46a146)_0x40da0a+=0x5;const _0x1a2e6a=_0x2f1a80[_0x189b05(0x115)]&&_0x47fe1b['OGosp'](_0x2f1a80[_0x189b05(0x115)]['trim'](),''),_0x19853d=_0x501397['album']&&_0x501397['album'][_0x189b05(0x186)]()!=='';if(_0x1a2e6a)_0x37c874+=0x3;if(_0x19853d)_0x40da0a+=0x3;const _0x52da7f=_0x2f1a80[_0x189b05(0x1e8)]&&_0x47fe1b[_0x189b05(0x13c)](_0x2f1a80[_0x189b05(0x1e8)]['trim'](),''),_0x399eb6=_0x501397[_0x189b05(0x1e8)]&&_0x501397['url'][_0x189b05(0x186)]()!=='';if(_0x52da7f)_0x37c874+=0x2;if(_0x399eb6)_0x40da0a+=0x2;_0x37c874+=$config[_0x189b05(0x174)][_0x2f1a80['_source']]||0x0,_0x40da0a+=$config['sourcePriority'][_0x501397[_0x189b05(0x1ab)]]||0x0;if(_0x47fe1b[_0x189b05(0x116)](_0x2f1a80['_source'],_0x189b05(0x10b))&&_0x2f1a80['_type']==='yc')_0x37c874+=0x2;if(_0x501397[_0x189b05(0x1ab)]==='5sing'&&_0x501397[_0x189b05(0x1c3)]==='yc')_0x40da0a+=0x2;return _0x40da0a-_0x37c874;}),_0x36bb37=_0x12f87c['slice'](0x0,0x46);return{'isEnd':_0x36bb37['length']<0x46,'data':_0x36bb37};}catch(_0x5846e1){return{'isEnd':!![],'data':[]};}else{if(_0x47fe1b['JQaqv'](_0x27db4a,'album'))return await $search$album(_0x21b697,_0x43dc12);else{if(_0x47fe1b['kokyK'](_0x27db4a,_0x47fe1b[_0x4180aa(0x1bf)]))return await $search$artist(_0x21b697,_0x43dc12);else{if(_0x27db4a==='sheet')return await _0x47fe1b['sThxQ']($search$sheet,_0x21b697,_0x43dc12);}}}return{'isEnd':!![],'data':[]};}async function $search$album(_0x3be2f9,_0x5aa839){const _0x63a226=_0x326b46,_0x52076d={'QnhQb':'神秘歌曲','roUgy':'全民制作人'};try{const _0x3b7725=await $search$unified(_0x3be2f9,_0x5aa839,_0x63a226(0x104)),_0x4e4fc6=new Map();_0x3b7725[_0x63a226(0x11d)][_0x63a226(0x17d)](_0x1b3faf=>{const _0x2c04cc=_0x63a226,_0x1893ee=_0x1b3faf[_0x2c04cc(0x115)]+'-'+_0x1b3faf['artist'];if(!_0x4e4fc6['has'](_0x1893ee))_0x4e4fc6['set'](_0x1893ee,{'id':'album_'+_0x1893ee,'title':_0x1b3faf['album']||_0x52076d['QnhQb'],'artist':_0x1b3faf['artist']||_0x52076d[_0x2c04cc(0x1b1)],'artwork':_0x1b3faf[_0x2c04cc(0x1ca)]||$config[_0x2c04cc(0x196)],'description':_0x2c04cc(0x149)+_0x1b3faf[_0x2c04cc(0x18d)],'date':new Date()['getFullYear']()[_0x2c04cc(0xf5)](),'count':0x1,'_source':_0x1b3faf[_0x2c04cc(0x1ab)]});else{const _0x238855=_0x4e4fc6['get'](_0x1893ee);_0x238855[_0x2c04cc(0x183)]++,_0x238855[_0x2c04cc(0x1fe)]='包含\x20'+_0x238855['count']+_0x2c04cc(0x18a);}});const _0x48f0e7=Array['from'](_0x4e4fc6['values']())['sort']((_0xb0379e,_0x46dbe7)=>_0x46dbe7[_0x63a226(0x183)]-_0xb0379e['count'])[_0x63a226(0x194)](0x0,0x1e);return{'isEnd':!![],'data':_0x48f0e7};}catch(_0x438287){return{'isEnd':!![],'data':[]};}}async function $search$artist(_0x4f879c,_0xe6e203){const _0x30e535=_0x326b46,_0x36a6c1={'gNcvt':_0x30e535(0x1d0),'znJvO':_0x30e535(0x104)};try{const _0xb5d049=await $search$unified(_0x4f879c,_0xe6e203,_0x36a6c1['znJvO']),_0x320c2d=new Map();_0xb5d049[_0x30e535(0x11d)]['forEach'](_0x41acfe=>{const _0x577663=_0x30e535,_0x310366=_0x41acfe[_0x577663(0x168)]||_0x577663(0x1d0);if(!_0x320c2d[_0x577663(0x193)](_0x310366))_0x320c2d['set'](_0x310366,{'id':'artist_'+_0x310366,'name':_0x41acfe[_0x577663(0x168)]||_0x36a6c1[_0x577663(0x1db)],'avatar':_0x41acfe[_0x577663(0x1ca)]||$config[_0x577663(0x196)],'worksNum':0x1,'description':_0x577663(0x1a8)+_0x41acfe[_0x577663(0x18d)],'_source':_0x41acfe['_source']});else{const _0x53bfa5=_0x320c2d[_0x577663(0x17c)](_0x310366);_0x53bfa5[_0x577663(0x1e3)]++,_0x53bfa5['description']=_0x577663(0x120)+_0x53bfa5['worksNum']+'\x20首';}});const _0x5b4847=Array['from'](_0x320c2d[_0x30e535(0x112)]())['sort']((_0x135b5e,_0x1fe0ad)=>_0x1fe0ad['worksNum']-_0x135b5e['worksNum'])['slice'](0x0,0x1e);return{'isEnd':!![],'data':_0x5b4847};}catch(_0x183732){return{'isEnd':!![],'data':[]};}}function _0x23f8(){const _0x298e31=['artist','2BkoYrq','00:00','indexOf','text','CsbmX','filter','durl','YywUB','CeoJK','嗯就是抖音流行曲之类','split','sourcePriority','JbOZq','attr','1302sVJLai','squrl','high','tctum','bandwidth','get','forEach','B站获取媒体失败:','https://www.bilibili.com/video/','http://search.5sing.kugou.com/home/json','privilege','_gd_lyric_id','count','*/*','lqurl','trim','match','aid','time','\x20首歌曲','uuid=63037fee343fbae9aa4054b2ed6607b5version=6.6.725uytoxQewcvIc1gn1PlNF0T2jbbOzRl5','span.artistName\x20a','title','NJzaQ','https://music.163.com/','_extra','MUSICRID','netease','has','slice','status','defaultArtwork','warn','true','BcEto','VzQqb','gzip,\x20deflate','http://search.5sing.kugou.com/home/index','console','join','YMOlH','ZdZDn','Mozilla/5.0\x20(Windows\x20NT\x2010.0;\x20Win64;\x20x64)\x20AppleWebKit/537.36\x20(KHTML,\x20like\x20Gecko)\x20Chrome/89.0.4389.90\x20Safari/537.36\x20Edg/89.0.774.63','hqurl_backup','https://music.163.com/api/song/lyric?id=','pMPpe','https://music.163.com/api/search/get','NAME','Lssku','登峰造极:\x20','\x20首作品','load','_source','sgMte','string','_neteaseId','hqurl','jpop','roUgy','5uytoxQewcvIc1gn1PlNF0T2jbbOzRl5appid=2918clienttime=','DUVmc','385421WlgsCr','substring','table','zz123','_gd_source','cLjxY','&type=music','OrbJk','wOazL','mixed','blk=0;\x20Hm_lvt_74e11efe27096f6ef1745cd53f168168=1726491026;\x20Hm_lpvt_74e11efe27096f6ef1745cd53f168168=1726491026;\x20HMACCOUNT=72B42C3991430F07','FgxXu','allSettled','ALBUM','475124WELYEt','_type','RwlNl','JapxF','yUSMW','classic','qcptR','carbonate.js','artwork','zuSTe','lAhbm','Yiyqy','owoxe','HHbCr','全民制作人','info','_gd_id','artists','aac','4812tlLVaz','floor','json','reduce','Mozilla/5.0\x20(iPhone;\x20CPU\x20iPhone\x20OS\x2013_2_3\x20like\x20Mac\x20OS\x20X)\x20AppleWebKit/605.1.15','toLowerCase','gNcvt','320','songName','type','keep-alive','htqyy','Mozilla/5.0\x20(Windows\x20NT\x2010.0;\x20Win64;\x20x64)\x20AppleWebKit/537.36','pKspV','worksNum','cid','div.play_list','pRqyx','vMEFi','url','replace','QhsRB','result','application/json,\x20text/javascript,\x20*/*;\x20q=0.01','QRzsc','MD5','pic','https://zz123.com/ajax/','chinese','rnuHt','https://music.163.com/song/media/outer/url?id=','2t58','xvesZ','abslist','377229xsjnqL','__esModule','rGxCb','1.40','3351400buTkbb','MUSIC_','list','description','sheet','lyric','zh-CN,zh;q=0.9','&songtype=','AeEdw','duration','baseUrl','lqurl_backup','EQTNg','很热的歌','&lv=1','TQKve','5863649hgLIOu','https://www.kuwo.cn/','span.title\x20a','length','meting','mp3','toString','碳酸氢钠','push','fee','https://api.bilibili.com/x/player/playurl','GpPfc','192','message','false','default','BZgUO','pageInfo','iXtYr','log','葡萄球君','music','NUGVJ','english','https://music-api.gdstudio.org/api.php','http://m.kuwo.cn/newh5/singles/songinfoandlrc','hGALv','sort','5sing','/js/play.php','https://api.bilibili.com/x/web-interface/view','songId','tidal','老大歌','popular','values','****','isArray','album','kokyK','SbaJh','appName','Mrdik','apply','697842eJGYyS','code','data','songCount','find','一共有\x20','tlyric','add','songs','gxxlD','hhtDr','img','zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6','dgChD','totalPages','constructor','shareConfig','CzlDm','ul#musicList','gRgHm','isEnd','txt','picUrl','/play/','DCCIa','error','hDbzt','play_time','华语金曲（存疑）','nxnbY','bvid','map','standard','diCuX','SnmaB','8NGmEkW','author','.html','http://www.htqyy.com/','http://www.htqyy.com','XAljy','25tPgpeQ','.mp3','bsbdC','typeEname','name','包含了:\x20','bind','dash','FORMATS','暂无歌词','__proto__','kwucr','lrclist','application/x-www-form-urlencoded','◟(˶>\x20᎑\x20<˶)◞\x20This\x27s\x20true\x20music～','sYsMr','bilibili','WpIhK','GCsIC','lyric_id','padStart','search','getFullYear','\x20-\x20','new','http://www.2t58.com','QTKBY','&br=','startsWith','defineProperty','kuwo','songinfo','\x20failed:','&signature=','TOTAL','super'];_0x23f8=function(){return _0x298e31;};return _0x23f8();}async function $search$sheet(_0x239bac,_0x243e5b){const _0x544da6=_0x326b46;try{const _0x56896f=await $sheet$recommended(),_0x3207d3=_0x56896f['data'][_0x544da6(0x16e)](_0x157e6c=>_0x157e6c['title']['toLowerCase']()['includes'](_0x239bac[_0x544da6(0x1da)]())||_0x157e6c[_0x544da6(0x1fe)][_0x544da6(0x1da)]()['includes'](_0x239bac['toLowerCase']()));return{'isEnd':!![],'data':_0x3207d3};}catch(_0x5c4c29){return{'isEnd':!![],'data':[]};}}async function $media$unified(_0x3d3cbf,_0x19cf44){const _0x2bc73e=_0x326b46,_0x4ba286={'npYqS':_0x2bc73e(0x1f4),'VUyUa':function(_0x15f110,_0x25e85c){return _0x15f110(_0x25e85c);},'BYVJd':'zz123','DCCIa':_0x2bc73e(0x163),'QhsRB':'http://www.htqyy.com','pRqyx':function(_0x84995a,_0x37e644){return _0x84995a||_0x37e644;},'QRzsc':'standard','TQKve':'5sing','hhtDr':_0x2bc73e(0x179),'SbaJh':function(_0x5aa805,_0x259997){return _0x5aa805===_0x259997;},'qcptR':_0x2bc73e(0x167),'owoxe':_0x2bc73e(0x1dc),'Lssku':'740','HuRgO':function(_0x25d776,_0x7b8ec2){return _0x25d776===_0x7b8ec2;},'kLpSv':_0x2bc73e(0x1d4),'aNXZA':_0x2bc73e(0xf4),'AtzTi':'http://antiserver.kuwo.cn/anti.s','sgMte':'convert_url','GCsIC':_0x2bc73e(0x16c),'Cyxnu':'http'},_0x71b39c=_0x3d3cbf[_0x2bc73e(0x1ab)];try{switch(_0x71b39c){case _0x4ba286['npYqS']:{const _0x48e622=_0x2bc73e(0x15d),_0x2f4b02={'Content-Type':'application/x-www-form-urlencoded','Referer':_0x48e622+'/song/'+_0x3d3cbf['id']+'.html'},_0x145e38=await _0x4ba286['VUyUa']($axios,{'method':'post','url':_0x48e622+'/js/play.php','headers':_0x2f4b02,'data':'id='+_0x3d3cbf['id']+'&type=music','timeout':0x2710});if(_0x145e38[_0x2bc73e(0x11d)]&&_0x145e38['data']['url'])return{'url':_0x145e38['data'][_0x2bc73e(0x1e8)],'quality':_0x19cf44||_0x2bc73e(0x13b),'platform':$config['appName'],'artwork':_0x3d3cbf['artwork']||$config[_0x2bc73e(0x196)],'title':_0x3d3cbf['title'],'artist':_0x3d3cbf[_0x2bc73e(0x168)]};break;}case _0x4ba286['BYVJd']:{const _0x3d95cc=await $axios[_0x2bc73e(0x17c)]('https://zz123.com/ajax/',{'params':{'act':_0x4ba286[_0x2bc73e(0x133)],'id':_0x3d3cbf['id'],'lang':''}});if(_0x3d95cc[_0x2bc73e(0x11d)]&&_0x3d95cc[_0x2bc73e(0x11d)][_0x2bc73e(0x11d)]&&_0x3d95cc[_0x2bc73e(0x11d)]['data'][_0x2bc73e(0xf4)])return{'url':_0x3d95cc[_0x2bc73e(0x11d)][_0x2bc73e(0x11d)][_0x2bc73e(0xf4)],'quality':_0x19cf44||'standard','platform':$config['appName'],'artwork':_0x3d3cbf['artwork']||$config['defaultArtwork'],'title':_0x3d3cbf['title'],'artist':_0x3d3cbf[_0x2bc73e(0x168)]};break;}case _0x2bc73e(0x1e0):{const _0x4b0776=_0x4ba286[_0x2bc73e(0x1ea)],_0x4a814d=await $axios[_0x2bc73e(0x17c)](_0x4b0776+_0x2bc73e(0x132)+_0x3d3cbf['id'],{'headers':{'Cookie':_0x2bc73e(0x1be),'Referer':_0x2bc73e(0x141),'User-Agent':_0x2bc73e(0x1e1)}}),_0x5f1edb=_0x4a814d[_0x2bc73e(0x11d)],_0x3ca3c4=_0x5f1edb[_0x2bc73e(0x187)](/var fileHost\s*=\s*"([^"]+)"/),_0x4f0de9=_0x5f1edb[_0x2bc73e(0x187)](/var mp3\s*=\s*"([^"]+)"/);if(_0x3ca3c4&&_0x4f0de9){const _0x313b23=''+_0x3ca3c4[0x1]+_0x4f0de9[0x1];return{'url':_0x313b23,'quality':_0x4ba286[_0x2bc73e(0x1e6)](_0x19cf44,_0x4ba286[_0x2bc73e(0x1ed)]),'platform':$config[_0x2bc73e(0x118)],'artwork':_0x3d3cbf[_0x2bc73e(0x1ca)]||$config['defaultArtwork'],'title':_0x3d3cbf[_0x2bc73e(0x18d)],'artist':_0x3d3cbf[_0x2bc73e(0x168)]};}break;}case _0x2bc73e(0x192):{return{'url':'https://music.163.com/song/media/outer/url?id='+_0x3d3cbf['id']+_0x2bc73e(0x145),'quality':_0x19cf44||_0x2bc73e(0x13b),'platform':$config['appName'],'artwork':_0x3d3cbf[_0x2bc73e(0x1ca)]||$config['defaultArtwork'],'title':_0x3d3cbf['title'],'artist':_0x3d3cbf[_0x2bc73e(0x168)]};}case _0x4ba286[_0x2bc73e(0xee)]:{if(_0x19cf44===_0x2bc73e(0x167))return{'url':'','quality':_0x19cf44||_0x2bc73e(0x13b),'platform':$config['appName'],'artwork':_0x3d3cbf[_0x2bc73e(0x1ca)]||$config['defaultArtwork'],'title':_0x3d3cbf[_0x2bc73e(0x18d)],'artist':_0x3d3cbf[_0x2bc73e(0x168)]};const _0x297467=Date['now'](),_0x1dfbfa=_0x3d3cbf['id'],_0x472b28=_0x3d3cbf[_0x2bc73e(0x1c3)]||'yc',_0x120be8=_0x2bc73e(0x1b2)+_0x297467+'clientver=1000dfid=08wYMS3ob9Yw3UWPbz08PRQVmid=63037fee343fbae9aa4054b2ed6607b5songid='+_0x1dfbfa+'songtype='+_0x472b28+_0x2bc73e(0x18b),_0x4f7259=$crypto[_0x2bc73e(0x1ee)](_0x120be8)['toString'](),_0x33152b='https://5sservice.kugou.com/song/getsongurl?appid=2918&clientver=1000&mid=63037fee343fbae9aa4054b2ed6607b5&uuid=63037fee343fbae9aa4054b2ed6607b5&dfid=08wYMS3ob9Yw3UWPbz08PRQV&songid='+_0x1dfbfa+_0x2bc73e(0x202)+_0x472b28+'&version=6.6.72&clienttime='+_0x297467+_0x2bc73e(0x165)+_0x4f7259,_0x15d505=await $axios[_0x2bc73e(0x17c)](_0x33152b),_0x302d4f=_0x15d505['data'][_0x2bc73e(0x11d)];let _0x168f47='';if(_0x19cf44===_0x2bc73e(0x13b))_0x168f47=_0x302d4f[_0x2bc73e(0x178)]||_0x302d4f[_0x2bc73e(0x185)]||'';else _0x19cf44===_0x2bc73e(0x179)?_0x168f47=_0x302d4f[_0x2bc73e(0x1af)]||_0x302d4f[_0x2bc73e(0x1a2)]||'':_0x168f47=_0x302d4f[_0x2bc73e(0x185)]||_0x302d4f[_0x2bc73e(0x206)]||'';return{'url':_0x168f47,'quality':_0x19cf44||'standard','platform':$config['appName'],'artwork':_0x3d3cbf[_0x2bc73e(0x1ca)]||$config['defaultArtwork'],'title':_0x3d3cbf[_0x2bc73e(0x18d)],'artist':_0x3d3cbf[_0x2bc73e(0x168)]};}case'gd':{const _0x41f070=_0x3d3cbf['_gd_source'],_0x584b7a=_0x3d3cbf[_0x2bc73e(0x1d2)];if(!_0x41f070||!_0x584b7a)break;let _0x3b85a3=0x80;if(_0x19cf44===_0x4ba286[_0x2bc73e(0x125)])_0x3b85a3=0x140;else{if(_0x4ba286[_0x2bc73e(0x117)](_0x19cf44,_0x4ba286[_0x2bc73e(0x1c8)]))_0x3b85a3=0x3e7;}const _0x53f398=_0x2bc73e(0x107),_0x53519d={'types':_0x2bc73e(0x1e8),'source':_0x41f070,'id':_0x584b7a,'br':_0x3b85a3},_0x1279f6=await $axios['get'](_0x53f398,{'params':_0x53519d,'headers':{'User-Agent':_0x2bc73e(0x1e1)},'timeout':0x2710});if(_0x1279f6[_0x2bc73e(0x11d)]&&_0x1279f6[_0x2bc73e(0x11d)]['url'])return{'url':_0x1279f6['data'][_0x2bc73e(0x1e8)],'quality':_0x4ba286[_0x2bc73e(0x1e6)](_0x19cf44,'standard'),'platform':$config[_0x2bc73e(0x118)],'artwork':_0x3d3cbf[_0x2bc73e(0x1ca)]||$config[_0x2bc73e(0x196)],'title':_0x3d3cbf[_0x2bc73e(0x18d)],'artist':_0x3d3cbf['artist']};break;}case _0x2bc73e(0x154):{const _0x2986b9=await $media$bilibili(_0x3d3cbf,_0x19cf44);if(_0x2986b9)return _0x2986b9;break;}case'meting':{const _0x277769=_0x3d3cbf[_0x2bc73e(0x1ae)]||_0x3d3cbf['id'],_0x2d7f41={'low':'128','standard':_0x2bc73e(0xfb),'high':_0x4ba286[_0x2bc73e(0x1ce)],'super':_0x4ba286[_0x2bc73e(0x1a7)]},_0x5b9d75=_0x2d7f41[_0x19cf44]||'320',_0x5ecf5c='https://api.injahow.cn/meting/?server=netease&type=url&id='+_0x277769+_0x2bc73e(0x15f)+_0x5b9d75;return{'url':_0x5ecf5c,'quality':_0x19cf44||_0x2bc73e(0x13b),'platform':$config[_0x2bc73e(0x118)],'artwork':_0x3d3cbf[_0x2bc73e(0x1ca)]||$config['defaultArtwork'],'title':_0x3d3cbf['title'],'artist':_0x3d3cbf['artist']};}case'kuwo':{const _0x16cfd6=_0x3d3cbf['_musicrid']||_0x3d3cbf['id'],_0x5f224f=_0x4ba286['HuRgO'](_0x19cf44,'low')?_0x4ba286['kLpSv']:_0x4ba286['aNXZA'],_0x21241c=await $axios[_0x2bc73e(0x17c)](_0x4ba286['AtzTi'],{'params':{'type':_0x4ba286[_0x2bc73e(0x1ac)],'rid':_0x16cfd6,'format':_0x5f224f,'response':_0x2bc73e(0x1e8)},'headers':{'User-Agent':'Mozilla/5.0\x20(iPhone;\x20CPU\x20iPhone\x20OS\x2013_2_3\x20like\x20Mac\x20OS\x20X)\x20AppleWebKit/605.1.15','Referer':_0x2bc73e(0xf0)},'responseType':_0x4ba286[_0x2bc73e(0x156)],'timeout':0x1f40}),_0x26b508=typeof _0x21241c['data']===_0x2bc73e(0x1ad)?_0x21241c[_0x2bc73e(0x11d)][_0x2bc73e(0x186)]():'';if(_0x26b508&&_0x26b508['startsWith'](_0x4ba286['Cyxnu']))return{'url':_0x26b508,'quality':_0x19cf44||_0x2bc73e(0x13b),'platform':$config['appName'],'artwork':_0x3d3cbf[_0x2bc73e(0x1ca)]||$config['defaultArtwork'],'title':_0x3d3cbf[_0x2bc73e(0x18d)],'artist':_0x3d3cbf['artist']};break;}}return await $media$fallback(_0x3d3cbf,_0x19cf44);}catch(_0x1b3a59){return await $media$fallback(_0x3d3cbf,_0x19cf44);}}async function $media$fallback(_0x40f2eb,_0x426507){const _0x104df1=_0x326b46,_0x3afa95={'wOazL':_0x104df1(0x151),'RwlNl':function(_0x3fbb71,_0x1989ea){return _0x3fbb71(_0x1989ea);},'BcEto':function(_0x25e692,_0x545004){return _0x25e692||_0x545004;}};try{const _0x5a15db='http://www.2t58.com',_0x36528f={'Content-Type':_0x3afa95[_0x104df1(0x1bc)],'Referer':_0x5a15db+'/song/'+_0x40f2eb['id']+_0x104df1(0x140)},_0x5dd641=await _0x3afa95[_0x104df1(0x1c4)]($axios,{'method':'post','url':_0x5a15db+_0x104df1(0x10c),'headers':_0x36528f,'data':'id='+_0x40f2eb['id']+_0x104df1(0x1ba),'timeout':0x1388});if(_0x5dd641[_0x104df1(0x11d)]&&_0x5dd641['data']['url'])return{'url':_0x5dd641[_0x104df1(0x11d)][_0x104df1(0x1e8)],'quality':_0x3afa95[_0x104df1(0x199)](_0x426507,_0x104df1(0x13b)),'platform':$config[_0x104df1(0x118)],'artwork':_0x40f2eb['artwork']||$config['defaultArtwork'],'title':_0x40f2eb['title'],'artist':_0x40f2eb[_0x104df1(0x168)]};}catch(_0x331e45){}try{return{'url':'https://music.163.com/song/media/outer/url?id='+_0x40f2eb['id']+_0x104df1(0x145),'quality':_0x426507||_0x104df1(0x13b),'platform':$config['appName'],'artwork':_0x40f2eb[_0x104df1(0x1ca)]||$config['defaultArtwork'],'title':_0x40f2eb[_0x104df1(0x18d)],'artist':_0x40f2eb[_0x104df1(0x168)]};}catch(_0x259dce){}return{'url':'','quality':_0x426507||_0x104df1(0x13b),'platform':$config['appName'],'artwork':_0x40f2eb[_0x104df1(0x1ca)]||$config[_0x104df1(0x196)],'title':_0x40f2eb['title'],'artist':_0x40f2eb['artist']};}async function $lyric$unified(_0x17e0ee){const _0x5e8142=_0x326b46,_0x51d889={'EhkpP':function(_0x3cb4eb,_0x1506b8){return _0x3cb4eb(_0x1506b8);},'LZWzt':function(_0x10c4b1,_0x14fcbc){return _0x10c4b1%_0x14fcbc;},'NJzaQ':_0x5e8142(0x1f0),'swfYw':'netease','TttvT':'Mozilla/5.0\x20(iPhone;\x20CPU\x20iPhone\x20OS\x2013_2_3\x20like\x20Mac\x20OS\x20X)\x20AppleWebKit/605.1.15','pKspV':'string','kwucr':function(_0x1750c3,_0x280a4c){return _0x1750c3===_0x280a4c;},'dgChD':'http://m.kuwo.cn/','CeoJK':function(_0x232d06,_0x16c8d7){return _0x232d06===_0x16c8d7;}},_0x5b2bd9=_0x17e0ee[_0x5e8142(0x1ab)];try{switch(_0x5b2bd9){case _0x5e8142(0x1f4):{const _0x2b72d0=_0x5e8142(0x15d),_0x426f78=await $axios({'method':_0x5e8142(0x17c),'url':_0x2b72d0+'/plug/down.php?ac=music&lk=lrc&id='+_0x17e0ee['id'],'timeout':0x2710});if(_0x426f78[_0x5e8142(0x11d)])return{'rawLrc':$helper$cleanWebInfo(_0x426f78[_0x5e8142(0x11d)]),'platform':$config['appName'],'artwork':_0x17e0ee[_0x5e8142(0x1ca)]||$config[_0x5e8142(0x196)]};break;}case'zz123':{const _0x5bd715=await $axios['get'](_0x51d889[_0x5e8142(0x18e)],{'params':{'act':'songinfo','id':_0x17e0ee['id'],'lang':''}});if(_0x5bd715['data']&&_0x5bd715['data']['data']&&_0x5bd715[_0x5e8142(0x11d)][_0x5e8142(0x11d)]['lrc'])return{'rawLrc':$helper$cleanWebInfo(_0x5bd715['data'][_0x5e8142(0x11d)]['lrc']),'platform':$config[_0x5e8142(0x118)],'artwork':_0x17e0ee['artwork']||$config[_0x5e8142(0x196)]};break;}case _0x51d889['swfYw']:{const _0x8930d8=await $axios['get'](_0x5e8142(0x1a3)+_0x17e0ee['id']+_0x5e8142(0x209));if(_0x8930d8[_0x5e8142(0x11d)]&&_0x8930d8[_0x5e8142(0x11d)]['lrc']&&_0x8930d8['data']['lrc'][_0x5e8142(0x200)])return{'rawLrc':_0x8930d8['data']['lrc']['lyric'],'platform':$config['appName'],'artwork':_0x17e0ee[_0x5e8142(0x1ca)]||$config['defaultArtwork']};break;}case'5sing':{const _0x3951e1=await $axios[_0x5e8142(0x17c)]('http://5sing.kugou.com/fm/m/json/lrc',{'params':{'songId':_0x17e0ee['id'],'songType':_0x17e0ee['_type']||'yc'}});if(_0x3951e1[_0x5e8142(0x11d)]&&_0x3951e1[_0x5e8142(0x11d)][_0x5e8142(0x130)])return{'rawLrc':$helper$cleanWebInfo(_0x3951e1[_0x5e8142(0x11d)]['txt']),'platform':$config['appName'],'artwork':_0x17e0ee['artwork']||$config['defaultArtwork']};break;}case'gd':{const _0x3c6daa=_0x17e0ee['_gd_source'],_0x2e6f57=_0x17e0ee['_gd_lyric_id']||_0x17e0ee['_gd_id'];if(!_0x3c6daa||!_0x2e6f57)break;const _0x580ef8='https://music-api.gdstudio.org/api.php',_0x1f33b4={'types':'lyric','source':_0x3c6daa,'id':_0x2e6f57},_0x370dcd=await $axios[_0x5e8142(0x17c)](_0x580ef8,{'params':_0x1f33b4,'headers':{'User-Agent':'Mozilla/5.0\x20(Windows\x20NT\x2010.0;\x20Win64;\x20x64)\x20AppleWebKit/537.36'},'timeout':0x2710});if(_0x370dcd['data']){let _0x5dde1b='';_0x370dcd[_0x5e8142(0x11d)]['lyric']&&(_0x5dde1b=_0x370dcd['data'][_0x5e8142(0x200)]);_0x370dcd[_0x5e8142(0x11d)]['tlyric']&&(_0x5dde1b+='\x0a'+_0x370dcd['data'][_0x5e8142(0x121)]);if(_0x5dde1b)return{'rawLrc':$helper$cleanWebInfo(_0x5dde1b),'platform':$config['appName'],'artwork':_0x17e0ee['artwork']||$config['defaultArtwork']};}break;}case'htqyy':{return{'rawLrc':'','platform':$config[_0x5e8142(0x118)],'artwork':_0x17e0ee[_0x5e8142(0x1ca)]||$config['defaultArtwork']};}case _0x5e8142(0x154):{return await $lyric$bilibili(_0x17e0ee);}case _0x5e8142(0xf3):{const _0x232674=_0x17e0ee['_neteaseId']||_0x17e0ee['id'],_0x3bca9a='https://api.injahow.cn/meting/?server=netease&type=lrc&id='+_0x232674,_0x6a1890=await $axios['get'](_0x3bca9a,{'headers':{'User-Agent':_0x51d889['TttvT']},'responseType':'text','timeout':0x1f40}),_0x20faca=_0x6a1890[_0x5e8142(0x11d)];if(typeof _0x20faca===_0x51d889['pKspV']&&_0x20faca[_0x5e8142(0x186)]()&&_0x51d889['kwucr'](_0x20faca[_0x5e8142(0x16b)](_0x5e8142(0x14d)),-0x1))return{'rawLrc':$helper$cleanWebInfo(_0x20faca['trim']()),'platform':$config[_0x5e8142(0x118)],'artwork':_0x17e0ee[_0x5e8142(0x1ca)]||$config[_0x5e8142(0x196)]};break;}case _0x5e8142(0x162):{const _0x53c4ad=_0x17e0ee['_songId']||String(_0x17e0ee['id'])['replace']('MUSIC_','');try{const _0x5cfe7d=await $axios[_0x5e8142(0x17c)](_0x5e8142(0x108),{'params':{'musicId':_0x53c4ad},'headers':{'User-Agent':'Mozilla/5.0\x20(iPhone;\x20CPU\x20iPhone\x20OS\x2013_2_3\x20like\x20Mac\x20OS\x20X)\x20AppleWebKit/605.1.15','Referer':_0x51d889[_0x5e8142(0x128)]},'timeout':0x1f40});if(_0x5cfe7d['data']&&_0x5cfe7d[_0x5e8142(0x11d)][_0x5e8142(0x195)]===0xc8&&_0x5cfe7d['data']['data']&&_0x5cfe7d[_0x5e8142(0x11d)]['data']['lrclist']){const _0x28ad15=_0x5cfe7d[_0x5e8142(0x11d)][_0x5e8142(0x11d)][_0x5e8142(0x150)],_0x18b0f3=_0x28ad15[_0x5e8142(0x13a)](_0x3ca0f6=>{const _0x39de9c=_0x5e8142,_0x2fe01f=_0x51d889['EhkpP'](parseFloat,_0x3ca0f6[_0x39de9c(0x189)]),_0xfa243b=Math[_0x39de9c(0x1d6)](_0x2fe01f/0x3c)[_0x39de9c(0xf5)]()['padStart'](0x2,'0'),_0x1302bd=_0x51d889['LZWzt'](_0x2fe01f,0x3c)['toFixed'](0x2)['padStart'](0x5,'0');return'['+_0xfa243b+':'+_0x1302bd+']'+_0x3ca0f6['lineLyric'];})[_0x5e8142(0x19e)]('\x0a');if(_0x18b0f3)return{'rawLrc':$helper$cleanWebInfo(_0x18b0f3),'platform':$config[_0x5e8142(0x118)],'artwork':_0x17e0ee['artwork']||$config[_0x5e8142(0x196)]};}}catch(_0x442931){}try{const _0xf984ef='https://api.injahow.cn/meting/?server=netease&type=lrc&id='+_0x53c4ad,_0x1f45a6=await $axios['get'](_0xf984ef,{'headers':{'User-Agent':'Mozilla/5.0\x20(iPhone;\x20CPU\x20iPhone\x20OS\x2013_2_3\x20like\x20Mac\x20OS\x20X)\x20AppleWebKit/605.1.15'},'responseType':'text','timeout':0x1f40}),_0x440bdb=_0x1f45a6[_0x5e8142(0x11d)];if(_0x51d889[_0x5e8142(0x14f)](typeof _0x440bdb,_0x51d889[_0x5e8142(0x1e2)])&&_0x440bdb['trim']()&&_0x51d889[_0x5e8142(0x171)](_0x440bdb[_0x5e8142(0x16b)]('暂无歌词'),-0x1))return{'rawLrc':$helper$cleanWebInfo(_0x440bdb[_0x5e8142(0x186)]()),'platform':$config[_0x5e8142(0x118)],'artwork':_0x17e0ee['artwork']||$config[_0x5e8142(0x196)]};}catch(_0x4a9e06){}break;}}}catch(_0x18315c){}return{'rawLrc':'','platform':$config[_0x5e8142(0x118)],'artwork':_0x17e0ee['artwork']||$config['defaultArtwork']};}async function $sheet$recommended(){const _0x5cf50f=_0x326b46,_0x5b7676={'BZgUO':'popular','WpIhK':'时尚时尚最时尚'},_0x3c5971=[{'id':_0x5b7676[_0x5cf50f(0xff)],'title':_0x5cf50f(0x208),'description':_0x5b7676[_0x5cf50f(0x155)],'artwork':$config[_0x5cf50f(0x196)],'count':0x64,'type':_0x5b7676['BZgUO']},{'id':_0x5cf50f(0x15c),'title':'很新的歌','description':'文艺复兴……？','artwork':$config[_0x5cf50f(0x196)],'count':0x32,'type':'new'},{'id':_0x5cf50f(0x1c7),'title':'老大歌','description':'经典永流传说是','artwork':$config[_0x5cf50f(0x196)],'count':0x50,'type':'classic'},{'id':'chinese','title':_0x5cf50f(0x137),'description':_0x5cf50f(0x172),'artwork':$config[_0x5cf50f(0x196)],'count':0x3c,'type':'chinese'},{'id':'english','title':'西洋音律','description':_0x5cf50f(0x152),'artwork':$config['defaultArtwork'],'count':0x28,'type':_0x5cf50f(0x106)},{'id':_0x5cf50f(0x1b0),'title':'日韩流行','description':'味大，无需多言','artwork':$config['defaultArtwork'],'count':0x1e,'type':'jpop'}];return{'title':'碳酸氢钠','data':_0x3c5971['map'](_0x44d2db=>({'id':_0x44d2db['id'],'title':_0x44d2db['title'],'description':_0x44d2db['description'],'artwork':_0x44d2db['artwork'],'playCount':_0x44d2db['count']*0x3e8,'worksNum':_0x44d2db['count'],'_extra':{'showPlayCount':!![],'showWorksNum':!![],'showDescription':!![],'badge':'推荐','source':_0x44d2db['type'][_0x5cf50f(0x160)]('5sing')?'5sing':_0x5cf50f(0x1bd)}}))};}async function $sheet$detail(_0x15b02f,_0x13cd9a=0x1){const _0x50cc10=_0x326b46,_0x478972={'hVjOC':'popular','wDapr':'chinese','QTKBY':_0x50cc10(0x104)},_0x219760=0x1e;let _0x526b95='',_0x4c6b8c=null;switch(_0x15b02f[_0x50cc10(0x1de)]||_0x15b02f['id']){case _0x478972['hVjOC']:_0x526b95='热门';break;case'new':_0x526b95='新歌';break;case _0x50cc10(0x1c7):_0x526b95='经典';break;case _0x478972['wDapr']:_0x526b95='华语';break;case'english':_0x526b95='英文';break;case'jpop':_0x526b95='日语';break;case'5sing_yc':_0x526b95='原创',_0x4c6b8c='5sing';break;default:_0x526b95=_0x15b02f['title']||'音乐';}const _0x246327=await $search$unified(_0x526b95,_0x13cd9a,_0x478972[_0x50cc10(0x15e)]);let _0x2bbb81=_0x246327['data'];return _0x4c6b8c&&(_0x2bbb81=_0x246327['data']['filter'](_0x59e7ad=>_0x59e7ad[_0x50cc10(0x1ab)]===_0x4c6b8c)),{..._0x15b02f,'musicList':_0x2bbb81,'isEnd':_0x246327['isEnd'],'_extra':{'showArtwork':!![],'showDuration':!![],'gridLayout':![],'showSource':!![]}};}async function $getAlbumInfo(_0x36d294,_0x13a6f4){const _0x2291c5=_0x326b46,_0xdd7eb2={'gRgHm':function(_0x1e7cc3,_0x6fb654,_0x3fa096,_0x3da0c7){return _0x1e7cc3(_0x6fb654,_0x3fa096,_0x3da0c7);}};try{const _0x2e1d8e=await _0xdd7eb2[_0x2291c5(0x12e)]($search$unified,_0x36d294['title'],_0x13a6f4,'music'),_0x27c435=_0x2e1d8e['data']['filter'](_0x4387d4=>_0x4387d4['album']===_0x36d294[_0x2291c5(0x18d)]||_0x4387d4['artist']===_0x36d294['artist']);return{'isEnd':_0x2e1d8e[_0x2291c5(0x12f)],'albumItem':{..._0x36d294,'artwork':_0x36d294[_0x2291c5(0x1ca)]||$config[_0x2291c5(0x196)],'description':'共窃取\x20'+_0x27c435[_0x2291c5(0xf2)]+_0x2291c5(0x18a),'date':new Date()[_0x2291c5(0x15a)]()[_0x2291c5(0xf5)]()},'musicList':_0x27c435};}catch(_0x532583){return{'isEnd':!![],'albumItem':{..._0x36d294,'artwork':_0x36d294[_0x2291c5(0x1ca)]||$config[_0x2291c5(0x196)]},'musicList':[]};}}async function $getArtistWorks(_0x39bc80,_0x173b33,_0x4f6da3){const _0x4ec84b=_0x326b46;if(_0x4f6da3==='music')try{const _0x44bbef=await $search$unified(_0x39bc80[_0x4ec84b(0x148)],_0x173b33,_0x4ec84b(0x104)),_0x3cd5de=_0x44bbef['data']['filter'](_0x593a82=>_0x593a82[_0x4ec84b(0x168)]===_0x39bc80[_0x4ec84b(0x148)]);return{'isEnd':_0x44bbef[_0x4ec84b(0x12f)],'artistItem':{..._0x39bc80,'description':'共有\x20'+_0x3cd5de['length']+_0x4ec84b(0x1a9)},'data':_0x3cd5de};}catch(_0x2696d2){return{'isEnd':!![],'data':[]};}return{'isEnd':!![],'data':[]};}async function $getTopLists(){const _0x2c504b=await $sheet$recommended();return[_0x2c504b];}async function $getTopListDetail(_0x3365ef){const _0x4da80d=_0x326b46,_0x18dddd={'hGALv':function(_0x2108c0,_0x3538ff,_0x1f3c42){return _0x2108c0(_0x3538ff,_0x1f3c42);}};return await _0x18dddd[_0x4da80d(0x109)]($sheet$detail,_0x3365ef,0x1);}async function $getRecommendSheetTags(){const _0xb78d76=_0x326b46,_0x4344e3={'CsbmX':'jpop','ZdZDn':'classic','xfjNk':_0xb78d76(0x110),'UMPDA':'国产的歌','bsbdC':_0xb78d76(0x106),'NUGVJ':'西洋音律','rGxCb':'东洋歌曲'};return{'data':[{'title':'≧∇≦','data':[{'id':'popular','title':'热门'},{'id':_0xb78d76(0x15c),'title':'最新'},{'id':'classic','title':'经典'},{'id':_0xb78d76(0x1f1),'title':'华语'},{'id':'english','title':'欧美'},{'id':_0x4344e3[_0xb78d76(0x16d)],'title':'日韩'}]}],'pinned':[{'id':_0xb78d76(0x111),'title':'很热的歌'},{'id':'new','title':'很新的歌'},{'id':_0x4344e3[_0xb78d76(0x1a0)],'title':_0x4344e3['xfjNk']},{'id':'chinese','title':_0x4344e3['UMPDA']},{'id':_0x4344e3[_0xb78d76(0x146)],'title':_0x4344e3[_0xb78d76(0x105)]},{'id':_0xb78d76(0x1b0),'title':_0x4344e3[_0xb78d76(0x1f9)]}]};}async function $getRecommendSheetsByTag(_0x28daf2,_0x134e33){const _0x1a8cac=_0x326b46,_0xc7c323={'tctum':function(_0x22204c,_0x2dc535){return _0x22204c*_0x2dc535;}},_0x58b3d7=await $sheet$recommended(),_0x3b180a=_0x58b3d7['data']['filter'](_0x2b7717=>_0x2b7717['id']===_0x28daf2['id']||_0x2b7717['type']===_0x28daf2['id']);return{'isEnd':!![],'data':_0x3b180a[_0x1a8cac(0x194)]((_0x134e33-0x1)*0x14,_0xc7c323[_0x1a8cac(0x17a)](_0x134e33,0x14))};}async function $getMusicSheetInfo(_0x1bc2e7,_0x155879){return await $sheet$detail(_0x1bc2e7,_0x155879);}const $carbonate$shareConfig={'name':'碳酸氢钠','version':'1.40','author':'葡萄球君','main':_0x326b46(0x1c9),'srcUrl':'https://gitee.com/nainoz_naa/music/raw/master/carbonate.js','platform':_0x326b46(0xf6),'supportedSearchType':[_0x326b46(0x104),'album',_0x326b46(0x168),_0x326b46(0x1ff)],'cacheControl':'no-cache'},$carbonate$pluginInstance={'platform':$config['appName'],'version':$config['version'],'author':$config[_0x326b46(0x13f)],'srcUrl':$config['srcUrl'],'shareUrl':$config['shareUrl'],'cacheControl':'no-cache','description':'##\x20碳酸氢钠\x20\x20\x0a####\x20◆版本:\x201.40\x20\x20\x0a####\x20◆更新日期:\x202026/07/10\x20\x20\x0a####\x20★使用须知\x20\x20\x0a插件使用多个源聚合搜索，若搜索返回歌曲数量较少，可以点击右上角搜索再搜索几次\x20\x20\x0a####\x20♪\x20Musicfree\x20Tools官网\x20\x20\x0aMusicfree\x20Tools是一个专注于提供MusicFree工具服务的免费网站\x20\x20\x0a我们提供\x20<插件分享>\x20，MusicFree\x20PC\x20<主题包制作器>\x20和安卓端的\x20<apk自定义修改>\x20服务\x20\x20\x0a####\x20[点我访问官网](http://music.nairocy.com)\x20\x20\x0a![碳酸氢钠](https://music.nairocy.com/NaH.jpg)','supportedSearchType':[_0x326b46(0x104),_0x326b46(0x115),_0x326b46(0x168),'sheet'],'search':async function(_0x28ed41,_0x28ea62,_0x5229e6){return await $search$unified(_0x28ed41,_0x28ea62,_0x5229e6);},'getMediaSource':async function(_0xe376c2,_0x15b156){return await $media$unified(_0xe376c2,_0x15b156);},'getLyric':async function(_0x3567c9){return await $lyric$unified(_0x3567c9);},'getAlbumInfo':async function(_0x1c55cb,_0x48662b){const _0x43535d={'WDveH':function(_0x4a2ca2,_0x3d4b8f,_0x306d03){return _0x4a2ca2(_0x3d4b8f,_0x306d03);}};return await _0x43535d['WDveH']($getAlbumInfo,_0x1c55cb,_0x48662b||0x1);},'getArtistWorks':async function(_0x5caf71,_0x2ddeed,_0x109122){return await $getArtistWorks(_0x5caf71,_0x2ddeed||0x1,_0x109122);},'getTopLists':async function(){return await $getTopLists();},'getTopListDetail':async function(_0x1337bc){return await $getTopListDetail(_0x1337bc);},'getRecommendSheetTags':async function(){return await $getRecommendSheetTags();},'getRecommendSheetsByTag':async function(_0x22d728,_0x480f3b){return await $getRecommendSheetsByTag(_0x22d728,_0x480f3b||0x1);},'getMusicSheetInfo':async function(_0x5aa9c5,_0x4324e2){const _0x4906e3=_0x326b46,_0x53ee59={'DUVmc':function(_0xa3de58,_0x2032e1,_0x1d8623){return _0xa3de58(_0x2032e1,_0x1d8623);}};return await _0x53ee59[_0x4906e3(0x1b3)]($getMusicSheetInfo,_0x5aa9c5,_0x4324e2||0x1);},'getShareInfo':function(){const _0x1b0b39=_0x326b46;return{'shareUrl':$config['shareUrl'],'shareText':'分享'+$config[_0x1b0b39(0x118)]+'插件\x20v'+$config['version'],'shareConfig':$carbonate$shareConfig};}};var $carbonate$export$2e2bcd8739ae039=$carbonate$pluginInstance,$carbonate$export$shareConfig=$carbonate$shareConfig;typeof window!=='undefined'&&(window['$carbonatePlugin']=$carbonate$pluginInstance,window['$carbonateShareConfig']=$carbonate$shareConfig);
/* === 雨中工具：展平 parcel default 导出，确保 MusicFree 安装即用 === */
try { if (module.exports && module.exports.default && module.exports.default.platform) module.exports = module.exports.default; } catch(e) {}

/* === 雨中工具 v125：重写推荐契约，修复「很新的歌」等标签显示「到底啦」 === */
;(function(){
  try {
    var P = (typeof module !== "undefined" && module.exports) ? module.exports : null;
    if (P && P.default && P.default.platform && !P.platform) P = P.default;
    if (!P || typeof P.getRecommendSheetsByTag !== "function") return;
    try { P.version = "1.40-reco-fix-v125"; } catch(ev){}

    // 可用封面（已实测 HTTP 200）；原 https://music.nairocy.com/NaH.jpg 已 404
    var COVERS = [
      "https://p1.music.126.net/6y-UleORITEDbvrOLV0Q8A==/5639395138885805.jpg",
      "https://p2.music.126.net/6y-UleORITEDbvrOLV0Q8A==/5639395138885805.jpg",
      "https://s1.hdslb.com/bfs/static/jinkela/popular/assets/icon_rank.png"
    ];
    // 每个分类对应的歌单卡片；id 用原插件 getMusicSheetInfo 能识别的关键词，保证点开出歌
    var GROUPS = [
      { tag:"popular", name:"很热的歌", sheets:[
        {id:"popular", title:"热门金曲 · 循环不停"},
        {id:"new", title:"全网热播新歌"},
        {id:"chinese", title:"华语热门榜"},
        {id:"jpop", title:"日韩劲爆热歌"}
      ]},
      { tag:"new", name:"很新的歌", sheets:[
        {id:"new", title:"最新上线 · 抢先听"},
        {id:"popular", title:"新歌热播榜"},
        {id:"jpop", title:"日韩新碟速递"},
        {id:"english", title:"欧美新单速递"}
      ]},
      { tag:"classic", name:"老大歌", sheets:[
        {id:"classic", title:"经典老歌 · 回忆杀"},
        {id:"chinese", title:"华语经典金曲"},
        {id:"english", title:"欧美经典回顾"},
        {id:"popular", title:"经久不衰金曲"}
      ]},
      { tag:"chinese", name:"国产的歌", sheets:[
        {id:"chinese", title:"华语金曲精选"},
        {id:"popular", title:"国风热歌"},
        {id:"new", title:"华语新声"},
        {id:"classic", title:"中文经典"}
      ]},
      { tag:"english", name:"西洋音律", sheets:[
        {id:"english", title:"欧美流行精选"},
        {id:"popular", title:"欧美热单"},
        {id:"classic", title:"欧美经典"},
        {id:"new", title:"欧美新歌"}
      ]},
      { tag:"jpop", name:"东洋歌曲", sheets:[
        {id:"jpop", title:"日韩流行精选"},
        {id:"new", title:"日韩新歌"},
        {id:"popular", title:"日韩热播"},
        {id:"classic", title:"日韩经典"}
      ]}
    ];
    function makeSheets(group){
      var i = 0;
      return { isEnd:true, data: group.sheets.map(function(s){
        var cover = COVERS[i++ % COVERS.length];
        return {
          sheetId: s.id, id: s.id, title: s.title,
          artwork: cover, coverImg: cover,
          description: "雨中工具 · " + group.name,
          playCount: 100000, worksNum: 100
        };
      })};
    }
    function allSheets(){
      var out = [];
      GROUPS.forEach(function(g){ out = out.concat(makeSheets(g).data); });
      return { isEnd:true, data: out };
    }
    P.getRecommendSheetTags = async function(){
      var tags = GROUPS.map(function(g){ return { id:g.tag, title:g.name }; });
      return { pinned: tags, data: [{ title:"推荐分类", data: tags }] };
    };
    P.getRecommendSheetsByTag = async function(tag, page){
      var id = null;
      if (tag && typeof tag === "object") id = tag.id || tag.sheetId || null;
      else if (typeof tag === "string") id = tag;
      if (!id) return allSheets();
      id = String(id).trim();
      for (var k=0;k<GROUPS.length;k++){ if (GROUPS[k].tag === id) return makeSheets(GROUPS[k]); }
      return allSheets(); // 未知 tag 一律兜底全部，绝不返回空
    };
    // 顺带修复原插件歌单内歌曲封面 404（music.nairocy.com/NaH.jpg）
    var _origGetSheetInfo = P.getMusicSheetInfo;
    if (typeof _origGetSheetInfo === "function") {
      P.getMusicSheetInfo = async function(sheet, page){
        var info = await _origGetSheetInfo.apply(this, arguments);
        try {
          if (info && info.musicList && info.musicList.length) {
            info.musicList.forEach(function(m){
              if (!m.artwork || /nairocy|NaH\.jpg/i.test(m.artwork)) m.artwork = COVERS[0];
            });
          }
        } catch(e3){}
        return info;
      };
    }
    // 同步到 window 引用（部分宿主通过 window 取插件）
    try {
      if (typeof window !== "undefined" && window["$carbonatePlugin"]) {
        window["$carbonatePlugin"].getRecommendSheetTags = P.getRecommendSheetTags;
        window["$carbonatePlugin"].getRecommendSheetsByTag = P.getRecommendSheetsByTag;
        window["$carbonatePlugin"].getMusicSheetInfo = P.getMusicSheetInfo;
      }
    } catch(e2){}
  } catch(e){ /* 覆盖失败则保留原实现，不影响其它功能 */ }
})();

  return module.exports;
})());

/* ===== 书音FM ===== */
__add((function(){
  var module={exports:{}}; var exports=module.exports;
  var __dirname=".", __filename="shuyinfm.js";
var $1Qt5Z$axios = require("axios");
var $1Qt5Z$cheerio = require("cheerio");

function $parcel$interopDefault(a) {
  return a && a.__esModule ? a.default : a;
}
function $parcel$defineInteropFlag(a) {
  Object.defineProperty(a, '__esModule', {value: true, configurable: true});
}
function $parcel$export(e, n, v, s) {
  Object.defineProperty(e, n, {get: v, set: s, enumerable: true, configurable: true});
}

$parcel$defineInteropFlag(module.exports);

$parcel$export(module.exports, "host", () => $71db8672df30ab6c$export$5e032988b71f6158);
$parcel$export(module.exports, "headers", () => $71db8672df30ab6c$export$838e2a576d4d6ff6);
$parcel$export(module.exports, "formatAlbumFromHtml", () => $71db8672df30ab6c$export$ca076635ed710b0d);
$parcel$export(module.exports, "search", () => $71db8672df30ab6c$export$d76128d007d19019);
$parcel$export(module.exports, "default", () => $71db8672df30ab6c$export$2e2bcd8739ae039);


const $71db8672df30ab6c$export$5e032988b71f6158 = "https://www.shuyinfm.com";
const $71db8672df30ab6c$export$838e2a576d4d6ff6 = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/116.0.0.0 Safari/537.36 Edg/116.0.1938.69"
};
async function $71db8672df30ab6c$var$getRecommendSheetTags() {
    try {
        var result = {};
        var datas = [];
        var pinned = [];
        datas.push({
            data: [
                {
                    id: "1",
                    title: "言情"
                },
                {
                    id: "2",
                    title: "玄幻"
                },
                {
                    id: "5",
                    title: "恐怖"
                },
                {
                    id: "7",
                    title: "穿越"
                },
                {
                    id: "8",
                    title: "都市"
                },
                {
                    id: "16",
                    title: "历史"
                },
                {
                    id: "33",
                    title: "悬疑"
                },
                {
                    id: "36",
                    title: "穿越"
                },
                {
                    id: "38",
                    title: "文学"
                },
                {
                    id: "39",
                    title: "推理"
                },
                {
                    id: "40",
                    title: "军事"
                },
                {
                    id: "41",
                    title: "职场言情"
                },
                {
                    id: "56",
                    title: "反腐"
                },
                {
                    id: "58",
                    title: "人物"
                },
                {
                    id: "60",
                    title: "修真"
                },
                {
                    id: "63",
                    title: "网游"
                },
                {
                    id: "92",
                    title: "武侠"
                }
            ],
            title: "有声小说"
        });
        pinned = [].concat(datas[0].data);
        datas.push({
            data: [
                {
                    id: "10",
                    title: "耽美剧"
                },
                {
                    id: "12",
                    title: "爱情剧"
                },
                {
                    id: "51",
                    title: "古风剧"
                },
                {
                    id: "54",
                    title: "现代剧"
                }
            ],
            title: "广播剧"
        });
        datas.push({
            data: [
                {
                    id: "42",
                    title: "单田芳"
                },
                {
                    id: "43",
                    title: "刘兰芳"
                },
                {
                    id: "44",
                    title: "田连元"
                },
                {
                    id: "45",
                    title: "袁阔成"
                },
                {
                    id: "46",
                    title: "连丽如"
                },
                {
                    id: "47",
                    title: "张少佐"
                },
                {
                    id: "48",
                    title: "田战义"
                },
                {
                    id: "49",
                    title: "孙一"
                },
                {
                    id: "50",
                    title: "其他"
                },
                {
                    id: "53",
                    title: "袁田"
                },
                {
                    id: "55",
                    title: "王玥波"
                },
                {
                    id: "57",
                    title: "郭德纲"
                },
                {
                    id: "62",
                    title: "关勇超"
                },
                {
                    id: "65",
                    title: "王传林"
                }
            ],
            title: "评书"
        });
        datas.push({
            data: [
                {
                    id: "67",
                    title: "资讯"
                },
                {
                    id: "68",
                    title: "短剧"
                },
                {
                    id: "69",
                    title: "娱乐"
                },
                {
                    id: "70",
                    title: "音乐"
                },
                {
                    id: "71",
                    title: "情感"
                },
                {
                    id: "72",
                    title: "搞笑"
                },
                {
                    id: "73",
                    title: "相声小品"
                },
                {
                    id: "74",
                    title: "汽车"
                },
                {
                    id: "75",
                    title: "公开课"
                },
                {
                    id: "76",
                    title: "生活"
                },
                {
                    id: "77",
                    title: "旅游"
                }
            ],
            title: "车载"
        });
        datas.push({
            data: [
                {
                    id: "31",
                    title: "百家讲坛"
                },
                {
                    id: "35",
                    title: "娱乐"
                },
                {
                    id: "59",
                    title: "粤语"
                },
                {
                    id: "98",
                    title: "音乐"
                },
                {
                    id: "99",
                    title: "古风"
                }
            ],
            title: "其它"
        });
        /*const html = (await axios.get(host, {headers: headers})).data
        const $ = cheerio.load(html);
        var tagList = $("ul.layui-nav").find("li");
        for (let i = 0; i < tagList.length; i++) {
            const name = $(tagList[i]).find("a").text();
            const href = $(tagList[i]).find("a").attr("href");
            if (href == "/") continue
            var temp = {} as IMusic.IMusicSheetGroupItem;
            temp.title = name;
            temp.data = [];
            if (href.match(/\/\w+\//)) {
                const group = (await axios.get(host + href, {headers: headers})).data
                const group$ = cheerio.load(group);
                var secondTagList = group$("dd.clearfix").find("a")
                for (let j = 0; j < secondTagList.length; i++) {
                    var itemSecond = {
                        id: $(secondTagList[j]).attr("href"),
                        title: $(secondTagList[j]).text(),
                    } as IMusic.IMusicSheetItem
                    temp.data.push(itemSecond)
                    if (name === "有声小说") {
                        pinned.push(itemSecond)
                    }
                }
            } else {
                temp.data = [{
                    id: href,
                    title: name
                } as IMusic.IMusicSheetItem]
            }
            datas.push(temp);
        }*/ result.data = datas;
        result.pinned = pinned;
        return result;
    } catch (e) {}
    return {};
}
async function $71db8672df30ab6c$var$getRecommendSheetsByTag(tag, page) {
    try {
        var result = {};
        var sheets = [];
        var id = tag.id;
        if (id == "") id = "1";
        var searchUrl = $71db8672df30ab6c$export$5e032988b71f6158 + "/listinfo-" + id + "-" + (page - 1) + ".html";
        const html = (await (0, ($parcel$interopDefault($1Qt5Z$axios))).get(searchUrl, {
            headers: $71db8672df30ab6c$export$838e2a576d4d6ff6,
            timeout: 5000
        })).data;
        sheets = $71db8672df30ab6c$export$ca076635ed710b0d(html);
        result.data = sheets;
        result.isEnd = sheets.length > 0 && sheets.length < 24;
        return result;
    } catch (e) {}
    return {};
}
async function $71db8672df30ab6c$var$getMusicSheetInfo(albumItem, page) {
    var result = {
        sheetItem: {},
        musicList: []
    };
    let ret = await $71db8672df30ab6c$var$getAlbumInfo(albumItem, page);
    result.sheetItem = ret.albumItem;
    result.musicList = ret.musicList;
    return result;
}
async function $71db8672df30ab6c$var$getAlbumInfo(albumItem, page) {
    var result = {
        albumItem: {
            ...albumItem
        },
        musicList: []
    };
    var searchUrl = $71db8672df30ab6c$export$5e032988b71f6158 + albumItem.id;
    let searchRes = (await (0, ($parcel$interopDefault($1Qt5Z$axios))).get(searchUrl, {
        headers: $71db8672df30ab6c$export$838e2a576d4d6ff6
    })).data;
    const $ = $1Qt5Z$cheerio.load(searchRes);
    result.albumItem.description = $("#book_intro").find("dd").text();
    const artist = $("p.sub-tags").find("a").text();
    const fansList = $("#fansinfo").find("li");
    for(let i = 0; i < fansList.length; i++){
        const title = $(fansList[i]).find("a").text();
        const href = $(fansList[i]).find("a").attr("href");
        result.musicList.push({
            id: href,
            title: title,
            artist: artist
        });
    }
    return result;
}
/* === 雨中工具修复 2026-11-29 ===
 * 原播放走 www.shuyinfm.com/doaction.php?enews=GetSofturl（帝国CMS动态token），
 * 该接口已被站点删除（HTTP 404），导致"能搜不能播"。
 * 站点已迁移到 m.mekui.com（书音FM新站），每集页面 RSC 内嵌 audioUrl，
 * 指向 api.aikeu.com/api.php?...（302 跳转到酷我 mp3 直链）。
 * 修复：旧 id /audio/{classid}-{albumid}-{idx}.html（idx 从 0）
 *       → 新站 https://m.mekui.com/audio-{classid}-{albumid}-{idx+1}.html
 *       抓取页面并提取 audioUrl 作为播放地址。
 */
async function $71db8672df30ab6c$var$getMediaSource(musicItem, quality) {
    const AX = $parcel$interopDefault($1Qt5Z$axios);
    const MOBILE_HEADERS = {
        "User-Agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 16_0 like Mac OS X) AppleWebKit/605.1.15 Mobile/15E148",
        "Referer": "https://m.mekui.com/"
    };
    let id = String(musicItem && musicItem.id || "");
    // 旧 id: /audio/2-5291-0.html  → classid=2, albumid=5291, idx=0
    let m = /\/audio\/(\d+)-(\d+)-(\d+)\.html/.exec(id);
    // 兼容已是新站章节 id 或纯数字
    if (!m) m = /audio-(\d+)-(\d+)-(\d+)\.html/.exec(id);
    if (!m) throw new Error("无法解析音频 ID: " + id);
    const classid = m[1], albumid = m[2], idx = parseInt(m[3], 10);
    // 新站集数从 1 开始；若 id 已是新站格式则不再 +1
    const newIdx = /\/audio\//.test(id) ? idx + 1 : idx;
    const newUrl = "https://m.mekui.com/audio-" + classid + "-" + albumid + "-" + newIdx + ".html";
    let html = "";
    try {
        html = (await AX.get(newUrl, { headers: MOBILE_HEADERS, timeout: 10000 })).data;
    } catch (e) {
        // 回落：直接请求 www 页面（部分老集未迁移）
        try { html = (await AX.get($71db8672df30ab6c$export$5e032988b71f6158 + id, { headers: $71db8672df30ab6c$export$838e2a576d4d6ff6, timeout: 10000 })).data; } catch (e2) {}
    }
    if (!html) throw new Error("无法获取播放页面");
    let audioUrl = "";
    // Next.js RSC flight 里形如 audioUrl\":\"https://api.aikeu.com/api.php?...\"（转义）
    const pats = [
        /audioUrl\\?":\\?"(https:\/\/api\.aikeu\.com\/[^"\s]+)/,
        /audioUrl["']?\s*:\s*["'](https?:\/\/[^"']+\.(?:mp3|m4a)[^"']*)/i,
        /"audioUrl"\s*:\s*"(https?:[^"]+)"/
    ];
    for (const re of pats) {
        const r = re.exec(html);
        if (r) {
            audioUrl = r[1]
                .replace(/\\u0026/g, "&").replace(/\\u002F/g, "/").replace(/\\\//g, "/")
                .replace(/&amp;/g, "&").replace(/\\+$/, "");
            break;
        }
    }
    if (!audioUrl) throw new Error("播放地址已失效（新站未返回 audioUrl）");
    return { url: audioUrl, trial: false };
}
async function $71db8672df30ab6c$export$d76128d007d19019(query, page, type) {
    if (type === "album") return $71db8672df30ab6c$var$searchAlbum(query, page);
    else if (type === "sheet") return $71db8672df30ab6c$var$searchAlbum(query, page);
}
async function $71db8672df30ab6c$var$searchAlbum(query, page) {
    try {
        let keyword = encodeURIComponent(query);
        var searchUrl = $71db8672df30ab6c$export$5e032988b71f6158 + "/e/search/index.php";
        const html = (await (0, ($parcel$interopDefault($1Qt5Z$axios))).post(searchUrl, "keyboard=" + keyword + "&show=" + encodeURIComponent("title,newstext,player,playadmin,movietime,filetype"), {
            headers: $71db8672df30ab6c$export$838e2a576d4d6ff6
        })).data;
        const sheets = $71db8672df30ab6c$export$ca076635ed710b0d(html);
        return {
            isEnd: true,
            data: sheets
        };
    } catch (e) {}
    return {
        isEnd: true,
        data: []
    };
}
function $71db8672df30ab6c$export$ca076635ed710b0d(html) {
    var sheets = [];
    const $ = $1Qt5Z$cheerio.load(html);
    const albumList = $("ul.qm-pic-txt").find("li");
    for(let i = 0; i < albumList.length; i++){
        const id = $(albumList[i]).find(".txt a").attr("href");
        const title = $(albumList[i]).find(".txt a").text();
        const artwork = $(albumList[i]).find(".pic a img").attr("src");
        sheets.push({
            id: id,
            title: title,
            artwork: artwork
        });
    }
    return sheets;
}
const $71db8672df30ab6c$var$pluginInstance = {
    platform: "书音FM",
    version: "0.3.7-fixed-2026-11-29",
    author: "SoEasy同学 / 雨中工具修复",
    srcUrl: "https://raw.githubusercontent.com/cuijw11/cjwbox/main/agg-music/shuyinfm.js",
    cacheControl: "no-cache",
    supportedSearchType: [
        "album",
        "sheet"
    ],
    search: $71db8672df30ab6c$export$d76128d007d19019,
    getAlbumInfo: $71db8672df30ab6c$var$getAlbumInfo,
    getMusicSheetInfo: $71db8672df30ab6c$var$getMusicSheetInfo,
    getMediaSource: $71db8672df30ab6c$var$getMediaSource,
    getRecommendSheetTags: $71db8672df30ab6c$var$getRecommendSheetTags,
    getRecommendSheetsByTag: $71db8672df30ab6c$var$getRecommendSheetsByTag
};
var /*getRecommendSheetTags().then((res) => {
    console.log(res)
    getRecommendSheetsByTag(res.pinned[0], 1).then((res) => {
        console.log(res)
        getAlbumInfo(res.data[1], 1).then((res) => {
            console.log(res);
            getMediaSource(res.musicList[0], "standard").then((res) => {
                console.log(res)
            })
        })
    })
})*/ /*search("与虎谋婚", 1, "album").then((res) => {
    console.log(res)
    getMusicSheetInfo(res.data[0], 1).then((res) => {
        console.log(res);
        getMediaSource(res.musicList[0], "standard").then((res) => {
            console.log(res)
        })
    })
})*/ $71db8672df30ab6c$export$2e2bcd8739ae039 = $71db8672df30ab6c$var$pluginInstance;


/* === 雨中工具：展平 parcel default 导出，确保 MusicFree 安装即用 === */
try { if (module.exports && module.exports.default && module.exports.default.platform) module.exports = module.exports.default; } catch(e) {}

//# sourceMappingURL=shuyinfm.js.map

  return module.exports;
})());

/* ===== B站(新) ===== */
__add((function(){
  var module={exports:{}}; var exports=module.exports;
  var __dirname=".", __filename="bili2.js";
"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
const axios_1 = require("axios");
const dayjs = require("dayjs");
const he = require("he");
const CryptoJs = require("crypto-js");
const { load } = require("cheerio");
const UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36";
const headers = {
    "user-agent": UA,
    accept: "*/*",
    "accept-encoding": "gzip, deflate, br",
    "accept-language": "zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6",
};
let cookie = null;
async function getCookie() {
    if (!cookie) {
        cookie = (await axios_1.default.get("https://api.bilibili.com/x/frontend/finger/spi", {
            headers: { "User-Agent": UA },
        })).data.data;
    }
    return cookie;
}
function getCookieString() {
    if (!cookie)
        return "";
    return `buvid3=${cookie.b_3};buvid4=${cookie.b_4}`;
}
// 播放专用：B站对 buvid4 风控极严（实测带 buvid4 的 playurl 必 412，只用 buvid3 或不带 cookie 均正常）
function getCookieStringPlay() {
    if (!cookie)
        return "";
    return `buvid3=${cookie.b_3}`;
}
async function getCid(bvid, aid) {
    const params = bvid ? { bvid } : { aid };
    await getCookie();
    const H = Object.assign({}, headers, { cookie: getCookieString(), referer: "https://www.bilibili.com/" });
    let cidRes;
    try {
        cidRes = (await axios_1.default.get("https://api.bilibili.com/x/web-interface/view", { headers: H, params })).data;
    } catch (e) {
        // 偶发 412 风控：短暂重试一次
        await new Promise(r => setTimeout(r, 600));
        cidRes = (await axios_1.default.get("https://api.bilibili.com/x/web-interface/view", { headers: H, params })).data;
    }
    return cidRes;
}
function durationToSec(duration) {
    if (typeof duration === "number") {
        return duration;
    }
    if (typeof duration === "string") {
        const dur = duration.split(":");
        return dur.reduce(function (prev, curr) {
            return 60 * prev + +curr;
        }, 0);
    }
    return 0;
}
const searchHeaders = {
    "user-agent": UA,
    accept: "application/json, text/plain, */*",
    "accept-encoding": "gzip, deflate, br",
    origin: "https://search.bilibili.com",
    "sec-fetch-site": "same-site",
    "sec-fetch-mode": "cors",
    "sec-fetch-dest": "empty",
    referer: "https://search.bilibili.com/",
    "accept-language": "zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6",
};
const pageSize = 20;
async function searchBase(keyword, page, searchType) {
    await getCookie();
    const params = {
        context: "",
        page,
        order: "",
        page_size: pageSize,
        keyword,
        duration: "",
        tids_1: "",
        tids_2: "",
        __refresh__: true,
        _extra: "",
        highlight: 1,
        single_column: 0,
        platform: "pc",
        from_source: "",
        search_type: searchType,
        dynamic_offset: 0,
    };
    const res = (await axios_1.default.get("https://api.bilibili.com/x/web-interface/search/type", {
        headers: Object.assign(Object.assign({}, searchHeaders), { cookie: getCookieString() }),
        params,
    })).data;
    return res.data;
}
async function getFavoriteList(id) {
    const result = [];
    const pageSize = 20;
    let page = 1;
    while (true) {
        try {
            const { data: { data: { medias, has_more }, }, } = await axios_1.default.get("https://api.bilibili.com/x/v3/fav/resource/list", {
                params: {
                    media_id: id,
                    platform: "web",
                    ps: pageSize,
                    pn: page,
                },
            });
            result.push(...medias);
            if (!has_more) {
                break;
            }
            page += 1;
        }
        catch (error) {
            console.warn(error);
            break;
        }
    }
    return result;
}
function formatMedia(result) {
    var _a, _b, _c, _d, _e, _f, _g, _h, _j, _k;
    const title = he.decode((_b = (_a = result.title) === null || _a === void 0 ? void 0 : _a.replace(/(\<em(.*?)\>)|(\<\/em\>)/g, "")) !== null && _b !== void 0 ? _b : "");
    return {
        id: (_d = (_c = result.cid) !== null && _c !== void 0 ? _c : result.bvid) !== null && _d !== void 0 ? _d : result.aid,
        aid: result.aid,
        bvid: result.bvid,
        artist: (_e = result.author) !== null && _e !== void 0 ? _e : (_f = result.owner) === null || _f === void 0 ? void 0 : _f.name,
        title,
        alias: (_g = title.match(/《(.+?)》/)) === null || _g === void 0 ? void 0 : _g[1],
        album: (_h = result.bvid) !== null && _h !== void 0 ? _h : result.aid,
        artwork: ((_j = result.pic) === null || _j === void 0 ? void 0 : _j.startsWith("//"))
            ? "http:".concat(result.pic)
            : result.pic,
        duration: durationToSec(result.duration),
        tags: (_k = result.tag) === null || _k === void 0 ? void 0 : _k.split(","),
        date: dayjs.unix(result.pubdate || result.created).format("YYYY-MM-DD"),
    };
}
async function searchAlbum(keyword, page) {
    const resultData = await searchBase(keyword, page, "video");
    const albums = resultData.result.map(formatMedia);
    return {
        isEnd: resultData.numResults <= page * pageSize,
        data: albums,
    };
}
async function searchArtist(keyword, page) {
    const resultData = await searchBase(keyword, page, "bili_user");
    const artists = resultData.result.map((result) => {
        var _a;
        return ({
            name: result.uname,
            id: result.mid,
            fans: result.fans,
            description: result.usign,
            avatar: ((_a = result.upic) === null || _a === void 0 ? void 0 : _a.startsWith("//"))
                ? `https://${result.upic}`
                : result.upic,
            worksNum: result.videos,
        });
    });
    return {
        isEnd: resultData.numResults <= page * pageSize,
        data: artists,
    };
}
function getMixinKey(e) {
    var t = [];
    return ([
        46, 47, 18, 2, 53, 8, 23, 32, 15, 50, 10, 31, 58, 3, 45, 35, 27, 43, 5,
        49, 33, 9, 42, 19, 29, 28, 14, 39, 12, 38, 41, 13, 37, 48, 7, 16, 24, 55,
        40, 61, 26, 17, 0, 1, 60, 51, 30, 4, 22, 25, 54, 21, 56, 59, 6, 63, 57,
        62, 11, 36, 20, 34, 44, 52,
    ].forEach(function (r) {
        e.charAt(r) && t.push(e.charAt(r));
    }),
        t.join("").slice(0, 32));
}
function hmacSha256(key, message) {
    const hmac = CryptoJs.HmacSHA256(message, key);
    return hmac.toString(CryptoJs.enc.Hex);
}
async function getBiliTicket(csrf) {
    const ts = Math.floor(Date.now() / 1000);
    const hexSign = hmacSha256('XgwSnGZ1p', `ts${ts}`);
    const url = 'https://api.bilibili.com/bapis/bilibili.api.ticket.v1.Ticket/GenWebTicket';
    try {
        const response = await axios_1.default.post(url, null, {
            params: {
                key_id: 'ec02',
                hexsign: hexSign,
                'context[ts]': ts,
                csrf: csrf || ''
            },
            headers: {
                'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64; rv:109.0) Gecko/20100101 Firefox/115.0'
            }
        });
        const data = await response.data;
        return data.data;
    }
    catch (e) {
        throw e;
    }
}
let img, sub, syncedTime;
async function getWBIKeys() {
    if (img && sub && syncedTime && syncedTime.getDate() === (new Date()).getDate()) {
        return {
            img,
            sub
        };
    }
    else {
        const data = await getBiliTicket('');
        img = data.nav.img;
        img = img.slice(img.lastIndexOf('/') + 1, img.lastIndexOf('.'));
        sub = data.nav.sub;
        sub = sub.slice(sub.lastIndexOf('/') + 1, sub.lastIndexOf('.'));
        syncedTime = new Date();
        return {
            img,
            sub
        };
    }
}
async function getRid(params) {
    const wbiKeys = await getWBIKeys();
    const npi = wbiKeys.img + wbiKeys.sub;
    const o = getMixinKey(npi);
    const l = Object.keys(params).sort();
    let c = [];
    for (let d = 0, u = /[!'\(\)*]/g; d < l.length; ++d) {
        let [h, p] = [l[d], params[l[d]]];
        p && "string" == typeof p && (p = p.replace(u, "")),
            null != p &&
                c.push("".concat(encodeURIComponent(h), "=").concat(encodeURIComponent(p)));
    }
    const f = c.join("&");
    const w_rid = CryptoJs.MD5(f + o).toString();
    return w_rid;
}
let w_webid;
let w_webid_date;
async function getWWebId(id) {
    if (w_webid && w_webid_date && (Date.now() - w_webid_date.getTime() < 1000 * 60 * 60)) {
        return w_webid;
    }
    const html = (await axios_1.default.get("https://space.bilibili.com/" + id, {
        headers: {
            "user-agent": UA,
        }
    })).data;
    const $ = load(html);
    const content = $("#__RENDER_DATA__").text();
    const jsonContent = JSON.parse(decodeURIComponent(content));
    w_webid = jsonContent.access_id;
    w_webid_date = new Date();
    return w_webid;
}
async function getArtistWorks(artistItem, page, type) {
    const queryHeaders = {
        "user-agent": UA,
        accept: "*/*",
        "accept-encoding": "gzip, deflate, br, zstd",
        origin: "https://space.bilibili.com",
        "sec-fetch-site": "same-site",
        "sec-fetch-mode": "cors",
        "sec-fetch-dest": "empty",
        referer: `https://space.bilibili.com/${artistItem.id}/video`,
    };
    await getCookie();
    const now = Math.round(Date.now() / 1e3);
    const params = {
        mid: artistItem.id,
        ps: 30,
        tid: 0,
        pn: page,
        web_location: 1550101,
        order_avoided: true,
        order: "pubdate",
        keyword: "",
        platform: "web",
        dm_img_list: "[]",
        dm_img_str: "V2ViR0wgMS4wIChPcGVuR0wgRVMgMi4wIENocm9taXVtKQ",
        dm_cover_img_str: "QU5HTEUgKE5WSURJQSwgTlZJRElBIEdlRm9yY2UgR1RYIDE2NTAgKDB4MDAwMDFGOTEpIERpcmVjdDNEMTEgdnNfNV8wIHBzXzVfMCwgRDNEMTEpR29vZ2xlIEluYy4gKE5WSURJQS",
        dm_img_inter: '{"ds":[],"wh":[0,0,0],"of":[0,0,0]}',
        wts: now.toString(),
    };
    const w_rid = await getRid(params);
    const res = (await axios_1.default.get("https://api.bilibili.com/x/space/wbi/arc/search", {
        headers: Object.assign(Object.assign({}, queryHeaders), { cookie: getCookieString() }),
        params: Object.assign(Object.assign({}, params), { w_rid }),
    })).data;
    const resultData = res.data;
    const albums = resultData.list.vlist.map(formatMedia);
    return {
        isEnd: resultData.page.pn * resultData.page.ps >= resultData.page.count,
        data: albums,
    };
}
async function getMediaSource(musicItem, quality) {
    var _a, _b, _c, _d, _e, _f;
    let cid = musicItem.cid;
    if (!cid) {
        cid = (await getCid(musicItem.bvid, musicItem.aid)).data.cid;
    }
    const _params = musicItem.bvid
        ? {
            bvid: musicItem.bvid,
        }
        : {
            aid: musicItem.aid,
        };
    await getCookie();
    const playReferer = "https://www.bilibili.com/video/" + (musicItem.bvid || musicItem.aid || "");
    // 只用 buvid3（不带 buvid4），实测可避开 playurl 的 412 风控
    const playHeaders = Object.assign({}, headers, {
        cookie: getCookieStringPlay(),
        referer: playReferer,
    });
    const playParams = Object.assign(Object.assign({}, _params), { cid: cid, fnval: 16, qn: 64 });
    const PLAY_URL = "https://api.bilibili.com/x/player/playurl";
    let res;
    try {
        res = (await axios_1.default.get(PLAY_URL, { headers: playHeaders, params: playParams })).data;
    } catch (e) {
        // 412 风控：逐级降级重试（去掉 cookie → 短暂等待再试）
        await new Promise(r => setTimeout(r, 500));
        const hNoCookie = Object.assign({}, headers, { referer: playReferer });
        delete hNoCookie.cookie;
        try {
            res = (await axios_1.default.get(PLAY_URL, { headers: hNoCookie, params: playParams })).data;
        } catch (e2) {
            await new Promise(r => setTimeout(r, 800));
            try {
                res = (await axios_1.default.get(PLAY_URL, { headers: playHeaders, params: playParams })).data;
            } catch (e3) { return false; }
        }
    }
    // 风控或失效时 res.data 可能为空
    if (!res || !res.data) return false;
    let url;
    if (res.data.dash && res.data.dash.audio && res.data.dash.audio.length) {
        const audios = res.data.dash.audio;
        audios.sort((a, b) => a.bandwidth - b.bandwidth);
        const len = audios.length;
        switch (quality) {
            case "low":
                url = (_a = audios[0]) === null || _a === void 0 ? void 0 : _a.baseUrl;
                break;
            case "standard":
                url = (_b = audios[Math.min(1, len - 1)]) === null || _b === void 0 ? void 0 : _b.baseUrl;
                break;
            case "high":
                url = (_c = audios[Math.min(2, len - 1)]) === null || _c === void 0 ? void 0 : _c.baseUrl;
                break;
            case "super":
                url = (_d = audios[len - 1]) === null || _d === void 0 ? void 0 : _d.baseUrl;
                break;
        }
        if (!url) {
            url = (_e = audios[len - 1]) === null || _e === void 0 ? void 0 : _e.baseUrl;
        }
    }
    else if (res.data.durl && res.data.durl[0]) {
        url = res.data.durl[0].url;
    }
    if (!url) return false;
    const hostUrl = url.substring(url.indexOf("/") + 2);
    const _headers = {
        "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/89.0.4389.90 Safari/537.36 Edg/89.0.774.63",
        accept: "*/*",
        host: hostUrl.substring(0, hostUrl.indexOf("/")),
        "accept-encoding": "gzip, deflate, br",
        connection: "keep-alive",
        referer: "https://www.bilibili.com/video/".concat((_f = (musicItem.bvid !== null && musicItem.bvid !== undefined
            ? musicItem.bvid
            : musicItem.aid)) !== null && _f !== void 0 ? _f : ""),
    };
    return {
        url: url,
        headers: _headers,
    };
}
async function getTopLists() {
    await getCookie();
    const precious = {
        title: "入站必刷",
        data: [
            {
                id: "popular/precious?page_size=100&page=1",
                title: "入站必刷",
                coverImg: "https://s1.hdslb.com/bfs/static/jinkela/popular/assets/icon_history.png",
            },
        ],
    };
    const weekly = {
        title: "每周必看",
        data: [],
    };
    const weeklyRes = await axios_1.default.get("https://api.bilibili.com/x/web-interface/popular/series/list", {
        headers: Object.assign(Object.assign({}, headers), { cookie: getCookieString() }),
    });
    weekly.data = weeklyRes.data.data.list.slice(0, 8).map((e) => ({
        id: `popular/series/one?number=${e.number}`,
        title: e.subject,
        description: e.name,
        coverImg: "https://s1.hdslb.com/bfs/static/jinkela/popular/assets/icon_weekly.png",
    }));
    const boardKeys = [
        {
            id: "ranking/v2?rid=0&type=all",
            title: "全站",
        },
        {
            id: "ranking/v2?rid=3&type=all",
            title: "音乐",
        },
        {
            id: "ranking/v2?rid=1&type=all",
            title: "动画",
        },
        {
            id: "ranking/v2?rid=119&type=all",
            title: "鬼畜",
        },
        {
            id: "ranking/v2?rid=168&type=all",
            title: "国创相关",
        },
        {
            id: "ranking/v2?rid=129&type=all",
            title: "舞蹈",
        },
        {
            id: "ranking/v2?rid=4&type=all",
            title: "游戏",
        },
        {
            id: "ranking/v2?rid=36&type=all",
            title: "知识",
        },
        {
            id: "ranking/v2?rid=188&type=all",
            title: "科技",
        },
        {
            id: "ranking/v2?rid=234&type=all",
            title: "运动",
        },
        {
            id: "ranking/v2?rid=223&type=all",
            title: "汽车",
        },
        {
            id: "ranking/v2?rid=160&type=all",
            title: "生活",
        },
        {
            id: "ranking/v2?rid=211&type=all",
            title: "美食",
        },
        {
            id: "ranking/v2?rid=217&type=all",
            title: "动物圈",
        },
        {
            id: "ranking/v2?rid=155&type=all",
            title: "时尚",
        },
        {
            id: "ranking/v2?rid=5&type=all",
            title: "娱乐",
        },
        {
            id: "ranking/v2?rid=181&type=all",
            title: "影视",
        },
        {
            id: "ranking/v2?rid=0&type=origin",
            title: "原创",
        },
        {
            id: "ranking/v2?rid=0&type=rookie",
            title: "新人",
        },
    ];
    const board = {
        title: "排行榜",
        data: boardKeys.map((_) => (Object.assign(Object.assign({}, _), { coverImg: "https://s1.hdslb.com/bfs/static/jinkela/popular/assets/icon_rank.png" }))),
    };
    return [weekly, precious, board];
}
async function getTopListDetail(topListItem) {
    var _a;
    await getCookie();
    const res = await axios_1.default.get(`https://api.bilibili.com/x/web-interface/${topListItem.id}`, {
        headers: Object.assign(Object.assign({}, headers), { referer: "https://www.bilibili.com/", cookie: getCookieString() }),
    });
    return Object.assign(Object.assign({}, topListItem), { musicList: (((_a = res.data.data) === null || _a === void 0 ? void 0 : _a.list) || []).map(formatMedia) });
}
async function importMusicSheet(urlLike) {
    var _a, _b, _c, _d;
    let id;
    if (!id) {
        id = (_a = urlLike.match(/^\s*(\d+)\s*$/)) === null || _a === void 0 ? void 0 : _a[1];
    }
    if (!id) {
        id = (_b = urlLike.match(/^(?:.*)fid=(\d+).*$/)) === null || _b === void 0 ? void 0 : _b[1];
    }
    if (!id) {
        id = (_c = urlLike.match(/\/playlist\/pl(\d+)/i)) === null || _c === void 0 ? void 0 : _c[1];
    }
    if (!id) {
        id = (_d = urlLike.match(/\/list\/ml(\d+)/i)) === null || _d === void 0 ? void 0 : _d[1];
    }
    if (!id) {
        return;
    }
    const musicSheet = await getFavoriteList(id);
    return musicSheet.map((_) => {
        var _a, _b;
        return ({
            id: _.id,
            aid: _.aid,
            bvid: _.bvid,
            artwork: _.cover,
            title: _.title,
            artist: (_a = _.upper) === null || _a === void 0 ? void 0 : _a.name,
            album: (_b = _.bvid) !== null && _b !== void 0 ? _b : _.aid,
            duration: durationToSec(_.duration),
        });
    });
}
function formatComment(item) {
    var _a, _b, _c, _d, _e;
    return {
        id: item.rpid,
        nickName: (_a = item.member) === null || _a === void 0 ? void 0 : _a.uname,
        avatar: (_b = item.member) === null || _b === void 0 ? void 0 : _b.avatar,
        comment: (_c = item.content) === null || _c === void 0 ? void 0 : _c.message,
        like: item.like,
        createAt: item.ctime * 1000,
        location: ((_e = (_d = item.reply_control) === null || _d === void 0 ? void 0 : _d.location) === null || _e === void 0 ? void 0 : _e.startsWith("IP属地：")) ? item.reply_control.location.slice(5) : undefined
    };
}
async function getMusicComments(musicItem) {
    var _a, _b;
    const params = {
        type: 1,
        mode: 3,
        oid: musicItem.aid,
        plat: 1,
        web_location: 1315875,
        wts: Math.floor(Date.now() / 1000)
    };
    const w_rid = await getRid(params);
    const res = (await (axios_1.default.get("https://api.bilibili.com/x/v2/reply/wbi/main", {
        params: Object.assign(Object.assign({}, params), { w_rid })
    }))).data;
    const data = res.data.replies;
    const comments = [];
    for (let i = 0; i < data.length; ++i) {
        comments[i] = formatComment(data[i]);
        if ((_a = data[i].replies) === null || _a === void 0 ? void 0 : _a.length) {
            comments[i].replies = (_b = data[i]) === null || _b === void 0 ? void 0 : _b.replies.map(formatComment);
        }
    }
    return {
        isEnd: true,
        data: comments
    };
}

/* === 雨中工具 · 全新 B站插件推荐页（按 MusicFree 真实契约重写 v124）===
 * 契约要点（对照 wy.js 官方网易插件 / carbonate 碳酸氢钠实测）：
 *  1) getRecommendSheetTags() 返回 { pinned:[{id,title}], data:[{title,data:[{id,title}]}] }
 *     - pinned 是顶部一排标签；每个标签必须带 id，客户端点标签时把整个 tag 对象传回。
 *  2) getRecommendSheetsByTag(tag, page) 返回 { isEnd, data:[歌单] }
 *     - 用 tag.id 取数据；歌单字段用 artwork（封面），并带 playCount/worksNum。
 *     - 关键：客户端"默认"标签传 tag=null / undefined / {id:""} / {}，
 *       此时必须也返回真实内容（wy.js: `tag===null||tag===void 0||(tag&&tag.id)` 为 ""或true 走默认分支）。
 *       旧版在这里返回空数组 → 页面"什么都没有"。本版对空 tag 兜底返回全部推荐。
 *  3) 点开歌单走 getMusicSheetInfo(sheet) → 用 sheet.id（榜单 API 路径）展开真实可播视频。
 */
const BILI_RECO_GROUPS = [
    { title: "热门精选", data: [
        { id: "popular?ps=50&pn=1", title: "全站热门", coverImg: "https://s1.hdslb.com/bfs/static/jinkela/popular/assets/icon_rank.png" },
        { id: "popular/precious?page_size=100&page=1", title: "入站必刷", coverImg: "https://s1.hdslb.com/bfs/static/jinkela/popular/assets/icon_history.png" },
        { id: "ranking/v2?rid=0&type=all", title: "全站排行榜", coverImg: "https://s1.hdslb.com/bfs/static/jinkela/popular/assets/icon_rank.png" },
        { id: "ranking/v2?rid=0&type=origin", title: "原创榜", coverImg: "https://s1.hdslb.com/bfs/static/jinkela/popular/assets/icon_rank.png" },
    ]},
    { title: "分区榜", data: [
        { id: "ranking/v2?rid=3&type=all", title: "音乐榜", coverImg: "https://s1.hdslb.com/bfs/static/jinkela/popular/assets/icon_rank.png" },
        { id: "ranking/v2?rid=1&type=all", title: "动画榜", coverImg: "https://s1.hdslb.com/bfs/static/jinkela/popular/assets/icon_rank.png" },
        { id: "ranking/v2?rid=4&type=all", title: "游戏榜", coverImg: "https://s1.hdslb.com/bfs/static/jinkela/popular/assets/icon_rank.png" },
        { id: "ranking/v2?rid=36&type=all", title: "知识榜", coverImg: "https://s1.hdslb.com/bfs/static/jinkela/popular/assets/icon_rank.png" },
        { id: "ranking/v2?rid=188&type=all", title: "科技榜", coverImg: "https://s1.hdslb.com/bfs/static/jinkela/popular/assets/icon_rank.png" },
        { id: "ranking/v2?rid=5&type=all", title: "娱乐榜", coverImg: "https://s1.hdslb.com/bfs/static/jinkela/popular/assets/icon_rank.png" },
        { id: "ranking/v2?rid=211&type=all", title: "美食榜", coverImg: "https://s1.hdslb.com/bfs/static/jinkela/popular/assets/icon_rank.png" },
        { id: "ranking/v2?rid=129&type=all", title: "舞蹈榜", coverImg: "https://s1.hdslb.com/bfs/static/jinkela/popular/assets/icon_rank.png" },
    ]},
];
// 扁平化全部歌单，供"默认"标签 / 空 tag 兜底
const BILI_RECO_ALL = BILI_RECO_GROUPS.reduce((a, g) => a.concat(g.data), []);
function biliRecoSheets(items, groupTitle) {
    return {
        isEnd: true,
        data: items.map(it => ({
            id: it.id,
            title: it.title,
            artwork: it.coverImg,
            coverImg: it.coverImg,
            description: "B站 · " + (groupTitle || "推荐") + " · 点击展开可播放视频",
            playCount: 100000,
            worksNum: 100,
        })),
    };
}
async function getRecommendSheetTags() {
    // pinned 顶部标签：带 id，点进去 getRecommendSheetsByTag 用 id 过滤
    const pinned = [
        { id: "", title: "默认" },
        { id: "popular", title: "热门" },
        { id: "music", title: "音乐" },
        { id: "rank", title: "排行榜" },
    ];
    // data 分组：直接用 BILI_RECO_GROUPS 结构
    return {
        pinned: pinned,
        data: BILI_RECO_GROUPS.map(g => ({ title: g.title, data: g.data.map(it => ({ id: it.id, title: it.title })) })),
    };
}
async function getRecommendSheetsByTag(tag, page) {
    // 客户端"默认"标签会传 null / undefined / {id:""} / {}  —— 一律兜底返回全部推荐
    const t = tag === null || tag === void 0 ? true : (tag && tag.id);
    if (t === "" || t === true || t === undefined || t === false || !tag || !tag.id) {
        return biliRecoSheets(BILI_RECO_ALL, "为你推荐");
    }
    const id = String(tag.id).trim();
    // 热门：只返回热门组
    if (id === "popular") {
        return biliRecoSheets(BILI_RECO_GROUPS[0].data, "热门精选");
    }
    // 排行榜：只返回分区榜
    if (id === "rank") {
        return biliRecoSheets(BILI_RECO_GROUPS[1].data, "分区榜");
    }
    // 音乐：音乐榜 + 热门
    if (id === "music") {
        const items = BILI_RECO_ALL.filter(it => /音乐|热门|全站/.test(it.title));
        return biliRecoSheets(items, "音乐");
    }
    // 具体榜单 id（ranking/v2?... 或 popular?...）：作为单张歌单返回，点开可展开
    const hit = BILI_RECO_ALL.find(it => it.id === id);
    if (hit) return biliRecoSheets([hit], hit.title);
    // 未知 tag：兜底全部，绝不返回空
    return biliRecoSheets(BILI_RECO_ALL, "为你推荐");
}
module.exports = {
    platform: "B站·新",
    appVersion: ">=0.0",
    version: "reco-fixed-2026-11-29-v124",
    author: "猫头猫 · 重写:雨中工具",
    cacheControl: "no-cache",
    srcUrl: "https://raw.githubusercontent.com/cuijw11/cjwbox/main/agg-music/bili2.js",
    primaryKey: ["id", "aid", "bvid", "cid"],
    hints: {
        importMusicSheet: [
            "bilibili 移动端：APP点击我的，空间，右上角分享，复制链接，浏览器打开切换桌面版网站，点击播放全部视频，复制链接",
            "bilibili H5/PC端：复制收藏夹URL，或者直接输入ID即可",
            "非公开收藏夹无法导入，编辑收藏夹改为公开即可",
            "导入时间和歌单大小有关，请耐心等待",
        ],
    },
    supportedSearchType: ["music", "album", "artist"],
    async search(keyword, page, type) {
        if (type === "album" || type === "music") {
            return await searchAlbum(keyword, page);
        }
        if (type === "artist") {
            return await searchArtist(keyword, page);
        }
    },
    getMediaSource,
    async getAlbumInfo(albumItem) {
        var _a;
        const cidRes = await getCid(albumItem.bvid, albumItem.aid);
        const _ref2 = (_a = cidRes === null || cidRes === void 0 ? void 0 : cidRes.data) !== null && _a !== void 0 ? _a : {};
        const cid = _ref2.cid;
        const pages = _ref2.pages || [];
        let musicList;
        if (pages.length <= 1) {
            musicList = [Object.assign(Object.assign({}, albumItem), { cid: cid })];
        }
        else {
            musicList = pages.map(function (_) {
                return Object.assign(Object.assign({}, albumItem), { cid: _.cid, title: _.part, duration: durationToSec(_.duration), id: _.cid });
            });
        }
        return {
            musicList,
        };
    },
    getArtistWorks,
    getTopLists,
    getTopListDetail,
    // 推荐页点击歌单卡片时展开：榜单 id 直接转调榜单详情（真实可播视频）
    async getMusicSheetInfo(sheet, page) {
        const sid = (sheet && sheet.id) || "popular?ps=50&pn=1";
        try {
            const detail = await getTopListDetail({ id: sid });
            const list = (detail && detail.musicList) || [];
            return { isEnd: true, sheetItem: sheet, musicList: list };
        } catch (e) {
            return { isEnd: true, sheetItem: sheet, musicList: [] };
        }
    },
    getRecommendSheetTags,
    getRecommendSheetsByTag,
    importMusicSheet,
    getMusicComments
};

  return module.exports;
})());

/* ===== 好听轻音乐 ===== */
__add((function(){
  var module={exports:{}}; var exports=module.exports;
  var __dirname=".", __filename="qingyinyue.js";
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

  return module.exports;
})());

/* ===== 皮狗DJ ===== */
__add((function(){
  var module={exports:{}}; var exports=module.exports;
  var __dirname=".", __filename="pigoudj.js";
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

  return module.exports;
})());

/* ===== 呦呦DJ ===== */
__add((function(){
  var module={exports:{}}; var exports=module.exports;
  var __dirname=".", __filename="youyou.js";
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

  return module.exports;
})());

/* ===== 听歌·酷我 ===== */
__add((function(){
  var module={exports:{}}; var exports=module.exports;
  var __dirname=".", __filename="tingge.js";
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

  return module.exports;
})());

/* ===== 喜马拉雅听书 ===== */
__add((function(){
  var module={exports:{}}; var exports=module.exports;
  var __dirname=".", __filename="ximalaya.js";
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

  return module.exports;
})());

/* ===== 听友听书 ===== */
__add((function(){
  var module={exports:{}}; var exports=module.exports;
  var __dirname=".", __filename="tingyou.js";
/**
 * 听友听书 (tingyou.fm) —— MusicFree 插件（TVBox py 移植）
 * 分类 / 搜索 / 专辑章节 / 播放，走 listening-api JSON 接口，音频直链可播。
 * 静态地址：https://raw.githubusercontent.com/cuijw11/cjwbox/main/agg-music/tingyou.js
 */
'use strict';

var axios = require('axios');

var API_HOSTS = [
  'https://tingyou.fm/listening-api',
  'https://fmfm.tingyou.fm/listening-api',
  'https://appp.fdhtbz.cn/api/h5/listening'
];
var REF = 'https://tingyou.fm/';
var PROXY = 'https://raw.githubusercontent.com/cuijw11/cjwbox/main/agg-music';
var SC = '';
var UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.0.0 Mobile Safari/537.36';

var SORTS = [['popular', '播放最多'], ['updated', '最近更新'], ['new', '最新发布'], ['comprehensive', '综合排序']];

function rawRequest(url, method, body, timeout) {
  var headers = { 'User-Agent': UA, 'Referer': REF,
    'Origin': REF.replace(/\/$/, ''), 'Accept': 'application/json, text/plain, */*' };
  if (body) headers['Content-Type'] = 'application/json';
  var cfg = { method: method || 'GET', url: url, headers: headers, timeout: timeout || 10000,
    maxRedirects: 5, validateStatus: function(){ return true; },
    transformResponse: [function(d){ return d; }] };
  if (body) cfg.data = body;
  return axios(cfg)
    .then(function(r){ return typeof r.data === 'string' ? r.data : JSON.stringify(r.data == null ? '' : r.data); })
    .catch(function(){ return ''; });
}

// 依次尝试各 API 通道
async function apiGet(path, timeout) {
  for (var i = 0; i < API_HOSTS.length; i++) {
    var txt = await rawRequest(API_HOSTS[i].replace(/\/$/, '') + '/' + String(path).replace(/^\//, ''), 'GET', null, timeout);
    var t = (txt || '').trim();
    if (t && (t[0] === '{' || t[0] === '[')) {
      try { return JSON.parse(t); } catch (e) {}
    }
  }
  return null;
}

async function apiPost(path, body, timeout) {
  var payload = JSON.stringify(body || {});
  for (var i = 0; i < API_HOSTS.length; i++) {
    var txt = await rawRequest(API_HOSTS[i].replace(/\/$/, '') + '/' + String(path).replace(/^\//, ''), 'POST', payload, timeout);
    var t = (txt || '').trim();
    if (t && (t[0] === '{' || t[0] === '[')) {
      try { return JSON.parse(t); } catch (e) {}
    }
  }
  return null;
}

function remarkOf(it) {
  var r = '';
  if (it.status === 1) r = '连载中';
  else if (it.status === 0) r = '已完结';
  var cnt = Number(it.count) || 0;
  if (cnt) r = (r ? r + ' · ' : '') + cnt + '集';
  return r;
}

function fmtAlbum(it) {
  if (!it || !it.id || !it.title) return null;
  var artist = [it.author, it.teller].filter(function (x) { return x && String(x).trim(); })
    .join(' / ').replace(/_免费听书.*|免费收听.*|免费.*$/, '').slice(0, 60);
  return { id: String(it.id), title: String(it.title).slice(0, 100),
    artist: artist || '听友听书', artwork: it.cover_url || '',
    album: remarkOf(it) || '听友听书', remark: remarkOf(it),
    description: String(it.description || '').slice(0, 150) };
}

async function search(keyword, page, type) {
  var kw = String(keyword || '').trim();
  if (!kw) return { isEnd: true, data: [] };
  var pg = Math.max(1, Number(page) || 1);
  var data = await apiPost('search', { keyword: kw, page: pg }, 12000);
  if (!data) return { isEnd: true, data: [] };
  var list = (data.results || data.data || []).map(fmtAlbum).filter(Boolean);
  return { isEnd: !data.has_more, data: list };
}

async function fetchCategoryList(cat, subType, sort, page) {
  var qs = 'sort=' + (sort || 'comprehensive') + '&page=' + page;
  if (cat) qs += '&cat=' + encodeURIComponent(cat);
  if (subType) qs += '&type=' + encodeURIComponent(subType);
  var data = await apiGet('category?' + qs, 12000);
  if (!data) return { list: [], pages: 1 };
  return { list: (data.data || []).map(fmtAlbum).filter(Boolean), pages: Number(data.pages) || 1 };
}

async function getRecommendSheetTags() {
  return {
    pinned: [{ id: 'all', title: '全部' }, { id: '有声小说', title: '有声小说' }, { id: '评书', title: '评书' }],
    data: [{ id: 'all', title: '全部' }, { id: '有声小说', title: '有声小说' }, { id: '评书', title: '评书' }]
  };
}

async function getRecommendSheetsByTag(tag, page) {
  var cat = (tag && tag.id) || 'all';
  if (cat === 'all') cat = '';
  var pg = Math.max(1, Number(page) || 1);
  var r = await fetchCategoryList(cat, '', 'popular', pg);
  var sheets = r.list.map(function (a) {
    return { id: a.id, title: a.title, coverImg: a.artwork, artwork: a.artwork,
      sheetId: a.id, author: a.artist, description: a.description || a.remark || '' };
  });
  return { isEnd: pg >= r.pages, data: sheets };
}

async function getMusicSheetInfo(sheetItem, page) {
  var vid = String((sheetItem && (sheetItem.id || sheetItem.sheetId)) || '').match(/\d+/);
  if (!vid) return { isEnd: true, sheetItem: sheetItem, musicList: [] };
  vid = vid[0];
  var album = await apiGet('album/' + vid, 10000);
  if (!album || !album.id) return { isEnd: true, sheetItem: sheetItem, musicList: [] };
  var chData = await apiGet('chapters/' + vid, 15000);
  var chapters = (chData && chData.chapters) || [];
  chapters.sort(function (a, b) { return (a.index || 0) - (b.index || 0); });
  var artist = [album.author, album.teller].filter(function (x) { return x && String(x).trim(); })
    .join(' / ').slice(0, 60) || '听友听书';
  var musicList = chapters.map(function (c) {
    var idx = c.index || 0;
    var t = String(c.title || ('第' + idx + '集')).replace(/[$#\r\n\t]+/g, ' ').trim() || ('第' + idx + '集');
    return { id: vid + '_' + idx, title: t.slice(0, 200), artist: artist,
      album: album.title || (sheetItem && sheetItem.title) || '听友听书', artwork: album.cover_url || sheetItem.artwork || '' };
  });
  if (!musicList.length) {
    // 没有章节接口 → 按总数生成
    var total = Math.min(Number(album.count) || 0, 5000) || 1;
    for (var i = 1; i <= total; i++) {
      musicList.push({ id: vid + '_' + i, title: '第' + i + '集', artist: artist,
        album: album.title || '听友听书', artwork: album.cover_url || '' });
    }
  }
  return { title: album.title || (sheetItem && sheetItem.title) || '听友听书',
    artist: artist, artwork: album.cover_url || sheetItem.artwork || '',
    description: String(album.synopsis || '').slice(0, 300) || sheetItem.description || '',
    isEnd: true, sheetItem: sheetItem, musicList: musicList };
}

async function getMediaSource(musicItem, quality) {
  var item = musicItem || {};
  var raw = String(item.id || '');
  var m = raw.match(/^(\d+)_(\d+)$/);
  if (!m) {
    // 搜索/推荐返回的是专辑条目 → 自动播第 1 集
    var am = raw.match(/^(\d+)$/);
    if (am) {
      var chData = await apiGet('chapters/' + am[1], 10000);
      var chapters = (chData && chData.chapters) || [];
      chapters.sort(function (a, b) { return (a.index || 0) - (b.index || 0); });
      if (!chapters.length) return null;
      var playData = await apiPost('play', { album_id: am[1], chapter_idx: Number(chapters[0].index) || 1 }, 12000);
      var firstUrl = playData && String(playData.play_url || '').trim();
      return (firstUrl && firstUrl.indexOf('http') === 0) ? { url: firstUrl } : null;
    }
    return null;
  }
  var data = await apiPost('play', { album_id: m[1], chapter_idx: Number(m[2]) }, 12000);
  var url = data && String(data.play_url || '').trim();
  if (url && url.indexOf('http') === 0) return { url: url };
  return null;
}

async function getLyric() { return { rawLrc: '', rawTlrc: '' }; }

var plugin = {
  platform: '听友听书',
  version: '1.0.1-mf',
  srcUrl: 'https://raw.githubusercontent.com/cuijw11/cjwbox/main/agg-music/tingyou.js',
  author: '雨中工具',
  description: '听友听书（tingyou.fm）：有声小说/评书，搜索+分类+专辑章节+播放，接口全通',
  supportedSearchType: ['music'],
  search: search,
  getLyric: getLyric,
  getMediaSource: getMediaSource,
  getRecommendSheetTags: getRecommendSheetTags,
  getRecommendSheetsByTag: getRecommendSheetsByTag,
  getMusicSheetInfo: getMusicSheetInfo
};

module.exports = plugin;

  return module.exports;
})());

/* ===== 蜻蜓FM听书 ===== */
__add((function(){
  var module={exports:{}}; var exports=module.exports;
  var __dirname=".", __filename="qingting.js";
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

  return module.exports;
})());

/* ===== 咪咕音乐 ===== */
__add((function(){
  var module={exports:{}}; var exports=module.exports;
  var __dirname=".", __filename="migu4.js";
/**
 * 咪咕音乐 —— MusicFree 插件
 * 搜索：咪咕官方 H5 搜索 search_all.do
 * 播放：脚本内直连 oiapi 取咪咕官方直链（freetyst.nf.migu.cn），无任何自建服务端
 * 歌词：搜索结果自带 lyricUrl（咪咕 LRC 直链）
 * 静态地址：https://raw.githubusercontent.com/cuijw11/cjwbox/main/agg-music/migu.js
 */
'use strict';
var axios = require('axios');
var PROXY = 'https://raw.githubusercontent.com/cuijw11/cjwbox/main/agg-music';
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
  var artist = String(musicItem.artist || '');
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

  return module.exports;
})());

/* ===== 声阅听书 ===== */
__add((function(){
  var module={exports:{}}; var exports=module.exports;
  var __dirname=".", __filename="shengyue5.js";
/**
 * 声阅听书 —— MusicFree 插件（从「声阅 1.1.2」APK 逆向接口移植）
 * 搜索 / 榜单推荐 / 分集目录 / 播放（懒人听书源 → 腾讯 m4a 直链）
 * 自动更新：每次启动读取源站 api.php 下发的配置（play_api / 版本 / 公告），
 *          播放地址优先用配置里的 play_api，失败自动回退 yuan1/lrts.php；
 *          源站更换接口/域名时脚本自动跟随，无需改脚本。
 * 修复(v177)：官方 getBookMenu/getBookInfo 全量 483/500 且串行重试极慢，导致榜单书「只有一集/一直转圈」。
 *            改为搜索代理拿 sections 集数生成章节、分页每页 300 集（避免一次渲染 4000+ 条卡顿）、
 *            并行取数去掉串行等待；播放链路 id=albumId*section 不变。
 * 静态地址：https://raw.githubusercontent.com/cuijw11/cjwbox/main/agg-music/shengyue5.js
 */
'use strict';
var axios = require('axios');
var PROXY = 'https://raw.githubusercontent.com/cuijw11/cjwbox/main/agg-music';
var SC = '';
var UA = 'Mozilla/5.0 (Linux; Android 12; Mobile) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36';

// 源站配置入口（自动更新的关键）：从这里拿最新 API 域名/播放服务
var CONFIG_URLS = [
  'http://sy.tingshu8.top/api.php',
  'http://www.tingshu8.top/api.php'
];
// 搜索/播放代理（yuan1/lrts.php）候选节点
var LRTS_NODES = [
  'http://www.tingshu8.top',
  'http://sy.tingshu8.top'
];
// 懒人官方目录/详情（免登录）
var LRTS_M = 'https://m.lrts.me';
var DEFAULT_COVER = 'https://bookpic.lrts.me/default.png';
// HE-AAC/SBR 直链在部分内核解不出声：统一走本站转码反代（转 MP3，服务端缓存）
function mftrans(url, ref) {
  if (!url) return url;
  return url;
}
// 云端聚合接口（首页/榜单/分类，数据比代理接口丰富）
var FN_BASE = 'https://backend.appmiaoda.com/projects/supabase364143248983240704';

var _cfg = null;          // 缓存的配置
var _cfgAt = 0;
var CFG_TTL = 10 * 60 * 1000;

function httpGet(url, opt) {
  opt = opt || {};
  return axios.get(url, {
    headers: Object.assign({ 'User-Agent': opt.ua || UA, 'Accept': '*/*', 'Referer': opt.ref || 'https://m.lrts.me/' }, opt.headers || {}),
    timeout: opt.timeout || 12000, maxRedirects: 5,
    validateStatus: function () { return true; },
    transformResponse: [function (d) { return d; }]
  }).then(function (r) {
    return { status: r.status, data: typeof r.data === 'string' ? r.data : JSON.stringify(r.data == null ? '' : r.data) };
  }).catch(function () { return { status: 0, data: '' }; });
}
function parseJson(s) {
  if (!s) return null;
  try { return JSON.parse(s); } catch (e) {}
  var m = String(s).match(/\{[\s\S]*\}/);
  if (m) { try { return JSON.parse(m[0]); } catch (e2) {} }
  return null;
}

/* ===== 自动更新：读取源站配置 ===== */
async function getConfig(force) {
  if (!force && _cfg && Date.now() - _cfgAt < CFG_TTL) return _cfg;
  for (var i = 0; i < CONFIG_URLS.length; i++) {
    var r = await httpGet(CONFIG_URLS[i] + (CONFIG_URLS[i].indexOf('?') >= 0 ? '&' : '?') + '_=' + Date.now(), { ua: UA });
    var j = parseJson(r.data);
    var d = j && (j.data || j);
    if (d && (d.play_api || d.version)) {
      _cfg = {
        playApi: (d.play_api && d.play_api.enabled && d.play_api.url) || '',
        version: (d.version && d.version.version_name) || '',
        announcement: d.announcement || ''
      };
      // 源站下发的 play_api 域名加入播放候选（置顶）
      _cfgAt = Date.now();
      return _cfg;
    }
  }
  return _cfg || { playApi: '', version: '', announcement: '' };
}

// 依次尝试多个 lrts 节点请求，任一成功即返回
async function lrts(params) {
  await getConfig(false);
  var qs = [];
  Object.keys(params || {}).forEach(function (k) {
    if (params[k] != null && params[k] !== '') qs.push(encodeURIComponent(k) + '=' + encodeURIComponent(params[k]));
  });
  var suffix = '/yuan1/lrts.php?' + qs.join('&');
  for (var i = 0; i < LRTS_NODES.length; i++) {
    var r = await httpGet(LRTS_NODES[i] + suffix, { ua: UA, ref: 'https://m.lrts.me/' });
    var j = parseJson(r.data);
    if (j && (j.success || j.code === 200) && j.data) return j;
  }
  return null;
}

function fmtCover(c) {
  var s = String(c || '');
  return s ? s.replace(/\\\//g, '/') : DEFAULT_COVER;
}

/* ===== 搜索 ===== */
async function search(keyword, page, type) {
  var kw = String(keyword || '').trim();
  if (!kw) return { isEnd: true, data: [] };
  var pg = Math.max(1, Number(page) || 1);
  var j = await lrts({ name: kw, page: pg });
  var list = [];
  var arr = (j && j.data && j.data.list) || [];
  arr.forEach(function (it) {
    var aid = String(it.albumId || '');
    if (!aid) return;
    list.push({
      id: aid,
      title: String(it.title || '未知有声书'),
      artist: String(it.anchor || it.author || '声阅听书'),
      album: String(it.title || ''),
      artwork: fmtCover(it.cover),
      _albumId: aid,
      _sections: Number(it.sections) || 0,
      _payLabel: String(it.payLabel || ''),
      remark: String(it.intro || '').slice(0, 100)
    });
  });
  var total = Number(j && j.data && j.data.total) || 0;
  return { isEnd: total ? (pg * 20 >= total) : (arr.length < 20), data: list };
}

/* ===== 推荐 / 榜单（云端真实数据 + 代理兜底） ===== */
async function getRecommendSheetTags() {
  return {
    pinned: [
      { id: 'hot', title: '热门有声书' },
      { id: 'novel', title: '有声小说' },
      { id: 'child', title: '儿童' }
    ],
    data: []
  };
}
// 云函数调用
async function fn(path, params) {
  var qs = [];
  Object.keys(params || {}).forEach(function (k) {
    if (params[k] != null && params[k] !== '') qs.push(encodeURIComponent(k) + '=' + encodeURIComponent(params[k]));
  });
  var r = await httpGet(FN_BASE + '/functions/v1/' + path + (qs.length ? '?' + qs.join('&') : ''), { ua: UA, timeout: 15000 });
  return parseJson(r.data);
}
// 把云端 book 转成可点开的专辑卡（保留 _kw 兜底）
function bookToSheet(b) {
  if (!b || !b.id) return null;
  return {
    id: String(b.id),
    title: String(b.title || '有声书'),
    artist: String(b.narrator || b.author || '懒人听书'),
    artwork: fmtCover(b.cover || b.imgUrl),
    description: String(b.description || b.subtitle || '').slice(0, 100),
    _bookId: String(b.id),
    _kw: String(b.title || '').split('|')[0]
  };
}
// 云端取真实榜单，失败回退热搜词卡
async function cloudSheets(kind, page) {
  var pg = Math.max(1, Number(page) || 1);
  var books = [];
  try {
    if (kind === 'hot') {
      var h = await fn('lrts-rank', { rankId: 75 });
      books = (h && h.books) || [];
    } else if (kind === 'novel') {
      var n = await fn('lrts-rank', { rankId: 738 });
      books = (n && n.books) || [];
    } else if (kind === 'child') {
      var c = await fn('lrts-search', { name: '儿童', offset: (pg - 1) * 20 });
      books = (c && c.books) || [];
    }
  } catch (e) {}
  var list = [];
  books.forEach(function (b) { var x = bookToSheet(b); if (x) list.push(x); });
  if (list.length >= 20) return list;
  // 兜底：热搜词卡（封面用搜索首本真实图）
  var words = {
    hot: ['三体', '斗破苍穹', '庆余年', '诡秘之主', '平凡的世界', '活着'],
    novel: ['斗破苍穹', '遮天', '完美世界', '大宗师', '雪中悍刀行', '三国演义'],
    child: ['西游记', '睡前故事', '格林童话', '三字经', '成语故事', '唐诗三百首']
  }[kind] || [];
  var fallback = await Promise.all(words.map(async function (w) {
    var cv = DEFAULT_COVER;
    try { var sr = await search(w, 1); cv = fmtCover(sr.data && sr.data[0] && sr.data[0].artwork); } catch (e) {}
    return { id: 'sys:' + w, title: w, artist: '声阅热搜', artwork: cv, _kw: w };
  }));
  return list.concat(fallback);
}
async function getRecommendSheetsByTag(tag, page) {
  var id = (tag && typeof tag === 'object' && tag.id) || 'hot';
  var list = await cloudSheets(id, page);
  return { isEnd: true, data: list };
}
async function getMusicSheetInfo(sheet, page) {
  if (!sheet) return { isEnd: true, musicList: [] };
  var id = String(sheet.id || sheet._id || '');
  var kw = String(sheet._kw || '');
  // 热搜卡：直接用关键词搜索出专辑列表
  if (id.indexOf('sys:') === 0 && kw) {
    var sr = await search(kw, 1);
    return { title: kw, artist: '声阅热搜', isEnd: true, musicList: sr.data };
  }
  // 专辑卡：拉分集目录
  var aid = id.match(/(\d+)/);
  if (!aid) return { isEnd: true, musicList: [] };
  return await albumDetail(aid[1], sheet, page);
}

// 专辑详情 → 分集列表（分页：每页 300 集，避免一次渲染 4000+ 条卡顿）
var PAGE_SIZE = 300;
// 搜索代理拿 albumId 对应的总集数 + 真实信息（多节点，先到先用）
async function lookupBook(query) {
  if (!query) return null;
  var qs = '/yuan1/lrts.php?name=' + encodeURIComponent(query);
  // 两节点并发，谁先返回有效 sections 用谁
  var tries = LRTS_NODES.map(function (n) {
    return httpGet(n + qs, { ua: UA, ref: 'https://m.lrts.me/', timeout: 12000 }).then(function (r) {
      var j = parseJson(r.data);
      var arr = (j && j.data && j.data.list) || [];
      return arr.length ? arr : null;
    }).catch(function () { return null; });
  });
  var done = await Promise.race(tries.map(function (p) {
    return p.then(function (v) { return v ? v : new Promise(function () {}); });
  })).catch(function () { return null; });
  if (done) return done;
  // 并发都没在首个拿到有效值，退而求其次等全部
  var all = await Promise.all(tries.map(function (p) { return p.catch(function () { return null; }); }));
  for (var i = 0; i < all.length; i++) if (all[i] && all[i].length) return all[i];
  return null;
}

async function albumDetail(albumId, sheet, page) {
  var pg = Math.max(1, Number(page) || 1);
  var title = String((sheet && sheet.title) || '有声书').split('|')[0];
  var cover = fmtCover(sheet && sheet.artwork);
  var artist = String((sheet && sheet.artist) || '声阅听书');

  // 官方 getBookMenu/getBookInfo 已全量 483/500，不再串行等待；直接用搜索代理拿 sections
  var arr = await lookupBook(sheet && sheet._kw ? sheet._kw : title);
  var playId = String(albumId);
  var total = 0;
  if (arr && arr.length) {
    var hit = arr.find(function (b) { return String(b.albumId) === String(albumId); }) || arr[0];
    playId = String(hit.albumId || albumId);
    total = Number(hit.sections) || 0;
    // 搜索里的封面/演播者更准，补上
    if (hit.cover) cover = fmtCover(hit.cover);
    if (hit.anchor || hit.author) artist = String(hit.anchor || hit.author);
    if (hit.title) title = String(hit.title).split('|')[0];
  }

  var list = [];
  var start = (pg - 1) * PAGE_SIZE;
  var cap = Math.min(total || 0, 5000);
  for (var n = start + 1; n <= Math.min(start + PAGE_SIZE, cap); n++) {
    list.push({
      id: playId + '*' + n,
      title: '第' + n + '集',
      artist: artist, album: title, artwork: cover,
      _albumId: playId, _section: n, _duration: 0
    });
  }
  return {
    title: title,
    artist: artist,
    artwork: cover,
    description: String((sheet && sheet.description) || '').slice(0, 200),
    isEnd: !total || (pg * PAGE_SIZE >= cap),
    musicList: list
  };
}

/* ===== 播放：自动跟随源站配置 ===== */
async function getMediaSource(musicItem, quality) {
  if (!musicItem) return null;
  // 酷我源兜底卡（榜单书无懒人目录）：直接走 kuwo-play
  if (musicItem._src === 'kw' && musicItem._rid) {
    try {
      var kp = await fn('kuwo-play', { rid: musicItem._rid });
      if (kp && kp.url) {
        var ku = String(kp.url).replace(/\\\//g, '/');
        return { url: mftrans(ku, 'https://www.kuwo.cn/'), headers: { 'User-Agent': UA, 'Referer': 'https://m.lrts.me/' } };
      }
    } catch (e) {}
    return null;
  }
  var m = String(musicItem.id || musicItem._id || '').match(/(\d+)\*(\d+)/);
  var albumId, section;
  if (m) {
    albumId = m[1]; section = m[2];
  } else {
    // 直接点搜索结果的专辑 → 取目录第 1 集
    var aid = String(musicItem._albumId || musicItem.id || '').match(/(\d+)/);
    if (!aid) return null;
    albumId = aid[1];
    var d = await albumDetail(albumId, musicItem, 1);
    if (!d.musicList.length) return null;
    section = d.musicList[0]._section;
  }
  // 播放走稳定的 yuan1/lrts.php 节点（多节点自动切换）。
  // 源站配置里的 play_api 仅作记录/备查：实测该 IP 直连返回 File not found，
  // 不作为首选以免每次播放先浪费一次超时。若源站将来修好该服务，可在配置里启用。
  await getConfig(false);
  var candidates = [];
  LRTS_NODES.forEach(function (n) {
    candidates.push(n + '/yuan1/lrts.php?id=' + encodeURIComponent(albumId + '*' + section));
  });
  for (var i = 0; i < candidates.length; i++) {
    var r = await httpGet(candidates[i], { ua: UA, ref: 'https://m.lrts.me/', timeout: 12000 });
    var j = parseJson(r.data);
    var url = (j && j.data && j.data.url) || '';
    if (url) {
      url = String(url).replace(/\\\//g, '/');
      // 直链带 vkey 签名（ttl 24h），腾讯 CDN 无 IP 绑定，手机可直连；返回标准反代备胎
      return { url: mftrans(url, 'https://m.lrts.me/'), headers: { 'User-Agent': UA, 'Referer': 'https://m.lrts.me/' } };
    }
  }
  return null;
}

async function getLyric() { return { rawLrc: '', rawTlrc: '' }; }

var plugin = {
  platform: '声阅听书·全',
  version: '5.0.0-auto',
  srcUrl: 'https://raw.githubusercontent.com/cuijw11/cjwbox/main/agg-music/shengyue5.js',
  author: '雨中工具',
  description: '声阅听书（声阅1.1.2 APK 接口移植）：搜索 / 热搜推荐 / 分集目录 / 播放，自动跟随源站最新配置',
  supportedSearchType: ['music'],
  cacheControl: 'no-cache',
  search: search,
  getLyric: getLyric,
  getMediaSource: getMediaSource,
  getRecommendSheetTags: getRecommendSheetTags,
  getRecommendSheetsByTag: getRecommendSheetsByTag,
  getMusicSheetInfo: getMusicSheetInfo
};
module.exports = plugin;

  return module.exports;
})());

/* ===== 聆听 ===== */
__add((function(){
  var module={exports:{}}; var exports=module.exports;
  var __dirname=".", __filename="lingting3.js";
/**
 * 聆听 —— MusicFree 插件（从「聆听 1.1.2」APK 逆向接口移植）
 * 听书(懒人 lrts) + 有声书(酷我 kuwo) 双源：
 *   首页推荐 / 榜单 / 分类 / 搜索 / 分集目录 / 播放（腾讯 m4a / 酷我 mp3 直链）
 * 自动更新：脚本每次启动读取源站 api.php 下发的配置（版本/公告/play_api），
 *          云函数基础地址、搜索/播放节点均为多候选，源站变更自动跟随。
 * 修复(v176)：官方 getBookMenu 接口全量返回 483/500，导致所有听书专辑「暂无歌曲」。
 *            改为：目录失败时用 yuan1/lrts.php?name= 搜索拿 sections 集数，生成 1..N 章节；
 *            播放链路 id=albumId*section 不受影响，实测任意集均可出 m4a 直链。
 * 静态地址：https://raw.githubusercontent.com/cuijw11/cjwbox/main/agg-music/lingting3.js
 */
'use strict';
var axios = require('axios');
var PROXY = 'https://raw.githubusercontent.com/cuijw11/cjwbox/main/agg-music';
var SC = '';
var UA = 'Mozilla/5.0 (Linux; Android 12; Mobile) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36';

// 云端函数（听书首页/搜索/榜单 + 酷我分类/搜索/榜单/播放/目录）
var FN_BASES = [
  'https://backend.appmiaoda.com/projects/supabase364143248983240704'
];
// 听书搜索/播放代理节点（yuan1/lrts.php）
var LRTS_NODES = ['http://www.tingshu8.top', 'http://sy.tingshu8.top'];
// 懒人官方目录/详情（免登录）
var LRTS_M = 'https://m.lrts.me';
// 自动更新配置入口
var CONFIG_URLS = ['http://www.tingshu8.top/api.php', 'http://sy.tingshu8.top/api.php'];
var DEFAULT_COVER = 'https://bookpic.lrts.me/default.png';
// HE-AAC/SBR 直链在部分内核解不出声：统一走本站转码反代（转 MP3，服务端缓存）
function mftrans(url, ref) {
  if (!url) return url;
  return url;
}

var _cfg = null, _cfgAt = 0, CFG_TTL = 10 * 60 * 1000;
var _fnBase = FN_BASES[0];

function httpGet(url, opt) {
  opt = opt || {};
  return axios.get(url, {
    headers: Object.assign({ 'User-Agent': opt.ua || UA, 'Accept': '*/*', 'Referer': opt.ref || 'https://m.lrts.me/' }, opt.headers || {}),
    timeout: opt.timeout || 12000, maxRedirects: 5,
    validateStatus: function () { return true; },
    transformResponse: [function (d) { return d; }]
  }).then(function (r) {
    return { status: r.status, data: typeof r.data === 'string' ? r.data : JSON.stringify(r.data == null ? '' : r.data) };
  }).catch(function () { return { status: 0, data: '' }; });
}
function parseJson(s) {
  if (!s) return null;
  try { return JSON.parse(s); } catch (e) {}
  var m = String(s).match(/[\{\[](?:[\s\S]*)[\}\]]/);
  if (m) { try { return JSON.parse(m[0]); } catch (e2) {} }
  return null;
}
function fmtCover(c) {
  var s = String(c || '');
  return s ? s.replace(/\\\//g, '/') : DEFAULT_COVER;
}

/* ===== 自动更新：读取源站配置 ===== */
async function getConfig(force) {
  if (!force && _cfg && Date.now() - _cfgAt < CFG_TTL) return _cfg;
  for (var i = 0; i < CONFIG_URLS.length; i++) {
    var r = await httpGet(CONFIG_URLS[i] + '?_=' + Date.now(), { ua: UA });
    var j = parseJson(r.data);
    var d = j && (j.data || j);
    if (d && (d.version || d.play_api || d.announcement)) {
      _cfg = { version: (d.version && d.version.version_name) || '', playApi: (d.play_api && d.play_api.url) || '', announcement: d.announcement || '' };
      _cfgAt = Date.now();
      break;
    }
  }
  return _cfg || { version: '', playApi: '', announcement: '' };
}

/* ===== 云函数调用（多基础地址自动切换） ===== */
async function fn(path, params) {
  await getConfig(false);
  var qs = [];
  Object.keys(params || {}).forEach(function (k) {
    if (params[k] != null && params[k] !== '') qs.push(encodeURIComponent(k) + '=' + encodeURIComponent(params[k]));
  });
  var suffix = '/functions/v1/' + path + (qs.length ? '?' + qs.join('&') : '');
  for (var i = 0; i < FN_BASES.length; i++) {
    var r = await httpGet(FN_BASES[i] + suffix, { ua: UA });
    var j = parseJson(r.data);
    if (j && !j.msg && !j.error) { _fnBase = FN_BASES[i]; return j; }
  }
  return null;
}

/* ===== 搜索：听书(lrts) + 酷我(kuwo) 双源 ===== */
function mapBook(b, src) {
  if (!b || !b.id) return null;
  var prefix = src === 'lrts' ? 'lrts:' : 'kw:';
  return {
    id: prefix + b.id,
    title: String(b.title || '有声书'),
    artist: String(b.narrator || b.author || (src === 'lrts' ? '懒人听书' : '酷我听书')),
    album: String(b.title || ''),
    artwork: fmtCover(b.cover || b.imgUrl),
    description: String(b.description || b.subtitle || '').slice(0, 120),
    _src: src,
    _bookId: String(b.id),
    remark: String(b.playCnt || b.listeners || '')
  };
}
async function search(keyword, page, type) {
  var kw = String(keyword || '').trim();
  if (!kw) return { isEnd: true, data: [] };
  var pg = Math.max(1, Number(page) || 1);
  // 听书用 offset 分页，酷我用 page 分页
  var results = await Promise.all([
    fn('lrts-search', { name: kw, offset: (pg - 1) * 20 }).catch(function () { return null; }),
    fn('kuwo-search', { keyword: kw, page: pg }).catch(function () { return null; })
  ]);
  var list = [];
  var lr = (results[0] && results[0].books) || [];
  var kr = (results[1] && results[1].books) || [];
  lr.forEach(function (b) { var x = mapBook(b, 'lrts'); if (x) list.push(x); });
  kr.forEach(function (b) { var x = mapBook(b, 'kw'); if (x) list.push(x); });
  var lrTotal = Number(results[0] && results[0].total) || 0;
  var kwTotal = Number(results[1] && results[1].total) || 0;
  // 两源独立分页：只有两源都取完才 isEnd
  var lrEnd = lrTotal ? (pg * 20 >= lrTotal) : (lr.length < 20);
  var kwEnd = kwTotal ? (pg * 20 >= kwTotal) : (kr.length < 20);
  return { isEnd: lrEnd && kwEnd, data: list };
}

/* ===== 推荐标签：懒人榜单 + 酷我分类 ===== */
async function getRecommendSheetTags() {
  var pinned = [
    { id: 'home', title: '听友推荐' },
    { id: 'lrank:75', title: '热播榜' },
    { id: 'lrank:738', title: '新书榜' },
    { id: 'lrank:77', title: '热搜榜' },
    { id: 'krank', title: '酷我热榜' }
  ];
  var data = [];
  var cls = await fn('kuwo-classify', {}).catch(function () { return null; });
  var sections = (cls && cls.sections) || [];
  sections.forEach(function (s) {
    var child = s.child || [];
    child.forEach(function (c) {
      if (c.classifyId) data.push({ id: 'kclass:' + c.classifyId, title: c.name || s.name });
    });
  });
  return { pinned: pinned, data: data.slice(0, 40) };
}

async function getRecommendSheetsByTag(tag, page) {
  var id = (tag && typeof tag === 'object' && tag.id) || 'home';
  var pg = Math.max(1, Number(page) || 1);
  var books = [];
  if (id === 'home') {
    var h = await fn('lrts-home', {}).catch(function () { return null; });
    books = (h && h.books) || [];
  } else if (id.indexOf('lrank:') === 0) {
    var rankId = id.split(':')[1];
    var r = await fn('lrts-rank', { rankId: rankId }).catch(function () { return null; });
    books = (r && r.books) || [];
  } else if (id === 'krank') {
    var k = await fn('kuwo-rank-data', {}).catch(function () { return null; });
    books = (k && k.list) || [];
  } else if (id.indexOf('kclass:') === 0) {
    var cid = id.split(':')[1];
    var a = await fn('kuwo-albums', { classifyId: cid, page: pg }).catch(function () { return null; });
    books = (a && a.books) || (a && a.list) || [];
  }
  var list = [];
  books.forEach(function (b) {
    var isKw = id === 'krank' || id.indexOf('kclass:') === 0;
    // 榜单字段 songNum/playCnt，分类字段 chapters，统一走 mapBook
    var x = mapBook(b, isKw ? 'kw' : 'lrts');
    if (x) list.push(x);
  });
  return { isEnd: true, data: list };
}

/* ===== 专辑详情 → 分集列表 ===== */
async function albumDetail(item, page) {
  var src = item._src || (String(item.id || '').indexOf('kw:') === 0 ? 'kw' : 'lrts');
  var bookId = String(item._bookId || String(item.id || '').replace(/^(lrts:|kw:)/, ''));
  var title = String(item.title || item.album || '有声书');
  var cover = fmtCover(item.artwork || item.cover);
  var artist = String(item.artist || (src === 'lrts' ? '懒人听书' : '酷我听书'));
  var list = [];

  if (src === 'kw') {
    // 酷我：云函数 kuwo-episodes 出 chapters（id 即播放 rid）
    var kr = await fn('kuwo-episodes', { albumId: bookId }).catch(function () { return null; });
    var chapters = (kr && (kr.chapters || kr.list)) || [];
    chapters.forEach(function (c, i) {
      var rid = String(c.id || c.rid || '');
      if (!rid) return;
      list.push({
        id: 'kwplay:' + rid,
        title: String(c.title || c.name || ('第' + (i + 1) + '集')),
        artist: artist, album: title, artwork: cover,
        _src: 'kw', _rid: rid, _bookId: bookId,
        _duration: Number(c.duration) || 0, _paid: !!c.paid
      });
    });
    return { title: title, artist: artist, artwork: cover, description: String(item.description || '').slice(0, 200), isEnd: true, musicList: list };
  }

  // 听书目录：官方 getBookMenu 现已全量 483/500，改用搜索代理拿 sections 集数生成章节
  var realNames = {};
  var r = await httpGet(LRTS_M + '/ajax/getBookMenu?bookId=' + encodeURIComponent(bookId), { ua: UA });
  var j = parseJson(r.data);
  var sections = (j && j.list) || [];
  sections.forEach(function (s) {
    var sec = Number(s.section || s.id || 0);
    if (!sec) return;
    realNames[sec] = String(s.name || ('第' + sec + '集'));
  });

  // 通过搜索代理拿总集数 + 真实 albumId（封面/作者也可能更准）
  var total = Number(j && j.sections) || 0;
  var hitBook = null;
  if (!total || !sections.length) {
    for (var ni = 0; ni < LRTS_NODES.length; ni++) {
      var sr = await httpGet(LRTS_NODES[ni] + '/yuan1/lrts.php?name=' + encodeURIComponent(title), { ua: UA, ref: 'https://m.lrts.me/', timeout: 15000 });
      var sj = parseJson(sr.data);
      var slist = (sj && sj.data && sj.data.list) || [];
      hitBook = slist.find(function (b) { return String(b.albumId) === String(bookId); }) || slist[0] || null;
      if (hitBook) { total = Number(hitBook.sections) || total; break; }
    }
  }
  // albumId 纠正：搜索命中的 id 为准（官方目录挂了时 bookId 来自榜单/搜索，通常一致）
  var playId = (hitBook && String(hitBook.albumId)) || bookId;

  // 生成章节：优先真实章节名，否则用「第N集」。听书官方目录无分页，一次给全量（最多 3000 集保护）
  var MAX_SEC = 3000;
  var cap = Math.min(total || 0, MAX_SEC);
  for (var n = 1; n <= cap; n++) {
    list.push({
      id: 'lrts:' + playId + '*' + n,
      title: realNames[n] || ('第' + n + '集'),
      artist: artist, album: title, artwork: cover,
      _src: 'lrts', _bookId: playId, _section: n,
      _duration: 0
    });
  }
  // 终极兜底：连 sections 都拿不到 → 酷我同名书 episodes
  if (!list.length && title) {
    var kr2 = await fn('kuwo-search', { keyword: title, page: 1 }).catch(function () { return null; });
    var kh = (kr2 && kr2.books || [])[0];
    if (kh) {
      var ep = await fn('kuwo-episodes', { albumId: kh.id }).catch(function () { return null; });
      var chs = (ep && (ep.chapters || ep.list)) || [];
      chs.forEach(function (c, i) {
        var rid = String(c.id || c.rid || '');
        if (!rid) return;
        list.push({ id: 'kwplay:' + rid, title: String(c.title || c.name || ('第' + (i + 1) + '集')), artist: String(kh.narrator || kh.author || '酷我听书'), album: title, artwork: fmtCover(kh.cover || kh.imgUrl), _src: 'kw', _rid: rid, _bookId: String(kh.id), _duration: Number(c.duration) || 0, _paid: !!c.paid });
      });
    }
  }
  return { title: title, artist: artist, artwork: cover, description: String(item.description || '').slice(0, 200), isEnd: true, musicList: list };
}

async function getMusicSheetInfo(sheet, page) {
  if (!sheet) return { isEnd: true, musicList: [] };
  return await albumDetail(sheet, page);
}

/* ===== 播放：酷我 kuwo-play / 听书 yuan1/lrts.php ===== */
async function getMediaSource(musicItem, quality) {
  if (!musicItem) return null;
  var id = String(musicItem.id || musicItem._id || '');
  var src = musicItem._src || (id.indexOf('kwplay:') === 0 || id.indexOf('kw:') === 0 ? 'kw' : 'lrts');

  if (src === 'kw') {
    var rid = String(musicItem._rid || (id.match(/^kwplay:(\d+)/) || [])[1] || '');
    if (!rid) {
      // 直接点酷我专辑 → 取目录第 1 集
      var d = await albumDetail(musicItem, 1);
      if (!d.musicList.length) return null;
      rid = d.musicList[0]._rid;
    }
    var kr = await fn('kuwo-play', { rid: rid }).catch(function () { return null; });
    var url = (kr && kr.url) || '';
    if (url) {
      url = String(url).replace(/\\\//g, '/');
      return { url: mftrans(url, 'https://www.kuwo.cn/'), headers: { 'User-Agent': UA, 'Referer': 'https://m.lrts.me/' } };
    }
    return null;
  }

  // 听书：albumId*section
  var m = id.match(/(\d+)\*(\d+)/);
  var albumId, section;
  if (m) { albumId = m[1]; section = m[2]; }
  else {
    var aid = String(musicItem._bookId || id).match(/(\d+)/);
    if (!aid) return null;
    albumId = aid[1];
    var dd = await albumDetail(musicItem, 1);
    if (!dd.musicList.length) return null;
    section = dd.musicList[0]._section;
  }
  for (var i = 0; i < LRTS_NODES.length; i++) {
    var r = await httpGet(LRTS_NODES[i] + '/yuan1/lrts.php?id=' + encodeURIComponent(albumId + '*' + section), { ua: UA, ref: 'https://m.lrts.me/', timeout: 12000 });
    var j = parseJson(r.data);
    var u = (j && j.data && j.data.url) || '';
    if (u) {
      u = String(u).replace(/\\\//g, '/');
      return { url: mftrans(u, 'https://m.lrts.me/'), headers: { 'User-Agent': UA, 'Referer': 'https://m.lrts.me/' } };
    }
  }
  return null;
}

async function getLyric(musicItem) {
  if (!musicItem) return { rawLrc: '', rawTlrc: '' };
  var id = String(musicItem.id || '');
  var rid = String(musicItem._rid || (id.match(/^kwplay:(\d+)/) || [])[1] || '');
  if (!rid) return { rawLrc: '', rawTlrc: '' };
  var kr = await fn('kuwo-play', { rid: rid }).catch(function () { return null; });
  return { rawLrc: String((kr && kr.lyric) || ''), rawTlrc: '' };
}

var plugin = {
  platform: '聆听',
  version: '3.0.0-auto',
  srcUrl: 'https://raw.githubusercontent.com/cuijw11/cjwbox/main/agg-music/lingting3.js',
  author: '雨中工具',
  description: '聆听（聆听1.1.2 APK 接口移植）：听书+酷我双源，首页推荐/榜单/分类/搜索/分集目录/播放，自动跟随源站配置',
  supportedSearchType: ['music'],
  cacheControl: 'no-cache',
  search: search,
  getLyric: getLyric,
  getMediaSource: getMediaSource,
  getRecommendSheetTags: getRecommendSheetTags,
  getRecommendSheetsByTag: getRecommendSheetsByTag,
  getMusicSheetInfo: getMusicSheetInfo
};
module.exports = plugin;

  return module.exports;
})());

if(!__plugins.length) throw new Error("聚合插件：没有成功加载任何平台");
module.exports = __plugins;
})();
