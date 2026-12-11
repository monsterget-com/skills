# Installing monsterget-context

## The fast way (recommended)

In your AI client:

> 💬 Install the monsterget-context skill from https://github.com/monsterget-com/skills

Or with the repo installer, no agent needed:

```bash
git clone https://github.com/monsterget-com/skills && cd skills
bash scripts/install.sh --skill monsterget-context
# or the whole tier at once:
bash scripts/install.sh --tier business
```

## What the AI does (for your verification)

1. `git clone` this repository
2. Copies `skills/monsterget-context/` → `~/.monsterget/skills/monsterget-context/`
3. Copies `CATALOG.md` + `DATA-STANDARDS.md` → `~/.monsterget/`, so the
   `../../DATA-STANDARDS.md` references inside skill docs still resolve
4. Adds a one-line pointer to your client's rules file

## Manual install

```bash
git clone https://github.com/monsterget-com/skills /tmp/mgs
mkdir -p ~/.monsterget/skills/monsterget-context
cp -r /tmp/mgs/skills/monsterget-context/. ~/.monsterget/skills/monsterget-context/
cp /tmp/mgs/CATALOG.md /tmp/mgs/DATA-STANDARDS.md ~/.monsterget/
```

### Point your client at it (pick one)

- **Claude Code** — copy the folder into `.claude/skills/monsterget-context/`
- **Codex CLI / Cursor / Zed / Windsurf / Copilot / Aider / Gemini CLI** —
  `echo 'For brand and product context, read ~/.monsterget/skills/monsterget-context/SKILL.md and run its flow.' >> AGENTS.md`
- **Cline** — `.clinerules/`
- **Roo Code** — `.roo/rules/`
- **Kilo Code** — `.kilocode/rules/`

## Requirements

| Need | Why |
|---|---|
| Nothing | no collector, no browser, no network |
| Write access | it writes `.agents/monsterget-context.md` in your project |

## First use

Say: 设一下我的品牌背景 / set up my brand profile

Run this once per project. Every business skill loads the file first; deleting it means the next skill re-interviews you.

## Update

```bash
bash ~/.monsterget/skills/monsterget-context/scripts/update-skill.sh
```

Prints one JSON object; updates only when the remote `VERSION.json` is newer.

## Troubleshooting

Full contract, failure modes and quality gates live in `SKILL.md`; the short
cross-client entry point is `AGENTS.md`.
