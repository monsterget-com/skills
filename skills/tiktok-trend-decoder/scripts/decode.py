#!/usr/bin/env python3
"""MonsterGet TikTok trend decoder — collector CSV in, strategy brief out.

Usage:
  python3 scripts/decode.py --job job.json
  python3 scripts/decode.py --videos videos.csv --comments comments.csv \
      --query espresso --out runs/espresso
  python3 scripts/decode.py --inspect videos.csv

Requires Python 3.10+ (standard library only).
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL_ROOT))

from lib import metrics  # noqa: E402
from lib.brief import build, render_markdown  # noqa: E402
from lib.ingest import describe_csv, load_comments, load_videos  # noqa: E402


def _version() -> dict:
    try:
        return json.loads((SKILL_ROOT / "VERSION.json").read_text("utf-8"))
    except Exception:
        return {"version": "0.0.0", "brief_schema": "1.0"}


def _write_csv(path: Path, rows: list[dict], fields: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def _resolve(path: Path, base: Path | None) -> Path:
    """Resolve a dataset path relative to the job file, then the CWD."""
    if path.is_absolute() or path.exists() or base is None:
        return path
    candidate = (base / path)
    return candidate if candidate.exists() else path


def _collect_paths(args, job: dict, base: Path | None) -> tuple[list[Path], list[Path]]:
    videos = [_resolve(Path(p).expanduser(), base) for p in (args.videos or [])]
    comments = [_resolve(Path(p).expanduser(), base) for p in (args.comments or [])]
    for ds in job.get("datasets") or []:
        if not ds.get("path"):
            continue
        path = _resolve(Path(str(ds.get("path"))).expanduser(), base)
        if str(ds.get("kind", "videos")).lower() == "comments":
            comments.append(path)
        else:
            videos.append(path)
    return sorted(videos), sorted(comments)


def main() -> int:
    parser = argparse.ArgumentParser(description="Decode TikTok collector CSVs into a strategy brief.")
    parser.add_argument("--job", default="", help="path to job JSON")
    parser.add_argument("--videos", action="append", default=[], help="video CSV (repeatable)")
    parser.add_argument("--comments", action="append", default=[], help="comment CSV (repeatable)")
    parser.add_argument("--query", default="", help="niche keyword / hashtag / competitor")
    parser.add_argument("--source", default="tag", choices=["tag", "search", "competitor", "mixed"])
    parser.add_argument("--market", default="", help="market, e.g. US")
    parser.add_argument("--content-lang", default="", help="language of the videos")
    parser.add_argument("--user-lang", default="", help="language of the report")
    parser.add_argument("--out", default="", help="output directory")
    parser.add_argument("--top", type=int, default=0, help="number of winners")
    parser.add_argument("--window", type=int, default=-1, help="window in days (0 = all)")
    parser.add_argument("--tier", default="", choices=["", "quick", "standard", "deep"])
    parser.add_argument("--window-reference", default="", choices=["", "now", "max"])
    parser.add_argument("--inspect", default="", help="print CSV headers and exit")
    parser.add_argument("--json-only", action="store_true", help="write files, print JSON paths only")
    args = parser.parse_args()

    if args.inspect:
        print(json.dumps(describe_csv(Path(args.inspect).expanduser().resolve()), ensure_ascii=False, indent=2))
        return 0

    job: dict = {}
    job_base: Path | None = None
    if args.job:
        job_path = Path(args.job).expanduser().resolve()
        job = json.loads(job_path.read_text("utf-8"))
        job_base = job_path.parent

    niche = dict(job.get("niche") or {})
    if args.query:
        niche["query"] = args.query
    if args.source and not niche.get("source"):
        niche["source"] = args.source
    if args.market:
        niche["market"] = args.market
    if args.content_lang:
        niche["content_lang"] = args.content_lang
    if args.user_lang:
        niche["user_lang"] = args.user_lang
    niche.setdefault("query", "")
    niche.setdefault("source", "tag")
    niche.setdefault("market", "")
    niche.setdefault("content_lang", "en")

    options = dict(job.get("options") or {})
    if args.top:
        options["top_n"] = args.top
    if args.window >= 0:
        options["window_days"] = args.window
    if args.tier:
        options["tier"] = args.tier
    if args.window_reference:
        options["window_reference"] = args.window_reference
    options.setdefault("top_n", 10)
    options.setdefault("window_days", 7)
    options.setdefault("window_reference", "now")
    options.setdefault("tier", "standard")
    options.setdefault("language", "zh")
    options.setdefault("exclude_ads", True)
    niche.setdefault("user_lang", options.get("language", "zh"))

    video_paths, comment_paths = _collect_paths(args, job, job_base)
    if not video_paths:
        print("ERROR: no video CSV given (--videos or job.datasets)", file=sys.stderr)
        return 2

    run_id = str(job.get("run_id") or datetime.now().strftime("%Y%m%d-%H%M%S"))
    out = Path(args.out or job.get("out") or f"runs/{run_id}").expanduser().resolve()
    out.mkdir(parents=True, exist_ok=True)

    column_map = options.get("column_map") or {}
    now = datetime.now(timezone.utc)
    raw_videos: list[dict] = []
    for p in video_paths:
        if not p.exists():
            print(f"ERROR: video CSV not found: {p}", file=sys.stderr)
            return 2
        raw_videos.extend(load_videos(p, column_map, now))
    raw_comments: list[dict] = []
    for p in comment_paths:
        if p.exists():
            raw_comments.extend(load_comments(p, column_map, now))

    videos, dup = metrics.dedupe(raw_videos)
    videos, ads = (([v for v in videos if not v.get("is_ad")], sum(1 for v in videos if v.get("is_ad")))
                   if options.get("exclude_ads", True) else (videos, 0))
    videos, empty = metrics.drop_unusable(videos)
    before_window = len(videos)
    videos, anchor = metrics.filter_window(videos, int(options["window_days"]),
                                           options["window_reference"], now)
    window_removed = before_window - len(videos)
    videos = metrics.score(videos)

    if not videos:
        print("ERROR: no usable videos after filtering (need plays > 0)", file=sys.stderr)
        (out / "quality.json").write_text(json.dumps({
            "ok": False, "errors": ["no usable videos"], "raw_rows": len(raw_videos),
        }, ensure_ascii=False, indent=2), "utf-8")
        return 2

    conf, reasons = metrics.confidence(videos, len(raw_comments),
                                       dated=any(v.get("posted_at") for v in videos),
                                       window_days=int(options["window_days"]))
    version = _version()
    manifest = {
        "run_id": run_id,
        "skill": "monsterget-tiktok-trend-decoder",
        "skill_version": version.get("version", "0.0.0"),
        "brief_schema": version.get("brief_schema", "1.0"),
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "niche": niche,
        "options": options,
        "datasets": {
            "videos": [str(p) for p in video_paths],
            "comments": [str(p) for p in comment_paths],
        },
        "sample": {
            "raw_rows": len(raw_videos),
            "duplicates_removed": dup,
            "ads_removed": ads,
            "unusable_removed": empty,
            "window_removed": window_removed,
            "videos": len(videos),
            "comments": len(raw_comments),
            "window_anchor": anchor.isoformat() if anchor else None,
        },
        "outputs": {
            "brief": "strategy-brief.json",
            "report": "brief.md",
            "tables": "tables/",
        },
    }

    brief = build(manifest, videos, raw_comments, anchor, conf, reasons)
    (out / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), "utf-8")
    (out / "strategy-brief.json").write_text(json.dumps(brief, ensure_ascii=False, indent=2), "utf-8")
    (out / "brief.md").write_text(render_markdown(brief), "utf-8")

    _write_csv(out / "tables" / "winners.csv",
               [{"rank": w["rank"], "plays": w["plays"], "followers": w["followers"],
                 "outlier": w["outlier_score"], "hook": w["hook"]["formula"], "format": w["format"],
                 "duration": w["duration_sec"], "author": w["author"], "url": w["url"]}
                for w in brief["winners"]],
               ["rank", "plays", "followers", "outlier", "hook", "format", "duration", "author", "url"])
    _write_csv(out / "tables" / "hook_formulas.csv",
               [{"formula": h["key"], "count": h["count"], "share": h["share"],
                 "median_outlier": h["median_outlier"], "median_plays": h["median_plays"]}
                for h in brief["patterns"]["hook_formulas"]],
               ["formula", "count", "share", "median_outlier", "median_plays"])
    _write_csv(out / "tables" / "sounds.csv",
               brief["patterns"]["sounds"],
               ["name", "count", "median_outlier", "span_days", "status"])
    _write_csv(out / "tables" / "comments.csv",
               [{"bucket": "question", **q} for q in brief["audience"]["questions"]]
               + [{"bucket": "objection", **q} for q in brief["audience"]["objections"]],
               ["bucket", "text", "likes", "video_url"])

    summary = {
        "ok": True,
        "run_id": run_id,
        "videos": len(videos),
        "comments": len(raw_comments),
        "confidence": conf,
        "top_hook": brief["patterns"]["hook_formulas"][0]["key"] if brief["patterns"]["hook_formulas"] else "unknown",
        "brief": str(out / "strategy-brief.json"),
        "report": str(out / "brief.md"),
    }
    if args.json_only:
        print(json.dumps(summary, ensure_ascii=False))
    else:
        print(f"brief:  {out / 'strategy-brief.json'}")
        print(f"report: {out / 'brief.md'}")
        print(f"videos: {len(videos)}  comments: {len(raw_comments)}  confidence: {conf}")
        for h in brief["patterns"]["hook_formulas"][:3]:
            print(f"  {h['key']}: share={h['share']:.0%} median_outlier={h['median_outlier']}x n={h['count']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
