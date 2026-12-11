"""Local file discovery and ffmpeg helpers. Standard library only."""
from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path

IMAGE_EXT = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tif", ".tiff", ".gif", ".heic"}
VIDEO_EXT = {".mp4", ".mov", ".mkv", ".avi", ".webm", ".flv", ".m4v", ".ts", ".wmv", ".mpg", ".mpeg"}
AUDIO_EXT = {".mp3", ".m4a", ".wav", ".aac", ".flac", ".ogg", ".opus", ".wma"}


def kind_of(path: Path) -> str | None:
    ext = path.suffix.lower()
    if ext in IMAGE_EXT:
        return "image"
    if ext in VIDEO_EXT:
        return "video"
    if ext in AUDIO_EXT:
        return "audio"
    return None


NOISE_DIRS = {"__pycache__", "node_modules", ".git", ".venv", "venv", ".ipynb_checkpoints"}


def _ignored(path: Path) -> bool:
    return path.name.startswith(".") or path.name in NOISE_DIRS


def discover(inputs: list[str], recursive: bool = True) -> tuple[list[Path], list[Path]]:
    """Expand files/directories into ``(media, skipped)``."""
    media: list[Path] = []
    skipped: list[Path] = []
    for raw in inputs:
        path = Path(raw).expanduser()
        if path.is_dir():
            pattern = "**/*" if recursive else "*"
            for child in sorted(path.glob(pattern)):
                if any(_ignored(Path(part)) for part in child.relative_to(path).parts[:-1]):
                    continue
                if _ignored(child):
                    continue
                if child.is_file():
                    (media if kind_of(child) else skipped).append(child.resolve())
        elif path.is_file():
            (media if kind_of(path) else skipped).append(path.resolve())
        else:
            skipped.append(path)
    seen: set[Path] = set()
    unique = []
    for p in media:
        if p not in seen:
            seen.add(p)
            unique.append(p)
    return unique, skipped


def slugify(path: Path, taken: set[str] | None = None) -> str:
    stem = re.sub(r"[^\w\-]+", "-", path.stem, flags=re.UNICODE).strip("-").lower() or "media"
    slug = stem
    if taken is not None:
        idx = 2
        while slug in taken:
            slug = f"{stem}-{idx}"
            idx += 1
        taken.add(slug)
    return slug


class FfmpegError(RuntimeError):
    pass


def ffmpeg(explicit: str | None = None) -> tuple[str, str]:
    """Return ``(ffmpeg, ffprobe)`` paths or raise with an install hint."""
    if explicit:
        ff = explicit
        sibling = Path(ff).with_name("ffprobe" + Path(ff).suffix)
        fp = str(sibling) if sibling.exists() else shutil.which("ffprobe")
    else:
        ff = shutil.which("ffmpeg")
        fp = shutil.which("ffprobe")
    if not ff:
        raise FfmpegError(
            "ffmpeg_missing: install ffmpeg and put it on PATH\n"
            "  - Windows: winget install Gyan.FFmpeg\n"
            "  - macOS:   brew install ffmpeg\n"
            "  - Linux:   sudo apt install ffmpeg\n"
            "Or pass --ffmpeg /path/to/ffmpeg"
        )
    return ff, (fp or "")


def _run(args: list[str]) -> str:
    proc = subprocess.run(args, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if proc.returncode != 0:
        raise FfmpegError((proc.stderr or proc.stdout or "").strip().splitlines()[-1] if (proc.stderr or proc.stdout) else "ffmpeg failed")
    return proc.stdout or ""


def probe_duration(path: Path, ffprobe: str) -> float | None:
    if not ffprobe:
        return None
    try:
        out = _run(
            [
                ffprobe,
                "-v",
                "error",
                "-show_entries",
                "format=duration",
                "-of",
                "json",
                str(path),
            ]
        )
        return float(json.loads(out)["format"]["duration"])
    except Exception:
        return None


def extract_audio(src: Path, dst: Path, ffmpeg_bin: str) -> Path:
    dst.parent.mkdir(parents=True, exist_ok=True)
    _run(
        [
            ffmpeg_bin,
            "-hide_banner",
            "-loglevel",
            "error",
            "-y",
            "-i",
            str(src),
            "-vn",
            "-ac",
            "1",
            "-ar",
            "16000",
            "-c:a",
            "pcm_s16le",
            str(dst),
        ]
    )
    return dst


def sample_frames(
    src: Path,
    outdir: Path,
    ffmpeg_bin: str,
    interval: float = 1.0,
    max_frames: int = 900,
) -> list[Path]:
    outdir.mkdir(parents=True, exist_ok=True)
    for stale in outdir.glob("f_*.jpg"):
        stale.unlink()
    _run(
        [
            ffmpeg_bin,
            "-hide_banner",
            "-loglevel",
            "error",
            "-y",
            "-i",
            str(src),
            "-vf",
            f"fps=1/{max(interval, 0.1):g}",
            "-frames:v",
            str(max_frames),
            "-q:v",
            "3",
            str(outdir / "f_%05d.jpg"),
        ]
    )
    return sorted(outdir.glob("f_*.jpg"))
