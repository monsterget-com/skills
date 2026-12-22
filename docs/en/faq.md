# FAQ

## Install & update

### Which skills should I install?

Install only the collectors for the platforms you need. For an App review report, add `app-reviews-analyst`.
For business analysis (VOC, Upwork leads), add the matching business skill.
Full list: [5-minute quickstart](getting-started.md#2-install).

### How do I upgrade?

Send the install message again; the AI overwrites `~/.monsterget/skills/<skill>/`.
Collectors can also run their own `update-skill.sh` to check for new versions.

### How do I uninstall?

Delete the skill folder: `~/.monsterget/skills/<skill>/`.
The shared `~/.monsterget/state.json` / `version.json` can stay — other skills still use them.

---

## First-time setup

### Why do I need the extension + logins?

Because collection runs inside your own browser, using your real login session. Without the extension, the page cannot extract data; without logging in, pages that require a login cannot load.

### Can I log in to TikTok only, without monsterget.com?

No. monsterget.com dispatches tasks and relays results back; the TikTok login lets the pages load normally.

### Do App Store / Google Play reviews need a store login?

No. Reviews are public data — you only need the extension + a monsterget.com login.

### What if I switch browsers?

Redo all three things in the same (new) browser: install the extension, log in to monsterget.com, log in to the target platform.

---

## Quick vs Standard vs Deep

| Tier | Use | Conclusion strength | Time |
|---|---|---|---|
| Quick | First signal / demo | Directional only — do not put in decisions | 3–5 min |
| Standard | Normal business report | Can go into a report / weekly review | 8–20 min |
| Deep | Competitors, multi-market, high stakes | More solid, still not the whole population | 30–60 min |

Typical volume (defaults, adjustable):

| Platform | Quick | Standard | Deep |
|---|---|---|---|
| App reviews | 100–200 per store | 500–1,000 per store | 2,000+ per store |
| TikTok | 50–100 videos / 100–200 comments | 300–500 videos / 500–1,000 comments | 1,000+ |
| X | 100 posts / 200 comments | 500 posts / 1,000 comments | 2,000+ |
| LinkedIn | 50 jobs / 20 profiles | 200 jobs / 100 profiles | 500 / 300 |
| Upwork | 30–50 jobs | 100–200 jobs | 300–500 |

> A Quick run must be labelled as a "small sample". If someone calls Quick a "full report", correct them.

---

## Reports & data

### Are the numbers in the report trustworthy?

Numbers come from `metrics.json`, computed by Python from the CSV — rerunning on the same CSV gives the same result.
But "reproducible numbers" does not mean "the conclusion must be right": sample, dictionary, and time window all have limits.

### Why does the report say Confidence is Low?

Common causes: sample too small, only one source, time window too narrow, data too old, a platform missing.
Treat Low as directional only; do not use it in formal decisions.

### Why can't I compare row counts across two platforms directly?

iOS and Android differ in review volume, rating distribution, and user mix.
Compare each platform's share within its own sample; never add the row counts together.

### Why do quotes in the report contain `[link hidden]`?

The report cleans emails, URLs, @handles, and phone numbers by default to avoid leaking personal information.
The raw CSV still contains the original public page text.

### I want to change the time window / add a competitor — do I need to re-scrape?

- Change time window, rating filter, segment, Top N, language: usually no re-scrape.
- Add a competitor, keyword, country, or expand the sample: yes — the AI should state how many scrapes and how long first.

---

## Troubleshooting

### Browser does not open / no reaction

1. Is the extension installed — in the browser you told the AI?
2. Are you logged in to monsterget.com?
3. Are you logged in to the target platform?
4. Is the browser window completely covered by other windows?
5. Did the task page open in the **system default browser** (usually Safari on macOS) instead of the browser with the extension? If so, copy the link into Edge/Chrome and open it there.

### Stuck at queued / `not_found`

Usually the extension never claimed the task: check that the extension is enabled, that it is the right browser, and that the page opened normally.
Another common cause: the page was opened by the system default browser (e.g. Safari), which has no extension, so the task is never claimed.
Ask the AI to go through the failure checklist item by item — do not blindly retry.

### 0 rows scraped

- Is the URL / keyword correct?
- Try a broader keyword or another country / language.
- Some content simply has no public data (private account, deleted, region-restricted).
- Do not hide a failure by "secretly retrying with another keyword"; ask the AI to explain why.

> Do not hand-edit scripts or docs under `~/.monsterget/skills/`: `update-skill.sh` auto-updates overwrite the whole folder, so local edits are lost. If a browser is installed in a non-default location, prefer the env vars `MONSTERGET_BROWSER_FULLPATH` / `MONSTERGET_BROWSER_EXE`.

### No report generated

- Requires Python 3.10+ (macOS/Linux usually ship it; on Windows install Python or use `py`).
- Do the CSV columns include rating / text / date? Missing columns raise an error instead of filling zeros.
- Is the sample below the minimum (default 50 rows)?

### Partial data only

The report lists what is missing under Coverage. Do not treat it as the full picture; scrape more or lower the conclusion strength.

---

## Capability limits

### Which platforms are supported?

TikTok (including TikTok Shop product/store data), X, LinkedIn (profiles / jobs / people), Upwork, App Store, Google Play.
26 Agent API scrapers in total.

### What can TikTok Shop collect?

Four types: product lists (search/category/home/deals/coupon pages, 1–1000 rows, default 200), product details (single or up to 50 URLs), store details (single or up to 50 stores: followers, sales, rating, public business phone/email/address), and store product lists (single or up to 50 stores, 1–1000 rows per store, default 200).
**TikTok Shop product reviews are devOnly (development debugging) and are not exposed to the Agent API / production**, so do not promise them. Store phone/email/address are public business contact data: use them only for legitimate merchant due diligence, never for spam or list selling.

### Why is Instagram not supported?

The site has an Instagram scraper, but it is not exposed to the Agent API. The skill will not pretend it can run.

### Can it analyze video captions / transcripts?

No. There are no subtitle / transcript fields. Only descriptions, titles, comments, and other text.

### Can it analyze ad libraries / ad creatives?

No. There is no ad library data.

### Can it build audience age / gender / income profiles?

No. There are no demographic attributes; commenter proxy metrics are low-confidence reference only.

### Can it map a full LinkedIn company org chart?

No. The employee list is devOnly. Rely on public jobs + people search + profiles.

---

## Privacy & compliance

### Is data uploaded to a server?

Collection happens in your browser; the server only relays task results temporarily — deleted after pickup, kept at most 24 hours.
CSVs and analysis outputs stay on your machine.

### Do reports show usernames / avatars?

Not by default; emails, URLs, @handles, and phone numbers are cleaned.

### Can bulk scraping get my account banned?

Possibly. Collection uses your own account, and bulk collection may violate the platform's ToS.
Control frequency, do not collect private content, and do not use it for harassment or selling lists.

### Can I sell the data to clients?

Deliver aggregate analysis and anonymized quotes only; never deliver personal lists, contact details, or identifiable personal information.
See the red lines in [Data & privacy (zh)](../zh/data-and-privacy.md).
