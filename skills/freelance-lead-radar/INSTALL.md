# Installing freelance-lead-radar

## The fast way (recommended)

In your AI client:

> 💬 Install the freelance-lead-radar skill from https://github.com/monsterget-com/skills

Or with the repo installer, no agent needed:

```bash
git clone https://github.com/monsterget-com/skills && cd skills
bash scripts/install.sh --skill freelance-lead-radar
# or the whole tier at once:
bash scripts/install.sh --tier business
```

## What the AI does (for your verification)

1. `git clone` this repository
2. Copies `skills/freelance-lead-radar/` → `~/.monsterget/skills/freelance-lead-radar/`
3. Copies `CATALOG.md` + `DATA-STANDARDS.md` → `~/.monsterget/`, so the
   `../../DATA-STANDARDS.md` references inside skill docs still resolve
4. Adds a one-line pointer to your client's rules file

## Manual install

```bash
git clone https://github.com/monsterget-com/skills /tmp/mgs
mkdir -p ~/.monsterget/skills/freelance-lead-radar
cp -r /tmp/mgs/skills/freelance-lead-radar/. ~/.monsterget/skills/freelance-lead-radar/
cp /tmp/mgs/CATALOG.md /tmp/mgs/DATA-STANDARDS.md ~/.monsterget/
```

### Point your client at it (pick one)

- **Claude Code** — copy the folder into `.claude/skills/freelance-lead-radar/`
- **Codex CLI / Cursor / Zed / Windsurf / Copilot / Aider / Gemini CLI** —
  `echo 'For Upwork leads and proposals, read ~/.monsterget/skills/freelance-lead-radar/SKILL.md and run its script.' >> AGENTS.md`
- **Cline** — `.clinerules/`
- **Roo Code** — `.roo/rules/`
- **Kilo Code** — `.kilocode/rules/`

## Requirements

| Need | Why |
|---|---|
| upwork-collector | job search results |
| Upwork login | in the same browser as the MonsterGet extension |

## First use

Say: 我是 React 前端，$60/小时，今天该投哪些 Upwork 单？

Drafts only — it never auto-applies or messages clients.

## Update

```bash
bash ~/.monsterget/skills/freelance-lead-radar/scripts/update-skill.sh
```

Prints one JSON object; updates only when the remote `VERSION.json` is newer.

## Troubleshooting

Full contract, failure modes and quality gates live in `SKILL.md`; the short
cross-client entry point is `AGENTS.md`.
