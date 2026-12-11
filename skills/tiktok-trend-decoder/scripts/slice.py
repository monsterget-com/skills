#!/usr/bin/env python3
"""Emit the slice of strategy-brief.json a writer skill needs.

The decoder owns this reader so the three writer skills stay thin and cannot
drift from the contract.

Usage:
  python3 scripts/slice.py --brief runs/x/strategy-brief.json --for hook
  python3 scripts/slice.py --brief runs/x/strategy-brief.json --for planner --top 7
  python3 scripts/slice.py --brief runs/x/strategy-brief.json --for caption
  python3 scripts/slice.py --brief runs/x/strategy-brief.json --check

Exit 2 with a readable reason when the brief is missing or incomplete.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

REQUIRED = ["brief_version", "niche", "winners", "patterns", "audience", "action", "guardrails"]


def find_brief(explicit: str) -> Path | None:
    if explicit:
        p = Path(explicit).expanduser()
        return p if p.exists() else None
    roots = [Path.cwd(), Path(__file__).resolve().parents[1], Path(__file__).resolve().parents[3]]
    for root in roots:
        runs = root / "runs"
        if runs.is_dir():
            hits = sorted(runs.glob("*/strategy-brief.json"), key=lambda p: p.stat().st_mtime, reverse=True)
            if hits:
                return hits[0]
    return None


def validate(brief: dict) -> list[str]:
    errors = [f"missing field: {k}" for k in REQUIRED if k not in brief]
    if not errors:
        if brief.get("brief_version") != "1.0":
            errors.append(f"unsupported brief_version: {brief.get('brief_version')}")
        if not brief["winners"]:
            errors.append("winners is empty")
        if not brief["niche"].get("query"):
            errors.append("niche.query is empty")
    return errors


def _winners(brief: dict, top: int, slim: bool = False) -> list[dict]:
    out = []
    for w in brief["winners"][:top]:
        row = {
            "rank": w["rank"], "url": w["url"], "title": w.get("title", ""),
            "author": w.get("author", ""), "plays": w.get("plays"),
            "outlier_score": w.get("outlier_score"),
            "duration_sec": w.get("duration_sec"),
            "format": w.get("format"),
            "hook_formula": w["hook"]["formula"],
            "hook_name": w["hook"]["name"],
            "sound": w.get("sound"),
        }
        if not slim:
            row["engagement_rate"] = w.get("engagement_rate")
            row["follower_band"] = w.get("follower_band")
        out.append(row)
    return out


def slice_for(brief: dict, consumer: str, top: int) -> dict:
    niche = brief["niche"]
    base = {
        "brief_version": brief["brief_version"],
        "run_id": brief.get("run_id", ""),
        "niche": niche,
        "confidence": brief["confidence"],
        "guardrails": brief["guardrails"],
    }
    if consumer == "hook":
        base["formulas"] = brief["action"]["formula_cards"]
        base["formula_ranking"] = brief["patterns"]["hook_formulas"][:5]
        base["winners"] = _winners(brief, top)
        base["questions"] = brief["audience"]["questions"]
        base["objections"] = brief["audience"]["objections"]
        base["variants"] = brief["action"]["variants"]
        base["pitfall"] = brief["action"]["pitfall"]
    elif consumer == "planner":
        base["patterns"] = brief["patterns"]
        base["winners"] = _winners(brief, top, slim=True)
        base["questions"] = brief["audience"]["questions"]
        base["pitfall"] = brief["action"]["pitfall"]
    elif consumer == "caption":
        base["winners"] = _winners(brief, top, slim=True)
        base["vocabulary"] = brief["audience"]["vocabulary"]
        base["objections"] = brief["audience"]["objections"]
        base["pitfall"] = brief["action"]["pitfall"]
    else:
        raise SystemExit(f"unknown consumer: {consumer}")
    return base


def main() -> int:
    ap = argparse.ArgumentParser(description="Slice strategy-brief.json for a writer skill.")
    ap.add_argument("--brief", default="")
    ap.add_argument("--for", dest="consumer", default="hook", choices=["hook", "planner", "caption"])
    ap.add_argument("--top", type=int, default=5)
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()

    path = find_brief(args.brief)
    if not path:
        print("ERROR: no strategy-brief.json found. Run tiktok-trend-decoder first, "
              "or pass --brief.", file=sys.stderr)
        return 2
    try:
        brief = json.loads(path.read_text("utf-8"))
    except json.JSONDecodeError as exc:
        print(f"ERROR: {path} is not valid JSON: {exc}", file=sys.stderr)
        return 2

    errors = validate(brief)
    if errors:
        print("ERROR: invalid brief:\n- " + "\n- ".join(errors), file=sys.stderr)
        return 2
    if args.check:
        print(json.dumps({"ok": True, "brief": str(path), "winners": len(brief["winners"])}, ensure_ascii=False))
        return 0

    payload = slice_for(brief, args.consumer, max(1, args.top))
    payload["source_brief"] = str(path)
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
