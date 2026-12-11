#!/usr/bin/env bash
# bootstrap.sh — create an isolated venv with the OCR + ASR engines this skill needs.
#
#   bash scripts/bootstrap.sh              # OCR + faster-whisper (recommended)
#   EXTRAS="funasr" bash scripts/bootstrap.sh   # add SenseVoice / Paraformer
#
# Nothing else in the skill requires these packages: extract.py imports them
# lazily, so --doctor / --list keep working on a bare Python.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
VENV="${VENV:-$ROOT/.venv}"
PY="${PYTHON:-python3}"
EXTRAS="${EXTRAS:-}"

say() { printf '%s\n' "$*"; }
die() { printf 'error: %s\n' "$*" >&2; exit 1; }

command -v "$PY" >/dev/null 2>&1 || die "python not found (set PYTHON=/path/to/python3.10+)"

ver="$("$PY" -c 'import sys; print("%d.%d" % sys.version_info[:2])')"
"$PY" - <<'EOF' || die "Python 3.10+ is required"
import sys
raise SystemExit(0 if sys.version_info >= (3, 10) else 1)
EOF
say "python $ver  ($PY)"

if command -v ffmpeg >/dev/null 2>&1; then
  say "ffmpeg  $(ffmpeg -version 2>/dev/null | head -n1 | cut -d' ' -f3)  ok"
else
  say "ffmpeg  MISSING — videos will fail. Install it, then re-run --doctor."
fi

BASE_PKGS="rapidocr onnxruntime faster-whisper"
EXTRA_PKGS=""
[ -n "$EXTRAS" ] && EXTRA_PKGS="$EXTRAS"

say ""
say "creating venv: $VENV"
if command -v uv >/dev/null 2>&1; then
  say "using uv"
  uv venv "$VENV" --python "$PY"
  # shellcheck disable=SC2086
  uv pip install --python "$VENV" $BASE_PKGS $EXTRA_PKGS
else
  say "using python -m venv (install uv for a much faster setup)"
  [ -d "$VENV" ] || "$PY" -m venv "$VENV"
  if [ -x "$VENV/bin/python" ]; then
    VPY="$VENV/bin/python"
  elif [ -x "$VENV/Scripts/python.exe" ]; then
    VPY="$VENV/Scripts/python.exe"
  else
    die "could not find the venv interpreter under $VENV"
  fi
  "$VPY" -m pip install --upgrade pip >/dev/null
  # shellcheck disable=SC2086
  "$VPY" -m pip install $BASE_PKGS $EXTRA_PKGS
fi

if [ -x "$VENV/bin/python" ]; then
  VPY="$VENV/bin/python"
else
  VPY="$VENV/Scripts/python.exe"
fi

say ""
say "verifying..."
"$VPY" "$ROOT/scripts/extract.py" --doctor || true

say ""
say "ready. run:"
say "  \"$VPY\" \"$ROOT/scripts/extract.py\" --in <file-or-dir> --out runs/batch-01"
say ""
say "tips:"
say "  - Chinese audio: EXTRAS=\"funasr\" bash scripts/bootstrap.sh, then add --asr sensevoice"
say "  - timestamps + SRT: use --asr faster-whisper (default) or --asr paraformer"
