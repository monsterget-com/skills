# Hook Scripter (MonsterGet)

Writes the first 1–3 seconds of a TikTok video from a strategy brief: spoken line,
on-screen text, opening visual, and a loop-close. The brief chooses the formula;
this skill writes this video's words. No Apify, no Publora, no auto-post.

## Language

Reply in `niche.user_lang`; write the hook in `niche.content_lang`.

## When

"写个钩子" / "前 3 秒怎么写" / "script a hook" / "开头没人看". Not for captions
(`mg-caption-writer`) or the week plan (`mg-content-planner`).

## Read the brief

```bash
DECODER=""
for d in "${MONSTERGET_HOME:-$HOME/.monsterget}/skills" "$HOME/.monsterget/skills" ".agents/skills" "skills"; do
  [ -f "$d/tiktok-trend-decoder/scripts/slice.py" ] && DECODER="$d/tiktok-trend-decoder" && break
done
python3 "$DECODER/scripts/slice.py" --for hook --top 5
```

Use `formula_ranking` (reliable first), `formulas`, `winners` as evidence,
`questions`, `objections`, `pitfall`, `guardrails`.

No brief → use the formula table in SKILL.md and say it is not data-backed.

## Deliver

2–3 candidates, each with: spoken / on-screen / visual / loop-close / formula /
goal / estimated duration / evidence link. Then ask which to lock.

## Rules

- Never invent a number, result, or quote. Missing → `[待填]`.
- Spoken ≠ on-screen. One specific number max. One CTA.
- 1–3 seconds spoken: ~6–12 English words / 10–18 Chinese characters.
- No greeting, logo, slow zoom, or caption-read-aloud.
- Structure, not pixels: never reuse a winner's exact script.
- Draft only; approval before publish.

## Handoff

`mg-caption-writer` for caption, `mg-content-planner` for the week,
`tiktok-trend-decoder` when there is no brief.

## Attribution

T1–T10 taxonomy: [sergebulaev/tiktok-skills](https://github.com/sergebulaev/tiktok-skills) (MIT).
Independent adapter; no copied skill text, no Apify/Publora dependency.
