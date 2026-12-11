# Installing mg-caption-writer

## The fast way (recommended)

In your AI client:

> 💬 Install the mg-caption-writer skill from https://github.com/monsterget-com/skills

Or with the repo installer, no agent needed:

```bash
git clone https://github.com/monsterget-com/skills && cd skills
bash scripts/install.sh --skill mg-caption-writer
# or the whole tier at once:
bash scripts/install.sh --tier writer
```

## What the AI does (for your verification)

1. `git clone` this repository
2. Copies `skills/mg-caption-writer/` → `~/.monsterget/skills/mg-caption-writer/`
3. Copies `CATALOG.md` + `DATA-STANDARDS.md` → `~/.monsterget/`, so the
   `../../DATA-STANDARDS.md` references inside skill docs still resolve
4. Adds a one-line pointer to your client's rules file

## Manual install

```bash
git clone https://github.com/monsterget-com/skills /tmp/mgs
mkdir -p ~/.monsterget/skills/mg-caption-writer
cp -r /tmp/mgs/skills/mg-caption-writer/. ~/.monsterget/skills/mg-caption-writer/
cp /tmp/mgs/CATALOG.md /tmp/mgs/DATA-STANDARDS.md ~/.monsterget/
```

### Point your client at it (pick one)

- **Claude Code** — copy the folder into `.claude/skills/mg-caption-writer/`
- **Codex CLI / Cursor / Zed / Windsurf / Copilot / Aider / Gemini CLI** —
  `echo 'For TikTok captions, read ~/.monsterget/skills/mg-caption-writer/SKILL.md.' >> AGENTS.md`
- **Cline** — `.clinerules/`
- **Roo Code** — `.roo/rules/`
- **Kilo Code** — `.kilocode/rules/`

## Requirements

| Need | Why |
|---|---|
| tiktok-trend-decoder | produces the `strategy-brief.json` this skill reads |
| An approved hook | from mg-hook-scripter, or your own |

## First use

Say: 根据这个钩子写文案和标签

Manual upload by default — no auto-post, no Publora.

## Update

```bash
bash ~/.monsterget/skills/mg-caption-writer/scripts/update-skill.sh
```

Prints one JSON object; updates only when the remote `VERSION.json` is newer.

## Troubleshooting

Full contract, failure modes and quality gates live in `SKILL.md`; the short
cross-client entry point is `AGENTS.md`.
