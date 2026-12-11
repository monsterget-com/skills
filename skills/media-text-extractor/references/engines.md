# Engines, licences, and when to switch

Everything here runs locally on CPU. No API keys, no uploads.

## Images — OCR

| Engine | Licence | Why / when |
|---|---|---|
| **RapidOCR** (default) | Apache-2.0 | onnxruntime, no GPU, strong on Chinese+English mixed text, returns boxes so we can rebuild reading order. ~0.3–1 s per image. **It runs Baidu's PP-OCR models** (`PP-OCRv6_det_small` / `ch_ppocr_mobile_v2.0_cls` / `PP-OCRv6_rec_small`), i.e. the same recognition core as PaddleOCR, just converted to ONNX |
| PaddleOCR | Apache-2.0 | Same model family, plus `PP-Structure` layout analysis (columns, tables) and larger `server` recognition models. Cost: the `paddlepaddle` install is heavy and awkward on Windows |
| Tesseract | Apache-2.0 | Needs a separate binary + language data; weak on mixed CJK and vertical text. Not recommended as primary |
| PaddleOCR-VL / dots.ocr / MinerU | Apache-2.0 (code; check model terms) | Only for posters, tables, handwriting, dense multi-column. Needs a GPU and ~10x the setup |

**Reading order matters more than the engine.** OCR returns unordered boxes; the
skill clusters them into lines by vertical centre (tolerance ≈ 0.6 × median box
height), sorts each line left→right, and inserts a paragraph break when the
vertical gap exceeds ≈ 1.9 × median height. If a long screenshot comes out
scrambled, that is the code path to look at (`lib/blocks.py::reading_order`).

### Dropping text that sits on a photo

A poster is flat colour around the characters; a bookshelf, a keyboard or a
street scene is not. `lib/background.py` measures, for every OCR box, the share
of pixels in the padded box that are *mid-tone* (45 < grey < 210):

| Image | Mid-tone share | Decision |
|---|---:|---|
| checklist / poster / mind map | 4–12% | keep |
| chat screenshot | ~12% | keep |
| bookshelf photo | 93% | drop |
| keyboard photo | 84% | drop |
| photo cover with a big title | 62% | drop |

Threshold is 30%. Boxes above it are discarded before reading order is built, so
the output is empty rather than 1,100 characters of book spines, and the file
gets `only_photo_background_text` instead of a fake success. `--keep-photo-text`
turns it off.

This is deliberately blunt: it cannot tell a deliberate caption burned onto a
photo from a book title in the photo. When that distinction matters, crop the
text area or use a VLM.

## Video — speech (ASR)

| Engine | Licence | Timestamps | Notes |
|---|---|---|---|
| **faster-whisper** (default) | MIT | yes | CTranslate2 Whisper. `small` ≈ 7x realtime on CPU, `large-v3` ≈ 2.6x. Best English/multilingual default |
| **FunASR / SenseVoice-Small** | MIT (code) | **no** | Chinese, Cantonese, English, Japanese, Korean + language ID, emotion, audio events. Non-autoregressive, ~17x realtime on CPU. Published CER on Chinese ~7.8% vs ~20% for Whisper-large-v3 (vendor benchmark) |
| **FunASR / Paraformer** | MIT (code) | yes | Chinese with sentence timestamps, ~15x realtime. Use when you need SRT |
| whisper.cpp | MIT | yes | No Python. Single binary + GGUF. Good for a zero-dependency distribution |
| whisperX | BSD-2 | yes (word-level) | Add when word-level alignment or speaker diarization is required |

Model weights can carry their own terms on HuggingFace / ModelScope even when
the code is MIT — confirm before shipping commercially.

### Picking

```
language known?
├─ zh / yue  → FunASR  (sensevoice for text, paraformer for SRT)
└─ other     → faster-whisper
timestamps needed?
├─ yes → faster-whisper or paraformer
└─ no  → sensevoice (fastest, most accurate on Chinese)
```

Whisper's failure mode on Cantonese is to label it `zh` and rewrite it into
standard Mandarin, silently dropping `呢 / 唔 / 嘅`. Always pass `--lang yue` and
use FunASR for Cantonese.

## Video — screen text (hard subtitles / on-screen copy)

Current implementation samples frames every `--frame-interval` seconds (default
1.0) with ffmpeg, OCRs each frame full-width, and collapses consecutive
near-identical frames (`SequenceMatcher` ratio ≥ 0.92) into one timed block.
That converts ~80 sampled frames into ~10 captions.

It is deliberately simple and has one real weakness: **full-frame OCR also reads
UI chrome** — platform handles, watermarks, progress bars, comment overlays.

Upgrade paths, in order of effort:

| Approach | When |
|---|---|
| Crop the bottom third before OCR | the captions are in a fixed band (most vertical short video) |
| `--frame-interval 0.5` | very fast cuts, one-line captions |
| **RapidVideOCR** (Apache-2.0, `pip install rapid-videocr`) | true hard-subtitle extraction: subtitle-region detection + OCR + dedupe, outputs SRT directly |
| **video-subtitle-extractor** (Apache-2.0, 9.7k★) | GUI-grade hardsub ripping with a region detector |
| VLM OCR on keyframes | stylised text, emoji-mixed copy, text over busy backgrounds |

## Media plumbing

| Tool | Licence | Use |
|---|---|---|
| **ffmpeg / ffprobe** | LGPL-2.1+ (GPL build also common) | audio extraction to 16 kHz mono PCM, frame sampling, duration probing |

`ffmpeg -vn -ac 1 -ar 16000 -c:a pcm_s16le` is what both ASR engines expect;
feeding them the original container is slower and less reliable.

## Deliberately not included

| Tool | Why not |
|---|---|
| yt-dlp | this skill only touches **already-downloaded** files |
| Firecrawl / Crawl4AI | web extraction, and Firecrawl is AGPL-3.0 (network copyleft) |
| trafilatura / MarkItDown | the user asked for images and videos, not pages or documents — adding them is ~30 lines if that changes |
| pyannote-audio | speaker diarization; weights are gated on HuggingFace, add only on request |
