#!/usr/bin/env python3
"""media-text-extractor — local images / videos -> text.

Standard library at import time; OCR and ASR packages are optional and probed
at runtime, so `--doctor`, `--list` and `--help` work on a bare Python.

Usage:
  python3 scripts/extract.py --doctor
  python3 scripts/extract.py --in ./downloads --out runs/batch-01
  python3 scripts/extract.py --in a.png --in b.mp4 --lang zh --video-mode both

uv (no manual install):
  uv run --with rapidocr --with onnxruntime --with faster-whisper \
    scripts/extract.py --in ./downloads --out runs/batch-01
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
import time
import traceback
from datetime import datetime, timezone
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL_ROOT / "lib"))

import blocks as blocks_mod  # noqa: E402
import media as media_mod  # noqa: E402
from blocks import Block, clock, to_srt  # noqa: E402

SCHEMA = "media-text/1"
VIDEO_MODES = ("both", "speech", "screen", "none")


def out(text: str = "") -> None:
    print(text, flush=True)


def note(text: str) -> None:
    print(text, file=sys.stderr, flush=True)


def skill_version() -> dict:
    try:
        return json.loads((SKILL_ROOT / "VERSION.json").read_text("utf-8"))
    except Exception:
        return {"version": "0.0.0", "output_schema": SCHEMA}


# --------------------------------------------------------------------------- #
# doctor / list
# --------------------------------------------------------------------------- #
def cmd_doctor() -> int:
    from importlib.util import find_spec

    import asr as asr_mod
    import ocr as ocr_mod

    ff = shutil.which("ffmpeg")
    fp = shutil.which("ffprobe")
    rapid = ocr_mod.available()

    out(f"media-text-extractor {skill_version().get('version', '?')}")
    out("")
    out(f"  python          {sys.version.split()[0]}")
    out(f"  ffmpeg          {'ok' if ff else 'MISSING  (needed for video)'}"
        + (f"  {ff}" if ff else ""))
    out(f"  ffprobe         {'ok' if fp else 'missing  (duration falls back to unknown)'}")
    out(f"  ocr             {rapid or 'MISSING  (pip install rapidocr onnxruntime)'}")
    asr_state = asr_mod.engines()
    out(f"  faster-whisper  {'ok' if asr_state['faster-whisper'] else 'missing'}")
    out(f"  funasr          {'ok' if asr_state['funasr'] else 'missing'}")
    out("")
    usable = []
    if rapid:
        usable.append("images")
    if (asr_state["faster-whisper"] or asr_state["funasr"]) and ff:
        usable.append("video speech")
    if rapid and ff:
        usable.append("video screen text")
    out("  can do: " + (", ".join(usable) if usable else "nothing yet — install the packages above"))
    if find_spec("cv2") is not None:
        out("  note: opencv is installed but not required by this skill")
    out("")
    out("  one-shot install (recommended):")
    out("    bash scripts/bootstrap.sh")
    out("  or without a venv:")
    out("    uv run --with rapidocr --with onnxruntime --with faster-whisper \\")
    out("      scripts/extract.py --in <path> --out runs/<id>")
    return 0


def cmd_list(inputs: list[str], recursive: bool) -> int:
    media, skipped = media_mod.discover(inputs, recursive)
    if not media:
        note("no media found — pass --in <file|dir> pointing at images or videos")
        for path in skipped:
            note(f"  skipped: {path}")
        return 3
    for path in media:
        size = path.stat().st_size
        out(f"{media_mod.kind_of(path):6s}  {size / 1_048_576:8.2f} MB  {path}")
    for path in skipped:
        note(f"skipped (not image/video/audio): {path}")
    return 0


# --------------------------------------------------------------------------- #
# per-file extraction
# --------------------------------------------------------------------------- #
def extract_image(path: Path, ocr_engine, keep_photo_text: bool = False):
    warnings: list[str] = []
    if ocr_engine is None:
        raise RuntimeError("ocr_engine_missing: images need RapidOCR")
    items = ocr_engine.read(path)
    dropped = 0
    if items and not keep_photo_text:
        import background

        if background.available():
            kept, dropped_items = background.split(items, background.photo_scores(path, items))
            dropped = len(dropped_items)
            # A few flat book covers can slip through a photo; if most of the
            # page is photo text, the whole image is a photo, not a document.
            if kept and dropped / (dropped + len(kept)) >= 0.7:
                dropped += len(kept)
                kept = []
            items = kept
            if dropped and not items:
                warnings.append("only_photo_background_text")
    text_blocks = blocks_mod.blocks_from_ocr(items)
    if not text_blocks and not dropped:
        warnings.append("no_text_detected")
    stats = {"boxes": len(items) + dropped}
    if dropped:
        stats["dropped_photo_boxes"] = dropped
    return text_blocks, {"ocr": ocr_engine.name}, warnings, stats


def extract_video(
    path: Path,
    kind: str,
    opts: argparse.Namespace,
    ocr_engine,
    asr_engine: str | None,
    workdir: Path,
    ffmpeg_bin: str,
    ffprobe_bin: str,
) -> tuple[list[Block], dict, list[str], dict]:
    warnings: list[str] = []
    engines: dict = {}
    duration = media_mod.probe_duration(path, ffprobe_bin)
    if duration is not None:
        engines["duration"] = duration

    speech: list[Block] = []
    if opts.video_mode in ("both", "speech") and asr_engine:
        wav = media_mod.extract_audio(path, workdir / "audio.wav", ffmpeg_bin)
        speech, asr_meta = _run_asr(opts, wav, asr_engine)
        engines["asr"] = asr_meta.get("model") or asr_engine
        if asr_meta.get("language"):
            engines["lang"] = asr_meta["language"]
        if not speech:
            warnings.append("no_speech_detected")
        if not asr_meta.get("timestamps", True):
            warnings.append("asr_without_timestamps")
    elif opts.video_mode in ("both", "speech") and opts.asr != "off":
        warnings.append("asr_skipped_no_engine")

    screen: list[Block] = []
    if kind == "audio":
        pass  # nothing to look at
    elif opts.video_mode in ("both", "screen") and ocr_engine is not None:
        frames = media_mod.sample_frames(
            path, workdir / "frames", ffmpeg_bin, opts.frame_interval, opts.max_frames
        )
        per_frame: list[tuple[float, list[Block]]] = []
        for idx, frame in enumerate(frames):
            try:
                frame_blocks = blocks_mod.blocks_from_ocr(ocr_engine.read(frame))
            except Exception as exc:  # a single bad frame must not kill the file
                warnings.append(f"frame_{idx + 1}_ocr_failed: {exc}")
                continue
            per_frame.append((idx * opts.frame_interval, frame_blocks))
        screen = blocks_mod.dedupe_frames(per_frame, tail=opts.frame_interval)
        engines["ocr"] = ocr_engine.name
        if not screen:
            warnings.append("no_screen_text_detected")
    elif opts.video_mode in ("both", "screen") and opts.ocr != "off":
        warnings.append("screen_skipped_no_ocr")

    if speech and screen and opts.merge:
        merged = blocks_mod.merge_speech_and_screen(speech, screen)
    elif speech and screen:
        merged = sorted(speech + screen, key=lambda b: b.start if b.start is not None else float("inf"))
    else:
        merged = speech or screen

    if not merged:
        warnings.append("no_text_detected")
    return merged, engines, warnings, {}


def _run_asr(opts: argparse.Namespace, wav, asr_engine: str) -> tuple[list[Block], dict]:
    import asr as asr_mod

    result, meta = asr_mod.transcribe(wav, asr_engine, opts.lang, opts.asr_model)
    return result, meta


# --------------------------------------------------------------------------- #
# renderers
# --------------------------------------------------------------------------- #
def render_markdown(docs: list[dict], run_id: str) -> str:
    total = len(docs)
    kinds = {}
    for doc in docs:
        kinds[doc["kind"]] = kinds.get(doc["kind"], 0) + 1
    kind_line = ", ".join(f"{v} {k}" for k, v in sorted(kinds.items()))

    engines = sorted({f"{k}={v}" for doc in docs for k, v in (doc.get("engines") or {}).items()})
    lines = [
        "# media-text-extractor",
        "",
        f"- run `{run_id}`",
        f"- files {total} ({kind_line})",
        f"- engines {', '.join(engines) if engines else 'n/a'}",
        "",
    ]

    for idx, doc in enumerate(docs, start=1):
        header = f"## {idx:02d} · {doc['name']}"
        detail = [doc["kind"]]
        if doc.get("duration"):
            detail.append(clock(doc["duration"]))
        if doc.get("engines"):
            detail.append(" ".join(f"{k}={v}" for k, v in doc["engines"].items()))
        dropped = (doc.get("stats") or {}).get("dropped_photo_boxes")
        if dropped:
            detail.append(f"dropped {dropped} photo-background boxes")
        lines += [header, " · ".join(detail), ""]

        if not doc["blocks"]:
            reason = "text was on a photo background" if dropped else "no text extracted"
            lines += [f"_({reason})_", ""]
            continue

        if doc["kind"] == "image":
            for block in doc["blocks"]:
                lines += [block["text"], ""]
        else:
            for block in doc["blocks"]:
                stamp = clock(block.get("start"))
                lines.append(f"[{stamp}] {block['text']}")
            lines.append("")

        if doc.get("warnings"):
            lines.append(f"> warnings: {', '.join(doc['warnings'])}")
            lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def write_outputs(
    outdir: Path,
    docs: list[dict],
    manifest: dict,
    run_id: str,
) -> None:
    outdir.mkdir(parents=True, exist_ok=True)

    (outdir / "text.md").write_text(render_markdown(docs, run_id), encoding="utf-8", newline="\n")

    document_blocks = []
    for doc in docs:
        payload_doc = {
            "slug": doc["slug"],
            "path": doc["path"],
            "name": doc["name"],
            "kind": doc["kind"],
            "duration": doc.get("duration"),
            "engines": doc.get("engines"),
            "warnings": doc.get("warnings", []),
            "blocks": doc["blocks"],
        }
        if doc.get("stats"):
            payload_doc["stats"] = doc["stats"]
        document_blocks.append(payload_doc)
    payload = {
        "schema": SCHEMA,
        "skill_version": skill_version().get("version"),
        "run_id": run_id,
        "generated_at": _now(),
        "documents": document_blocks,
    }
    (outdir / "text.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8", newline="\n"
    )

    srt_dir = outdir / "srt"
    for doc in docs:
        if doc["kind"] not in ("video", "audio"):
            continue
        # Rebuild Blocks so the renderer can use the shared timing code.
        rebuilt = [
            Block(text=b["text"], start=b.get("start"), end=b.get("end"))
            for b in doc["blocks"]
        ]
        srt = to_srt(rebuilt)
        if srt:
            srt_dir.mkdir(parents=True, exist_ok=True)
            (srt_dir / f"{doc['slug']}.srt").write_text(srt, encoding="utf-8", newline="\n")

    (outdir / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8", newline="\n"
    )


def _now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


# --------------------------------------------------------------------------- #
# main
# --------------------------------------------------------------------------- #
def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="media-text-extractor",
        description="Extract text from local images and videos (OCR + speech + on-screen text).",
    )
    parser.add_argument("--in", dest="inputs", action="append", default=[], metavar="PATH",
                        help="image/video file or directory (repeatable)")
    parser.add_argument("--out", default=None, metavar="DIR",
                        help="output run directory (default: runs/<run-id>)")
    parser.add_argument("--run-id", default=None)
    parser.add_argument("--lang", default="auto",
                        help="audio language: auto|zh|yue|en|ja|ko (default auto)")
    parser.add_argument("--ocr", default="auto", choices=("auto", "rapidocr", "off"),
                        help="OCR engine (default rapidocr when installed)")
    parser.add_argument("--asr", default="auto",
                        choices=("auto", "faster-whisper", "sensevoice", "paraformer", "off"),
                        help="speech engine (default: auto picks per language)")
    parser.add_argument("--asr-model", default=None,
                        help="faster-whisper size (tiny/base/small/medium/large-v3/turbo) "
                             "or a FunASR model id")
    parser.add_argument("--video-mode", default="speech", choices=VIDEO_MODES,
                        help="speech = audio only (default); both = speech + on-screen text; "
                             "screen = on-screen text only; none = nothing")
    parser.add_argument("--keep-photo-text", action="store_true",
                        help="keep OCR text that sits on a photo background "
                             "(bookshelf/keyboard/street). Off by default.")
    parser.add_argument("--frame-interval", type=float, default=1.0,
                        help="seconds between sampled frames for on-screen text (default 1.0)")
    parser.add_argument("--max-frames", type=int, default=900,
                        help="frame cap per video (default 900)")
    parser.add_argument("--no-merge", dest="merge", action="store_false",
                        help="keep speech and screen blocks separate")
    parser.add_argument("--keep-temp", action="store_true",
                        help="keep extracted wav/frames under <out>/cache")
    parser.add_argument("--ffmpeg", default=None, help="path to ffmpeg")
    parser.add_argument("--recursive", action="store_true", default=True)
    parser.add_argument("--no-recursive", dest="recursive", action="store_false")
    parser.add_argument("--doctor", action="store_true", help="report installed engines and exit")
    parser.add_argument("--list", action="store_true", help="list discovered media and exit")
    parser.add_argument("--quiet", action="store_true")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    opts = parser.parse_args(argv)

    if opts.doctor:
        return cmd_doctor()
    if opts.list:
        return cmd_list(opts.inputs, opts.recursive)
    if not opts.inputs:
        parser.print_help()
        note("\nerror: pass --in <file|dir> (or --doctor to check engines)")
        return 2

    media, skipped = media_mod.discover(opts.inputs, opts.recursive)
    if not media:
        note("error: no images or videos found in the given paths")
        for path in skipped:
            note(f"  skipped: {path}")
        return 3

    run_id = opts.run_id or datetime.now().strftime("%Y%m%d-%H%M%S")
    outdir = Path(opts.out) if opts.out else SKILL_ROOT.parent.parent / "runs" / run_id
    outdir = outdir.resolve()

    # ---- engines ----
    ocr_engine = None
    ocr_error = None
    if opts.ocr != "off":
        try:
            import ocr as ocr_mod

            if ocr_mod.available():
                ocr_engine = ocr_mod.Ocr(opts.ocr)
            else:
                ocr_error = "rapidocr not installed"
        except Exception as exc:
            ocr_error = str(exc)

    asr_engine = None
    asr_error = None
    if opts.asr != "off" and any(media_mod.kind_of(p) in ("video", "audio") for p in media):
        try:
            import asr as asr_mod

            asr_engine = asr_mod.resolve(opts.asr, opts.lang)
        except Exception as exc:
            asr_error = str(exc)

    ffmpeg_bin, ffprobe_bin = "", ""
    if any(media_mod.kind_of(p) in ("video", "audio") for p in media):
        try:
            ffmpeg_bin, ffprobe_bin = media_mod.ffmpeg(opts.ffmpeg)
        except media_mod.FfmpegError as exc:
            note(f"error: {exc}")
            return 2

    if ocr_error and asr_error:
        note(f"error: no engine available\n  ocr: {ocr_error}\n  asr: {asr_error}")
        return 2

    # ---- run ----
    started_all = time.time()
    docs: list[dict] = []
    report_files: list[dict] = []
    taken: set[str] = set()
    cache = outdir / "cache"

    for path in media:
        kind = media_mod.kind_of(path)
        slug = media_mod.slugify(path, taken)
        workdir = cache / slug
        t0 = time.time()
        entry = {"path": str(path), "name": path.name, "kind": kind, "slug": slug}
        try:
            if kind == "image":
                result, engines, warnings, stats = extract_image(
                    path, ocr_engine, keep_photo_text=opts.keep_photo_text
                )
                duration = None
            else:
                result, engines, warnings, stats = extract_video(
                    path, kind, opts, ocr_engine, asr_engine, workdir, ffmpeg_bin, ffprobe_bin
                )
                duration = engines.get("duration")
            doc = {
                "slug": slug,
                "path": str(path),
                "name": path.name,
                "kind": kind,
                "duration": duration,
                "engines": {k: v for k, v in engines.items() if k != "duration" and v is not None},
                "warnings": warnings,
                "blocks": [b.as_dict() for b in result],
            }
            if stats:
                doc["stats"] = stats
            docs.append(doc)
            entry.update(
                {
                    "status": "ok" if result else "empty",
                    "blocks": len(result),
                    "timed": sum(1 for b in result if b.start is not None),
                    "warnings": warnings,
                    "elapsed_s": round(time.time() - t0, 2),
                }
            )
            if stats:
                entry["stats"] = stats
            if not opts.quiet:
                label = "ok" if result else "empty"
                note(f"[{label}] {path.name} — {len(result)} blocks ({', '.join(warnings) or 'clean'})")
        except Exception as exc:
            entry.update(
                {
                    "status": "failed",
                    "error": f"{type(exc).__name__}: {exc}",
                    "elapsed_s": round(time.time() - t0, 2),
                }
            )
            if not opts.quiet:
                note(f"[fail] {path.name} — {exc}")
                if opts.keep_temp:
                    traceback.print_exc()
        report_files.append(entry)

    manifest = {
        "schema": SCHEMA,
        "skill_version": skill_version().get("version"),
        "run_id": run_id,
        "generated_at": _now(),
        "inputs": opts.inputs,
        "options": {
            "lang": opts.lang,
            "ocr": opts.ocr,
            "asr": opts.asr,
            "asr_model": opts.asr_model,
            "video_mode": opts.video_mode,
            "frame_interval": opts.frame_interval,
            "merge": opts.merge,
        },
        "engines": {
            "ocr": ocr_engine.name if ocr_engine else None,
            "asr": asr_engine,
            "ocr_error": ocr_error,
            "asr_error": asr_error,
            "ffmpeg": ffmpeg_bin,
        },
        "files": report_files,
        "skipped": [str(p) for p in skipped],
        "totals": {
            "files": len(report_files),
            "ok": sum(1 for f in report_files if f["status"] == "ok"),
            "empty": sum(1 for f in report_files if f["status"] == "empty"),
            "failed": sum(1 for f in report_files if f["status"] == "failed"),
            "blocks": sum(len(d["blocks"]) for d in docs),
            "elapsed_s": round(time.time() - started_all, 2),
        },
    }

    write_outputs(outdir, docs, manifest, run_id)

    if not opts.keep_temp:
        shutil.rmtree(cache, ignore_errors=True)

    if not opts.quiet:
        note("")
        note(f"done in {manifest['totals']['elapsed_s']}s -> {outdir}")
        note(f"  {manifest['totals']['blocks']} blocks from {manifest['totals']['files']} files"
             f" (empty {manifest['totals']['empty']}, failed {manifest['totals']['failed']})")
        note(f"  text.md · text.json · manifest.json" + (" · srt/" if any(d['kind'] != 'image' for d in docs) else ""))
    out(str(outdir))
    return 0 if manifest["totals"]["failed"] == 0 else 1


if __name__ == "__main__":
    try:
        if hasattr(sys.stdout, "reconfigure"):
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        if hasattr(sys.stderr, "reconfigure"):
            sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    raise SystemExit(main())
