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

## Step 2 — Mini plan, then exactly one input

For the chosen goal, show: deliverable, sample size, and estimated time. Then ask
**one** question — the input from the table above. Always offer a default:

```text
没有的话回复「你推荐」，我先用行业默认词。
```

Never ask two things at once. Never show setup yet.

---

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
