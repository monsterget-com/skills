---
name: mg-content-planner
description: >-
  Build a TikTok week from a strategy brief: per-day hook formula, topic, format,
  target length, sound, goal, and CTA — plus a hook-batching schedule and one A/B
  test. Uses the brief's follower-normalized outliers instead of guessing what to
  post. Use when the user asks "这周发什么", "排个一周计划", "plan a week of
  TikTok", or has a strategy-brief.json and needs a schedule. Not for writing a
  single hook (mg-hook-scripter) or captions (mg-caption-writer).
---

# Content Planner (thin adapter)

Turns a strategy brief into a week the user can actually film. The brief says
what is working; this skill decides **the order, the mix, and the batch**.

## 🌍 Language rule

Reply in `niche.user_lang`, plan topics in `niche.content_lang`. Explain the
plan in Chinese while the on-screen copy stays English when that is the market.

## When to use / not

Use:
- "这周发什么？"
- "给我排 5 条，别都一个套路"
- "plan a week of TikTok for my niche"
- "哪个先拍、哪个先发"

Not:
- No brief → run `tiktok-trend-decoder` first, or plan from the fallback table
  and label it "not data-backed".
- One hook → `mg-hook-scripter`.
- Caption → `mg-caption-writer`.
- Publishing calendar / auto-post → out of scope.

## Input

1. `strategy-brief.json` (path optional; auto-discovers the newest run).
2. Capacity: how many videos this week (default 5).
3. Constraints: filming days, who is on camera, props, language.
4. Optional goal: growth / saves / comments / sales.

## Read the brief

```bash
DECODER=""
for d in "${MONSTERGET_HOME:-$HOME/.monsterget}/skills" "$HOME/.monsterget/skills" ".agents/skills" "skills"; do
  if [ -f "$d/tiktok-trend-decoder/scripts/slice.py" ]; then DECODER="$d/tiktok-trend-decoder"; break; fi
done
[ -n "$DECODER" ] || { echo "tiktok-trend-decoder not installed"; exit 1; }
python3 "$DECODER/scripts/slice.py" --for planner --top 7
```

Use:

| Field | Use |
|---|---|
| `patterns.hook_formulas` | which formulas to schedule; skip `reliable: false` |
| `patterns.formats` | format mix (tutorial / listicle / story / talking_head) |
| `patterns.lengths.winner_median_sec` | target length ±20% |
| `patterns.sounds` | sound shortlist; only `status: rising`, max 2 uses |
| `winners[]` | evidence + the angle to adapt |
| `questions[]` | one reply-to-comment slot if any exist |
| `pitfall` | the constraint every slot must respect |
| `confidence` | if Low, say the plan is directional |

## Steps

1. **Set the goal mix.** Over the week, cover at least one `saves` slot and one
   `shares` slot if the brief supports them; comments slots are for identity or
   controversy topics.
2. **Allocate formulas.** Take from `hook_formulas` with `reliable: true`.
   No formula more than twice; no `reliable: false` formula more than once.
3. **Assign formats and lengths.** Match the winning format mix; set a length
   target within ±20% of `winner_median_sec`.
4. **Pick sounds.** Only from `sounds` with `status: rising`; reuse a sound at
   most twice; if the list is empty, say "这批爆款没有反复出现的音频，别硬蹭".
5. **Pick topics.** Prefer `questions[]` (answer on camera), then the angle
   behind `winners[]`. Never restate a winner's title as the topic.
6. **Batch the filming.** Group slots by set/look; put all hooks in one session.
7. **Add one A/B test.** Two slots differ on exactly one variable (formula or
   length), everything else equal.
8. **Show the plan and wait for approval.**

## Hard rules

- **Do not exceed capacity.** 5 slots means 5, not 7.
- **One goal per video.** A video that asks for save + comment + follow asks for
  nothing.
- **No invented trends.** If `sounds` is empty, plan without one.
- **No copied topics.** Adapt the structure, not the creator's angle or words.
- **Respect the pitfall** in every slot (e.g. no effect promises when comments
  are skeptical).
- **Label confidence.** Low → "directional, re-run after 30+ videos".
- **Approval before production.** This skill does not publish.

## Output template

```markdown
## 本周计划（5 条，Standard，Medium）

**一句话**：以 T3 为主轴（本垂类超额 2.33x），T5 做一条转发位，留一条回答评论区。

| 天 | 主题 | 钩子 | 格式 | 目标时长 | 音频 | 目标 | CTA |
|---|---|---|---|---|---|---|---|
| 一 | ... | T3 | tutorial | 19–23s | — | saves | 收藏 |
| 三 | ... | T5 | talking_head | 14–18s | sound A | shares | 转发 |
| 五 | ... | T4（回答评论） | talking_head | 20–24s | — | comments | 评论 |
| 六 | ... | T7 | listicle | 24–30s | — | saves | 收藏 |
| 日 | ... | T2 | tutorial | 15–19s | sound A | completion | 看完 |

## 拍摄批处理
- 批次 1（周一/三/五）：同一套衣服、同一机位，一次拍 3 个钩子
- 批次 2（周六/日）：需要道具/外景

## 音频 shortlist
- sound A — rising，2 次以内；窗口见 brief

## 一个 A/B
- 周六 vs 周日：只差钩子公式（T7 vs T2），其他保持一致

## 每条必须先填
- 真实数字/结果（没有就换选题）
```

## Handoff

- Write each hook → `mg-hook-scripter`
- Caption → `mg-caption-writer`
- Need fresher data → re-run `tiktok-trend-decoder`

## Attribution

Formula taxonomy follows
[sergebulaev/tiktok-skills](https://github.com/sergebulaev/tiktok-skills)
(MIT). Independent adapter; no Apify or Publora dependency.
