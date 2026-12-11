"""Heuristic hook / format classification for TikTok videos.

The collector returns titles, covers, sounds and comments — not transcripts of
the spoken line. Everything here is therefore an *inference* from the text the
collector does return, and the output carries ``confidence: inferred``. We never
pretend to have heard the video.

Formulas follow the 10-shape taxonomy in sergebulaev/tiktok-skills
(references/hook-formulas.md, MIT). Names and goals are kept compatible so a
downstream writer skill can map a brief straight onto its own formula table.
"""
from __future__ import annotations

import re

FORMULAS: dict[str, dict] = {
    "T1": {
        "name_zh": "冷开场结果", "name_en": "Cold-Open Result", "goal": "completion",
        "why_zh": "先给成品结果，再承诺过程，观众为了看“怎么做”留下来。",
        "spoken_zh": "我试了 [次数] 次、花了 [时间].. 这个才是成的那个。",
        "screen_zh": "[结果] 只要 [时间]",
        "visual_zh": "第一帧就是成品，不要 logo、不要问候。",
    },
    "T2": {
        "name_zh": "模式打断", "name_en": "Pattern Interrupt", "goal": "completion",
        "why_zh": "第一秒打破预期，把滑动的手指停下来。",
        "spoken_zh": "别再 [常见做法] 了.. 你一直做反了。",
        "screen_zh": "你 [做法] 的方式是错的",
        "visual_zh": "一个和垂类不搭的动作或物体，再切回你。",
    },
    "T3": {
        "name_zh": "具体数字揭示", "name_en": "Specific-Number Reveal", "goal": "saves",
        "why_zh": "一个精确到“怪”的数字最容易被收藏，也最像真的。",
        "spoken_zh": "[异常精确的数字] [在量什么].. 大多数人会猜错。",
        "screen_zh": "[数字] [单位]",
        "visual_zh": "数字占满第一帧，紧接着给证据。",
    },
    "T4": {
        "name_zh": "开放问题", "name_en": "Open Loop Question", "goal": "comments",
        "why_zh": "把视频要回答的问题直接问出来，评论区会先猜。",
        "spoken_zh": "为什么 [反直觉的事] 会这样？我替你试过了。",
        "screen_zh": "为什么 [反直觉的事]？",
        "visual_zh": "你在提问的那一刻，手停在半空。",
    },
    "T5": {
        "name_zh": "精准共鸣", "name_en": "Relatable Call-Out", "goal": "shares",
        "why_zh": "点名一个足够具体的共同经历，观众会想起一个人并转发。",
        "spoken_zh": "如果你也 [非常具体的行为].. 这条就是说你的。",
        "screen_zh": "POV: 你 [具体瞬间]",
        "visual_zh": "第一帧直接重演那个瞬间。",
    },
    "T6": {
        "name_zh": "无缓冲断言", "name_en": "Bold Claim, No Hedge", "goal": "comments",
        "why_zh": "不加“我觉得”“可能”，评论区会来争论，争论就是流量。",
        "spoken_zh": "[反主流、你愿意当面辩护的断言]。",
        "screen_zh": "[断言，4–7 个词]",
        "visual_zh": "正面、静止、不剪辑，表示你是认真的。",
    },
    "T7": {
        "name_zh": "清单承诺", "name_en": "Listicle Promise", "goal": "saves",
        "why_zh": "先承诺编号，观众为了第 3 条会看到最后，且值得收藏。",
        "spoken_zh": "[N] 个 [东西]，能 [具体收益]。第 [X] 个连我都意外。",
        "screen_zh": "[N] 个 [东西]（先收藏）",
        "visual_zh": "第一秒起，角落就挂 1/[N] 计数器。",
    },
    "T8": {
        "name_zh": "故事中段切入", "name_en": "Story In Medias Res", "goal": "completion",
        "why_zh": "直接从最紧张的一刻开始，省掉被划走的铺垫。",
        "spoken_zh": "当时我 [最糟的时刻]，然后 [升级]。",
        "screen_zh": "差一点就 [灾难]",
        "visual_zh": "先给最有戏剧性的画面，再倒回。",
    },
    "T9": {
        "name_zh": "教程冷启动", "name_en": "Tutorial Cold Start", "goal": "saves",
        "why_zh": "没有开场白，第一秒直接第一步，同时预览结果。",
        "spoken_zh": "[时间] 内做出 [具体结果]，第一步，现在。",
        "screen_zh": "如何 [结果]（先收藏）",
        "visual_zh": "1 秒结果闪现，直接切第一步。",
    },
    "T10": {
        "name_zh": "蹭热点加转折", "name_en": "Trend-Ride With A Twist", "goal": "shares",
        "why_zh": "熟悉的音频带来现成流量，转折让它变成你的。",
        "spoken_zh": "[热点原句]，但换成 [你的垂类]。",
        "screen_zh": "[热点预期文案].. 除了 [你的转折]",
        "visual_zh": "先复刻可识别的热点节拍，再给转折。",
    },
}

_RULES: list[tuple[str, float, re.Pattern]] = [
    ("T3", 3.0, re.compile(
        r"(?:\d+\s*[.．]\s*\d+|"
        r"\d{2,}\s*(?:分钟|小时|天|次|块|刀|美元|%|x|倍|万|"
        r"\b(?:minutes?|mins?|hours?|hrs?|seconds?|secs?|days?|weeks?|dollars?|bucks|k|m)\b))",
        re.I)),
    ("T4", 3.2, re.compile(r"[?？]|为什么|为啥|怎么|如何|哪个|能不能|可以吗|有没有|why |what |how |which ", re.I)),
    ("T9", 3.6, re.compile(r"教你|如何|怎么做|步骤|教程|手把手|how to|step \d|tutorial|guide", re.I)),
    ("T7", 3.0, re.compile(r"\b\d{1,2}\s*(?:个|种|件|招|步|ways|things|tips|tricks|mistakes)\b|第\s*\d\s*[个条步]|\b\d{1,2}\s*(?:个|种|件|招|步)", re.I)),
    ("T2", 3.0, re.compile(r"别再|不要再|错了|误区|做反|停一下|stop |backwards|mistake|wrong way", re.I)),
    ("T5", 3.0, re.compile(r"\bpov\b|如果你也|你是不是|有没有人|when you|if you (?:also|ever|still|keep|bought|spent|reheat|watch)|that one friend", re.I)),
    ("T6", 3.0, re.compile(r"一定|根本|千万别|没人告诉你|说实话|不推荐|not the problem|unpopular opinion|hot take|nobody tells|overrated|underrated", re.I)),
    ("T1", 2.0, re.compile(r"终于|结果|做到了|我试了|took me|i tried|after \d+|finally|it worked", re.I)),
    ("T8", 2.0, re.compile(r"那天|当时|差点|storytime|so i |almost |worst moment", re.I)),
    ("T10", 2.0, re.compile(r"跟拍|挑战|同款|这个音乐|配上|trend|sound|challenge|twist", re.I)),
]

_FORMAT_RULES: list[tuple[str, re.Pattern]] = [
    ("tutorial", re.compile(r"教你|如何|步骤|教程|how to|tutorial|step \d", re.I)),
    ("listicle", re.compile(r"\b\d{1,2}\s*(?:个|种|件|招|步|ways|things|tips)\b|第\s*\d", re.I)),
    ("story", re.compile(r"那天|当时|差点|storytime|so i |almost", re.I)),
    ("skit", re.compile(r"剧情|演绎|skit|pov|短剧", re.I)),
    ("reaction", re.compile(r"反应|reaction|看了|回应|reply", re.I)),
]


def _text(video: dict) -> str:
    # Hashtags are metadata, not hook copy. Including them made every
    # #tutorial video look like a T9, so they stay out of the classifier.
    parts = [video.get("title") or "", video.get("transcript") or ""]
    return " ".join(p for p in parts if p).strip()


_EN: dict[str, dict] = {
    "T1": {"spoken": "it took me [number] tries and [time].. this is the one that worked.",
           "screen": "[result] in [time]",
           "visual": "the finished result in frame one. no logo, no greeting.",
           "why": "show the payoff first, then promise the how, so viewers stay for the method."},
    "T2": {"spoken": "stop [common thing].. you are doing it backwards.",
           "screen": "you are doing [thing] wrong",
           "visual": "an unexpected motion or object, then snap back to you.",
           "why": "breaking the expected frame in second one stops the thumb."},
    "T3": {"spoken": "[odd-precision number] [what it measures].. most people guess way off.",
           "screen": "[number] [unit]",
           "visual": "the number big in frame one, then the proof.",
           "why": "one precise, odd number is the most save-worthy unit on TikTok."},
    "T4": {"spoken": "why does [surprising thing] happen? i tested it so you do not have to.",
           "screen": "why does [surprising thing] happen?",
           "visual": "you mid-gesture, caught at the question.",
           "why": "a named question opens a loop and invites guesses in the comments."},
    "T5": {"spoken": "if you [very specific behavior].. this video is calling you out.",
           "screen": "POV: you [specific moment]",
           "visual": "a re-enactment of the exact moment, first frame.",
           "why": "recognition is instant and shareable; specificity is the whole trick."},
    "T6": {"spoken": "[flat contrarian claim, no hedge].",
           "screen": "[the claim, 4 to 7 words]",
           "visual": "you straight to camera, still, holding the frame.",
           "why": "a confident claim invites the argument, and the argument is reach."},
    "T7": {"spoken": "[N] [things] that [specific payoff]. number [X] surprised even me.",
           "screen": "[N] [things] for [payoff]",
           "visual": "the 1/[N] counter in the corner from the first second.",
           "why": "a numbered promise is heavy save-bait and pulls viewers to the end."},
    "T8": {"spoken": "so i am [worst moment of the story], and then [raise the stakes].",
           "screen": "this almost [disaster]",
           "visual": "the most dramatic frame first, then rewind.",
           "why": "starting at the tension skips the warm-up the scroll punishes."},
    "T9": {"spoken": "here is how to [specific result] in [timeframe]. step one, right now.",
           "screen": "how to [result] (save this)",
           "visual": "a 1-second flash of the result, then straight to step one.",
           "why": "a no-intro tutorial with the result previewed is the most-saved format."},
    "T10": {"spoken": "[the trend's setup line], but for [your niche].",
           "screen": "[expected trend text].. except [your twist]",
           "visual": "the recognizable trend beat, then the twist.",
           "why": "the sound carries reach; the twist makes it yours and shareable."},
}


def classify(video: dict) -> dict:
    """Return the best-matching hook formula plus the signals behind it."""
    text = _text(video)
    if not text:
        return {"formula": "unknown", "score": 0.0, "confidence": "low", "signals": []}

    scored: list[tuple[str, float]] = []
    for formula, weight, pattern in _RULES:
        hits = pattern.findall(text)
        if hits:
            # repeated evidence is capped so one keyword cannot dominate
            scored.append((formula, weight + min(len(hits) - 1, 2) * 0.5))
    if not scored:
        return {"formula": "unknown", "score": 0.0, "confidence": "low", "signals": []}

    scored.sort(key=lambda x: (-x[1], x[0]))
    best, score = scored[0]
    runner_up = scored[1][1] if len(scored) > 1 else 0.0
    margin = score - runner_up
    if score >= 4.0 and margin >= 1.0:
        confidence = "medium"
    elif score >= 2.0:
        confidence = "low"
    else:
        confidence = "low"
    if video.get("transcript"):
        confidence = {"low": "medium", "medium": "medium"}.get(confidence, confidence)

    return {
        "formula": best,
        "score": round(score, 2),
        "confidence": confidence,
        "signals": [f for f, _ in scored[:3]],
    }


def classify_format(video: dict) -> str:
    text = _text(video)
    for name, pattern in _FORMAT_RULES:
        if pattern.search(text):
            return name
    return "talking_head" if video.get("author") else "unknown"


def formula_card(formula: str, top_video: dict | None, lang: str = "zh") -> dict:
    spec = FORMULAS.get(formula)
    if not spec:
        return {}
    if lang == "en":
        card = {
            "formula": formula,
            "name": spec["name_en"],
            "goal": spec["goal"],
            "spoken": _EN[formula]["spoken"],
            "on_screen": _EN[formula]["screen"],
            "visual": _EN[formula]["visual"],
            "why": _EN[formula]["why"],
        }
    else:
        card = {
            "formula": formula,
            "name": spec["name_zh"],
            "goal": spec["goal"],
            "spoken": spec["spoken_zh"],
            "on_screen": spec["screen_zh"],
            "visual": spec["visual_zh"],
            "why": spec["why_zh"],
        }
    card["evidence_url"] = (top_video or {}).get("url", "")
    card["evidence_outlier"] = (top_video or {}).get("outlier_score")
    return card


_FILL_IN_ZH = {
    "T3": ["一个你能在画面里证明的真实数字", "这个数字背后的证据画面"],
    "T9": ["一个真实、可复现的结果", "从头到尾的步骤"],
    "T5": ["一个足够具体、只有同频人才懂的行为", "第一帧就能重演的场景"],
    "T4": ["一个真实被问到的问题", "你亲自测过的答案"],
}
_FILL_IN_EN = {
    "T3": ["a real number you can prove on screen", "the evidence shot behind it"],
    "T9": ["a real result you can reproduce", "the steps from start to finish"],
    "T5": ["a specific behavior only your niche recognises", "the moment you can re-enact in frame one"],
    "T4": ["a question people actually ask", "an answer you tested yourself"],
}


def variants(cards: list[dict], topic: str, questions: list[dict], lang: str = "zh") -> list[dict]:
    """Two filmable hook variants built on the winning formulas.

    Slots stay as [brackets] on purpose: the decoder never invents a number or a
    result. The user (or the writer skill) fills them with something true.
    """
    out: list[dict] = []
    fill = _FILL_IN_EN if lang == "en" else _FILL_IN_ZH
    default_fill = ["a real result", "evidence in frame one"] if lang == "en" else ["一个真实结果", "第一帧能看到的证据"]
    for idx, card in enumerate(cards[:2]):
        q = (questions[idx]["text"] if idx < len(questions) else "").strip()
        formula = card.get("formula", "")
        if lang == "en":
            angle = f'answer the question viewers keep asking: "{q}"' if q else f"one concrete {topic} win"
            spoken = card.get("spoken", "").replace("[specific result]", f"[{topic} result]")
        else:
            angle = f'回答评论区反复问的：「{q}」' if q else f"一个具体的 {topic} 结果"
            spoken = card.get("spoken", "").replace("[具体结果]", f"[{topic} 结果]")
        out.append({
            "id": f"variant_{chr(65 + idx)}",
            "based_on": formula,
            "spoken": spoken,
            "on_screen": card.get("on_screen", ""),
            "visual": card.get("visual", ""),
            "angle": angle,
            "fill_in": fill.get(formula, default_fill),
        })
    return out
