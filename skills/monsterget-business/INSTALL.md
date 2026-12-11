# Installing monsterget-business

## The fast way (recommended)

In your AI client:

> 💬 Install the monsterget-business skill from https://github.com/monsterget-com/skills

Or with the repo installer, no agent needed:

```bash
git clone https://github.com/monsterget-com/skills && cd skills
bash scripts/install.sh --skill monsterget-business
# or the whole tier at once:
bash scripts/install.sh --tier business
```

## What the AI does (for your verification)

1. `git clone` this repository
2. Copies `skills/monsterget-business/` → `~/.monsterget/skills/monsterget-business/`
3. Copies `CATALOG.md` + `DATA-STANDARDS.md` → `~/.monsterget/`, so the
   `../../DATA-STANDARDS.md` references inside skill docs still resolve
4. Adds a one-line pointer to your client's rules file

## Manual install

```bash
git clone https://github.com/monsterget-com/skills /tmp/mgs
mkdir -p ~/.monsterget/skills/monsterget-business
cp -r /tmp/mgs/skills/monsterget-business/. ~/.monsterget/skills/monsterget-business/
cp /tmp/mgs/CATALOG.md /tmp/mgs/DATA-STANDARDS.md ~/.monsterget/
```

### Point your client at it (pick one)

- **Claude Code** — copy the folder into `.claude/skills/monsterget-business/`
- **Codex CLI / Cursor / Zed / Windsurf / Copilot / Aider / Gemini CLI** —
  `echo 'For MonsterGet business questions, read ~/.monsterget/skills/monsterget-business/SKILL.md and route from there.' >> AGENTS.md`
- **Cline** — `.clinerules/`
- **Roo Code** — `.roo/rules/`
- **Kilo Code** — `.kilocode/rules/`

## Requirements

| Need | Why |
|---|---|
| monsterget-context | recommended first — otherwise the router asks 2–4 questions |
| Collectors | only the platforms the chosen task needs |

## First use

Ask a business question, e.g. 我们 App 的用户为什么流失？

The router shows a data plan and asks for confirmation before running anything.

## Update

```bash
bash ~/.monsterget/skills/monsterget-business/scripts/update-skill.sh
```

Prints one JSON object; updates only when the remote `VERSION.json` is newer.

## Troubleshooting

Full contract, failure modes and quality gates live in `SKILL.md`; the short
cross-client entry point is `AGENTS.md`.
