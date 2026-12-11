# Installing voc-miner

## The fast way (recommended)

In your AI client:

> 💬 Install the voc-miner skill from https://github.com/monsterget-com/skills

Or with the repo installer, no agent needed:

```bash
git clone https://github.com/monsterget-com/skills && cd skills
bash scripts/install.sh --skill voc-miner
# or the whole tier at once:
bash scripts/install.sh --tier business
```

## What the AI does (for your verification)

1. `git clone` this repository
2. Copies `skills/voc-miner/` → `~/.monsterget/skills/voc-miner/`
3. Copies `CATALOG.md` + `DATA-STANDARDS.md` → `~/.monsterget/`, so the
   `../../DATA-STANDARDS.md` references inside skill docs still resolve
4. Adds a one-line pointer to your client's rules file

## Manual install

```bash
git clone https://github.com/monsterget-com/skills /tmp/mgs
mkdir -p ~/.monsterget/skills/voc-miner
cp -r /tmp/mgs/skills/voc-miner/. ~/.monsterget/skills/voc-miner/
cp /tmp/mgs/CATALOG.md /tmp/mgs/DATA-STANDARDS.md ~/.monsterget/
```

### Point your client at it (pick one)

- **Claude Code** — copy the folder into `.claude/skills/voc-miner/`
- **Codex CLI / Cursor / Zed / Windsurf / Copilot / Aider / Gemini CLI** —
  `echo 'For VOC / 评论分析 / 用户之声, read ~/.monsterget/skills/voc-miner/SKILL.md and run its script.' >> AGENTS.md`
- **Cline** — `.clinerules/`
- **Roo Code** — `.roo/rules/`
- **Kilo Code** — `.kilocode/rules/`

## Requirements

| Need | Why |
|---|---|
| tiktok-collector | comment mining on TikTok |
| x-collector | comment mining on X |
| app-reviews-collector | App Store + Google Play reviews (extension 1.12.0+) |
| Python 3.10+ | optional — `scripts/analyze.py` computes the stats |

## First use

Say: 分析一下我们品牌在 TikTok 和 App Store 上的用户抱怨

Install the collectors first: `bash scripts/install.sh --collectors`.

## Update

```bash
bash ~/.monsterget/skills/voc-miner/scripts/update-skill.sh
```

Prints one JSON object; updates only when the remote `VERSION.json` is newer.

## Troubleshooting

Full contract, failure modes and quality gates live in `SKILL.md`; the short
cross-client entry point is `AGENTS.md`.
