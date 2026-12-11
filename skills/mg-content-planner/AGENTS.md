# Content Planner (MonsterGet)

Turns a strategy brief into a filmable week: per-day formula, topic, format,
target length, sound, goal, CTA, plus a batching schedule and one A/B test.

## Language

Reply in `niche.user_lang`; plan topics in `niche.content_lang`.

## When

"这周发什么" / "排个一周计划" / "plan a week of TikTok". Not for one hook
(`mg-hook-scripter`) or captions (`mg-caption-writer`).

## Read the brief

```bash
DECODER=""
for d in "${MONSTERGET_HOME:-$HOME/.monsterget}/skills" "$HOME/.monsterget/skills" ".agents/skills" "skills"; do
  [ -f "$d/tiktok-trend-decoder/scripts/slice.py" ] && DECODER="$d/tiktok-trend-decoder" && break
done
python3 "$DECODER/scripts/slice.py" --for planner --top 7
```

Use `patterns.hook_formulas` (reliable first), `patterns.formats`,
`patterns.lengths.winner_median_sec`, `patterns.sounds` (`status: rising` only),
`winners`, `questions`, `pitfall`, `confidence`.

## Deliver

A table (day / topic / formula / format / target length / sound / goal / CTA),
a two-batch filming schedule, a sound shortlist (max 2 uses each), and one A/B
test that changes a single variable.

## Rules

- Capacity is a hard limit. One goal per video.
- No formula more than twice; `reliable: false` at most once.
- Length within ±20% of `winner_median_sec`.
- No sounds list → plan without a sound; do not invent a trend.
- If `confidence` is Low, label the plan "directional".
- No copied topics or creators' angles. Draft only; no publishing.

## Handoff

`mg-hook-scripter` per slot, `mg-caption-writer` per video,
`tiktok-trend-decoder` for fresher data.

## Attribution

Formula taxonomy: [sergebulaev/tiktok-skills](https://github.com/sergebulaev/tiktok-skills) (MIT).
Independent adapter; no Apify/Publora dependency.
