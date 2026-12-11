# Installing mg-content-planner

## The fast way (recommended)

In your AI client:

> 💬 Install the mg-content-planner skill from https://github.com/monsterget-com/skills

Or with the repo installer, no agent needed:

```bash
git clone https://github.com/monsterget-com/skills && cd skills
bash scripts/install.sh --skill mg-content-planner
# or the whole tier at once:
bash scripts/install.sh --tier writer
```

## What the AI does (for your verification)

1. `git clone` this repository
2. Copies `skills/mg-content-planner/` → `~/.monsterget/skills/mg-content-planner/`
3. Copies `CATALOG.md` + `DATA-STANDARDS.md` → `~/.monsterget/`, so the
   `../../DATA-STANDARDS.md` references inside skill docs still resolve
4. Adds a one-line pointer to your client's rules file

## Manual install

```bash
git clone https://github.com/monsterget-com/skills /tmp/mgs
mkdir -p ~/.monsterget/skills/mg-content-planner
cp -r /tmp/mgs/skills/mg-content-planner/. ~/.monsterget/skills/mg-content-planner/
cp /tmp/mgs/CATALOG.md /tmp/mgs/DATA-STANDARDS.md ~/.monsterget/
```

### Point your client at it (pick one)

- **Claude Code** — copy the folder into `.claude/skills/mg-content-planner/`
- **Codex CLI / Cursor / Zed / Windsurf / Copilot / Aider / Gemini CLI** —
  `echo 'For a TikTok week plan, read ~/.monsterget/skills/mg-content-planner/SKILL.md.' >> AGENTS.md`
- **Cline** — `.clinerules/`
- **Roo Code** — `.roo/rules/`
- **Kilo Code** — `.kilocode/rules/`

## Requirements

| Need | Why |
|---|---|
| tiktok-trend-decoder | produces the `strategy-brief.json` this skill reads |

## First use

Say: 根据这份 brief 排一周内容

Capacity-limited: it plans only what you can actually film.

## Update

```bash
bash ~/.monsterget/skills/mg-content-planner/scripts/update-skill.sh
```

Prints one JSON object; updates only when the remote `VERSION.json` is newer.

## Troubleshooting

Full contract, failure modes and quality gates live in `SKILL.md`; the short
cross-client entry point is `AGENTS.md`.
