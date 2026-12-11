# Caption Writer (MonsterGet)

Writes the TikTok caption, 3–5 hashtags, cover text, and post settings for an
approved hook block, using the niche vocabulary and objections from a strategy
brief. Manual upload by default: no Publora, no auto-post.

## Language

Explain in `niche.user_lang`; write the caption in `niche.content_lang`.

## When

"写文案" / "配 caption" / "hashtag 怎么选" / "write the caption". Not for the hook
(`mg-hook-scripter`) or the week plan (`mg-content-planner`).

## Read the brief

```bash
DECODER=""
for d in "${MONSTERGET_HOME:-$HOME/.monsterget}/skills" "$HOME/.monsterget/skills" ".agents/skills" "skills"; do
  [ -f "$d/tiktok-trend-decoder/scripts/slice.py" ] && DECODER="$d/tiktok-trend-decoder" && break
done
python3 "$DECODER/scripts/slice.py" --for caption --top 3
```

Use `vocabulary`, `objections`, `winners` (tone benchmark only), `pitfall`,
`niche.content_lang`, `guardrails`.

## Deliver

Caption (≤2,200 chars, aim 80–200), 3–5 mixed-reach hashtags, cover text
(3–7 words), settings (viewer / comments / duet / stitch / disclosure), and a
manual upload checklist.

## Rules

- Caption adds context or answers one objection; never repeats the hook.
- Use the audience's words, not marketing synonyms.
- No invented claims, prices, results, guarantees, or urgency.
- One CTA matching the hook's goal.
- Disclose sponsored / affiliate content in text and settings.
- Never copy a competitor's caption. No medical/financial/legal advice.
- Manual upload only; never claim a post was scheduled or published.

## Handoff

`mg-hook-scripter` for a new hook, `mg-content-planner` for the week,
`tiktok-trend-decoder` for fresh vocabulary.

## Attribution

Independent adapter. T1–T10 taxonomy: [sergebulaev/tiktok-skills](https://github.com/sergebulaev/tiktok-skills) (MIT).
No Apify/Publora dependency, no copied skill text.
