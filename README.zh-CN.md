# 🛡️ MonsterGet Skills — 为 AI 打造的反封禁网页采集

> **告别封号。通过你自己的真实浏览器采集 TikTok、X/Twitter、LinkedIn、Upwork、App Store 和 Google Play —— 用你已登录的会话。AI 全自动，零配置，永久免费。**

[English](README.md) · **简体中文** · [日本語](README.ja.md) · [Español](README.es.md) · [Português](README.pt.md)

> 🆕 **第一次用？** 先读 [5 分钟上手](docs/zh/getting-started.md)，再看 [业务菜单](docs/zh/business-menu.md) 和 [常见问题](docs/zh/faq.md)。

[![永久免费](https://img.shields.io/badge/🆓-永久免费-22bb33?style=flat-square)](https://monsterget.com)
[![AI 原生](https://img.shields.io/badge/🤖-AI%20原生-2196F3?style=flat-square)](https://monsterget.com)
[![1000万条](https://img.shields.io/badge/📦-注册即享%201000万条-FF9800?style=flat-square)](https://monsterget.com)
[![Install via npx skills](https://img.shields.io/badge/🧩-Install%20via%20skills.sh-000?style=flat-square)](https://skills.sh)
[![Install via Claude Code](https://img.shields.io/badge/⚡-Install%20via%20Claude%20Code-6B46C1?style=flat-square)](https://github.com/monsterget-com/skills)

---

## ✨ 这是什么？

**MonsterGet Skills** 让任何 AI 助手变身 TikTok、X/Twitter、LinkedIn、Upwork、应用商店数据引擎 —— 而且不会让你的账号被封。

网页采集有一个公开的秘密：**服务端采集器会被封。** TikTok、Instagram、LinkedIn —— 它们都在对抗无头浏览器、机房 IP 和代理池。你加固，它们封得更狠。这是一场你注定输的军备竞赛。

MonsterGet 换了个玩法：**采集发生在你自己的浏览器里**，用你真实的登录会话。TikTok 看到的是一个真实用户。你拿到的是数据。

| 方案 | 反封禁 | 配置成本 | 费用 |
|------|--------|---------|------|
| ❌ 服务端采集器 | ❌ 被封 | 数小时配置 | 代理 + 服务器 |
| ❌ 无头浏览器 | ❌ 很快被识别 | Selenium/Playwright | 服务器账单 |
| ✅ **MonsterGet（你的浏览器）** | ✅ **隐形** | **2 分钟，一次性** | **🆓 免费额度：1000万条** |

## 🚀 能做什么？

| 使用场景 | 拿到的数据 |
|---------|-----------|
| 🔍 **达人挖掘** | 按关键词搜索创作者 → CSV 含简介、粉丝数、头像 |
| 🎬 **视频调研** | 按关键词搜索视频 → CSV 含播放、点赞、评论、分享链接 |
| 🏷️ **标签情报** | 输入一个标签 → 该标签下所有视频的 CSV |
| 👤 **账号审核** | 获取某创作者发布的全部视频 → 完整数据 |
| 📊 **批量拉取主页** | 一次 50+ 个账号 → 一个 CSV，聚合统计 |
| 💼 **LinkedIn 档案** | 档案头部 + 完整 About 简介 → 每个档案一行 |
| 🧑‍💼 **LinkedIn 相似用户** | "为你推荐更多用户" → 姓名、头衔、共同好友 |
| 🔎 **LinkedIn 岗位** | 按搜索 URL 采集岗位，25 条/页，多页 / 自动抓到底 |
| 👥 **LinkedIn 用户** | 按关键词/地区/行业搜索用户 → 姓名、头衔、主页链接 |
| 🍎 **App Store 评论** | 按 App + 国家采集 iOS 评论 → 评分、标题、正文、开发者回复 |
| 🤖 **Google Play 评论** | 按 App + 语言采集 Android 评论 → 评分、正文、版本、点赞数 |

所有结果都是干净的 CSV 文件 —— Excel 打开、导入分析工具，或喂回给你的 AI。

## 🤖 AI 原生设计

兼容**所有**主流 AI 编程工具：

`Claude Code` · `Codex CLI` · `Cursor` · `Windsurf` · `Cline` · `Roo Code` · `Kilo Code` · `Copilot` · `Gemini CLI` · `Zed` · `Aider` · `Continue` · `Junie` · `Warp` · `Devin`

该 skill **与具体 agent 无关**：所有 shell 操作都由协议化的独立脚本完成，输出 JSON，无论底层驱动 agent 是 Claude Code 还是其他工具，行为完全一致。

AI 负责全部编排：

```
🧠 AI："我需要 TikTok 数据做市场调研"
   ↓
🔗 在你的浏览器中打开一个 URL
   ↓
🌐 你真实的 TikTok 会话 + MonsterGet 扩展完成采集
   ↓
📥 AI 下载 CSV 并交付给你
```

**你永远不用碰 Python、Selenium、代理或验证码。** AI 做编排，你的浏览器做采集。

## 🎁 定价，讲道理的那种

| 档位 | 额度 | 并发窗口 | 价格 |
|------|------|---------|------|
| 免费 | **1000万条** | 1 | **🆓 $0 —— 永久** |
| 会员 | 更多 | 更多并行 | 合理 |

没有套路。没有"14 天后过期"的假免费。1000 万条是真的。

## 💬 用户怎么说

> *"我当时在轮换 50 个代理，TikTok 还是封我。MonsterGet 直接就能跑 —— 每次都是第一次就成了。"*
> —— **电商数据分析师**

> *"我跟我的 Claude 说'帮我找 200 个美妆领域的 TikTok 达人'。3 分钟后回来一个 CSV。一行代码都没写。"*
> —— **营销机构主理人**

> *"配置花了 2 分钟。我已经采集了 200 万条。还在免费用量内。这感觉不太合法，但显然没问题。"*
> —— **增长黑客**

## 📚 真实案例 —— 完整步骤 + 真实数据

> 所有案例都是作者亲自操作的完整记录。每个案例包含：对 AI 说的原话、AI 的完整反馈、实际 CSV 数据预览、分析过程和最终结论。

| # | 主题 | 你能学到什么 |
|---|------|-------------|
| 1 | [竞品分析](skills/tiktok-collector/case-studies/01-competitor-analysis.md) | 抓取一个品牌最近的 100 条视频，分析出它表现最好的内容类型 |
| 2 | [达人挖掘：两步漏斗法](skills/tiktok-collector/case-studies/02-creator-discovery.md) | 先搜内容→提取创作者→逐个深挖 50 条视频+互动率 |
| 3 | [粉丝数是最大的谎言](skills/tiktok-collector/case-studies/03-fake-follower-exposed.md) | 14.4 万粉 vs 7.3 万粉，粉丝少一倍的达人真实触达反而高 74 倍 |

[📂 查看全部案例 →](skills/tiktok-collector/case-studies/)

## ⏱️ 首次配置 —— 2 分钟，一次性

| 步骤 | 做什么 |
|------|--------|
| 1 | [注册免费账号](https://monsterget.com) —— 邮箱 + 密码，完成 |
| 2 | [安装浏览器扩展](https://monsterget.com/install) —— Chrome/Edge，一键 |
| 3 | 把 skill 文件夹复制到你的 AI 客户端 → 完成 |

之后，**每次采集都是瞬间完成。** 再也不用配置。永远。

## 📦 可用的 Skill

| Skill | 功能 | 类型数 |
|-------|------|--------|
| [🎵 tiktok-collector](skills/tiktok-collector/SKILL.md) | 视频搜索、达人挖掘、标签、达人视频/资料、视频评论与详情、TikTok Shop 商品列表/商品详情/店铺详情/店铺商品列表 | 11 |
| [🐦 x-collector](skills/x-collector/SKILL.md) | 搜索信息流、搜索用户、账号资料、用户推文、推文详情/评论、首页信息流 | 7 |
| [💼 linkedin-collector](skills/linkedin-collector/SKILL.md) | LinkedIn 档案头部 + About、相似用户推荐、批量拉取、岗位搜索、用户搜索、岗位详情 | 5 |
| [💼 upwork-collector](skills/upwork-collector/SKILL.md) | Upwork 岗位搜索，支持指定 URL、页数与 autoAll | 1 |
| [⭐ app-reviews-collector](skills/app-reviews-collector/SKILL.md) | iOS App Store + Android Google Play 评论，多国家/多语言 | 2 |
| [📊 app-reviews-analyst](skills/app-reviews-analyst/SKILL.md) | 评论 CSV → 评分/主题/趋势指标 + 单文件 HTML 报告（Python 3.10+） | CSV → 报告 |

**共 26 个爬虫**，统一走 Agent API（`scrapers_api` v4；目录版本是内容指纹，自动更新，当前 `45737`；扩展 **1.8.0+**，App Store / Google Play 评论需 **1.12.0+**，TikTok Shop 采集建议用最新版扩展）。

### 🧠 业务与分析 Skill

采集器负责拿数据，业务/分析 Skill 负责把数据变成决策。

| Skill | 作用 | 状态 |
|---|---|---|
| [monsterget-context](skills/monsterget-context/SKILL.md) | 品牌/产品/ICP/语气/禁区；业务 Skill 可选读取 | ✅ |
| [monsterget-business](skills/monsterget-business/SKILL.md) | 根据业务问题选对 Skill，估算数据量/时间 | ✅ |
| [voc-miner](skills/voc-miner/SKILL.md) | 评论 + 应用商店评论 → 用户之声报告 | ✅ |
| [freelance-lead-radar](skills/freelance-lead-radar/SKILL.md) | Upwork 岗位 → 机会榜单 + proposal 草稿 + 报价建议 | ✅ |
| [app-reviews-analyst](skills/app-reviews-analyst/SKILL.md) | 确定性评论指标 + 单文件 HTML 报告，可迭代、可分享 | ✅ |
| [tiktok-collector](skills/tiktok-collector/ONBOARDING.md) | 价值优先的首次引导：先选业务目标，再给标注清楚的 Quick 小样 | ✅ |

使用顺序：`monsterget-context`（可选）→ `monsterget-business` → 具体业务 Skill。
完整目录和路由表见 [CATALOG.md](CATALOG.md)。

**数据量标准：** 首次运行默认 **Quick**，并明确标注为小样；完整报告默认
**Standard**（1,000–2,000 条有效数据）。用户选择前先展示 Quick / Standard / Deep
的区别。每个 Skill 的配额、采集器上限、饱和判断和置信度规则见
[DATA-STANDARDS.md](DATA-STANDARDS.md)。

> `v2` 预览中的业务 Skill 已于 2026-11-27 合入 `main`。

## 🔧 安装方法

**不用记任何命令。** 打开你的 AI 助手（Claude Code / Codex / Cursor / Cline…），在对话框里发：

> 💬 安装 skill tiktok-collector，https://github.com/monsterget-com/skills

> 💬 安装 skill x-collector，https://github.com/monsterget-com/skills

> 💬 安装 skill linkedin-collector，https://github.com/monsterget-com/skills

> 💬 安装 skill upwork-collector，https://github.com/monsterget-com/skills

> 💬 安装 skill app-reviews-collector，https://github.com/monsterget-com/skills
>
> 💬 安装 skill app-reviews-analyst，https://github.com/monsterget-com/skills
>
> 💬 安装 skill monsterget-context，https://github.com/monsterget-com/skills
>
> 💬 安装 skill monsterget-business，https://github.com/monsterget-com/skills
>
> 💬 安装 skill voc-miner，https://github.com/monsterget-com/skills
>
> 💬 安装 skill freelance-lead-radar，https://github.com/monsterget-com/skills

AI 会自动克隆仓库，安装运行时，并配置自身。

### AI 具体做的事

1. 克隆本仓库
2. 复制 `skills/<skill>/` → `~/.monsterget/skills/<skill>/` —— **共享运行时目录**（每个 skill 一个文件夹，平铺共存）
3. 在自己对应的 rules 文件中添加一行指针

因为运行时放在一个固定位置（`~/.monsterget/skills/`），**你所有 AI 客户端共享它**。安装一次，Claude Code、Codex、Cursor、Cline 都能用。

**想手动安装？** 见对应 skill 目录下的 `INSTALL.md` —— 有手动步骤和每个客户端的指针位置。

**没有 shell 权限**（比如纯网页版 ChatGPT）？把所选 `skills/<skill>/SKILL.md` 的内容粘贴到你的自定义指令中，AI 会文字指引你完成每一步。

> **从旧的单 skill 目录迁移**（`~/.monsterget/skill/`）？只需一次：
> ```bash
> mkdir -p ~/.monsterget/skills && mv ~/.monsterget/skill ~/.monsterget/skills/tiktok-collector
> ```
> 然后更新 rules 里的指针。tiktok 与 linkedin 运行时从此平铺共存、互不冲突。

## 🧠 架构（实际发生了什么）

```
AI ──▶ 生成 taskId + 打开浏览器 URL
         │
你的浏览器 ──▶ MonsterGet 扩展在你的 TikTok/LinkedIn/应用商店标签页中执行采集
                   │
                数据行流入服务器缓冲区 ──▶ AI 轮询并下载 CSV
```

**交付后服务器不留任何数据。** 隐私优先设计。

## 📄 许可证

MIT —— 见 [LICENSE](LICENSE)。

---

> **准备好不再跟反爬系统对抗了吗？** [免费注册 →](https://monsterget.com)
>
> *1000 万条额度。一个浏览器会话。零账号被封。*
