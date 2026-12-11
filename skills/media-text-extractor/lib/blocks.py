"""Text-block model, reading order, frame de-duplication and merging.

Standard library only — this module must import cleanly *without* OCR or ASR
packages installed, so the CLI can still run `--doctor`, `--list` and the tests.
"""
from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass, field
from difflib import SequenceMatcher

CJK_RE = re.compile(r"[\u3000-\u303f\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff\u3040-\u30ff\uac00-\ud7af]")
TAG_RE = re.compile(r"<\|[^|]*\|>")
SPACE_RE = re.compile(r"[ \t\u00a0]+")


# --------------------------------------------------------------------------- #
# model
# --------------------------------------------------------------------------- #
@dataclass
class Block:
    """One unit of extracted text.

    `start`/`end` are seconds from the media start; they stay ``None`` when the
    engine cannot produce reliable timings (e.g. SenseVoice text output).
    """

    text: str
    start: float | None = None
    end: float | None = None
    conf: float | None = None
    source: str = "ocr"  # ocr | asr | both
    meta: dict = field(default_factory=dict)

    def as_dict(self) -> dict:
        out: dict = {"text": self.text, "source": self.source}
        if self.start is not None:
            out["start"] = round(float(self.start), 3)
        if self.end is not None:
            out["end"] = round(float(self.end), 3)
        if self.conf is not None:
            out["conf"] = round(float(self.conf), 4)
        if self.meta:
            out["meta"] = self.meta
        return out


# --------------------------------------------------------------------------- #
# text helpers
# --------------------------------------------------------------------------- #
def normalize(text: str) -> str:
    """Comparison key: NFKC, lowercase, all whitespace removed."""
    return SPACE_RE.sub("", unicodedata.normalize("NFKC", text or "")).replace("\n", "").lower()


def strip_tags(text: str) -> str:
    """Remove FunASR rich-transcription tags such as ``<|zh|><|NEUTRAL|>``."""
    return TAG_RE.sub("", text or "").strip()


def similarity(a: str, b: str) -> float:
    a, b = normalize(a), normalize(b)
    if not a or not b:
        return 0.0
    if a == b:
        return 1.0
    return SequenceMatcher(None, a, b).ratio()


def _join(left: str, right: str) -> str:
    """Join two same-line fragments, without a space between CJK characters."""
    if not left:
        return right
    if not right:
        return left
    if CJK_RE.match(left[-1]) and CJK_RE.match(right[0]):
        return left + right
    return left + " " + right


# --------------------------------------------------------------------------- #
# reading order (image OCR)
# --------------------------------------------------------------------------- #
def _yc(box):  # vertical centre
    return sum(p[1] for p in box) / len(box)


def _height(box):
    ys = [p[1] for p in box]
    return max(ys) - min(ys)


def _x0(box):
    return min(p[0] for p in box)


def reading_order(items: list[dict], line_tol_ratio: float = 0.6) -> tuple[list[dict], float]:
    """Group OCR boxes into lines, left-to-right, top-to-bottom.

    Returns ``(lines, median_height)`` where each line is
    ``{"yc": float, "items": [...]}``.
    """
    usable = [it for it in items if it.get("text") and it.get("box")]
    if not usable:
        return [], 12.0

    heights = sorted(_height(it["box"]) for it in usable)
    median = heights[len(heights) // 2] or 12.0
    tol = max(median * line_tol_ratio, 4.0)

    lines: list[dict] = []
    for it in sorted(usable, key=lambda item: _yc(item["box"])):
        if lines and abs(_yc(it["box"]) - lines[-1]["yc"]) <= tol:
            lines[-1]["items"].append(it)
            lines[-1]["yc"] = sum(_yc(i["box"]) for i in lines[-1]["items"]) / len(lines[-1]["items"])
        else:
            lines.append({"yc": _yc(it["box"]), "items": [it]})

    for line in lines:
        line["items"].sort(key=lambda it: _x0(it["box"]))
    return lines, median


def blocks_from_ocr(items: list[dict], paragraph_gap: float = 1.9) -> list[Block]:
    """Turn raw OCR boxes into paragraph blocks in human reading order."""
    lines, median = reading_order(items)
    if not lines:
        return []

    paragraphs: list[list[str]] = [[]]
    prev_yc = lines[0]["yc"]
    for line in lines:
        if line["yc"] - prev_yc > median * paragraph_gap and paragraphs[-1]:
            paragraphs.append([])
        joined = ""
        for it in line["items"]:
            joined = _join(joined, str(it["text"]).strip())
        if joined:
            paragraphs[-1].append(joined)
        prev_yc = line["yc"]

    blocks: list[Block] = []
    for para in paragraphs:
        text = "\n".join(para).strip()
        if not text:
            continue
        confs = [float(i["conf"]) for i in items if i.get("conf") is not None]
        blocks.append(Block(text=text, conf=sum(confs) / len(confs) if confs else None, source="ocr"))
    return blocks


# --------------------------------------------------------------------------- #
# frame de-duplication (screen text on video)
# --------------------------------------------------------------------------- #
def _frame_lines(blocks: list[Block]) -> list[tuple[str, float | None]]:
    out: list[tuple[str, float | None]] = []
    for b in blocks:
        for line in b.text.split("\n"):
            line = line.strip()
            if line:
                out.append((line, b.conf))
    return out


def _same_segment(a: str, b: str, threshold: float) -> bool:
    """Consecutive-frame grouping: tolerate a caption that grows or shrinks."""
    na, nb = normalize(a), normalize(b)
    if not na or not nb:
        return False
    if na == nb:
        return True
    short, long = (na, nb) if len(na) <= len(nb) else (nb, na)
    if len(short) >= 4 and short in long and len(short) / len(long) >= 0.7:
        return True
    return similarity(na, nb) >= threshold


def _group_consecutive(
    frames: list[tuple[float, list[Block]]],
    threshold: float,
    tail: float,
) -> list[Block]:
    groups: list[dict] = []
    for t, blocks in frames:
        text = "\n".join(b.text for b in blocks).strip()
        if not text:
            continue
        confs = [b.conf for b in blocks if b.conf is not None]
        conf = sum(confs) / len(confs) if confs else None
        if groups and _same_segment(groups[-1]["text"], text, threshold):
            groups[-1]["end"] = t
            if len(text) > len(groups[-1]["text"]):
                groups[-1]["text"] = text
        else:
            groups.append({"start": t, "end": t, "text": text, "conf": conf})

    return [
        Block(
            text=g["text"],
            start=g["start"],
            end=g["end"] + tail if tail else g["end"],
            conf=g["conf"],
            source="ocr",
        )
        for g in groups
    ]


def _same_line_ish(a: str, b: str) -> bool:
    """True when two OCR variants probably come from the same on-screen line.

    CJK has no spaces, so OCR sometimes merges two stacked lines into one, or
    splits one line in two. Containment + fuzzy ratio covers both.
    """
    if a == b:
        return True
    if not a or not b:
        return False
    short, long = (a, b) if len(a) <= len(b) else (b, a)
    if len(short) >= 4 and short in long and len(short) / len(long) >= 0.4:
        return True
    return similarity(a, b) >= 0.9


def dedupe_frames(
    frames: list[tuple[float, list[Block]]],
    threshold: float = 0.92,
    tail: float = 0.0,
    static_ratio: float = 0.6,
) -> list[Block]:
    """Collapse per-frame OCR into timed blocks.

    Two things happen here, because short video has two kinds of on-screen text:

    * **static lines** — a title card, account handle or watermark that sits on
      screen for most of the clip. Detected by frequency and emitted *once*,
      otherwise every frame re-emits the same title next to a fresh subtitle.
    * **dynamic text** — captions that change. Consecutive frames whose text is
      >= ``threshold`` similar extend the same block.

    ``frames`` is ``[(seconds, blocks), ...]`` in ascending order.
    """
    usable = [(t, blocks) for t, blocks in frames if any(b.text.strip() for b in blocks)]
    if not usable:
        return []

    per_frame = [_frame_lines(blocks) for _, blocks in usable]
    count = len(usable)
    step = tail or (
        (usable[-1][0] - usable[0][0]) / max(count - 1, 1) if count > 1 else 1.0
    )

    # Cluster OCR variants of the same line (merged/split/fuzzy) so a title that
    # is read slightly differently in each frame is still recognised as static.
    clusters: list[dict] = []
    for idx, lines in enumerate(per_frame):
        for order, (line, conf) in enumerate(lines):
            key = normalize(line)
            if not key:
                continue
            target = None
            for cluster in clusters:
                if any(_same_line_ish(key, other) for other in cluster["keys"]):
                    target = cluster
                    break
            if target is None:
                target = {"keys": {key}, "idx": set(), "order": order,
                          "votes": {}, "conf": conf, "first": line}
                clusters.append(target)
            target["keys"].add(key)
            target["idx"].add(idx)
            target["votes"][line] = target["votes"].get(line, 0) + 1
            if target["conf"] is None:
                target["conf"] = conf

    threshold_frames = max(2, static_ratio * count)
    static = [c for c in clusters if len(c["idx"]) >= threshold_frames]
    static_keys = set().union(*(c["keys"] for c in static)) if static else set()

    static_blocks: list[Block] = []
    for cluster in static:
        text = max(cluster["votes"].items(), key=lambda kv: kv[1])[0]
        static_blocks.append(
            Block(
                text=text,
                start=usable[min(cluster["idx"])][0],
                end=usable[max(cluster["idx"])][0] + step,
                conf=cluster["conf"],
                source="ocr",
                meta={"static": True, "order": cluster["order"]},
            )
        )
    static_blocks.sort(key=lambda b: (b.start, b.meta.get("order", 0)))

    dynamic: list[tuple[float, list[Block]]] = []
    for (t, _), lines in zip(usable, per_frame):
        kept = [
            (line, conf)
            for line, conf in lines
            if normalize(line) and normalize(line) not in static_keys
        ]
        if not kept:
            dynamic.append((t, []))
            continue
        confs = [c for _, c in kept if c is not None]
        dynamic.append(
            (
                t,
                [
                    Block(
                        text="\n".join(text for text, _ in kept),
                        conf=sum(confs) / len(confs) if confs else None,
                    )
                ],
            )
        )

    merged = static_blocks + _group_consecutive(dynamic, threshold, tail)
    merged.sort(key=lambda b: (b.start if b.start is not None else float("inf"), b.meta.get("order", 500)))
    return merged


# --------------------------------------------------------------------------- #
# speech + screen merge
# --------------------------------------------------------------------------- #
def _overlap_ratio(a: Block, b: Block) -> float:
    if a.start is None or b.start is None:
        return 0.0
    a_end = a.end if a.end is not None else a.start
    b_end = b.end if b.end is not None else b.start
    start, end = max(a.start, b.start), min(a_end, b_end)
    if end <= start:
        return 0.0
    span = min(a_end - a.start, b_end - b.start)
    if span <= 0:
        return 1.0
    return (end - start) / span


def _best_match(
    speech: list[Block],
    screen: Block,
    min_overlap: float,
    min_sim: float,
    max_len_ratio: float | None = None,
) -> Block | None:
    for a in speech:
        if _overlap_ratio(a, screen) < min_overlap:
            continue
        if max_len_ratio is not None:
            # A 3-line slide is much longer than one spoken sentence; letting it
            # whole-match would swallow the lines that were never spoken.
            la, ls = len(normalize(a.text)) or 1, len(normalize(screen.text)) or 1
            if max(la, ls) > min(la, ls) * max_len_ratio:
                continue
        if similarity(a.text, screen.text) >= min_sim:
            return a
    return None


def _partial_match(speech: list[Block], screen: Block, min_overlap: float) -> Block | None:
    """Match a screen caption that is only a fragment of a spoken sentence."""
    key = normalize(screen.text)
    if len(key) < 4:
        return None
    for a in speech:
        if _overlap_ratio(a, screen) < min_overlap:
            continue
        if key in normalize(a.text):
            return a
    return None


def _strip_repeats(speech: list[Block], screen: list[Block], window: float = 10.0) -> list[Block]:
    """Drop screen lines that repeat something already said/shown nearby.

    Caption changes are sampled mid-crossfade, so a frame often carries the
    previous caption as well as the next one. Without this, every caption
    transition leaves a duplicate block behind.
    """
    accepted: list[Block] = []
    for block in screen:
        if block.start is None:
            accepted.append(block)
            continue
        novel = []
        for line in [ln.strip() for ln in block.text.split("\n") if ln.strip()]:
            key = normalize(line)
            if not key:
                continue
            duplicate = False
            for other in speech + accepted:
                if other.start is None or abs(other.start - block.start) > window:
                    continue
                if key in normalize(other.text):
                    duplicate = True
                    break
            if not duplicate:
                novel.append(line)
        if novel:
            block.text = "\n".join(novel)
            accepted.append(block)
    return accepted


def merge_speech_and_screen(
    speech: list[Block],
    screen: list[Block],
    min_overlap: float = 0.5,
    min_sim: float = 0.6,
) -> list[Block]:
    """Mark speech blocks that also appear on screen as ``both``.

    Screen blocks that duplicate a speech block are dropped; unique screen text
    (the burned-in captions the microphone never heard) is kept with
    ``source="ocr"``.

    A static screen with several lines arrives as one block while the ASR
    splits the same words into several sentences — so a block that matches
    nothing as a whole is retried line by line.
    """
    kept: list[Block] = []
    for s in screen:
        match = _best_match(speech, s, min_overlap, min_sim, max_len_ratio=1.3)
        if match is not None:
            _mark_both(match, s.text, s.conf)
            continue

        fragment = _partial_match(speech, s, min_overlap)
        if fragment is not None:
            _mark_both(fragment, s.text, s.conf)
            continue

        lines = [line.strip() for line in s.text.split("\n") if line.strip()]
        if len(lines) > 1:
            leftovers: list[str] = []
            for line in lines:
                probe = Block(text=line, start=s.start, end=s.end, conf=s.conf, source="ocr")
                hit = _best_match(speech, probe, min_overlap, min_sim) or _partial_match(
                    speech, probe, min_overlap
                )
                if hit is not None:
                    _mark_both(hit, line, s.conf)
                else:
                    leftovers.append(line)
            if leftovers:
                kept.append(
                    Block(
                        text="\n".join(leftovers),
                        start=s.start,
                        end=s.end,
                        conf=s.conf,
                        source="ocr",
                    )
                )
            continue

        kept.append(s)

    merged = speech + _strip_repeats(speech, kept)
    merged.sort(key=lambda b: (b.start if b.start is not None else float("inf")))
    return merged


def _mark_both(target: Block, screen_text: str, conf: float | None) -> None:
    target.source = "both"
    prior = target.meta.get("screen")
    target.meta["screen"] = f"{prior}\n{screen_text}" if prior else screen_text
    if target.conf is None:
        target.conf = conf


# --------------------------------------------------------------------------- #
# renderers
# --------------------------------------------------------------------------- #
def _ts(seconds: float) -> str:
    total = int(round(max(seconds, 0.0) * 1000))
    hours, total = divmod(total, 3_600_000)
    minutes, total = divmod(total, 60_000)
    secs, millis = divmod(total, 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"


def to_srt(blocks: list[Block]) -> str:
    """SRT for blocks that carry timings. Returns ``""`` when nothing is timed."""
    timed = [b for b in blocks if b.start is not None]
    if not timed:
        return ""
    cues: list[str] = []
    for idx, b in enumerate(timed, start=1):
        end = b.end if b.end is not None else b.start
        if end <= b.start:
            end = b.start + 1.0
        cues.append(f"{idx}\n{_ts(b.start)} --> {_ts(end)}\n{b.text}\n")
    return "\n".join(cues)


def clock(seconds: float | None) -> str:
    if seconds is None:
        return "--:--"
    total = int(seconds)
    hours, total = divmod(total, 3600)
    minutes, secs = divmod(total, 60)
    if hours:
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"
    return f"{minutes:02d}:{secs:02d}"
