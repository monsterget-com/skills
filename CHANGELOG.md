# Changelog

## Unreleased

### Known limitations

- **Agent buffer row cap:** the Agent buffer currently rejects requests above 1,000 cumulative rows per task (or 4 MB per POST), so large review counts / batch products must be split under 1,000 rows per Agent task (see per-collector row-cap notes; website exports have no such buffer cap).
- `app-reviews-collector`: `stars` option removed from Agent-facing scaffolds/docs (it is not wired into the Agent API task options for App Store / Google Play — parameter ignored; existing backend behaviour unchanged); filter locally by `评分` after download.

### Fixed

- **Agent CSV fields (2026-12-26, platform-side):** Agent CSV delivery now runs the page-side normalizer for `tiktok_shop_store`, `tiktok_shop_product`, `tiktok_shop_search`, `tiktok_shop_store_products`, `app_store_reviews`, `google_play_reviews`, and `upwork_search_jobs`. `tiktok_shop_store` popup contact fields (`phone`/`email`/`address`/`businessName`, plus `shopUrl`) are merged per origin child task at buffer ingest (requires the updated extension); App Store `已编辑` is `是`/`否`, Google Play dates are ISO strings, filters/dedupe/sort/cap apply, and Upwork `jobUrl` is absolute with cleaned prefixes and alias columns. Collector docs updated to state that Agent CSV now matches the website result table (row-cap note remains).
- macOS collectors: `lib.sh` now probes `~/Applications` for Edge/Chrome (in addition to `/Applications`) and `open_url` no longer falls back to bare `open "$url"` (which opened the task URL in Safari / the system default browser, where no extension exists to claim the task). If the binary path is missing, `open -a` asks LaunchServices for the chosen browser by name instead.
- macOS stock `bash` 3.2 crash: `open_url` no longer expands an empty array under `set -u` (removed the `profile_args` array in tiktok/x `lib.sh`), so `bash run-scrape.sh` works with `/bin/bash` on macOS.
- Collector failure checklists (all 5 collectors + `docs/zh/faq.md`): now ask the user to confirm the task page opened in the extension-installed browser window, not the system default browser.

### Added

- TikTok Shop collector coverage synced from the getall scraper catalog: 4 new Agent API types in `tiktok-collector` — `tiktok_shop_search` (商品列表：搜索/分类/首页/活动/优惠券页, 1–1000, default 200), `tiktok_shop_product` (商品详情, 1 per URL, batch ≤50), `tiktok_shop_store` (店铺详情, 1 per URL, batch ≤50), `tiktok_shop_store_products` (店铺商品列表, 1–1000 per store, default 200, batch ≤50). `tiktok_comments` count max raised 200 → 500. Catalog fingerprint `45737`, total 26 Agent API scrapers (TikTok 11 types). `tiktok_shop_reviews` stays devOnly and is not advertised.
- English parity docs: new `docs/en/faq.md` (full English FAQ mirroring `docs/zh/faq.md`, linked from `docs/README.md` and `docs/en/getting-started.md`), and an English failure-checklist copy block (4 items; 3 for app-reviews) in each collector `SKILL.md`, matching the Chinese copy.
- Capability-first onboarding: every menu option now shows **what it can produce** before asking for input, then 3–4 copyable example sentences, then exactly one question. New `docs/zh/capabilities.md` lists all 22 collection types per platform (input → output → count range) straight from the live catalog, and each collector's `AGENTS.md` carries its own 平台 capability table so the agent can answer "你们能抓什么" at any time.
- `docs/zh/install-flow.md` 首页新增「一张图看懂」总览：安装 → 首页菜单 → 小样计划 → 单输入 → 即时配置 → Quick 小样 → 交付 → A/B/C，含未开放能力的拦截分支与「首页」回路；并标出用户全程只需要做 3 次决定。原先的 6 张细节图保留为展开版。
- Home-menu fallback: `scripts/menu.sh` prints a compact 5-option menu (with the contact card) when `ONBOARDING.md` cannot be found, so 首页 never returns an error. `ONBOARDING.md` and the client block written by `--client` both tell the agent to restate the five options rather than say "menu not found". `selftest.sh` asserts the fallback exits 0, keeps all five labels and both contact links, and that its labels still match the full menu (39 checks).
- `scripts/menu.sh` — the menu is now the skill's **home page**, not a one-shot greeting. The installer drops it at `~/.monsterget/menu.sh`; saying 首页 / 回到首页 / 菜单 / menu / help / 重来 prints the same text again, with no setup and no repeated questions. The menu also ends with the author's contact card (TikTok @monsterget_mike + Xiaohongshu), and `selftest.sh` asserts both links and the 首页 hint survive any copy edit (35 checks).
- `install.sh --menu` prints the post-install first message **verbatim**, extracted from the marked block in `ONBOARDING.md` so the text cannot drift from the doc. `install.sh --client claude|cursor|copilot|gemini|cline|roo|kilo|aider|windsurf|all` writes that message into the file each client actually reads (`CLAUDE.md`, `.cursor/rules/monsterget.mdc`, `.github/copilot-instructions.md`, `GEMINI.md`, ...) as an idempotent marked block; without it nothing is written into the user's project. `selftest.sh` now asserts the menu has all 5 options, keeps the second-batch line, has no code fences, starts with the greeting, and that the client block is written once (29 checks).
- `ONBOARDING.md` — repo-level first message. A repo install (`--all`, `--collectors`, several skills) now has its own value-first menu: 5 outcomes (抓数据 / 听用户在说什么 / 找选题写内容 / 接单 / 本地转文字), one input, just-in-time setup, and the six second-batch skills named once as not open. The installer copies it to `~/.monsterget/ONBOARDING.md`.
- `docs/zh/install-flow.md` — 用户可见的安装与交互流程（5 张流程图）：安装引导、TikTok 采集完整交互、其他采集器首次交互、业务问题路由、未开放能力的拦截规则，以及一次会话最多问几次。
- Router 降级：第二批 6 个未发布 skill（`creator-due-diligence` `competitor-teardown` `talent-map` `aso-pulse` `creator-growth-audit` `job-fit-coach`）在 `monsterget-business` 路由表与 `CATALOG.md` 中标记为 🚧，并新增规则：不执行、不假装、不静默替代，必须明说并给出最接近的已开放方案。
- `scripts/selftest.sh` + `.github/workflows/ci.yml` — offline gate (21 checks) on ubuntu, macos and windows: shell syntax, manifest validation, install all 15 skills into a temp dir, assert the four-part docs and no `runs/` `tests/` `__pycache__` leakage, idempotent `--pointer`, valid `--json`, and non-zero exit on bad input.
- `INSTALL.md` for the ten skills that lacked one, and `VERSION.json` + `update-skill.sh` for every skill that could not self-update (now 15/15).
- `scripts/install.sh` — tiered installer. A bare run installs the 5 collectors (387 KB); `--all` installs every shipped skill (761 KB); also `--tier`, `--skill`, `--dest`, `--dry-run`, `--list`, `--json`, and `--pointer FILE` (appends one idempotent routing line instead of one line per skill). Copies `CATALOG.md` + `DATA-STANDARDS.md` to `~/.monsterget/` so `../../DATA-STANDARDS.md` references resolve after install, and never copies `runs/`, `__pycache__`, or `*.pyc`.
- `skills/index.json` — machine-readable install manifest: tier, real size, dependencies, runtime deps, and excluded entries for every shipped skill. `validate-skills.py` now fails when the manifest drifts from the repo.
- `media-text-extractor` — local images + videos → text, fully offline. Three routes (image OCR, speech ASR, OCR over sampled frames for burned-in captions) merged into one timeline where a line that was both spoken and shown is tagged `source: "both"`. Emits `text.md`, `text.json` (`media-text/1`), `srt/<slug>.srt`, `manifest.json`. No collector, no browser. Python 3.10+; engines (`rapidocr`, `faster-whisper`, `funasr`) are optional and probed at runtime via `--doctor`. Static overlays (title cards, watermarks) are detected and emitted once instead of once per frame; crossfade duplicates are stripped. Text sitting on a photo background is dropped by default (`--keep-photo-text` overrides) so a bookshelf returns nothing instead of book spines; video defaults to speech-only (`--video-mode both` adds on-screen text). 60 offline tests.
- `tiktok-trend-decoder` — TikTok videos + comments CSV → `strategy-brief.json` + `brief.md`: follower-normalized outliers, T1–T10 hook inference, 3 formula cards, 2 filmable variants, 1 data-backed pitfall, and audience questions. Python 3.10+, no Apify/Publora. Includes an `e2e.py` orchestrator (scrape → decode → comment pass → re-decode) with a fixture mode; 16 stdlib tests including the writer-skill contract.
- `mg-hook-scripter`, `mg-content-planner`, `mg-caption-writer` — thin writer adapters that read `strategy-brief.json` through `tiktok-trend-decoder/scripts/slice.py`. No upstream code copied, no Apify/Publora; hooks, week plan, caption + settings, manual upload by default.
- `app-reviews-analyst` — CSV → deterministic rating/theme/trend metrics, a self-contained HTML report, `metrics.json`, and `tables/*.csv` for downstream content skills (Python 3.10+).
- Business skills merged from the `v2` preview into `main`: `monsterget-context`, `monsterget-business`, `voc-miner`, `freelance-lead-radar`, plus `CATALOG.md`, `DATA-STANDARDS.md`, `MIGRATION.md`, `scripts/resolve-runtime.sh` and `scripts/validate-skills.py`.

### Changed

- `tiktok-collector` — value-first onboarding pilot: show a 4-goal business menu before setup, ask one input, then show only the setup the chosen task needs; deliver a labelled Quick sample first and offer Standard. Adds `ONBOARDING.md` and `scripts/set-onboarding.sh` to remember the goal across sessions.
- First sample defaults to Quick (labelled as a small sample); full reports default to Standard. The Quick / Standard / Deep difference is shown before the user chooses.
- Collectors aligned with the declarative Agent API catalog (content fingerprint `19144`, 22 scrapers).

### Docs

- Added a user guide under `docs/`: 5-minute quickstart, business menu (9 clusters), how to read a report, data & privacy, FAQ, plus an English quickstart.
- Internal research and product-plan documents moved to `local/docs/` (gitignored) and removed from the public history.
- Fixed the TikTok case-study index: removed four links to unwritten cases.

## v2.0.0-preview — 2026-11-25

### Added

- `monsterget-context` — shared business context (brand, product, ICP, voice, guardrails).
- `monsterget-business` — router from a business question to the right skill.
- `voc-miner` — VOC report from TikTok/X comments + App Store/Google Play reviews.
  - `scripts/analyze.py` — stdlib-only normalizer + deterministic stats.
  - `references/taxonomy.md` / `references/output-template.md`.
  - `evals/` with 3 cases + fixture smoke test.
- `freelance-lead-radar` — ranked Upwork leads + proposal drafts + pricing guidance.
  - `references/scoring.md` / `references/output-template.md`.
  - `evals/` with 3 cases.
- `CATALOG.md` — collectors + context + router + business skill catalog.
- `scripts/resolve-runtime.sh` — find a collector's `run-scrape.sh` across install layouts.
- `scripts/validate-skills.py` — frontmatter / duplicate-name / collector-presence checks.

### Changed

- `README.md` / `README.zh-CN.md` — added the v2 business skills preview.
- `AGENTS.md` — added the three-layer flow and business-skill install rules.

### Compatibility

- Collectors unchanged: 5 skills, 22 Agent API scrapers.
- `scrapers_api` v4; extension 1.8.0+ (1.12.0+ for app-store reviews).
- Existing `~/.monsterget/skills/<collector>/` installs keep working.

### Known gaps

- `voc-miner` theme coding is LLM-driven; the analyzer only normalizes and computes
  deterministic stats. No automatic theme clustering yet.
- `freelance-lead-radar` scoring is a rubric, not a trained model.
- Business skills were merged into `main` on 2026-11-27; the first design-partner
  cases still need to pass before they are promoted in the README.
- LinkedIn company employees and profile batch remain devOnly.
