# MonsterGet Skills Catalog

> 这是 MonsterGet 的目录文件。它同时给人看，也给 agent 看。
>
> 规则：**先看业务菜单，再决定要不要 `monsterget-context`；用 `monsterget-business` 选 Skill，最后执行具体 Skill。**

## 0. Data volume standard

First run defaults to **Quick** and must be labelled as a small sample; a full
report defaults to **Standard**. Deep is for high-stakes work:

| Tier | Use when | Typical total |
|---|---|---|
| Quick | first sample / demo | 200–400 items |
| **Standard** | normal client report | **1,000–2,000 items** |
| Deep | enterprise / investment | 3,000–4,000 items |

See [DATA-STANDARDS.md](DATA-STANDARDS.md) for per-skill quotas, collector caps,
counting rules, saturation and confidence. A report must state how many unique
items it analyzed, from which sources, in which date range, and why that is enough.

## 0. Start here

```text
第一次用？
  1. 安装 collector（按平台）
  2. 先选业务目标，拿到一个 Quick 小样
  3. 需要完整报告时升到 Standard
  4. monsterget-context 可选：只在需要品牌语气/ICP/禁区时读
```

### 一次性装整层（`scripts/install.sh`）

整个仓可安装内容只有 **≈848 KB**，所以"整层安装"是合理选项，不必逐个装：

```bash
bash scripts/install.sh              # 仅 collector 层（默认）— ~390 KB
bash scripts/install.sh --all        # 全部 15 个 skill — ~848 KB
bash scripts/install.sh --tier business --tier analysis
bash scripts/install.sh --list       # 看每层内容和真实体积
```

| Tier | 包含 | 体积 | 运行时依赖 |
|---|---|---:|---|
| `collector`（默认） | tiktok / x / linkedin / upwork / app-reviews | ~390 KB | bash + 浏览器扩展 |
| `business` | monsterget-business / monsterget-context / voc-miner / freelance-lead-radar | ~116 KB | 对应 collector |
| `analysis` | app-reviews-analyst / tiktok-trend-decoder | ~180 KB | Python 3.10+ + collector CSV |
| `writer` | mg-hook-scripter / mg-content-planner / mg-caption-writer | ~46 KB | strategy-brief.json |
| `local` | media-text-extractor | ~94 KB | Python 3.10+；ffmpeg/OCR/ASR 可选 |

机器可读清单在 `skills/index.json`（每层的依赖、体积、status）；`scripts/validate-skills.py` 会在清单与实际目录不一致时报错。安装器同时把 `CATALOG.md` 和 `DATA-STANDARDS.md` 复制到 `~/.monsterget/`，这样 skill 文档里的 `../../DATA-STANDARDS.md` 引用才不会悬空。

## 1. Collectors（数据层）

| Skill | Platform | Types | 安装 |
|---|---|---:|---|
| `tiktok-collector` | TikTok（含 TikTok Shop） | 11 | “Install tiktok-collector from monsterget-com/skills” |
| `x-collector` | X/Twitter | 7 | “Install x-collector from monsterget-com/skills” |
| `linkedin-collector` | LinkedIn | 5 | “Install linkedin-collector from monsterget-com/skills” |
| `upwork-collector` | Upwork | 1 | “Install upwork-collector from monsterget-com/skills” |
| `app-reviews-collector` | App Store + Google Play | 2 | “Install app-reviews-collector from monsterget-com/skills” |

> 合计 **26 个 Agent API 爬虫**（catalog fingerprint `45737`）。其中 TikTok 11 个：原 7 个 + TikTok Shop 4 个（商品列表 `tiktok_shop_search`、商品详情 `tiktok_shop_product`、店铺详情 `tiktok_shop_store`、店铺商品列表 `tiktok_shop_store_products`）；`tiktok_comments` 单次上限已升至 500。站点另有 4 个 Instagram 爬虫未暴露给 Agent API；TikTok Shop 商品评论、LinkedIn 公司员工、档案批量仍是 devOnly。
>
> Collectors 只负责取数，不做业务分析。它们共用 `run-scrape.sh` 协议和 `~/.monsterget/state.json`。

## 2. Foundation（上下文层）

| Skill | 作用 | 输出 |
|---|---|---|
| `monsterget-context` | 建立/读取品牌、产品、ICP、受众、语气、禁区 | `.agents/monsterget-context.md` |

## 3. Router（路由层）

| Skill | 作用 | 输出 |
|---|---|---|
| `monsterget-business` | 根据用户意图选业务 Skill，估算数据量/时间，确认后执行 | 选中的 Skill + 数据计划 + 预估 |

## 4. Business Skills（业务层）

| Skill | 业务问题 | 依赖 | 状态 |
|---|---|---|---|
| `voc-miner` | 跨平台用户之声：抱怨、需求、流失原因 | TikTok/X 评论 + App 评论 | ✅ main |
| `app-reviews-analyst` | App 评论：双端差评、主题、趋势、竞品空位 | App Store/Play CSV | ✅ main |
| `tiktok-trend-decoder` | 垂类什么在起量：钩子公式、2 个可拍变体、1 条避坑 | TikTok 视频/评论 CSV | ✅ main |
| `mg-hook-scripter` | 这条视频前 3 秒怎么写 | `tiktok-trend-decoder` brief | ✅ main |
| `mg-content-planner` | 这周发什么、怎么排、怎么批量拍 | `tiktok-trend-decoder` brief | ✅ main |
| `mg-caption-writer` | caption、hashtag、封面文字、发布设置 | brief + 已通过的钩子 | ✅ main |
| `media-text-extractor` | 本地图片/视频转文字：OCR + 语音转写 + 画面字幕，合并成带时间戳文稿 | 本地文件（无需 collector） | ✅ main |
| `freelance-lead-radar` | 今天该投哪些 Upwork 单、怎么写 proposal | Upwork | ✅ main |
| `creator-due-diligence` | 该签谁、该投谁、有没有风险 | TikTok/X | 📋 第二批 |
| `competitor-teardown` | 竞品什么内容有效、我们该测什么 | TikTok/X | 📋 第二批 |
| `creator-growth-audit` | 我的账号为什么涨不动 | TikTok/X | 📋 第二批 |
| `aso-pulse` | 评分为什么掉、版本有没有回归 | App Store/Play | 📋 第二批（数据已就绪） |
| `talent-map` | 目标公司在招谁、人才在哪 | LinkedIn | 📋 第二批（公司员工 devOnly） |
| `job-fit-coach` | 这个岗位我配不配、怎么准备 | LinkedIn | 📋 第二批（岗位详情已就绪） |

## 5. 路由表

| 用户说 | 选 |
|---|---|
| 用户抱怨 / 跨平台 VOC / 产品需求 | `voc-miner` |
| App 评论 / 双端对比 / 版本问题 / 竞品差评 | `app-reviews-analyst` |
| 垂类爆款 / 什么在起量 / 钩子拆解 / 竞品内容打法 | `tiktok-trend-decoder` |
| 写钩子 / 前 3 秒 / hook / 开头没人看 | `mg-hook-scripter` |
| 一周计划 / 这周发什么 / 排期 | `mg-content-planner` |
| 文案 / caption / hashtag / 发布设置 | `mg-caption-writer` |
| TikTok Shop 商品 / 店铺 / 选品 / 商品详情 / 店铺商品 | `tiktok-collector` |
| 图片转文字 / 截图 OCR / 视频转文字稿 / 提取画面字幕 | `media-text-extractor` |
| 达人 / 网红 / 合作 / 带货 / 背调 | `creator-due-diligence` 🚧 第二批 |
| 竞品 / 对标 / 内容策略 / 爆款 | `competitor-teardown` 🚧 第二批 |
| 招聘 / 人才地图 / 目标公司 / HR | `talent-map` 🚧 第二批 |
| ASO 评分 / 版本回归（完整版） | `aso-pulse`（第二批） |
| Upwork / 接单 / 自由职业 / proposal | `freelance-lead-radar` |
| 我的账号 / 涨粉 / 诊断 | `creator-growth-audit` 🚧 第二批 |
| 求职 / 面试 / 岗位匹配 | `job-fit-coach` 🚧 第二批 |
| 不确定 | 问 1–2 个问题，再选 |

## 6. 安装方式

### 自定义 installer（现有用户）

```text
Install the <skill> skill from https://github.com/monsterget-com/skills
```

AI 会把 `skills/<skill>/.` 复制到 `~/.monsterget/skills/<skill>/`。

### npx skills（新用户 / 多 agent）

```bash
npx skills add monsterget-com/skills --skill monsterget-context
npx skills add monsterget-com/skills --skill monsterget-business
npx skills add monsterget-com/skills --skill voc-miner
npx skills add monsterget-com/skills --skill freelance-lead-radar
npx skills add monsterget-com/skills --skill app-reviews-analyst
npx skills add monsterget-com/skills --skill tiktok-trend-decoder
npx skills add monsterget-com/skills --skill mg-hook-scripter
npx skills add monsterget-com/skills --skill mg-content-planner
npx skills add monsterget-com/skills --skill mg-caption-writer
```

### Plugin（Claude Code / Codex）

```bash
/plugin marketplace add monsterget-com/skills
/plugin install monsterget-skills
```

## 7. 版本

- catalog fingerprint: `45737`（26 个 Agent API 爬虫）
- extension: `1.8.0+`（TikTok/X/LinkedIn/Upwork）；App Store 评论 `1.12.0+`；TikTok Shop 商品/店铺采集建议使用最新版扩展（1.14.5+）
- Business / analysis skills: `v2.0.0+` / `analyst 1.0.0+`

## 8. License

MIT（public repo）。企业私有 Skill 放 private repo。
