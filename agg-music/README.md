# 聚合音源（18 平台 · 开源干净版）

一次导入 18 个音乐 / 听书平台的聚合音源，**不含任何自建服务器地址、口令或反代接口**，全部直连各平台公开接口。

## 平台列表

网易音乐、酷狗音乐、酷我音乐、QQ音乐、开心汽水、碳酸氢钠、书音FM、B站(新)、好听轻音乐、皮狗DJ、呦呦DJ、听歌·酷我、喜马拉雅听书、听友听书、蜻蜓FM听书、咪咕音乐、声阅听书、聆听。

## 导入方式

### MusicFree（推荐）
复制下面这个订阅地址，在 MusicFree 里「插件 → 从网络导入 / 订阅」粘贴即可一次装齐全部 18 个平台：

```
https://raw.githubusercontent.com/cuijw11/cjwbox/main/agg-music/allinone.json
```

如果想按平台单独导入，用 `allinone.json` 里每个平台对应的 `url`。

### 洛雪音乐（LX Music）
同样支持订阅 `allinone.json`，或在「音源设置 → 自定义音源」逐个填入单文件地址。

### 单文件全平台
`allinone.js` 是一个文件内含全部 18 个平台的聚合插件，可直接作为插件导入：

```
https://raw.githubusercontent.com/cuijw11/cjwbox/main/agg-music/allinone.js
```

## 目录说明

| 文件 | 说明 |
|---|---|
| `allinone.json` | 订阅清单，18 个平台逐一列出，可一键导入 |
| `allinone.js` | 单文件聚合版，一个文件含全部 18 个平台 |
| `mflx-all.json` | 单文件聚合版的订阅入口 |
| `*.js` | 18 个平台的独立插件源码 |

## 关于播放

- 各平台播放链接直连官方 / 公开接口，无需任何自建服务。
- 部分平台（如 DJ、听书类）的音频直链可能带防盗链，能否播放取决于平台策略和网络环境；封面图片同理，个别可能不显示，但不影响搜索和列表。
- 咪咕音乐通过公开接口 `oiapi` 换取官方直链（`freetyst.nf.migu.cn`），已验证可直连播放；该接口为第三方免费服务，若其波动可能导致咪咕暂时失效。

## 换用自己的仓库

如果你的 GitHub 用户名或仓库名与 `cuijw11/cjwbox` 不同，把仓库内所有 `raw.githubusercontent.com/cuijw11/cjwbox` 批量替换成你自己的 `raw.githubusercontent.com/用户名/仓库名` 即可（订阅 JSON 和 JS 里的 `srcUrl` 都需要改）。

## 免责声明

本仓库仅收录插件源码，音乐 / 听书内容版权归各平台所有，仅供个人学习与技术研究使用，请勿用于商业用途。
