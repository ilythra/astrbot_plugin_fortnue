# astrbot_plugin_fortnue

**关于此插件的命名，一开始是 fortune 打错了，后面干脆就这样了。**

一个**高度可定制**的今日运势插件，旨在为用户提供精美的二次元风格运势图片、纯文本运势与 LLM 工具调用体验。

## 为什么说它高度可定制？

- **图源完全自定义**：支持静态列表、API 图源、对象列表图源，可自由配置图源权重、忽略列表、请求头、附加信息模板（PID/作者等）、图片镜像替换与网络代理。
- **图片审查策略自定义**：支持 AstrBot 内置提供商或 OpenAI Compatible API，可配置图源黑白名单、重试/切换图源/提示用户/自动打码等失败处理策略，以及自定义审查提示词与马赛克块大小。
- **显示样式自定义**：可配置头像大小、信息卡片高度、是否显示幸运提示与每日建议、JPEG 输出质量等。
- **运势内容自定义**：通过 `fortune_data.json` 自由编辑运势等级、描述与今日建议。
- **指令与 AI 能力丰富**：支持 `/jrys`、`/jryst`、`/jrysn`、`/jrysl` 管理指令组，并提供 `get_fortnue` LLM 工具。
- **多平台适配**：一份插件即可适配 `aiocqhttp`、QQ 官方机器人（WebSocket / Webhook）与 Discord。

# 支持的 AstrBot 版本与平台适配器

- **支持的 AstrBot 版本**：`>=4.5.0,<5`（已在 AstrBot 4.x 环境适配）
- **支持的平台适配器**：

| 适配器 ID | 平台 / 接入方式 | 支持情况 |
| :--- | :--- | :--- |
| `aiocqhttp` | QQ（OneBot v11） | 完整支持（含 QQ 头像） |
| `qq_official` | QQ 官方机器人（WebSocket） | 完整支持（图片自动转换上传；头像优先使用 AstrBot 传入的 `sender_avatar`，无头像时使用默认占位头像） |
| `qq_official_webhook` | QQ 官方机器人（Webhook） | 完整支持（与 WebSocket 走同一套 QQ 官方能力） |
| `discord` | Discord | 完整支持（头像取自 Discord 用户 `display_avatar`） |

> [!NOTE]
> - QQ 官方机器人的用户 ID 为 OpenID，无法通过 qlogo 获取 QQ 头像；AstrBot 新版会通过 `sender_avatar` 提供头像，旧版无该字段时自动使用默认占位头像。
> - 不同平台的用户运势数据会按平台隔离（`aiocqhttp` 保持原有数据 key 以兼容历史数据）。

# 使用
```plaintext
/今日运势
/运势
/jrys
```
均可触发。

![今日运势](_README.Assets/p1.png)

# 安装

## 插件市场 (推荐)
在 AstrBot 插件市场搜索 `fortnue` 即可一键安装。

## 源码安装
1. 进入 AstrBot 的插件目录：
   ```bash
   cd {AstrBot安装目录}/data/plugins
   ```
2. 克隆仓库：
   ```bash
   git clone https://github.com/Xbodwf/astrbot_plugin_fortnue.git
   ```
3. 安装依赖：
   ```bash
   cd astrbot_plugin_fortnue
   pip install -r requirements.txt
   ```
4. 重启 AstrBot。

# 指令说明

| 指令 | 说明 | 示例 |
| :--- | :--- | :--- |
| `/jrys` | 生成今日运势图片 | `/jrys` |
| `/jryst` | 生成今日运势纯文本（无图片） | `/jryst` |
| `/jrysl source <图源名称>` | 指定图源生成运势 | `/jrysl source pixiv` |
| `/jrysl last` | 获取上一张生成的运势背景图 (原图) | `/jrysl last` |
| `/jrysn` | 随机从图源中获取一张背景图 (无运势信息) | `/jrysn` |
| `/jrysl none source <图源名称>` | 从指定图源获取背景图 | `/jrysl none source pixiv` |
| `/jrysl restore` | 重置所有人的运势数据 | `/jrysl restore` |

# 图源配置指南

插件支持高度自定义的图源配置，所有配置均在插件目录下的 `backgrounds.json` 中完成。

### 1. 静态图源 (数组类型)
最简单的配置方式，直接提供图片 URL 或本地路径的列表。
```json
"my_static_source": [
    "https://example.com/1.jpg",
    "https://example.com/2.png",
    "./data/plugins/astrbot_plugin_fortnue/local_img.jpg"
]
```

### 2. API 图源 (api 类型)

#### 2.1 图片图源
```jsonc
"mwm-moe": {
    "type": "api",
    "url": "https://t.mwm.moe/mp",
    "method": "get",
    "expected": "image" // API返回的内容是直接适合嵌入的图片
},
```

#### 2.2 URL图源
图源本身只返回对应图片的URL(如pixiv类api)

通过请求外部 API 动态获取图片 URL。
```jsonc
"pixiv_api": {
    "type": "api",
    "url": "https://api.example.com/get_image",
    "method": "get",
    "expected": "url",
    "token": "data.image_url", // JSON 解析路径
    "headers": {
        "User-Agent": "..." 
    }, //用于请求图片API的请求头
    "img_headers": {
        "Referer": "https://pixiv.net/" 
    },// 专门用于下载图片的请求头
    "replacement": {
        "pattern": "i\\.pixiv\\.re",
        "replace": "o.edcms.pw"
    }, //replacement: 可选项，用于替换图片url,如镜像站
    "addition": "PID: {data.pid}" // 附加信息模板
}
```

### 3. 对象列表图源 (object 类型)
适用于已经拥有图片列表及其相关元数据（如 PID、作者等）的情况。
```jsonc
"pixiv_links": {
    "type": "object",
    "sources": [
        {
            "url": "https://example.com/img1.jpg",
            "pid": "10001",
            "author": "User1"
        },
        {
            "url": "https://example.com/img2.jpg",
            "pid": "10002"
        }
    ],
    "img_headers": {
        "referer": "https://pixiv.net/"
    },
    "addition": "PID: {pid} | Author: {author}" // 变量从选中的对象中提取
}
```

> [!NOTE]
> - `addition` 字段支持模板字符串，变量名需与 `object` 中的键或 API 返回的 JSON 结构对应。
> - `img_headers` 非常重要，尤其是对于 Pixiv 等有防盗链限制的图源，通常需要配置 `referer`。
> - 修改 `backgrounds.json` 后无需重启插件，下次请求会自动加载新配置。

# 配置项说明 (config.json)

在 AstrBot 管理面板或 `config.json` 中可以配置以下项：
- `proxy`: 网络代理地址 (如 `http://127.0.0.1:7890`)。
- `image_quality`: 输出图片的 JPEG 质量 (1-100)。

# 变更日志
请参阅 [CHANGELOG.md](CHANGELOG.md) 获取详细的更新历史。
