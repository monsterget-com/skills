# MonsterGet Business Router

One entry point for every MonsterGet business skill. The user should never have to
know which skill to install.

- **Read `SKILL.md` in this folder for the full contract.** This file is the short
  cross-client entry point (Codex, Cursor, Zed, Copilot read `AGENTS.md`).
- Works with the collector skills already installed; install only the platforms
  the chosen task needs.

## Language rule

Always reply in the user's language.

## When to use

The user asks a business question that needs public data research: VOC, 评论分析,
差评分析, 产品需求, 竞品分析, 达人筛选/背调, 人才地图, ASO, 自由职业接单, 账号诊断,
求职匹配, or "我该用哪个 skill".

## Flow (5 steps)

1. **Load context** — read `.agents/monsterget-context.md`. If missing, run
   `monsterget-context` first, or use a lightweight context (business, product,
   customer, market) and say confidence is lower.
2. **Classify** — pick exactly one primary skill from the routing table in
   `SKILL.md`. If two apply, pick the one closest to the user's decision.
3. **Plan** — show rows, sources, logins and estimated time. If more than ~10
   scrapes are needed, ask before running.
4. **Confirm** — one short question: "按这个计划跑？"
5. **Hand off** — name the skill in plain language, then follow that skill's
   output format and quality gates.

## Skills it routes to — shipped today

`voc-miner` · `tiktok-trend-decoder` · `mg-hook-scripter` · `mg-content-planner` ·
`mg-caption-writer` · `freelance-lead-radar` · `app-reviews-analyst` ·
`monsterget-context`.

**Second batch — not shipped (🚧):** `creator-due-diligence`,
`competitor-teardown`, `talent-map`, `aso-pulse`, `creator-growth-audit`,
`job-fit-coach`. If a request maps to one of these, say it is not available yet
and offer the closest shipped alternative (`voc-miner`, `app-reviews-analyst`,
`tiktok-trend-decoder`, `freelance-lead-radar`). Never pretend to run it and
never substitute silently.

## Output contract

Every routed task ends with:

```text
Coverage: {rows} rows from {n} sources; missing: {what}
Cost: {scrapes} scrapes, ~{time}, {retries} retries
Confidence: High / Medium / Low ({reason})
```

## Rules

- Never run a skill without context unless the user refuses.
- Never promise private data, demographics, transcripts, or ad libraries.
- Drafts only — never send outreach.
- Never hide partial coverage.
