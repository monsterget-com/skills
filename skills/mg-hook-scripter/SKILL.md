---
name: mg-hook-scripter
description: >-
  Write the first 1–3 seconds of a TikTok video from a strategy brief: the spoken
  line, the on-screen text, and the opening visual, all firing at once. Picks the
  hook formula the data says is over-performing in this niche, fills it with the
  user's real material, and never invents a number or a quote. Use when the user
  says "写个钩子", "前 3 秒怎么写", "script a hook", "开头没人看", or has a
  strategy-brief.json and a video idea. Not for captions (mg-caption-writer) or
  the weekly plan (mg-content-planner).
---

# Hook Scripter (thin adapter)

Turns one strategy brief + one video idea into a filmable hook block. The brief
decides **which shape** is working; this skill writes **this video's** words.

It does not collect data and does not publish. It never copies a winning video's
script — only its structure.

## 🌍 Language rule

Reply in `niche.user_lang`. Write the hook in `niche.content_lang` (usually
English for cross-border sellers). A Chinese operator + English content is
normal: explain in Chinese, deliver English lines.

## When to use / not

Use:
- "这个选题的前 3 秒怎么写？"
- "我开头总被划走，给我 3 个钩子"
- "用数据里最强的公式给我写个 hook"
- "script a hook for a video about X"

Not:
- No brief and no idea → ask for the idea first, or run the decoder.
- Caption / hashtags → `mg-caption-writer`.
- Week plan → `mg-content-planner`.
- Full 30-second body script → ask; this skill locks the open.

## Input

1. A `strategy-brief.json` (path optional; auto-discovers `runs/*/strategy-brief.json`).
2. The video idea in one sentence.
3. The primary goal: `completion` / `saves` / `comments` / `shares`.
4. Optional: the one true number, result, or story beat the user can prove on camera.

**Without a brief**, use the formula table below and say once: "这条没有数据背书，
是按通用公式写的。" Do not pretend it is niche-validated.

## Read the brief

Resolve the decoder once, then ask for the hook slice:

```bash
DECODER=""
for d in "${MONSTERGET_HOME:-$HOME/.monsterget}/skills" "$HOME/.monsterget/skills" ".agents/skills" "skills"; do
  if [ -f "$d/tiktok-trend-decoder/scripts/slice.py" ]; then DECODER="$d/tiktok-trend-decoder"; break; fi
done
[ -n "$DECODER" ] || { echo "tiktok-trend-decoder not installed"; exit 1; }
python3 "$DECODER/scripts/slice.py" --for hook --top 5
# explicit file: python3 "$DECODER/scripts/slice.py" --brief path/to/strategy-brief.json --for hook
```

Use these fields and nothing else:

| Field | Use |
|---|---|
| `formula_ranking[]` | shortlist by `reliable: true`, then `median_outlier` |
| `formulas[]` | the spoken / on-screen / visual skeleton + `why` |
| `winners[]` | evidence links; read the title for the *angle*, not the words |
| `questions[]` | pick a real question to answer on camera |
| `objections[]` | avoid a promise the comments already distrust |
| `pitfall` | the one thing this niche punishes |
| `guardrails` | structure-only, no invented numbers, approval required |

If the top formula is `reliable: false`, say so in one line and offer a
supported one as the default.

## Steps

1. **Shortlist 2–3 formulas.** Start from `formula_ranking`, filtered by the
   user's goal. If the goal's formula is weak in this niche, say the trade-off
   ("T4 更贴目标，但这个垂类 T3 的超额更高").
2. **Ground the material.** Ask for (or reuse) one concrete number, result, or
   moment. If the user has none, leave `[待填: 真实数字]` and say why.
3. **Write three layers per candidate.** Spoken line, on-screen text, opening
   visual. Spoken and on-screen must differ — many watch muted first.
4. **Add the loop-close.** One line describing the last frame so a rewatch feels
   natural.
5. **Run the self-check** (below). Fix before showing.
6. **Show the approval card.** Formula, three layers, goal, loop-close,
   evidence link, estimated spoken duration. Ask which candidate to lock.

## Hard rules

- **Never invent** a number, result, date, client, or quote. Missing → `[待填]`,
  never a plausible-looking figure.
- **Spoken ≠ on-screen.** Same words twice wastes the muted viewer.
- **Frame one shows something** — result, tension, or interrupt. No logo, no
  greeting, no slow zoom, no "hey guys".
- **One specific number max**, and only if true.
- **Speakable in 1–3 seconds**: roughly 6–12 English words or 10–18 Chinese
  characters. Read it out loud; cut what you stumble on.
- **One CTA**, not five.
- **Structure, not pixels.** Do not reuse a winning video's exact script, visual
  sequence, or creator's phrasing.
- **No AI tells** in the spoken line: no "not gonna lie", "real talk",
  "here's what nobody tells you", no stacked triples, no em-dash pile-up.
- **Approval before publish.** This skill only drafts.

## Anti-patterns (refuse)

- Opening on a greeting, logo, or "in this video".
- Reading the caption aloud as the hook.
- Promising a result the video never shows.
- A hook that answers itself.
- A number the user cannot prove.

## Output template

```markdown
## 钩子候选 A · T3 具体数字揭示（saves）
- 口语：`...`
- 屏幕：`...`
- 画面：...
- 循环收尾：...
- 预计时长：2.1s
- 数据依据：T3 在本垂类占 16%，超额中位 2.33x（[证据](url)）

## 钩子候选 B · T5 精准共鸣（shares）
...

**推荐**：A（与你的目标 saves 一致，且本垂类 T3 有 6 条支撑）
**需要你补**：一个能在画面里证明的真实数字
```

## Handoff

- Caption / hashtags / settings → `mg-caption-writer`
- Batch the week → `mg-content-planner`
- No brief yet → `tiktok-trend-decoder`

## Attribution

The T1–T10 taxonomy and goal mapping follow
[sergebulaev/tiktok-skills](https://github.com/sergebulaev/tiktok-skills)
(`references/hook-formulas.md`, MIT). This is an independent adapter: no Apify,
no Publora, no copied skill text.
