# strategy-brief.json — version 1.0

The brief is the contract between the decoder and every writer skill. If a
consumer needs a number, it reads it here; it does not recompute from CSV.

## Top level

| Field | Type | Meaning |
|---|---|---|
| `brief_version` | string | `"1.0"`; bump on breaking changes |
| `generated_at` | ISO-8601 | when the run finished |
| `run_id` | string | matches `manifest.json` |
| `skill`, `skill_version` | string | producer identity |
| `niche` | object | `{query, source, market, content_lang, user_lang}` |
| `sample` | object | counts after filtering (see below) |
| `confidence` | object | `{level: High/Medium/Low, reasons[]}` |
| `normalization` | object | the exact formula used, so it can be audited |
| `winners` | array | top videos, ranked by `outlier_score` |
| `patterns` | object | aggregated hook / format / length / sound stats |
| `audience` | object | questions, objections, top comments, vocabulary |
| `action` | object | formula cards, 2 variants, 1 pitfall |
| `guardrails` | object | copyright + honesty constraints |
| `limitations` | array | what this sample cannot support |

## sample

```json
{
  "videos": 128, "comments": 340, "window_days": 7, "tier": "standard",
  "deduped": 4, "excluded_ads": 2, "excluded_empty": 1, "window_removed": 12
}
```

`videos` is the analyzed sample, not the raw row count. The raw count lives in
`manifest.json` as `sample.raw_rows`.

## winners[]

```json
{
  "rank": 1,
  "url": "https://www.tiktok.com/@x/video/740...",
  "author": "@x", "followers": 4200, "follower_band": "micro",
  "plays": 820000, "likes": 96000, "comments": 2100, "shares": 12400,
  "saves": null,
  "posted_at": "2026-12-06T09:12:00+00:00",
  "duration_sec": 21,
  "outlier_score": 26.45,
  "engagement_rate": 0.1348,
  "views_per_follower": 195.24,
  "format": "tutorial | listicle | story | skit | reaction | talking_head | unknown",
  "sound": "original sound - x",
  "hook": {
    "formula": "T3",
    "name": "具体数字揭示",
    "goal": "saves",
    "confidence": "low | medium",
    "inferred": true,
    "inferred_from": "title + transcript(if any)",
    "signals": ["T3", "T4"]
  },
  "title": "47 minutes of grinding.."
}
```

`outlier_score` is the only ranking key. `engagement_rate` and
`views_per_follower` are supporting context, not rank keys.

## patterns

```json
{
  "hook_formulas": [
    {"key": "T3", "count": 18, "share": 0.32, "median_outlier": 6.1,
     "median_plays": 410000, "reliable": true}
  ],
  "formats": [{"key": "tutorial", "count": 24, "share": 0.19,
               "median_outlier": 3.2, "median_plays": 210000}],
  "lengths": {"sample_median_sec": 24, "winner_median_sec": 19},
  "sounds": [{"name": "...", "count": 11, "median_outlier": 4.2,
              "span_days": 6, "status": "rising"}]
}
```

`reliable` is true only when `count >= 3` and `share >= 0.05`. A consumer must
treat `reliable: false` as a hypothesis and say so to the user.

`status` is `rising` when at least half of the uses appeared in the last 3 days
of the window, otherwise `steady` (or `unknown` when dates are missing). There is
no invented "days left".

## audience

```json
{
  "total": 312,
  "questions": [{"text": "why is my shot bitter?", "likes": 320, "video_url": "..."}],
  "objections": [{"text": "$2000 for this? overpriced", "likes": 410, "video_url": "..."}],
  "top": [{"text": "...", "likes": 500}],
  "vocabulary": [{"term": "channeling", "count": 9}]
}
```

Questions exclude anything that also matches the objection patterns, so a
writer never turns a complaint into an "answer this on camera" idea by accident.

## action

```json
{
  "formula_cards": [{"formula": "T3", "name": "...", "goal": "saves",
                     "spoken": "...", "on_screen": "...", "visual": "...",
                     "why": "...", "count": 6, "share": 0.16,
                     "median_outlier": 2.33, "reliable": true,
                     "evidence_url": "...", "evidence_outlier": 26.45}],
  "variants": [{"id": "variant_A", "based_on": "T3",
                "spoken": "...", "on_screen": "...", "visual": "...",
                "angle": "回答评论区反复问的：「...」",
                "fill_in": ["一个你能在画面里证明的真实数字", "..."]}],
  "pitfall": {"rule": "objection_in_hook", "text": "...", "evidence": "..."}
}
```

`pitfall.rule` is one of `objection_in_hook`, `no_recurring_sound`,
`shorter_wins`, `small_sample_formula`, `attribution`.

## guardrails

```json
{
  "copyright": "structure_only",
  "note": "Migrate the hook/format/structure, never the pixels or the verbatim script.",
  "no_invented_numbers": true,
  "approval_required": true
}
```

A consumer that ignores `structure_only` is out of contract.

## Compatibility rules

1. Add fields freely; never repurpose an existing one.
2. Bump `brief_version` only on rename/removal/semantic change.
3. Consumers must tolerate unknown fields and missing optional fields.
4. `saves` may be `null`; do not treat it as zero.
