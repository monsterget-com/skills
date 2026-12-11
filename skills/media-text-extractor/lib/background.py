"""Tell designed text apart from text that happens to sit on a photo.

A poster, a slide or a chat screenshot is mostly flat colour around the
characters. A bookshelf, a keyboard or a street scene is a photo: the pixels
around every word are mid-tone and colourful. That difference is cheap to
measure and does not need a model.

The module is optional — it needs numpy + Pillow, which RapidOCR already pulls
in. Without them `available()` is False and the filter is simply skipped.
"""
from __future__ import annotations

from pathlib import Path

try:  # pragma: no cover - exercised by import
    import numpy as np
    from PIL import Image

    _HAVE_LIBS = True
except Exception:  # pragma: no cover
    _HAVE_LIBS = False

# Pixels darker than 45 and brighter than 210 are "ink" or "paper"; the rest is
# the mush of a photograph.
DARK, LIGHT = 45, 210
PHOTO_THRESHOLD = 30.0  # percent of mid-tone pixels around the box


def available() -> bool:
    return _HAVE_LIBS


def _mid_tone_share(rgb, box, pad_ratio: float = 0.35) -> float:
    h_img, w_img = rgb.shape[:2]
    xs = [p[0] for p in box]
    ys = [p[1] for p in box]
    if not xs or not ys:
        return 0.0
    x0, y0, x1, y1 = min(xs), min(ys), max(xs), max(ys)
    pad = max(int(max(y1 - y0, 1) * pad_ratio), 2)
    X0, Y0 = max(int(x0) - pad, 0), max(int(y0) - pad, 0)
    X1, Y1 = min(int(x1) + pad, w_img), min(int(y1) + pad, h_img)
    if X1 - X0 < 4 or Y1 - Y0 < 4:
        return 0.0
    region = rgb[Y0:Y1, X0:X1].astype(np.float32).mean(axis=2)
    return float(((region > DARK) & (region < LIGHT)).mean()) * 100.0


def photo_scores(image: str | Path, items: list[dict]) -> list[float]:
    """Mid-tone share (0-100) of the pixels around each OCR box."""
    if not _HAVE_LIBS or not items:
        return [0.0] * len(items)
    rgb = np.asarray(Image.open(image).convert("RGB"))
    return [_mid_tone_share(rgb, it.get("box") or []) for it in items]


def split(items: list[dict], scores: list[float], threshold: float = PHOTO_THRESHOLD):
    """Return ``(kept, dropped)`` by whether each box sits on a photo."""
    kept, dropped = [], []
    for item, score in zip(items, scores):
        (dropped if score >= threshold else kept).append(item)
    return kept, dropped
