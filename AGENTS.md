# MonsterGet Skills

This repository bundles AI-agent skills that collect web data (TikTok, X/Twitter,
LinkedIn, Upwork) through the user's own logged-in browser — no server-side
scraping, no proxies, no Python packages.

## What's here

| Path | Skill | Coverage |
|------|-------|----------|
| [skills/tiktok-collector/](skills/tiktok-collector/) | TikTok video/creator/hashtag/profile/comments/detail + TikTok Shop product/store data | 11 types |
| [skills/x-collector/](skills/x-collector/) | X search/profiles/user tweets/tweet detail/comments/home feed | 7 types |
| [skills/linkedin-collector/](skills/linkedin-collector/) | LinkedIn profile, similar-people recommendations, job search, people search, job detail | 5 types |
| [skills/upwork-collector/](skills/upwork-collector/) | Upwork job search (single/multi-page, auto-all) | 1 type |
| [skills/app-reviews-collector/](skills/app-reviews-collector/) | iOS App Store + Android Google Play reviews (multi-country/language) | 2 types |
| [skills/app-reviews-analyst/](skills/app-reviews-analyst/) | App review analysis + self-contained HTML report (Python 3.10+) | CSV → report |
| [skills/tiktok-trend-decoder/](skills/tiktok-trend-decoder/) | TikTok niche decode: videos + comments → strategy brief with hook formulas, 2 variants, 1 pitfall (Python 3.10+) | CSV → brief |
| [skills/media-text-extractor/](skills/media-text-extractor/) | Local images + videos → text: OCR, speech-to-text, burned-in captions, merged with timestamps (Python 3.10+) | file → text |

Together they cover the 26 scrapers exposed by the platform Agent API
(`scrapers_api` v4; the catalog version is a content fingerprint, currently `45737`; extension **1.8.0+**, **1.12.0+** for app-store reviews; newer for TikTok Shop scrapers).

`app-reviews-analyst` is the first **analysis** skill. It turns collector CSVs into
an HTML report and `metrics.json` for downstream content skills. It requires
Python 3.10+ (standard library only). Collector skills remain zero-install.

`media-text-extractor` is the first **local-file** skill: it needs no collector and
no browser — it reads images and videos the user already downloaded and returns
`text.md` / `text.json` / `srt/`. It is the one skill that may need external
runtimes (ffmpeg, plus `rapidocr` and/or `faster-whisper` / `funasr`); they are
optional, probed at runtime via `--doctor`, and can be installed with
`uv run --with ...` or `bash scripts/bootstrap.sh`.

### Business and analysis skills

Collectors get data; business and analysis skills turn data into a decision. The flow is:

```text
monsterget-context (optional)  ->  monsterget-business  ->  voc-miner / freelance-lead-radar / ...
app-reviews-collector          ->  app-reviews-analyst  ->  report.html + metrics.json
tiktok-collector               ->  tiktok-trend-decoder ->  strategy-brief.json
                                                          ->  mg-hook-scripter   -> hook block
                                                          ->  mg-content-planner -> week plan
                                                          ->  mg-caption-writer  -> caption + settings
local images/videos            ->  media-text-extractor ->  text.json / text.md / srt/
```

| Path | Skill | What it does |
|------|-------|--------------|
| [skills/monsterget-context/](skills/monsterget-context/) | Business context | Brand, product, ICP, voice, guardrails -> `.agents/monsterget-context.md` |
| [skills/monsterget-business/](skills/monsterget-business/) | Router | Picks the right business skill and estimates data/time |
| [skills/voc-miner/](skills/voc-miner/) | VOC Miner | TikTok/X comments + App Store/Play reviews -> evidence-backed VOC report |
| [skills/freelance-lead-radar/](skills/freelance-lead-radar/) | Freelance Lead Radar | Upwork jobs -> ranked leads + proposal drafts |
| [skills/tiktok-trend-decoder/](skills/tiktok-trend-decoder/) | Trend Decoder | Videos + comments CSV -> strategy brief (hooks, variants, pitfall) |
| [skills/mg-hook-scripter/](skills/mg-hook-scripter/) | Hook Scripter | Brief + idea -> 2–3 filmable 3-second hooks |
| [skills/mg-content-planner/](skills/mg-content-planner/) | Content Planner | Brief -> capacity-limited week + batching + one A/B |
| [skills/mg-caption-writer/](skills/mg-caption-writer/) | Caption Writer | Approved hook -> caption, hashtags, settings (manual upload) |
| [skills/media-text-extractor/](skills/media-text-extractor/) | Media Text Extractor | local images/videos -> OCR + speech + burned-in captions -> `text.md` / `text.json` / `srt/` (Python 3.10+, engines optional) |

Business skills do **not** duplicate the collector runtime. Each business skill
ships `scripts/resolve-runtime.sh` and uses it to find the collector:

```bash
SKILL_DIR="${MONSTERGET_HOME:-$HOME/.monsterget}/skills/voc-miner"
[ -d "$SKILL_DIR" ] || SKILL_DIR=".agents/skills/voc-miner"
RUN_SCRAPE="$(bash "$SKILL_DIR/scripts/resolve-runtime.sh" tiktok-collector)"
bash "$RUN_SCRAPE" /tiktok-search-video query "..." 50
```

**Data volume:** the first sample defaults to **Quick** and must be labelled as a
small sample; a full report defaults to **Standard** (1,000–2,000 analyzed items).
Show the Quick / Standard / Deep difference before the user chooses. Read
[DATA-STANDARDS.md](DATA-STANDARDS.md) before planning a scrape; never silently
run a demo-sized sample for a real report.

Business skills were merged from the `v2` preview into `main` on 2026-11-27. The
`tiktok-collector` value-first onboarding pilot is part of the same merge; its
`ONBOARDING.md` is the standalone fallback when the `monsterget` front door is not
installed.

## What stays out of the public repo

This is a shared, user-facing project: only files a user (or their AI client)
needs belong in git. Maintainer-only material lives in `local/` (gitignored) and
in `.git/info/exclude` (machine-local, never committed).

| Path | Why it is not committed |
|---|---|
| `local/` | internal plans, research, dev harnesses (`local/scripts/run_agent_matrix.py`) |
| `skills/*/tests/` | local-only test suites, excluded via `.git/info/exclude`; not installed |
| `runs/`, `skills/*/runs/` | generated analysis output (CSV/JSON/HTML are user data, not repo content) |
| `agent/`, `.agents/`, `.claude/`, `skills-lock.json` | local install/upload artifacts |
| `skills/viral-probe/` | unpublished — no `SKILL.md` yet, so it cannot be installed |

Keep in the repo: `README.md` (all languages), `docs/` (incl. `docs/zh/capabilities.md`), `CATALOG.md`,
`DATA-STANDARDS.md`, `MIGRATION.md`, `AGENTS.md`, `LICENSE`, `scripts/install.sh`,
`scripts/selftest.sh`, `scripts/menu.sh`, `scripts/resolve-runtime.sh`,
`scripts/validate-skills.py`,
`skills/index.json`, `.github/workflows/ci.yml`, and the 15 shipped
`skills/<name>/` folders.

Before pushing, run the gate (this is exactly what CI runs):

```bash
bash scripts/selftest.sh
```

It syntax-checks every shell script, validates the manifest, installs all 15
skills into a temp dir and asserts the result (15 skill folders, four-part docs,
no `runs/` `tests/` `__pycache__` leakage, idempotent pointer, valid `--json`,
non-zero exit on bad input). Use `--quick` to skip the installer exercises.

## Installing a skill

Say in your chat:

> Install the tiktok-collector skill from https://github.com/monsterget-com/skills
>
> Install the x-collector skill from https://github.com/monsterget-com/skills
>
> Install the linkedin-collector skill from https://github.com/monsterget-com/skills
>
> Install the upwork-collector skill from https://github.com/monsterget-com/skills
>
> Install the app-reviews-collector skill from https://github.com/monsterget-com/skills
>
> Install the app-reviews-analyst skill from https://github.com/monsterget-com/skills
>
> Install the tiktok-trend-decoder skill from https://github.com/monsterget-com/skills
>
> Install the media-text-extractor skill from https://github.com/monsterget-com/skills
>
> Install the mg-hook-scripter skill from https://github.com/monsterget-com/skills
>
> Install the mg-content-planner skill from https://github.com/monsterget-com/skills
>
> Install the mg-caption-writer skill from https://github.com/monsterget-com/skills
>
> Install the monsterget-context skill from https://github.com/monsterget-com/skills
>
> Install the monsterget-business skill from https://github.com/monsterget-com/skills
>
> Install the voc-miner skill from https://github.com/monsterget-com/skills
>
> Install the freelance-lead-radar skill from https://github.com/monsterget-com/skills

### Tiered install — `scripts/install.sh` (no agent needed)

The whole repo is ~0.81 MB of shippable content, so installing a whole tier is
cheap. A bare run installs the **5 collectors only**; nothing else is copied:

```bash
bash scripts/install.sh                    # collectors (default) — ~390 KB
bash scripts/install.sh --all              # every shipped skill — ~848 KB
bash scripts/install.sh --tier business    # one tier (repeatable)
bash scripts/install.sh --skill voc-miner  # one skill (repeatable)
bash scripts/install.sh --list             # tiers, real sizes, runtime deps
bash scripts/install.sh --dest /custom/skills --dry-run
bash scripts/install.sh --pointer AGENTS.md   # append ONE routing line, idempotent
bash scripts/install.sh --menu                # print the first message, verbatim
bash scripts/menu.sh                         # same text, also installed as ~/.monsterget/menu.sh
bash scripts/install.sh --client claude       # write that message into CLAUDE.md
```

`--client` writes the first message into the file your AI client actually reads:
`claude` → `CLAUDE.md`, `codex` → `AGENTS.md`, `cursor` →
`.cursor/rules/monsterget.mdc`, `copilot` → `.github/copilot-instructions.md`,
`gemini` → `GEMINI.md`, `cline` → `.clinerules/`, `roo` → `.roo/rules/`,
`kilo` → `.kilocode/rules/`, `aider` → `CONVENTIONS.md`, `windsurf` →
`.windsurfrules`, or `all`. The block is marked and replaced on re-run, never
duplicated. Without `--client`, nothing is written into the user's project.

Tiers: `collector` (5, default) → `business` (4) → `analysis` (2) → `writer` (3)
→ `local` (1). `skills/index.json` is the machine-readable manifest (tier, size,
dependencies per skill); `validate-skills.py` fails if it drifts from the repo.

The installer also copies `CATALOG.md` and `DATA-STANDARDS.md` to
`<dest>/../` — that is what makes the `../../DATA-STANDARDS.md` references inside
skill docs resolve after install. It never copies `runs/`, `__pycache__`, or
`*.pyc`.

### Self-install contract (for the agent receiving that instruction)

1. Clone this repository.
2. Copy the requested skill into the shared runtime directory under its
   per-skill folder (the trailing `/.` merges files, so a re-install overwrites
   instead of nesting):

   ```bash
   mkdir -p ~/.monsterget/skills/<skill> && cp -r skills/<skill>/. ~/.monsterget/skills/<skill>/
   ```

   Then copy the two root docs one level up, so the `../../DATA-STANDARDS.md`
   and `../../CATALOG.md` references inside skill docs still resolve:

   ```bash
   mkdir -p ~/.monsterget && cp CATALOG.md DATA-STANDARDS.md ~/.monsterget/
   ```

   Or skip both steps and run the installer, which does exactly this:
   `bash scripts/install.sh --skill <skill>`.

   Skills live side-by-side: `~/.monsterget/skills/tiktok-collector/`,
   `~/.monsterget/skills/x-collector/`, `~/.monsterget/skills/linkedin-collector/`,
   `~/.monsterget/skills/upwork-collector/`, `~/.monsterget/skills/app-reviews-collector/`,
   `~/.monsterget/skills/app-reviews-analyst/`,
   `~/.monsterget/skills/tiktok-trend-decoder/`,
   `~/.monsterget/skills/media-text-extractor/`, plus business skills under
   `~/.monsterget/skills/monsterget-context/`,
   `~/.monsterget/skills/monsterget-business/`, `~/.monsterget/skills/voc-miner/`,
   `~/.monsterget/skills/freelance-lead-radar/`, and the writer adapters
   `~/.monsterget/skills/mg-hook-scripter/`,
   `~/.monsterget/skills/mg-content-planner/`,
   `~/.monsterget/skills/mg-caption-writer/`.
   Each is self-contained. The shared
   `~/.monsterget/state.json` (browser choice, download dir) and
   `~/.monsterget/version.json` (scrapers API version) carry cross-skill settings.

   **Business skill dependencies:** install the collectors it needs first
   (`voc-miner` -> `tiktok-collector`, `x-collector`, `app-reviews-collector`;
   `freelance-lead-radar` -> `upwork-collector`;
   `app-reviews-analyst` -> `app-reviews-collector`;
   `tiktok-trend-decoder` -> `tiktok-collector`;
   `mg-hook-scripter` / `mg-content-planner` / `mg-caption-writer` ->
   `tiktok-trend-decoder`). Business skills find the
   collector runtime with `scripts/resolve-runtime.sh`; `app-reviews-analyst`
   and `tiktok-trend-decoder` need Python 3.10+ and read collector CSVs directly.

   `media-text-extractor` needs **no collector** — it takes local files. It does
   need `ffmpeg` for video/audio, and at least one of `rapidocr` (+
   `onnxruntime`) for images, `faster-whisper` or `funasr` for speech. All three
   are optional at install time: `--doctor` reports what is present and the skill
   runs the routes that work.

3. Add a one-line pointer in your own custom-instructions / rules file:

   ```markdown
   For TikTok data, read ~/.monsterget/skills/tiktok-collector/SKILL.md and run its scripts.
   For X/Twitter data, read ~/.monsterget/skills/x-collector/SKILL.md and run its scripts.
   For LinkedIn data, read ~/.monsterget/skills/linkedin-collector/SKILL.md and run its scripts.
   For Upwork data, read ~/.monsterget/skills/upwork-collector/SKILL.md and run its scripts.
   For App Store / Google Play reviews, read ~/.monsterget/skills/app-reviews-collector/SKILL.md and run its scripts.
   For App review analysis and HTML reports, read ~/.monsterget/skills/app-reviews-analyst/SKILL.md and run its scripts.
   For TikTok niche/viral decode (hooks, variants, pitfalls), read ~/.monsterget/skills/tiktok-trend-decoder/SKILL.md and run its scripts.
   For text from local images/videos (OCR, transcripts, on-screen captions), read ~/.monsterget/skills/media-text-extractor/SKILL.md and run its scripts.
   For writing TikTok hooks, read ~/.monsterget/skills/mg-hook-scripter/SKILL.md and run its scripts.
   For a TikTok week plan, read ~/.monsterget/skills/mg-content-planner/SKILL.md and run its scripts.
   For TikTok captions and settings, read ~/.monsterget/skills/mg-caption-writer/SKILL.md and run its scripts.
   For business context, read ~/.monsterget/skills/monsterget-context/SKILL.md first.
   For business research, read ~/.monsterget/skills/monsterget-business/SKILL.md and route to the right skill.
   ```

4. Read the requested skill's `SKILL.md` (or `AGENTS.md` for non-Claude clients)
   and follow its flow.

5. **Immediately run the First-Run flow.** Install is the one moment the user
   is listening, and the first message decides whether they stay. Pick the branch:

   - **One named skill installed** → that skill's `AGENTS.md`. If it defines a
     value-first onboarding (`tiktok-collector`), start with its value menu.
     Otherwise follow its setup guide (extension → monsterget.com login → target
     site login when required; app-store reviews need no store login), the manual
     confirmation step, and `choose-browser.sh`.
   - **The repo installed** (several skills, `--all`, `--collectors`) → run
     `bash <repo>/scripts/install.sh --menu` and send **that output verbatim** as
     the first message. Do not retype or paraphrase it: the script is the source
     of truth for the 5-outcome menu (抓数据 / 听用户在说什么 / 找选题写内容 /
     接单 / 本地转文字). Never answer a repo install with a list of installed
     skills, and never open with setup steps.
   - **The menu is the home page, not a one-shot greeting.** When the user says
     首页 / 回到首页 / 菜单 / 我还能做什么 / menu / help / 重来, run
     `bash ~/.monsterget/menu.sh` and send the output verbatim — no setup, no
     re-scan, no repeated questions. Keep the author's TikTok and Xiaohongshu
     links at the bottom intact.
   - **If that script is missing or fails, never answer "menu not found".** Restate
     the five options from `ONBOARDING.md` (labels are enough), keep the two
     contact links, and say the full menu comes back by re-installing. The home
     page must always return something usable.
   - Either way, mention the six second-batch skills **once, in one line**, as not
     open yet — then continue with the chosen goal.

   **Never run detection scripts, scan the disk, or verify programmatically** —
   the user's manual confirmation is the only check.

## Shared Agent contract

- All skills use the same `run-scrape.sh` protocol:
  `run-scrape.sh <pagePath> <param> <value> [count] [key=value ...]`
- The AI discovers the live catalog from `GET /api/agent/scrapers`; the catalog version is a content fingerprint that changes when any scraper changes.
- Only the types whose `platform` matches the skill are used.
- Agent work is isolated behind `task_type='agent'` and
  `auto=1&agentTaskId`; manual scraping on the platform is unchanged.

## License

MIT
