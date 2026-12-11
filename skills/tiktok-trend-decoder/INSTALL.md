# Installing tiktok-trend-decoder

## The fast way (recommended)

In your AI client:

> 💬 Install the tiktok-trend-decoder skill from https://github.com/monsterget-com/skills

Or with the repo installer, no agent needed:

```bash
git clone https://github.com/monsterget-com/skills && cd skills
bash scripts/install.sh --skill tiktok-trend-decoder
# or the whole tier at once:
bash scripts/install.sh --tier analysis
```

## What the AI does (for your verification)

1. `git clone` this repository
2. Copies `skills/tiktok-trend-decoder/` → `~/.monsterget/skills/tiktok-trend-decoder/`
3. Copies `CATALOG.md` + `DATA-STANDARDS.md` → `~/.monsterget/`, so the
   `../../DATA-STANDARDS.md` references inside skill docs still resolve
4. Adds a one-line pointer to your client's rules file

## Manual install

```bash
git clone https://github.com/monsterget-com/skills /tmp/mgs
mkdir -p ~/.monsterget/skills/tiktok-trend-decoder
cp -r /tmp/mgs/skills/tiktok-trend-decoder/. ~/.monsterget/skills/tiktok-trend-decoder/
cp /tmp/mgs/CATALOG.md /tmp/mgs/DATA-STANDARDS.md ~/.monsterget/
```

### Point your client at it (pick one)

- **Claude Code** — copy the folder into `.claude/skills/tiktok-trend-decoder/`
- **Codex CLI / Cursor / Zed / Windsurf / Copilot / Aider / Gemini CLI** —
  `echo 'For TikTok niche decoding, read ~/.monsterget/skills/tiktok-trend-decoder/SKILL.md and run its scripts.' >> AGENTS.md`
- **Cline** — `.clinerules/`
- **Roo Code** — `.roo/rules/`
- **Kilo Code** — `.kilocode/rules/`

## Requirements

| Need | Why |
|---|---|
| tiktok-collector | videos + comments CSV |
| Python 3.10+ | standard library only, no extra packages |

## First use

Say: 帮我解码这个垂类什么在起量（或直接跑 `python3 scripts/e2e.py --fixtures examples --query espresso --out runs/demo`）

Outputs `strategy-brief.json` + `brief.md`; the mg-* writer skills read the brief.

## Update

```bash
bash ~/.monsterget/skills/tiktok-trend-decoder/scripts/update-skill.sh
```

Prints one JSON object; updates only when the remote `VERSION.json` is newer.

## Troubleshooting

Full contract, failure modes and quality gates live in `SKILL.md`; the short
cross-client entry point is `AGENTS.md`.
