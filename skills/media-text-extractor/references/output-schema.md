# Output schema — `media-text/1`

Two files matter: `text.json` (machine contract) and `manifest.json` (run
record). `text.md` is for humans and can be regenerated from `text.json`.

## `text.json`

```jsonc
{
  "schema": "media-text/1",
  "skill_version": "0.1.0",
  "run_id": "20261208-141500",
  "generated_at": "2026-12-08T06:15:00+00:00",
  "documents": [ Document, ... ]
}
```

### Document

| Field | Type | Notes |
|---|---|---|
| `slug` | string | stable id, used for filenames (`srt/<slug>.srt`) |
| `path` | string | absolute source path |
| `name` | string | original file name |
| `kind` | `"image"` \| `"video"` \| `"audio"` | |
| `duration` | number \| null | seconds; null when ffprobe is unavailable |
| `engines` | object | what actually ran, e.g. `{"asr":"faster-whisper:small","lang":"zh","ocr":"rapidocr"}` |
| `stats` | object | optional: `{"boxes": N, "dropped_photo_boxes": M}` |
| `warnings` | string[] | see [Warning codes](#warning-codes) |
| `blocks` | Block[] | in reading/speaking order |

### Block

| Field | Type | Notes |
|---|---|---|
| `text` | string | plain text, no OCR/ASR markup |
| `source` | `"ocr"` \| `"asr"` \| `"both"` | **required** — where the text came from |
| `start` | number | seconds; omitted when untimed |
| `end` | number | seconds; omitted when untimed |
| `conf` | number | 0..1; omitted when the engine gives no score |
| `meta` | object | `{"static": true, "order": n}` on a persistent overlay; `{"screen": "..."}` when `source` is `both` |

`source` semantics:

- `asr` — heard, not seen.
- `ocr` — seen, not heard (burned-in caption, title card, logo).
- `both` — the same line appeared in audio and on screen; `meta.screen` keeps the
  screen spelling (usually the cleaner one).

### Ordering

- Images: top-to-bottom, left-to-right, grouped into paragraphs.
- Video/audio: ascending `start`; untimed blocks sort last.

## `manifest.json`

```jsonc
{
  "schema": "media-text/1",
  "run_id": "...",
  "generated_at": "...",
  "inputs": [".../downloads"],
  "options": {"lang": "zh", "ocr": "auto", "asr": "auto", "video_mode": "both",
              "frame_interval": 1.0, "merge": true},
  "engines": {"ocr": "rapidocr", "asr": "faster-whisper",
              "ocr_error": null, "asr_error": null, "ffmpeg": "..."},
  "files": [FileReport, ...],
  "skipped": ["..."],
  "totals": {"files": 12, "ok": 10, "empty": 1, "failed": 1,
             "blocks": 418, "elapsed_s": 642.1}
}
```

### FileReport

| Field | Notes |
|---|---|
| `status` | `ok` (has blocks) \| `empty` (ran, found no text) \| `failed` (threw) |
| `blocks`, `timed` | block count and how many carry timings |
| `warnings` | same codes as on the document |
| `elapsed_s` | wall time for this file |
| `error` | only on `failed`: `"TypeError: ..."` |

## Warning codes

| Code | Meaning | What to tell the user |
|---|---|---|
| `no_text_detected` | engine ran, found nothing | image may be blank/low-res, or video has no speech |
| `only_photo_background_text` | all text sat on a photo background | intended: this is a photo, not a document. Override with `--keep-photo-text` |
| `no_speech_detected` | ASR returned zero segments | music-only, silent, or wrong `--lang` |
| `no_screen_text_detected` | frame OCR found nothing | no burned-in text |
| `asr_without_timestamps` | engine cannot time segments | no SRT for this file; use `--asr paraformer` |
| `asr_skipped_no_engine` | `--video-mode` wanted speech, no ASR installed | install faster-whisper or funasr |
| `screen_skipped_no_ocr` | `--video-mode` wanted screen text, no OCR installed | install rapidocr |
| `frame_N_ocr_failed: ...` | one sampled frame errored | usually harmless; re-run with `--keep-temp` to inspect |

## Compatibility rules for downstream skills

1. Read `source` before quoting anything. Never present `ocr` as speech.
2. Treat `conf < 0.5` as low confidence; say "可能" not "就是".
3. Do not recompute timings — use `start`/`end` as given.
4. Respect `warnings`; an `empty` document is not a zero-length document, it is
   a failed extraction and must be surfaced.
