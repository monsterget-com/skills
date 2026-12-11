"""OCR adapter (RapidOCR). Optional dependency — import guarded on purpose."""
from __future__ import annotations

import logging
import os
from pathlib import Path


def _quiet_logging() -> None:
    """RapidOCR logs model paths at INFO; keep stdout/stderr readable."""
    if os.environ.get("MEDIA_TEXT_VERBOSE"):
        return
    for name in ("RapidOCR", "rapidocr", "onnxruntime"):
        logging.getLogger(name).setLevel(logging.ERROR)


def _import_engine():
    """Return (factory, name) for whichever RapidOCR package is installed."""
    try:  # RapidOCR >= 2.x
        from rapidocr import RapidOCR  # type: ignore

        return RapidOCR, "rapidocr"
    except Exception:
        pass
    try:  # legacy package name
        from rapidocr_onnxruntime import RapidOCR  # type: ignore

        return RapidOCR, "rapidocr_onnxruntime"
    except Exception:
        return None, None


def available() -> str | None:
    _, name = _import_engine()
    return name


class Ocr:
    """Thin, version-tolerant wrapper around RapidOCR's inconsistent API."""

    def __init__(self, engine_name: str = "auto", **kwargs):
        factory, detected = _import_engine()
        if factory is None:
            raise RuntimeError(
                "ocr_engine_missing: install RapidOCR first — "
                "`pip install rapidocr onnxruntime`"
            )
        if engine_name not in ("auto", "rapidocr", "rapidocr_onnxruntime"):
            raise RuntimeError(f"ocr_engine_unsupported: {engine_name}")
        self.name = detected
        self._engine = factory(**kwargs)
        # RapidOCR resets its own logger level during construction, so silence
        # it only afterwards, or the model-path INFO lines leak into our output.
        _quiet_logging()

    def read(self, image: str | Path) -> list[dict]:
        """Return ``[{"box": [(x, y), ...], "text": str, "conf": float}, ...]``."""
        raw = self._engine(str(image))
        return _normalize(raw)


def _as_list(value):
    if value is None:
        return []
    if hasattr(value, "tolist"):  # numpy array
        return value.tolist()
    return value


def _box_points(box) -> list[tuple[float, float]]:
    box = _as_list(box)
    if not box:
        return []
    if isinstance(box[0], (int, float)):  # flat [x1, y1, x2, y2, ...]
        return [(float(box[i]), float(box[i + 1])) for i in range(0, len(box) - 1, 2)]
    if isinstance(box[0], (list, tuple)) and len(box[0]) >= 2:
        return [(float(p[0]), float(p[1])) for p in box]
    return []


def _normalize(raw) -> list[dict]:
    """Accept every result shape RapidOCR has shipped so far."""
    # (1) v2+ dataclass: .boxes / .txts / .scores  (numpy arrays — never `or` them)
    txts = getattr(raw, "txts", None)
    if txts is not None:
        boxes_raw = getattr(raw, "boxes", None)
        scores_raw = getattr(raw, "scores", None)
        boxes = _as_list(boxes_raw) if boxes_raw is not None else []
        scores = _as_list(scores_raw) if scores_raw is not None else []
        items = []
        for idx, text in enumerate(txts):
            if not text:
                continue
            box = boxes[idx] if idx < len(boxes) else []
            score = scores[idx] if idx < len(scores) else None
            items.append(
                {
                    "box": _box_points(box),
                    "text": str(text),
                    "conf": float(score) if score is not None else None,
                }
            )
        return items

    # (2) legacy tuple: ([[box, text, score], ...], elapse)
    rows = raw
    if isinstance(raw, tuple) and raw:
        rows = raw[0]
    rows = _as_list(rows) or []

    items = []
    for row in rows:
        row = _as_list(row)
        if not row or len(row) < 2:
            continue
        box = _box_points(row[0])
        text = str(row[1] or "")
        if not text:
            continue
        conf = None
        if len(row) > 2 and isinstance(row[2], (int, float)):
            conf = float(row[2])
        items.append({"box": box, "text": text, "conf": conf})
    return items
