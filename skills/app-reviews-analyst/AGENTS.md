# App Reviews Analyst

Turn App Store (iOS) and Google Play (Android) review CSVs into a decision-ready
report: rating distribution, complaint themes, daily negative trend, anonymized
quotes, plus `metrics.json` / `tables/*.csv` for downstream skills.

- **Read `SKILL.md` in this folder for the full job schema and report contents.**
  This file is the short cross-client entry point.
- **Does not collect data.** Run `app-reviews-collector` first, or accept a CSV the
  user already exported.
- Python 3.10+ (standard library only). No browser, no network.

## Language rule

Always reply in the user's language. The report itself supports `zh` / `en` via
`options.language`.

## When to use

"分析这个 App 的差评", "对比 iOS 和安卓", "哪个版本问题最多", "把这两份评论 CSV 做
成一份报告", "给我一份能发给老板/客户的评论分析".

Not for: collecting reviews, Xiaohongshu cards, video, or publishing.

## Inputs

1. CSV from `monsterget-app-reviews-collector` (UTF-8, one file per store is
   recommended). Required: `评分`/`rating`, `正文`/`text`, `时间`/`date`.
   Optional: `平台`, `国家`, `语言`, `版本`, `评论ID`, `点赞数`.
2. A job JSON: datasets, filters, sampling, output (`examples/job.example.json`).

## How to run

```bash
SKILL_DIR="${MONSTERGET_HOME:-$HOME/.monsterget}/skills/app-reviews-analyst"
[ -d "$SKILL_DIR" ] || SKILL_DIR=".agents/skills/app-reviews-analyst"
python3 "$SKILL_DIR/scripts/run.py" --job job.json
```

## Output

```text
runs/<run_id>/
  manifest.json   # run contract for downstream skills
  metrics.json    # metrics, sample, quality, taxonomy version
  report.html     # single file, inline CSS/SVG, print to PDF
  tables/         # rating_distribution, theme_share, daily, quotes
  quality.json    # only when the run is rejected
```

`metrics.json` + `manifest.json` are the handoff contract — downstream skills must
read them instead of recomputing numbers.

## Rules

- **No PII.** Quotes are scrubbed of emails, URLs, @handles, phone numbers. Never
  show usernames or avatars.
- **No invented numbers.** Every metric comes from the CSV; narrative is
  template-based.
- **No causal claims** — "associated with", not "caused by".
- Always label the sample: rows, date range, locale, filters.
- Never compare raw counts across platforms; compare shares within a segment.
- `min_rows` guards small samples — lower it only for a deliberate test.
