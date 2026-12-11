#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Run the MonsterGet agent-API matrix through the skill protocol.

This mirrors what the bash skills do (tiktok-collector / x-collector /
linkedin-collector / app-reviews-collector):

  1. GET  /api/agent/generate-task-id
  2. open   {page}?auto=1&agentTaskId=...&{param}=...&count=N
  3. poll   /api/agent/delivery/task/{id}/status
  4. GET    /api/agent/delivery/task/{id}/data   -> CSV

The browser page (user's logged-in debug Edge + MonsterGet extension) does the
actual scrape; this script only orchestrates and validates the delivered CSV
against tests/ai_pack_matrix.json.

Usage:
  <getall>/.venv/Scripts/python.exe scripts/run_agent_matrix.py \
      --repo F:/project/02claude/getall \
      --out runs/agent-matrix-20261209_1200 \
      --gap 8 --only tiktok_tag,x_search_user
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

BASE_URL = "https://monsterget.com"


def http_json(url: str, timeout: int = 20):
    with urllib.request.urlopen(url, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def http_download(url: str, out: Path, timeout: int = 120) -> int:
    out.parent.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(url, timeout=timeout) as r, out.open("wb") as f:
        data = r.read()
        f.write(data)
        return len(data)


def build_options(cfg: dict) -> dict:
    """Map matrix extra_inputs (form selectors) to agent-API option names."""
    mapping = {
        "#maxRepliesInput": "max_replies",
        "#fromPageInput": "page",
        "#toPageInput": "pages",
        "#sortSelect": "sort",
        "#feedSelect": "feed",
        "#includeRepliesInput": "include_replies",
        "#languagesInput": "languages",
        "#countriesInput": "countries",
    }
    opts = {}
    for item in (cfg.get("input") or {}).get("extra_inputs") or []:
        name = mapping.get(item.get("selector") or "")
        if name:
            opts[name] = item.get("value")
    return opts


def pick_count(cfg: dict, spec: dict) -> int:
    inp = cfg.get("input") or {}
    raw = cfg.get("smoke_count")
    if raw is None:
        raw = inp.get("count")
    if raw is None:
        raw = cfg.get("smoke_count") or (spec.get("count") or {}).get("default") or 20
    try:
        n = int(raw)
    except Exception:
        n = int((spec.get("count") or {}).get("default") or 20)
    cmin = int((spec.get("count") or {}).get("min") or 1)
    cmax = int((spec.get("count") or {}).get("max") or 100000)
    return max(cmin, min(n, cmax))


def build_url(spec: dict, cfg: dict, task_id: str, extra_options: dict | None = None) -> str:
    inp = cfg.get("input") or {}
    param = spec.get("param") or ""
    value = inp.get("value")
    count = pick_count(cfg, spec)
    q = [("auto", "1"), ("agentTaskId", task_id)]
    if param and value is not None and str(value) != "":
        q.append((param, str(value)))
    q.append(("count", str(count)))
    opts = build_options(cfg)
    if extra_options:
        opts.update(extra_options)
    for k, v in opts.items():
        if v is not None and str(v) != "":
            q.append((k, str(v)))
    return BASE_URL + spec["page"] + "?" + urllib.parse.urlencode(q)


def read_csv_rows(path: Path) -> list[dict]:
    if not path.exists() or path.stat().st_size == 0:
        return []
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=r"F:\project\02claude\getall")
    ap.add_argument("--out", required=True)
    ap.add_argument("--matrix", default="")
    ap.add_argument("--only", default="")
    ap.add_argument("--gap", type=int, default=8)
    ap.add_argument("--timeout", type=int, default=600)
    ap.add_argument("--poll", type=int, default=5)
    ap.add_argument("--option", action="append", default=[],
                    help="extra key=value option for every task, repeatable (e.g. --option export_video=1)")
    ap.add_argument("--value", default="", help="override the matrix input value for every task")
    args = ap.parse_args()

    extra_options = {}
    for kv in args.option:
        if "=" in kv:
            k, v = kv.split("=", 1)
            extra_options[k.strip()] = v.strip()

    repo = Path(args.repo).resolve()
    sys.path.insert(0, str(repo / "tests" / "tools" / "ai_pack_e2e"))
    sys.path.insert(0, str(repo))
    import run_matrix as rm  # noqa: E402
    from scripts.cdp_helpers import ensure_cdp  # noqa: E402

    matrix_path = Path(args.matrix) if args.matrix else repo / "tests" / "ai_pack_matrix.json"
    matrix = json.loads(matrix_path.read_text(encoding="utf-8"))
    catalog = http_json(BASE_URL + "/api/agent/scrapers")["scrapers"]
    by_slug = {s.get("slug"): s for s in catalog}

    wanted = [x.strip() for x in args.only.split(",") if x.strip()]
    if not wanted:
        wanted = list(matrix)
    runnable = [s for s in wanted if s in matrix and s in by_slug]

    out_dir = Path(args.out)
    if not out_dir.is_absolute():
        out_dir = Path(__file__).resolve().parent.parent / out_dir
    out_dir.mkdir(parents=True, exist_ok=True)

    browser = ensure_cdp()
    ctx = browser.contexts[0]
    results = []

    for idx, slug in enumerate(runnable):
        cfg = matrix[slug]
        if args.value:
            cfg = json.loads(json.dumps(cfg))
            cfg.setdefault("input", {})["value"] = args.value
        spec = by_slug[slug]
        art = out_dir / slug
        art.mkdir(parents=True, exist_ok=True)
        t0 = time.time()
        notes = []
        status = "fail"
        rows_count = 0
        completeness = None
        dup = None
        tparse = None
        task_id = ""
        page = None
        try:
            task_id = http_json(BASE_URL + "/api/agent/generate-task-id", timeout=15)["taskId"]
            url = build_url(spec, cfg, task_id, extra_options)
            page = ctx.new_page()
            page.goto(url, wait_until="domcontentloaded", timeout=45000)
            (art / "scrape_url.txt").write_text(url, encoding="utf-8")

            deadline = time.time() + args.timeout
            final = {}
            while time.time() < deadline:
                try:
                    final = http_json(
                        BASE_URL + "/api/agent/delivery/task/" + task_id + "/status", timeout=15
                    )
                except Exception as exc:  # transient network
                    final = {"status": "not_found", "error": str(exc)[:120]}
                st = str(final.get("status") or "")
                if st in ("ready", "downloaded", "failed", "error"):
                    break
                time.sleep(args.poll)

            st = str(final.get("status") or "")
            (art / "status.json").write_text(
                json.dumps(final, ensure_ascii=False, indent=2), encoding="utf-8"
            )
            if st not in ("ready", "downloaded"):
                notes.append("agent status=" + (st or "timeout"))
                status = "skip" if st == "not_found" else "fail"
            else:
                filename = final.get("filename") or (slug + ".csv")
                try:
                    http_download(
                        BASE_URL + "/api/agent/delivery/task/" + task_id + "/data",
                        art / "task.csv",
                    )
                except Exception:
                    # 409 = already downloaded/tombstoned; retry once with a fresh task
                    raise
                rows = read_csv_rows(art / "task.csv")
                rows = rm.apply_delivery_transform(slug, rows, cfg)
                rows_count = len(rows)
                if not rows:
                    notes.append("delivered CSV had 0 rows (filename=" + filename + ")")
                    status = "fail"
                else:
                    val = rm.validate_data(rows, cfg, "smoke")
                    status = val["status"]
                    rows_count = val["rows"]
                    completeness = val.get("field_completeness")
                    dup = val.get("duplicate_rate")
                    tparse = val.get("time_parse_rate")
                    notes.extend(val.get("notes") or [])
        except Exception as exc:
            notes.append("runner error: " + type(exc).__name__ + ": " + str(exc)[:160])
            status = "fail"
        finally:
            try:
                if page is not None:
                    page.close()
            except Exception:
                pass
            elapsed = round(time.time() - t0, 1)

        res = {
            "slug": slug,
            "mode": "smoke",
            "status": status,
            "notes": notes,
            "rows": rows_count,
            "field_completeness": completeness,
            "duplicate_rate": dup,
            "time_parse_rate": tparse,
            "task_id": task_id,
            "artifacts": str(art),
            "elapsed_s": elapsed,
            "source": "skill-agent-api",
        }
        results.append(res)
        (art / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
        comp = f"{completeness:.0%}" if isinstance(completeness, (int, float)) else "-"
        print(f"[{idx + 1}/{len(runnable)}] {slug:24s} {status:5s} rows={rows_count:4d} fields={comp:>4s} {elapsed:6.1f}s")

        if idx + 1 < len(runnable):
            time.sleep(args.gap)

    summary = {
        "date": time.strftime("%Y-%m-%d %H:%M"),
        "mode": "smoke",
        "source": "skill-agent-api",
        "base_url": BASE_URL,
        "results": results,
    }
    (out_dir / "summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    counts = {k: sum(1 for r in results if r["status"] == k) for k in ("pass", "warn", "fail", "skip")}
    print("SUMMARY", counts)
    print("out:", out_dir)
    return 0 if counts["fail"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
