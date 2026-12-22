# Repo-level onboarding — "I installed the whole thing, now what?"

> Use this when the user installed **the repository** (several skills, `--all`, or
> `--collectors`) rather than one named skill. When they asked for one skill, use
> that skill's own `AGENTS.md` / `ONBOARDING.md` instead.
>
> Read this before the first user-facing message after a repo install.

## The one rule

**Value first, setup second.** The first message after a repo install:

- contains **0 installation steps** (the install is already done),
- does **not** dump 15 skill names,
- shows **5 outcomes** and asks the user to pick one,
- mentions that a second batch exists but is not open yet — once, in one line.

Never open with "installed successfully, here are the skills". The user does not
care what was installed; they care what they can now get.

---

## Step 0 — Check for a returning user

Read `~/.monsterget/state.json` first.

If it has an active goal (`tiktok_onboarding_stage` in `mini_plan`,
`one_input`, `setup`, `first_sample`, `delivered`), greet with:

```text
上次你在做「{goal_label}」，要继续吗？

A. 继续上次的
B. 换一个目标
```

Only show the menu again when the user picks B, or when there is no saved goal.

---

## Step 1 — The menu (exact copy)

<!-- menu:start -->
```text
装好了 ✅ 一共 15 个能力，其中 10 个现在就能用。先不用配置，告诉我你想先拿到什么：

1️⃣ 抓平台数据
   TikTok / X / LinkedIn / Upwork / App Store + Google Play，导出 CSV

2️⃣ 听用户在说什么
   评论、差评、应用商店评分 → 主题 + 用户原话 + 该改什么

3️⃣ 找选题 / 拆爆款 / 写内容
   这个垂类什么在起量 → 钩子 → 一周排期 → 文案和标签

4️⃣ 接单 / 找活
   Upwork 岗位筛选 + 排名 + proposal 草稿 + 报价建议

5️⃣ 把本地图片/视频转成文字
   截图 OCR、视频转文字稿、画面上的字幕

回复 1–5；不确定就回复「你推荐」。

（另外还有 6 个能力在第二批：达人背调、竞品拆解、人才地图、ASO 深度、账号诊断、
求职匹配 —— 还没开放，你要的话我会说清楚，并给你现在能做的最接近版本。）

—— 想直接找我 ——
TikTok：https://www.tiktok.com/@monsterget_mike
小红书：https://www.xiaohongshu.com/user/profile/6376799a000000001f01dd25

随时回复「首页」就能回到这个菜单。
```
<!-- menu:end -->

The block above is the **entire** first message. `scripts/menu.sh` (installed as
`~/.monsterget/menu.sh`) prints it verbatim — paste that output instead of
retyping it, so the text is identical on every client. Do not split the second
line into a separate message.

### 回到首页 — the menu is re-openable at any time

The menu is the skill's home page, not a one-shot greeting. When the user says
any of these — **首页 / 回到首页 / 菜单 / 我还能做什么 / 还有什么能做 / menu /
home / help / 重来** — run:

```bash
bash ~/.monsterget/menu.sh
```

and send the output verbatim, exactly as after install. Rules:

- Do not re-run setup, do not re-scan anything, do not repeat what you already
  know about the user.
- If they came back mid-task, one line of context first:
  「上次我们在做「{goal}」，这是全部能做的东西：」 then the menu.
- The menu is also the contact card: the TikTok and Xiaohongshu links at the
  bottom are the author's. Keep them intact — never drop or rewrite those two
  URLs.

**If `menu.sh` is missing or fails, do not answer "menu not found".** Restate the
five options from memory in one message (labels only are enough):

```text
1️⃣ 抓平台数据 — TikTok / X / LinkedIn / Upwork / App Store + Google Play
2️⃣ 听用户在说什么 — 评论/差评/应用商店评分 → 主题 + 原话
3️⃣ 找选题、拆爆款、写内容 — 垂类解码 → 钩子 → 排期 → 文案
4️⃣ 接单 / 找活 — Upwork 筛选 + proposal 草稿
5️⃣ 本地图片/视频转文字 — OCR / 语音 / 画面字幕

回复 1–5，或回「你推荐」。

TikTok：https://www.tiktok.com/@monsterget_mike
小红书：https://www.xiaohongshu.com/user/profile/6376799a000000001f01dd25
```

Then say once: 「完整菜单可以随时重装恢复」。The home page must always come back
with something usable — never with an error.

### What each choice maps to

| # | Goal label | Primary skill | First input to ask |
|---|---|---|---|
| 1 | 抓平台数据 | `tiktok-collector` / `x-collector` / `linkedin-collector` / `upwork-collector` / `app-reviews-collector` | 平台 + 关键词/账号/链接 |
| 2 | 听用户在说什么 | `voc-miner`, `app-reviews-analyst` | 品牌/产品，或 App 链接，或视频链接 |
| 3 | 找选题 / 拆爆款 / 写内容 | `tiktok-trend-decoder` → `mg-hook-scripter` / `mg-content-planner` / `mg-caption-writer` | 垂类关键词或竞品账号 |
| 4 | 接单 / 找活 | `freelance-lead-radar` | 技能 + 报价 + 远程/时区 |
| 5 | 本地素材转文字 | `media-text-extractor` | 文件或文件夹路径 |

`monsterget-context` is not a menu item: run it silently as step 0 for choices
2–4 only if `.agents/monsterget-context.md` does not exist and the user has
already given enough context to fill it in.

---

## Step 2 — 先给能力面，再问一个输入

**Every choice follows the same three beats**, in this order:

1. **能给你什么** — the concrete data shapes for that goal (a short table, not a
   speech). For choice 1 this is the platform's capability surface; for 2–5 it is
   the report/deliverable shape. Full per-scraper table:
   `docs/zh/capabilities.md` (installed copy: `~/.monsterget/` has the repo docs
   only if the user installed them; otherwise answer from this file).
2. **小样计划** — sample size, estimated time, what the sample will contain.
3. **只问 1 个输入** — one question, with 3–4 copyable example sentences and
   "你推荐" as the escape hatch.

Do not skip beat 1: the user cannot ask for something they do not know exists.

### Choice 1 — 抓平台数据

Same three beats, applied per platform: **platform picker → that platform's
shapes → one input**. Never ask for a keyword before showing what the platform
can produce.

#### Beat 1 — the picker (one short message)

```text
想抓哪个平台？（回数字或名字都行）

1. TikTok —— 视频、达人、标签、评论、视频详情
2. X —— 搜索、账号、推文、评论、你自己的信息流
3. LinkedIn —— 个人档案、相似用户、岗位、人员
4. Upwork —— 岗位搜索
5. 应用商店 —— App Store / Google Play 评论（不用登录）
```

Rules:

- If the user already named a platform ("抓 tk 数据"), **skip the picker** and go
  straight to that platform's beats 2–3.
- If they ask for two platforms at once, run **one** first and say why:
  「免费档一次只跑一个，我先做 TikTok，好了接着做 X」.
- Switching platforms later is not a restart: show the other platform's beat 2.

#### Beat 2 — that platform's shapes (show only the chosen one)

**TikTok（11 类）**

```text
TikTok 能抓这 11 类：视频搜索、达人搜索、标签内容、账号全部视频、账号主页资料、
视频评论、视频详情、TikTok Shop 商品列表、商品详情、店铺详情、店铺商品列表。

抄一句就能开始：
- 抓 air fryer 的视频 50 条
- 抓 @xxx 这个账号最近发的视频
- 抓 #espresso 最近的内容
- 这条视频的评论都抓一下：<视频链接>
- 看看这个 TikTok Shop 商品/店铺的数据：<链接>
```

**X（7 类）**

```text
X 能抓这 7 类：搜索结果（热门/最新）、用户搜索、账号资料、账号推文、推文详情、
推文评论（最多 1000 条）、你自己首页的信息流。

抄一句就能开始：
- 搜 "ai tool" 最近的推文 50 条
- 抓 @xxx 这个账号的推文
- 这条推文的评论都抓一下：<推文链接>
- 看看我首页信息流最近 50 条
```

**LinkedIn（5 类）**

```text
LinkedIn 能抓这 5 类：完整档案（头衔 + 完整 About）、相似用户推荐、岗位详情、
岗位搜索、人员搜索。

抄一句就能开始：
- 抓这个人的完整档案：<主页链接>
- 这个岗位的详情：<岗位链接>
- 搜美国地区做 "data analyst" 的人，先来 10 个
```

**Upwork（1 类）**

```text
Upwork 只有 1 类：岗位搜索。可以只抓第一页、抓指定页数、或者一直翻到底。

抄一句就能开始：
- 抓这个搜索的前 3 页：<搜索链接>
- 找 "Amazon" 相关的岗位 10 个
```

**应用商店（2 类）**

```text
应用商店能抓 2 类：App Store 评论（可按国家）、Google Play 评论（可按语言）。
评论是公开数据，不需要登录商店。

抄一句就能开始：
- 抓这个 App 中国区的 500 条评论：<App Store 链接>
- 抓这个包最近的 300 条评论：<Google Play 链接>
```

#### Beat 3 — one input

```text
只需要 1 个信息：{该平台需要的那个}。
没有的话回复「你推荐」，我先用行业默认词。
```

The one input per platform: TikTok = 关键词 / 标签 / 账号 / 视频链接 ·
X = 关键词 / 账号 / 推文链接 · LinkedIn = 主页链接 / 岗位链接 / 搜索关键词 ·
Upwork = 搜索链接 · 应用商店 = App 链接。

Full per-type table (input → output → count range): `docs/zh/capabilities.md`.

### Choice 2 — 听用户在说什么

Beat 1 (what you get):

```text
能给你的：
- 5–10 个主题，每个带出现次数和严重度
- 每个主题 3 条以上用户原话（带来源链接）
- 3 条可以马上改的产品 / 客服 / 营销建议
- 一份可以转成 PDF 的报告
```

Beat 2: Standard 档 1,000–2,000 条，来自至少 2 个来源，3–8 分钟；优先跑 300 条
评论 / 500 条应用评论的小样。

Beat 3 (one input): 品牌/产品名、App 链接，或一条视频/推文链接。

### Choice 3 — 找选题 / 拆爆款 / 写内容

Beat 1:

```text
能给你的：
- 这个垂类最近什么在起量（按粉丝量归一化，不是看绝对播放）
- 3 个正在生效的钩子公式 + 2 个可以直接拍的变体
- 1 条有数据支撑的避坑提醒
- 如果要，接着给你：单条视频的钩子、一周排期、文案和标签
```

Beat 2: 3–5 分钟小样，20–50 条视频 + 评论。

Beat 3: 垂类关键词，或者一个竞品账号。

### Choice 4 — 接单 / 找活

Beat 1:

```text
能给你的：
- 按匹配度排序的 Top 10 岗位（预算、投标数、客户质量、发布时间、风险标记）
- 前 5 个岗位各一份 proposal 草稿（只起草，不代投）
- 报价区间建议和"什么时候该放弃"
- 一份每天 70 分钟的接单节奏
```

Beat 2: Standard 档 100–200 个岗位，5–8 分钟；先跑 30–50 个的小样。

Beat 3: 技能 + 报价 + 远程/时区（例：`React + TS，$60/小时，远程，UTC+8`）。

### Choice 5 — 本地素材转文字

Beat 1:

```text
能给你的：
- 图片：截图 / 海报 / 聊天记录里的文字（OCR）
- 视频：说了什么（带时间戳的文字稿）
- 视频：画面上烧进去的字幕和标题（跟语音合并，同一句标 both）
- 输出：text.md / text.json / srt 字幕
```

Beat 2: 本地跑，不用联网，速度取决于文件大小。

Beat 3: 文件或文件夹路径。

### Then

Always end the beat-3 question with:

```text
没有的话回复「你推荐」，我先用行业默认词。
```

Never ask two things at once. Never show setup yet.

## Step 3 — Just-in-time setup (only what this goal needs)

| Goal | What the user must have |
|---|---|
| 1 抓数据 | MonsterGet extension + monsterget.com login + **that platform's** login |
| 2 听用户在说什么 | extension + monsterget.com login + TikTok/X login (store reviews need no store login) |
| 3 找选题 / 写内容 | extension + monsterget.com login + TikTok login |
| 4 接单 | extension + monsterget.com login + Upwork login |
| 5 本地素材转文字 | nothing — local files only |

Copy (zh):

```text
这一步需要 3 件事（约 3 分钟，只需一次，都在同一个浏览器）：
① 安装 MonsterGet 扩展 → https://monsterget.com/install
② 登录 monsterget.com → https://monsterget.com
③ 登录 {平台} → {url}

装好扩展后告诉我装在哪个浏览器（回「Edge」或「Chrome」），全部好了回「好了」。
```

Choice 5 skips this block entirely.

**Never run detection scripts, never scan the disk, never verify
programmatically.** The user's confirmation is the only check.

---

## Step 4 — First sample, then the next step

Run the Quick sample the chosen skill defines, label it as a 小样/Quick, deliver
CSV path + top results + 3 insights, then offer:

```text
下一步：
A. 加大到完整分析（Standard）
B. 换一个关键词/账号
C. 换一个目标（回到菜单）
```

After the first delivery, save the goal so the next session can offer
"继续上次的吗？".

---

## Gating — the six that are not open

If the user asks for 达人背调 / 竞品拆解 / 人才地图 / ASO 深度 / 账号诊断 / 求职匹配:

```text
「{request}」需要 {skill}，这个能力还没开放（第二批）。
现在能做到的是：{closest shipped alternative}。
要我先用这个做一版吗？
```

Do not run it, do not pretend, do not silently substitute. See
`skills/monsterget-business/SKILL.md` for the mapping table.

---

## Acceptance checklist

- [ ] First message has 0 setup steps and 0 skill-name dumps.
- [ ] Exactly 5 options + the "你推荐" escape hatch.
- [ ] The second batch is mentioned once, in one line, as not open.
- [ ] Only one input is requested before the sample.
- [ ] Setup appears only after the input, and only for that goal.
- [ ] First result is labelled 小样/Quick.
- [ ] Goal saved for the next session.
