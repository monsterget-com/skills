# Installing mg-hook-scripter

## The fast way (recommended)

In your AI client:

> 💬 Install the mg-hook-scripter skill from https://github.com/monsterget-com/skills

Or with the repo installer, no agent needed:

```bash
git clone https://github.com/monsterget-com/skills && cd skills
bash scripts/install.sh --skill mg-hook-scripter
# or the whole tier at once:
bash scripts/install.sh --tier writer
```

## What the AI does (for your verification)

1. `git clone` this repository
2. Copies `skills/mg-hook-scripter/` → `~/.monsterget/skills/mg-hook-scripter/`
3. Copies `CATALOG.md` + `DATA-STANDARDS.md` → `~/.monsterget/`, so the
   `../../DATA-STANDARDS.md` references inside skill docs still resolve
4. Adds a one-line pointer to your client's rules file

## Manual install

```bash
git clone https://github.com/monsterget-com/skills /tmp/mgs
mkdir -p ~/.monsterget/skills/mg-hook-scripter
cp -r /tmp/mgs/skills/mg-hook-scripter/. ~/.monsterget/skills/mg-hook-scripter/
cp /tmp/mgs/CATALOG.md /tmp/mgs/DATA-STANDARDS.md ~/.monsterget/
```

### Point your client at it (pick one)

- **Claude Code** — copy the folder into `.claude/skills/mg-hook-scripter/`
- **Codex CLI / Cursor / Zed / Windsurf / Copilot / Aider / Gemini CLI** —
  `echo 'For TikTok hooks, read ~/.monsterget/skills/mg-hook-scripter/SKILL.md.' >> AGENTS.md`
- **Cline** — `.clinerules/`
- **Roo Code** — `.roo/rules/`
- **Kilo Code** — `.kilocode/rules/`

## Requirements

| Need | Why |
|---|---|
| tiktok-trend-decoder | produces the `strategy-brief.json` this skill reads |

## First use

Say: 根据这份 brief 写 3 个开头钩子

Thin adapter — it never invents numbers or quotes that are not in the brief.

## Update

```bash
bash ~/.monsterget/skills/mg-hook-scripter/scripts/update-skill.sh
```

Prints one JSON object; updates only when the remote `VERSION.json` is newer.

## Troubleshooting

Full contract, failure modes and quality gates live in `SKILL.md`; the short
cross-client entry point is `AGENTS.md`.
