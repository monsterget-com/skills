"""Assemble the strategy brief (JSON contract) and its Markdown rendering."""
from __future__ import annotations

from datetime import datetime, timezone

from .hooks import FORMULAS, formula_card, variants
from . import metrics


def _compact(n, lang: str) -> str:
    if n is None:
        return "—"
    n = float(n)
    if lang == "en":
        if n >= 1_000_000:
            return f"{n / 1_000_000:.1f}M".replace(".0M", "M")
        if n >= 1_000:
            return f"{n / 1_000:.1f}K".replace(".0K", "K")
        return str(int(n))
    if n >= 100_000_000:
        return f"{n / 100_000_000:.1f}亿"
    if n >= 10_000:
        return f"{n / 10_000:.1f}万"
    return str(int(n))


def build(manifest: dict, videos: list[dict], comments: list[dict], anchor,
          conf: str, conf_reasons: list[str]) -> dict:
    lang = "en" if manifest["niche"].get("user_lang") == "en" else "zh"
    top_n = int(manifest["options"].get("top_n", 10))
    winners = metrics.rank(videos, top_n)
    hooks = metrics.hook_stats(videos)
    formats = metrics.format_stats(videos)
    lengths = metrics.length_stats(videos, winners)
    sounds = metrics.sound_stats(videos, anchor)
    audience = metrics.comment_stats(comments, limit=5)
    pitfall = metrics.pick_pitfall(videos, hooks, sounds, audience, lengths)

    cards = []
    for entry in hooks[:3]:
        evidence = next((w for w in winners if w["hook"]["formula"] == entry["key"]), None)
        card = formula_card(entry["key"], evidence, lang)
        if card:
            card["share"] = entry["share"]
            card["median_outlier"] = entry["median_outlier"]
            card["count"] = entry["count"]
            card["reliable"] = entry.get("reliable", False)
            cards.append(card)

    business = {
        "videos": len(videos),
        "comments": len(comments),
        "window_days": manifest["options"].get("window_days"),
        "deduped": manifest["sample"].get("duplicates_removed", 0),
        "excluded_ads": manifest["sample"].get("ads_removed", 0),
        "excluded_empty": manifest["sample"].get("unusable_removed", 0),
        "window_removed": manifest["sample"].get("window_removed", 0),
        "tier": manifest["options"].get("tier", "standard"),
    }

    return {
        "brief_version": "1.0",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "run_id": manifest["run_id"],
        "skill": "monsterget-tiktok-trend-decoder",
        "skill_version": manifest.get("skill_version", "0.0.0"),
        "niche": manifest["niche"],
        "sample": business,
        "confidence": {"level": conf, "reasons": conf_reasons},
        "normalization": {
            "outlier": "plays / median(plays of the same follower band); band with <3 videos falls back to the global median",
            "engagement_rate": "(likes + comments + shares) / plays",
            "bands": {b: [lo, hi if hi != float("inf") else None] for b, lo, hi in metrics.BANDS},
            "window_reference": manifest["options"].get("window_reference", "now"),
        },
        "winners": [
            {
                "rank": i + 1,
                "url": w.get("url", ""),
                "author": w.get("author", ""),
                "followers": w.get("followers"),
                "follower_band": w.get("follower_band"),
                "plays": w.get("plays"),
                "likes": w.get("likes"),
                "comments": w.get("comments"),
                "shares": w.get("shares"),
                "saves": w.get("saves"),
                "posted_at": w["posted_at"].isoformat() if w.get("posted_at") else None,
                "duration_sec": w.get("duration"),
                "outlier_score": w.get("outlier_score"),
                "engagement_rate": w.get("engagement_rate"),
                "views_per_follower": w.get("views_per_follower"),
                "format": w.get("format"),
                "sound": w.get("sound") or None,
                "hook": {
                    "formula": w["hook"]["formula"],
                    "name": FORMULAS.get(w["hook"]["formula"], {}).get(
                        "name_en" if lang == "en" else "name_zh", "unknown"),
                    "goal": FORMULAS.get(w["hook"]["formula"], {}).get("goal", "unknown"),
                    "confidence": w["hook"]["confidence"],
                    "inferred": True,
                    "inferred_from": "title + transcript(if any)",
                    "signals": w["hook"]["signals"],
                },
                "title": w.get("title", "")[:180],
            }
            for i, w in enumerate(winners)
        ],
        "patterns": {
            "hook_formulas": hooks,
            "formats": formats,
            "lengths": lengths,
            "sounds": sounds,
        },
        "audience": audience,
        "action": {
            "formula_cards": cards,
            "variants": variants(cards, manifest["niche"].get("query", ""), audience["questions"], lang),
            "pitfall": pitfall,
        },
        "guardrails": {
            "copyright": "structure_only",
            "note": "Migrate the hook/format/structure, never the pixels or the verbatim script.",
            "no_invented_numbers": True,
            "approval_required": True,
        },
        "limitations": conf_reasons + [
            "钩子是从标题（以及可选的转录文本）推断的，不是语音转录；标注为 inferred。",
            "超额倍数只做同粉丝量级内的相对比较，不是因果。",
            "TikTok 数据有时效，超过 14 天请重跑。",
        ],
    }


def _fmt_pct(x: float) -> str:
    return f"{x * 100:.0f}%"


def render_markdown(brief: dict) -> str:
    lang = "en" if brief["niche"].get("user_lang") == "en" else "zh"
    q = brief["niche"].get("query", "")
    s = brief["sample"]
    hooks = brief["patterns"]["hook_formulas"]
    cards = brief["action"]["formula_cards"]
    pitfall = brief["action"]["pitfall"]
    lengths = brief["patterns"]["lengths"]
    head = next((h for h in hooks if h.get("reliable")), hooks[0] if hooks else None)
    top_hook = head["key"] if head else "unknown"
    top_name = FORMULAS.get(top_hook, {}).get("name_en" if lang == "en" else "name_zh", top_hook)
    head_caveat = "" if (head and head.get("reliable")) else "（样本不足，先当假设）"
    second_name = ""
    if len(hooks) > 1:
        second_name = FORMULAS.get(hooks[1]["key"], {}).get("name_en" if lang == "en" else "name_zh", "")

    if lang == "en":
        return _render_en(brief, q, s, cards, pitfall, top_name, second_name)

    lines: list[str] = []
    lines.append(f"# TikTok 垂类爆款解码：{q or '未命名'}")
    lines.append("")
    verdict = f"过去 {s['window_days']} 天、{s['videos']} 条去重视频里，**{top_name}**{head_caveat} 是同粉丝量级下超额播放最高的钩子形状"
    if second_name:
        verdict += f"，**{second_name}** 次之"
    verdict += f"。最该先避开的是：{pitfall['text'].split('。')[0]}。"
    lines.append(f"**一句话**：{verdict}")
    lines.append("")
    lines.append("## 样本与口径")
    lines.append("")
    lines.append(f"- 视频 **{s['videos']}** 条 / 评论 **{s['comments']}** 条；窗口 {s['window_days']} 天")
    lines.append(f"- 去除重复 {s['deduped']} 条、无播放 {s['excluded_empty']} 条、广告 {s['excluded_ads']} 条、窗口外 {s.get('window_removed', 0)} 条")
    lines.append("- 归一化：同粉丝量级内 `播放 / 该量级中位数 = 超额倍数`，避免大号效应")
    reasons = "；".join(brief["confidence"]["reasons"]) or "样本量与时窗满足当前档位"
    lines.append(f"- 置信度：**{brief['confidence']['level']}**（{reasons}）")
    lines.append("")
    lines.append("## 1. 现在起量的钩子公式")
    lines.append("")
    lines.append("| 公式 | 名称 | 样本 | 占比 | 超额播放中位数 | 目标 | 证据 |")
    lines.append("|---|---|---:|---:|---:|---|---|")
    for h in hooks[:5]:
        name = FORMULAS.get(h["key"], {}).get("name_zh", h["key"])
        ev = next((w for w in brief["winners"] if w["hook"]["formula"] == h["key"]), {})
        url = ev.get("url", "")
        flag = "" if h.get("reliable") else " ⚠️"
        lines.append(f"| {h['key']} | {name}{flag} | {h['count']} | {_fmt_pct(h['share'])} | {h['median_outlier']}x | "
                     f"{FORMULAS.get(h['key'], {}).get('goal', '')} | {('[' + str(ev.get('outlier_score')) + 'x](' + url + ')') if url else '—'} |")
    if any(not h.get("reliable") for h in hooks[:3]):
        lines.append("")
        lines.append("> ⚠️ 带标记的公式样本 <3 条或占比 <5%，只能当假设去测，不要当结论复制。")
    lines.append("")
    for card in cards:
        lines.append(f"### 公式卡 {card['formula']} · {card['name']}")
        lines.append("")
        lines.append(f"- 口语钩子：`{card['spoken']}`")
        lines.append(f"- 屏幕文字：`{card['on_screen']}`")
        lines.append(f"- 开场画面：{card['visual']}")
        lines.append(f"- 为什么有效：{card['why']}")
        lines.append(f"- 数据：出现 {card['count']} 次，占 {_fmt_pct(card['share'])}，超额中位 {card['median_outlier']}x")
        lines.append("")
    lines.append(f"## 2. Top {len(brief['winners'])} 爆款（按超额倍数）")
    lines.append("")
    lines.append("| # | 播放 | 粉丝 | 超额 | 钩子 | 时长 | 作者 | 链接 |")
    lines.append("|---:|---:|---:|---:|---|---:|---|---|")
    for w in brief["winners"]:
        name = FORMULAS.get(w["hook"]["formula"], {}).get("name_zh", "—")
        dur = f"{w['duration_sec']}s" if w.get("duration_sec") else "—"
        link = f"[打开]({w['url']})" if w.get("url") else "—"
        lines.append(f"| {w['rank']} | {_compact(w['plays'], 'zh')} | {_compact(w['followers'], 'zh')} | "
                     f"{w['outlier_score']}x | {name} | {dur} | {w['author'] or '—'} | {link} |")
    lines.append("")
    lines.append("## 3. 两个可拍变体")
    lines.append("")
    for v in brief["action"]["variants"]:
        lines.append(f"### 变体 {v['id'].split('_')[-1]}（基于 {v['based_on']}）")
        lines.append("")
        lines.append(f"- 角度：{v['angle']}")
        lines.append(f"- 口语：`{v['spoken']}`")
        lines.append(f"- 屏幕：`{v['on_screen']}`")
        lines.append(f"- 画面：{v['visual']}")
        lines.append(f"- 必须自己填：{'、'.join(v['fill_in'])}")
        lines.append("")
    lines.append("## 4. 评论区在问什么")
    lines.append("")
    aud = brief["audience"]
    if aud.get("questions"):
        for x in aud["questions"][:5]:
            lines.append(f"- 「{x['text']}」（{x['likes']} 赞）")
    else:
        lines.append("- 本次没有采到评论，或评论里没有明显问题。补一轮评论抓取再看。")
    if aud.get("objections"):
        lines.append("")
        lines.append("**反复出现的质疑**：")
        for x in aud["objections"][:3]:
            lines.append(f"- 「{x['text']}」")
    lines.append("")
    lines.append("## 5. 避坑")
    lines.append("")
    lines.append(f"- {pitfall['text']}")
    if pitfall.get("evidence"):
        lines.append(f"- 证据：{pitfall['evidence']}")
    lines.append("")
    lines.append("## 6. 局限")
    lines.append("")
    for x in brief["limitations"]:
        lines.append(f"- {x}")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("**怎么用这份简报**：把 `strategy-brief.json` 交给写作 skill（钩子/脚本/文案），"
                 "它只读 `winners`、`patterns`、`audience`、`guardrails`，不要重新算数。")
    lines.append("")
    return "\n".join(lines)


def _render_en(brief: dict, q: str, s: dict, cards: list[dict], pitfall: dict,
               top_name: str, second_name: str) -> str:
    lines = [f"# TikTok niche decode: {q or 'untitled'}", ""]
    lines.append(f"**One line**: across {s['videos']} unique videos in the last {s['window_days']} days, "
                 f"**{top_name}** has the highest over-performance for its account size"
                 + (f", with **{second_name}** second" if second_name else "") + ".")
    lines.append("")
    lines.append("## Sample")
    lines.append("")
    lines.append(f"- {s['videos']} videos / {s['comments']} comments; window {s['window_days']} days")
    lines.append(f"- removed: {s['deduped']} duplicates, {s['excluded_empty']} no-play, {s['excluded_ads']} ads")
    lines.append(f"- confidence: **{brief['confidence']['level']}**")
    lines.append("")
    lines.append("## Hook formulas")
    lines.append("")
    lines.append("| Formula | Share | Median outlier | Goal |")
    lines.append("|---|---:|---:|---|")
    for h in brief["patterns"]["hook_formulas"][:5]:
        name = FORMULAS.get(h["key"], {}).get("name_en", h["key"])
        lines.append(f"| {name} | {_fmt_pct(h['share'])} | {h['median_outlier']}x | {FORMULAS.get(h['key'], {}).get('goal', '')} |")
    lines.append("")
    for c in cards:
        lines.append(f"### {c['formula']} · {c['name']}")
        lines.append(f"- Spoken: `{c['spoken']}`")
        lines.append(f"- On screen: `{c['on_screen']}`")
        lines.append(f"- Visual: {c['visual']}")
        lines.append("")
    lines.append("## Top winners")
    lines.append("")
    for w in brief["winners"]:
        lines.append(f"- {_compact(w['plays'], 'en')} plays · {w['outlier_score']}x · {w['hook']['formula']} · {w['url']}")
    lines.append("")
    lines.append("## Two filmable variants")
    lines.append("")
    for v in brief["action"]["variants"]:
        lines.append(f"- **{v['id']}** ({v['based_on']}): `{v['spoken']}` / `{v['on_screen']}`")
    lines.append("")
    lines.append(f"## Pitfall\n\n- {pitfall['text']}")
    lines.append("")
    return "\n".join(lines)
