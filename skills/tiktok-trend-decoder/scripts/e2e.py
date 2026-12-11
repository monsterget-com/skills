#!/usr/bin/env python3
"""End-to-end orchestrator: collect -> decode -> collect comments -> decode.

Two modes:
  --fixtures DIR   skip the browser entirely, use the CSVs in DIR (demo / CI)
  default          drive the MonsterGet tiktok-collector through bash

The browser step needs bash + the collector scripts, which exist on macOS and
Linux. On Windows run it inside WSL or Git Bash; the fixture mode always works.

Usage:
  python3 scripts/e2e.py --fixtures examples --query espresso --out runs/demo
  python3 scripts/e2e.py --query espresso --source tag --count 120 --out runs/espresso
  python3 scripts/e2e.py --query "mike tyson" --source search --count 200 --comments-top 3
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parents[1]
DECODE = SKILL_ROOT / "scripts" / "decode.py"


def find_collector(explicit: str = "") -> Path | None:
    if explicit:
        p = Path(explicit).expanduser().resolve()
        return p if p.exists() else None
    roots = [
        Path(os.environ.get("MONSTERGET_HOME", Path.home() / ".monsterget")) / "skills",
        Path.home() / ".monsterget" / "skills",
        Path.cwd() / "skills",
        SKILL_ROOT.parent,
    ]
    for root in roots:
        p = root / "tiktok-collector" / "scripts" / "run-scrape.sh"
        if p.exists():
            return p
    return None


def bash_binary() -> str | None:
    """Allow tests/Windows users to point at a working bash (or a stand-in)."""
    return os.environ.get("MONSTERGET_BASH") or shutil.which("bash")


def run_scrape(script: Path, page: str, param: str, value: str, count: int) -> dict:
    bash = bash_binary()
    cmd = [bash or "bash", str(script), page, param, value, str(count)]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"collector failed ({proc.returncode}): {(proc.stderr or proc.stdout)[-500:]}")
    payload = None
    for line in reversed((proc.stdout or "").splitlines()):
        line = line.strip()
        if line.startswith("{"):
            try:
                payload = json.loads(line)
                break
            except json.JSONDecodeError:
                continue
    if not payload:
        raise RuntimeError(f"collector printed no JSON: {proc.stdout[-500:]}")
    if payload.get("status") not in {"ready", "downloaded"}:
        raise RuntimeError(f"collector status={payload.get('status')} empty={payload.get('empty')}")
    directory = Path(payload.get("dir") or ".").expanduser()
    file = Path(payload.get("file") or "")
    path = file if file.is_absolute() else directory / file
    if not path.exists():
        raise RuntimeError(f"collector reported {path} but the file is missing")
    payload["csv"] = str(path)
    return payload


def scrape_page(source: str) -> tuple[str, str]:
    return {
        "tag": ("/tiktok-tag", "query"),
        "search": ("/tiktok-search-video", "query"),
        "competitor": ("/tiktok-user-videos", "username"),
    }[source]


def decode(video_csvs: list[str], comment_csvs: list[str], args, out: Path) -> dict:
    cmd = [sys.executable, str(DECODE)]
    for p in video_csvs:
        cmd += ["--videos", p]
    for p in comment_csvs:
        cmd += ["--comments", p]
    cmd += [
        "--query", args.query,
        "--source", args.source,
        "--market", args.market,
        "--content-lang", args.content_lang,
        "--user-lang", args.user_lang,
        "--out", str(out),
        "--top", str(args.top),
        "--window", str(args.window),
        "--tier", args.tier,
        "--window-reference", args.window_reference,
        "--json-only",
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"decode failed: {proc.stderr[-800:]}")
    return json.loads(proc.stdout.strip().splitlines()[-1])


def winners_from_brief(path: Path, limit: int) -> list[str]:
    brief = json.loads(path.read_text("utf-8"))
    urls = [w["url"] for w in brief.get("winners", []) if w.get("url")]
    return urls[:limit]


def main() -> int:
    ap = argparse.ArgumentParser(description="TikTok niche decode, end to end.")
    ap.add_argument("--query", required=True)
    ap.add_argument("--source", default="tag", choices=["tag", "search", "competitor"])
    ap.add_argument("--market", default="")
    ap.add_argument("--content-lang", default="en")
    ap.add_argument("--user-lang", default="zh")
    ap.add_argument("--count", type=int, default=120)
    ap.add_argument("--top", type=int, default=10)
    ap.add_argument("--window", type=int, default=7)
    ap.add_argument("--tier", default="standard")
    ap.add_argument("--window-reference", default="now", choices=["now", "max"])
    ap.add_argument("--comments-top", type=int, default=3)
    ap.add_argument("--comments-count", type=int, default=100)
    ap.add_argument("--skip-comments", action="store_true")
    ap.add_argument("--fixtures", default="", help="directory with videos.csv and comments.csv")
    ap.add_argument("--collector", default="", help="explicit run-scrape.sh path")
    ap.add_argument("--out", default="")
    ap.add_argument("--run-id", default="")
    args = ap.parse_args()

    out = Path(args.out or f"runs/{args.run_id or args.query.replace(' ', '-')}").expanduser().resolve()
    out.mkdir(parents=True, exist_ok=True)

    # collector hard caps (DATA-STANDARDS.md §5)
    if args.count > 300:
        print(f"count {args.count} > collector max 300; clamping", file=sys.stderr)
        args.count = 300
    if args.comments_count > 200:
        print(f"comments-count {args.comments_count} > collector max 200; clamping", file=sys.stderr)
        args.comments_count = 200

    steps: list[str] = []

    if args.fixtures:
        fixtures = Path(args.fixtures).expanduser().resolve()
        video_csvs = sorted(str(p) for p in fixtures.glob("*video*.csv"))
        comment_csvs = sorted(str(p) for p in fixtures.glob("*comment*.csv"))
        if not video_csvs:
            print(f"ERROR: no *video*.csv in {fixtures}", file=sys.stderr)
            return 2
        steps.append(f"fixtures: {len(video_csvs)} video csv, {len(comment_csvs)} comment csv")
    else:
        script = find_collector(args.collector)
        if not script:
            print("ERROR: tiktok-collector not found. Install it, or use --fixtures.", file=sys.stderr)
            return 2
        if not bash_binary():
            print("ERROR: bash not found. Use WSL/Git Bash, or --fixtures.", file=sys.stderr)
            return 2
        page, param = scrape_page(args.source)
        print(f"[1/4] scrape {args.source}: {args.query} x {args.count}", file=sys.stderr)
        try:
            result = run_scrape(script, page, param, args.query, args.count)
        except Exception as exc:
            print(f"ERROR: {exc}", file=sys.stderr)
            print("Check: extension installed, monsterget.com + tiktok.com logged in, "
                  "scraper window visible. Or run with --fixtures.", file=sys.stderr)
            return 2
        video_csvs = [result["csv"]]
        comment_csvs = []
        steps.append(f"videos: {result.get('rowCount')} rows -> {result['csv']}")

    print("[2/4] decode pass 1" if not args.fixtures else "[1/2] decode pass 1", file=sys.stderr)
    summary = decode(video_csvs, comment_csvs, args, out)

    if not args.fixtures and not args.skip_comments and args.comments_top > 0:
        script = find_collector(args.collector)
        urls = winners_from_brief(out / "strategy-brief.json", args.comments_top)
        got = []
        for i, url in enumerate(urls, 1):
            print(f"[3/4] comments {i}/{len(urls)}: {url}", file=sys.stderr)
            try:
                res = run_scrape(script, "/tiktok-comments", "value", url, args.comments_count)
                got.append(res["csv"])
                steps.append(f"comments: {res.get('rowCount')} rows")
            except Exception as exc:  # keep going; comments are optional
                print(f"  skipped: {exc}", file=sys.stderr)
        if got:
            comment_csvs = got
            print("[4/4] decode pass 2" if not args.fixtures else "[2/2] decode with comments", file=sys.stderr)
            summary = decode(video_csvs, comment_csvs, args, out)
    elif args.fixtures:
        print("[2/2] decode with comments", file=sys.stderr)
    else:
        print("[3/4] comments skipped", file=sys.stderr)
        print("[4/4] done", file=sys.stderr)

    manifest = {
        "ok": True,
        "query": args.query,
        "source": args.source,
        "steps": steps,
        "outputs": {
            "brief": str(out / "strategy-brief.json"),
            "report": str(out / "brief.md"),
            "manifest": str(out / "manifest.json"),
        },
        "summary": summary,
    }
    (out / "e2e.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), "utf-8")
    print(json.dumps(manifest, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
