# Installing media-text-extractor

## The fast way (recommended)

In your AI client:

> 💬 Install the media-text-extractor skill from https://github.com/monsterget-com/skills

Or with the repo installer, no agent needed:

```bash
git clone https://github.com/monsterget-com/skills && cd skills
bash scripts/install.sh --skill media-text-extractor
# or the whole tier at once:
bash scripts/install.sh --tier local
```

## What the AI does (for your verification)

1. `git clone` this repository
2. Copies `skills/media-text-extractor/` → `~/.monsterget/skills/media-text-extractor/`
3. Copies `CATALOG.md` + `DATA-STANDARDS.md` → `~/.monsterget/`, so the
   `../../DATA-STANDARDS.md` references inside skill docs still resolve
4. Adds a one-line pointer to your client's rules file

## Manual install

```bash
git clone https://github.com/monsterget-com/skills /tmp/mgs
mkdir -p ~/.monsterget/skills/media-text-extractor
cp -r /tmp/mgs/skills/media-text-extractor/. ~/.monsterget/skills/media-text-extractor/
cp /tmp/mgs/CATALOG.md /tmp/mgs/DATA-STANDARDS.md ~/.monsterget/
```

### Point your client at it (pick one)

- **Claude Code** — copy the folder into `.claude/skills/media-text-extractor/`
- **Codex CLI / Cursor / Zed / Windsurf / Copilot / Aider / Gemini CLI** —
  `echo 'For text from local images/videos, read ~/.monsterget/skills/media-text-extractor/SKILL.md and run its scripts.' >> AGENTS.md`
- **Cline** — `.clinerules/`
- **Roo Code** — `.roo/rules/`
- **Kilo Code** — `.kilocode/rules/`

## Requirements

| Need | Why |
|---|---|
| Python 3.10+ | required |
| ffmpeg | needed for video/audio |
| rapidocr (+ onnxruntime) | optional — image OCR |
| faster-whisper or funasr | optional — speech to text |

## First use

Say: 把这个文件夹里的图文字都提出来 / 这个视频说了什么，给我文字稿

Optional engines can be installed with `bash scripts/bootstrap.sh`; `python3 scripts/media-text.py --doctor` reports what is present.

## Update

```bash
bash ~/.monsterget/skills/media-text-extractor/scripts/update-skill.sh
```

Prints one JSON object; updates only when the remote `VERSION.json` is newer.

## Troubleshooting

Full contract, failure modes and quality gates live in `SKILL.md`; the short
cross-client entry point is `AGENTS.md`.
