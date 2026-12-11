#!/usr/bin/env python3
"""media-text — one-line front door for the media-text-extractor skill.

Turns local images into text (OCR) and local videos/audio into transcripts
(speech-to-text), with no analysis and no downloading.

Usage:
  media-text <path> [<path> ...]              # auto: images -> OCR, videos -> speech
  media-text img  <path> [...]                # images only, videos skipped
  media-text vid  <path> [...] [--lang zh]    # videos/audio -> speech only
  media-text both <path> [...]                # speech + burned-in screen text
  media-text screen <path> [...]              # burned-in screen text only
  media-text doctor                           # what engines are installed
  media-text list <path>                      # what files would be processed

Any other flag is passed straight through to scripts/extract.py
(--lang, --asr, --ocr, --frame-interval, --keep-photo-text, --out, ...).
Default output directory: runs/media-text-<timestamp> under the current dir.
"""
from __future__ import annotations

import json
import subprocess
import sys
import time
from pathlib import Path

MODES = {
    "auto": [],
    "img": ["--video-mode", "none"],
    "vid": ["--video-mode", "speech"],
    "both": ["--video-mode", "both"],
    "screen": ["--video-mode", "screen"],
}

# flags from extract.py that consume the next token
VALUE_FLAGS = {
    "--lang", "--ocr", "--asr", "--asr-model", "--video-mode", "--frame-interval",
    "--max-frames", "--ffmpeg", "--out", "--run-id", "--in",
}


def split_args(argv: list[str]) -> tuple[list[str], list[str]]:
    """Return (paths, passthrough_flags)."""
    paths: list[str] = []
    flags: list[str] = []
    i = 0
    while i < len(argv):
        token = argv[i]
        if token.startswith("-"):
            flags.append(token)
            if token in VALUE_FLAGS and i + 1 < len(argv):
                flags.append(argv[i + 1])
                i += 2
                continue
            i += 1
            continue
        paths.append(token)
        i += 1
    return paths, flags


def summarize(out_dir: Path) -> str:
    contract = out_dir / "text.json"
    if not contract.exists():
        return f"  (no text.json written — check {out_dir / 'manifest.json'})"
    data = json.loads(contract.read_text(encoding="utf-8"))
    docs = data.get("documents", [])
    filled = [d for d in docs if d.get("blocks")]
    chars = sum(len(b.get("text", "")) for d in docs for b in d.get("blocks", []))
    lines = [f"  files: {len(docs)}  with text: {len(filled)}  characters: {chars}"]
    for doc in docs[:10]:
        status = doc.get("status") or ("ok" if doc.get("blocks") else "empty")
        lines.append(f"    - {doc.get('name')}: {status}, {len(doc.get('blocks', []))} blocks")
    if len(docs) > 10:
        lines.append(f"    ... {len(docs) - 10} more")
    return "\n".join(lines)


def main(argv: list[str]) -> int:
    if not argv or argv[0] in {"-h", "--help", "help"}:
        print(__doc__)
        return 0

    mode = argv[0] if argv[0] in MODES else "auto"
    rest = argv[1:] if mode != "auto" else argv

    if rest and rest[0] in {"doctor", "--doctor"}:
        cmd = [sys.executable, str(Path(__file__).with_name("extract.py")), "--doctor"]
        return subprocess.call(cmd)

    paths, flags = split_args(rest)
    if not paths:
        print("media-text: no input path given\n", file=sys.stderr)
        print(__doc__, file=sys.stderr)
        return 2

    if "--list" in flags:
        cmd = [sys.executable, str(Path(__file__).with_name("extract.py")), "--list"]
        for path in paths:
            cmd += ["--in", path]
        return subprocess.call(cmd)

    out_dir = None
    if "--out" in flags:
        out_dir = Path(flags[flags.index("--out") + 1])
    else:
        stamp = time.strftime("%Y%m%d-%H%M%S")
        out_dir = Path.cwd() / "runs" / f"media-text-{stamp}"

    cmd = [sys.executable, str(Path(__file__).with_name("extract.py"))]
    for path in paths:
        cmd += ["--in", path]
    cmd += ["--out", str(out_dir)]
    cmd += MODES[mode]
    cmd += flags
    if mode == "auto":
        pass

    print(f"media-text: {len(paths)} input(s), mode={mode} -> {out_dir}")
    code = subprocess.call(cmd)
    if code == 0:
        print(f"\noutput: {out_dir}")
        print(f"  text.md   {(out_dir / 'text.md')}")
        print(f"  text.json {(out_dir / 'text.json')}")
        print(summarize(out_dir))
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
