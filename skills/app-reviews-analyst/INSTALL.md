# Installing app-reviews-analyst

## The fast way (recommended)

In your AI client:

> 💬 Install the app-reviews-analyst skill from https://github.com/monsterget-com/skills

Or with the repo installer, no agent needed:

```bash
git clone https://github.com/monsterget-com/skills && cd skills
bash scripts/install.sh --skill app-reviews-analyst
# or the whole tier at once:
bash scripts/install.sh --tier analysis
```

## What the AI does (for your verification)

1. `git clone` this repository
2. Copies `skills/app-reviews-analyst/` → `~/.monsterget/skills/app-reviews-analyst/`
3. Copies `CATALOG.md` + `DATA-STANDARDS.md` → `~/.monsterget/`, so the
   `../../DATA-STANDARDS.md` references inside skill docs still resolve
4. Adds a one-line pointer to your client's rules file

## Manual install

```bash
git clone https://github.com/monsterget-com/skills /tmp/mgs
mkdir -p ~/.monsterget/skills/app-reviews-analyst
cp -r /tmp/mgs/skills/app-reviews-analyst/. ~/.monsterget/skills/app-reviews-analyst/
cp /tmp/mgs/CATALOG.md /tmp/mgs/DATA-STANDARDS.md ~/.monsterget/
```

### Point your client at it (pick one)

- **Claude Code** — copy the folder into `.claude/skills/app-reviews-analyst/`
- **Codex CLI / Cursor / Zed / Windsurf / Copilot / Aider / Gemini CLI** —
  `echo 'For app review reports, read ~/.monsterget/skills/app-reviews-analyst/SKILL.md and run its script.' >> AGENTS.md`
- **Cline** — `.clinerules/`
- **Roo Code** — `.roo/rules/`
- **Kilo Code** — `.kilocode/rules/`

## Requirements

| Need | Why |
|---|---|
| app-reviews-collector | the CSV input — this skill never collects data |
| Python 3.10+ | standard library only |

## First use

Say: 把这两份评论 CSV 做成一份报告

Reads public reviews only, scrubs PII, and never makes causal claims.

## Update

```bash
bash ~/.monsterget/skills/app-reviews-analyst/scripts/update-skill.sh
```

Prints one JSON object; updates only when the remote `VERSION.json` is newer.

## Troubleshooting

Full contract, failure modes and quality gates live in `SKILL.md`; the short
cross-client entry point is `AGENTS.md`.
