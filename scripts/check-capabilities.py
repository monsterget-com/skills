#!/usr/bin/env python3
"""Keep the user-facing capability table honest.

`docs/zh/capabilities.md` is the page a user reads when they ask "what can you
grab?". It must list exactly the scrapers this repo ships, with the same per
platform counts as the install manifest. This check fails if the two drift apart.

Usage:  python scripts/check-capabilities.py
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / "docs" / "zh" / "capabilities.md"
INDEX = ROOT / "skills" / "index.json"

# heading fragment -> manifest skill whose `types` count it must match
SECTIONS = {
    "TikTok": "tiktok-collector",
    "X / Twitter": "x-collector",
    "LinkedIn": "linkedin-collector",
    "Upwork": "upwork-collector",
    "App Store / Google Play": "app-reviews-collector",
}


def main() -> int:
    errors: list[str] = []
    if not DOC.exists():
        print(f"missing {DOC.relative_to(ROOT)}", file=sys.stderr)
        return 1
    text = DOC.read_text(encoding="utf-8")
    manifest = json.loads(INDEX.read_text(encoding="utf-8"))
    types = {s["name"]: s.get("types") for s in manifest["skills"] if s.get("types")}

    parts = re.split(r"^## ", text, flags=re.M)[1:]
    found: dict[str, int] = {}
    for part in parts:
        title = part.split("\n", 1)[0].strip()
        for label in SECTIONS:
            if title.startswith(label):
                rows = [
                    line for line in part.splitlines()
                    if line.startswith("|")
                    and "---" not in line
                    and "你给什么" not in line
                ]
                found[label] = len(rows)

    total_expected = sum(v for v in types.values())
    for label, skill in SECTIONS.items():
        want = types.get(skill)
        got = found.get(label)
        if want is None:
            errors.append(f"manifest has no types count for {skill}")
        elif got is None:
            errors.append(f"capabilities.md has no '## {label}' section")
        elif got != want:
            errors.append(f"{label}: {got} rows in capabilities.md, {want} types in {skill}")

    total_rows = sum(found.values())
    if total_rows != total_expected:
        errors.append(f"total rows {total_rows} != {total_expected} shipped scrapers")

    if "拿不到的东西" not in text:
        errors.append("capabilities.md lost the 'what we cannot get' section")

    if errors:
        print("Capability check failed:")
        for e in errors:
            print(f"- {e}")
        return 1

    print(f"Capabilities match the manifest: {total_rows} scrapers across "
          f"{len(found)} platforms.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
