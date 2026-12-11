"""Deterministic metrics for the TikTok trend decoder.

Everything here is arithmetic over the CSV plus explicit, stated rules. No
model calls, no guessed numbers. The point is to answer one question honestly:
*which videos over-performed for their account size*, and what shape they share.
"""
from __future__ import annotations

import math
import re
from collections import Counter
from datetime import datetime, timedelta, timezone

from .hooks import classify, classify_format

BANDS = [
    ("nano", 0, 1_000),
    ("micro", 1_000, 10_000),
    ("mid", 10_000, 100_000),
    ("macro", 100_000, 1_000_000),
    ("mega", 1_000_000, math.inf),
]


def band(followers: int | None) -> str:
    if followers is None:
        return "unknown"
    for name, lo, hi in BANDS:
        if lo <= followers < hi:
            return name
    return "mega"


def _pct(sorted_vals: list[float], p: float) -> float:
    if not sorted_vals:
        return 0.0
    k = (len(sorted_vals) - 1) * p
    lo, hi = math.floor(k), math.ceil(k)
    if lo == hi:
        return float(sorted_vals[lo])
    return sorted_vals[lo] * (hi - k) + sorted_vals[hi] * (k - lo)


def median(values: list[float]) -> float:
    return _pct(sorted(values), 0.5)


MERGE_FIELDS = (
    "duration", "saves", "shares", "comments", "likes", "followers",
    "posted_at", "title", "author", "sound", "format",
)


def _merge_record(base: dict, extra: dict) -> dict:
    """Keep ``base`` but fill its empty fields from ``extra``."""
    merged = dict(base)
    for field in MERGE_FIELDS:
        current = merged.get(field)
        incoming = extra.get(field)
        if current in (None, "", 0) and incoming not in (None, "", 0):
            merged[field] = incoming
    return merged


def dedupe(videos: list[dict]) -> tuple[list[dict], int]:
    """Collapse rows that describe the same video.

    The same video can appear in a search CSV and a detail CSV with different
    snapshot values (detail rows usually carry ``duration``, search rows do
    not). Keeping whichever row happened to be read first makes the brief
    depend on file order, so the winner is picked deterministically: the row
    with the highest play count wins, and missing fields are filled from the
    other rows.
    """
    merged: dict[str, dict] = {}
    order: list[str] = []
    for v in videos:
        key = v.get("id") or v.get("url") or ""
        if not key:
            continue
        if key not in merged:
            merged[key] = v
            order.append(key)
            continue
        current = merged[key]
        cur_plays = float(current.get("plays") or 0)
        new_plays = float(v.get("plays") or 0)
        if new_plays > cur_plays:
            merged[key] = _merge_record(v, current)
        else:
            merged[key] = _merge_record(current, v)
    out = [merged[key] for key in order]
    return out, len(videos) - len(out)


def filter_window(videos: list[dict], days: int, reference: str = "now",
                  now: datetime | None = None) -> tuple[list[dict], datetime | None]:
    """Keep videos posted inside the window. ``reference=max`` uses the newest
    row as the clock and is only meant for fixture/demo runs."""
    now = now or datetime.now(timezone.utc)
    dated = [v for v in videos if v.get("posted_at")]
    if not dated:
        return videos, None
    if reference == "max":
        anchor = max(v["posted_at"] for v in dated)
    else:
        anchor = now
    if days <= 0:
        return videos, anchor
    cutoff = anchor - timedelta(days=days)
    kept = [v for v in videos if not v.get("posted_at") or v["posted_at"] >= cutoff]
    return kept, anchor


def drop_unusable(videos: list[dict]) -> tuple[list[dict], int]:
    out = [v for v in videos if (v.get("plays") or 0) > 0]
    return out, len(videos) - len(out)


def score(videos: list[dict]) -> list[dict]:
    """Add outlier_score / engagement_rate / views_per_follower / follower_band.

    outlier_score = plays / median(plays of the same follower band). It answers
    "how much bigger than its peers is this video", which is the only fair way to
    compare a 2k-follower account with a 2M-follower account.
    """
    by_band: dict[str, list[float]] = {}
    for v in videos:
        v["follower_band"] = band(v.get("followers"))
        by_band.setdefault(v["follower_band"], []).append(float(v.get("plays") or 0))
    band_median = {b: median(vals) for b, vals in by_band.items()}
    global_median = median([float(v.get("plays") or 0) for v in videos]) or 1.0

    for v in videos:
        plays = float(v.get("plays") or 0)
        base = band_median.get(v["follower_band"], 0) or global_median
        if len(by_band.get(v["follower_band"], [])) < 3:
            base = global_median
        v["outlier_score"] = round(plays / base, 2) if base else 0.0
        eng = (v.get("likes") or 0) + (v.get("comments") or 0) + (v.get("shares") or 0)
        v["engagement_rate"] = round(eng / plays, 4) if plays else 0.0
        v["views_per_follower"] = round(plays / v["followers"], 2) if v.get("followers") else None
        v["hook"] = classify(v)
        v["format"] = classify_format(v)
    return videos


def rank(videos: list[dict], top_n: int = 10) -> list[dict]:
    return sorted(
        videos,
        key=lambda v: (-(v.get("outlier_score") or 0), -(v.get("plays") or 0), v.get("url") or ""),
    )[:top_n]


def _group_stats(items: list[dict], key: str, total: int) -> list[dict]:
    groups: dict[str, list[dict]] = {}
    for v in items:
        k = v.get(key)
        if isinstance(k, dict):
            k = k.get("formula")
        if k and k not in {"unknown", ""}:
            groups.setdefault(str(k), []).append(v)
    out = []
    for k, rows in groups.items():
        out.append({
            "key": k,
            "count": len(rows),
            "share": round(len(rows) / total, 3) if total else 0.0,
            "median_outlier": round(median([r.get("outlier_score") or 0 for r in rows]), 2),
            "median_plays": int(median([r.get("plays") or 0 for r in rows])),
        })
    return sorted(out, key=lambda d: (-d["median_outlier"], -d["count"], d["key"]))


def hook_stats(videos: list[dict]) -> list[dict]:
    stats = _group_stats(videos, "hook", len(videos))
    # A formula backed by one lucky video is a hypothesis, not a pattern. Require
    # >=3 videos and >=5% of the sample before it can headline the brief.
    for s in stats:
        s["reliable"] = s["count"] >= 3 and s["share"] >= 0.05
    return sorted(stats, key=lambda d: (not d["reliable"], -d["median_outlier"], -d["count"], d["key"]))


def format_stats(videos: list[dict]) -> list[dict]:
    return _group_stats(videos, "format", len(videos))


def length_stats(videos: list[dict], winners: list[dict]) -> dict:
    durs = [v["duration"] for v in videos if v.get("duration")]
    wdurs = [v["duration"] for v in winners if v.get("duration")]
    return {
        "sample_median_sec": int(median(durs)) if durs else None,
        "winner_median_sec": int(median(wdurs)) if wdurs else None,
    }


def sound_stats(videos: list[dict], anchor: datetime | None) -> list[dict]:
    groups: dict[str, list[dict]] = {}
    for v in videos:
        s = (v.get("sound") or "").strip()
        if s:
            groups.setdefault(s, []).append(v)
    out = []
    for name, rows in groups.items():
        dates = [r["posted_at"] for r in rows if r.get("posted_at")]
        span = None
        status = "unknown"
        if dates and anchor:
            span = max(0, (anchor - min(dates)).days)
            recent = sum(1 for d in dates if (anchor - d).days <= 3)
            status = "rising" if recent >= max(2, len(dates) / 2) else "steady"
        out.append({
            "name": name,
            "count": len(rows),
            "median_outlier": round(median([r.get("outlier_score") or 0 for r in rows]), 2),
            "span_days": span,
            "status": status,
        })
    return sorted(
        [o for o in out if o["count"] >= 2],
        key=lambda d: (-d["median_outlier"], -d["count"], d.get("name") or d.get("key") or ""),
    )[:8]


_QUESTION = re.compile(r"[?？]|\b(how|why|what|which|where|can i|does|is it)\b|怎么|如何|为什么|为啥|哪个|哪里|能不能|可以吗|有没有|求")
_OBJECTION = re.compile(r"太贵|好贵|贵|没用|智商税|踩雷|翻车|后悔|退款|退货|骗人|吹|广告|scam|waste|overpriced|refund|doesn't work|not worth|fake", re.I)


def comment_stats(comments: list[dict], limit: int = 5) -> dict:
    if not comments:
        return {"total": 0, "questions": [], "objections": [], "top": [], "vocabulary": []}
    uniq: dict[str, dict] = {}
    for c in comments:
        text = (c.get("text") or "").strip()
        if len(text) < 2:
            continue
        key = text.lower()
        if key not in uniq or (c.get("likes") or 0) > (uniq[key].get("likes") or 0):
            uniq[key] = c
    rows = list(uniq.values())
    questions = sorted([c for c in rows
                        if len(c["text"]) <= 160 and _QUESTION.search(c["text"])
                        and not _OBJECTION.search(c["text"])],
                       key=lambda c: (-(c.get("likes") or 0), c["text"].lower()))[:limit]
    objections = sorted([c for c in rows if len(c["text"]) <= 160 and _OBJECTION.search(c["text"])],
                        key=lambda c: (-(c.get("likes") or 0), c["text"].lower()))[:limit]
    top = sorted(rows, key=lambda c: (-(c.get("likes") or 0), c["text"].lower()))[:limit]
    return {
        "total": len(rows),
        "questions": [{"text": c["text"], "likes": c.get("likes") or 0, "video_url": c.get("video_url") or ""} for c in questions],
        "objections": [{"text": c["text"], "likes": c.get("likes") or 0, "video_url": c.get("video_url") or ""} for c in objections],
        "top": [{"text": c["text"], "likes": c.get("likes") or 0} for c in top],
        "vocabulary": vocabulary(rows),
    }


def vocabulary(rows: list[dict], limit: int = 20) -> list[dict]:
    from .ingest import STOPWORDS

    counter: Counter[str] = Counter()
    for c in rows:
        text = (c.get("text") or "").lower()
        for tok in re.findall(r"[a-z][a-z0-9'-]{2,}", text):
            if tok not in STOPWORDS:
                counter[tok] += 1
        for run in re.findall(r"[\u4e00-\u9fff]{2,}", text):
            for n in (2, 3, 4):
                for i in range(0, max(0, len(run) - n + 1)):
                    gram = run[i:i + n]
                    if gram not in STOPWORDS:
                        counter[gram] += 1
    return [{"term": t, "count": c} for t, c in counter.most_common(limit) if c >= 3]


def confidence(videos: list[dict], comments_count: int, dated: bool, window_days: int) -> tuple[str, list[str]]:
    n = len(videos)
    reasons: list[str] = []
    if n >= 100:
        level = "High"
    elif n >= 30:
        level = "Medium"
    else:
        level = "Low"
        reasons.append(f"只有 {n} 条可用视频（<30）")
    if not dated:
        level = "Low" if level == "Medium" else level
        reasons.append("CSV 无可用发布时间，无法确认时效")
    if window_days and window_days > 14:
        reasons.append(f"窗口 {window_days} 天偏长，趋势可能已换挡")
    if comments_count < 50:
        reasons.append("评论样本 <50，受众信号只做参考")
    return level, reasons


def pick_pitfall(videos: list[dict], hooks: list[dict], sounds: list[dict],
                 comments: dict, lengths: dict) -> dict:
    """Choose one data-backed warning instead of a generic tip."""
    if comments.get("objections") and len(comments["objections"]) >= 2:
        return {
            "rule": "objection_in_hook",
            "text": "评论里反复出现质疑（价格/效果/真假）。钩子里先别承诺效果，先用可验证的数字或对比，否则会把争议引到“你是不是在吹”。",
            "evidence": comments["objections"][0]["text"],
        }
    if not sounds:
        return {
            "rule": "no_recurring_sound",
            "text": "这批爆款里没有反复出现的音频。别硬蹭一个不相关的热音频，先把钩子和前 3 秒做扎实。",
            "evidence": "",
        }
    winner_len = lengths.get("winner_median_sec")
    sample_len = lengths.get("sample_median_sec")
    if winner_len and sample_len and winner_len <= sample_len * 0.8:
        return {
            "rule": "shorter_wins",
            "text": f"爆款中位时长 {winner_len}s，明显短于样本 {sample_len}s。这条垂类现在奖励“更短、更快给结果”，别把钩子埋在铺垫后面。",
            "evidence": "",
        }
    if hooks and hooks[0]["median_outlier"] >= 4 and hooks[0]["count"] < 3:
        return {
            "rule": "small_sample_formula",
            "text": f"最强的 {hooks[0]['key']} 只有 {hooks[0]['count']} 条证据。把它当假设去测，不要当结论复制。",
            "evidence": "",
        }
    return {
        "rule": "attribution",
        "text": "播放高不等于内容好，可能来自大号、投流或热点。先看“同粉丝量级的超额倍数”，再决定抄哪个结构。",
        "evidence": "",
    }
