"""Speech-to-text adapters: faster-whisper and FunASR (SenseVoice / Paraformer).

Optional dependencies — every import is guarded so the CLI still runs without
them and can print an actionable hint instead of a traceback.
"""
from __future__ import annotations

import logging
import os
import warnings
from pathlib import Path

from blocks import Block, strip_tags


def _quiet() -> None:
    """Keep model-download chatter out of the CLI output."""
    if os.environ.get("MEDIA_TEXT_VERBOSE"):
        return
    os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")
    os.environ.setdefault("HF_HUB_DISABLE_PROGRESS_BARS", "1")
    os.environ.setdefault("HF_HUB_DISABLE_TELEMETRY", "1")
    os.environ.setdefault("TRANSFORMERS_VERBOSITY", "error")
    logging.getLogger("huggingface_hub").setLevel(logging.ERROR)
    logging.getLogger("faster_whisper").setLevel(logging.WARNING)
    warnings.filterwarnings("ignore", module="huggingface_hub")
    warnings.filterwarnings("ignore", message=".*symlink.*")


_quiet()

SENSEVOICE = "iic/SenseVoiceSmall"
PARAFORMER_ZH = "paraformer-zh"

LANG_ALIASES = {
    "zh-cn": "zh",
    "zh-hans": "zh",
    "zh-tw": "zh",
    "cn": "zh",
    "yue": "yue",
    "cantonese": "yue",
}


def normalize_lang(lang: str | None) -> str | None:
    if not lang or lang == "auto":
        return None
    return LANG_ALIASES.get(lang.lower(), lang.lower())


def engines() -> dict[str, bool]:
    from importlib.util import find_spec

    return {
        "faster-whisper": find_spec("faster_whisper") is not None,
        "funasr": find_spec("funasr") is not None,
    }


def resolve(asr: str, lang: str | None) -> str:
    """Decide which engine actually runs, or raise with an install hint."""
    have = engines()
    lang = normalize_lang(lang)

    if asr == "auto":
        # Chinese/Cantonese accuracy is materially better on FunASR, but
        # faster-whisper is far more likely to be installed.
        if lang in ("zh", "yue") and have["funasr"]:
            return "sensevoice"
        if have["faster-whisper"]:
            return "faster-whisper"
        if have["funasr"]:
            return "sensevoice"
        raise RuntimeError(
            "asr_engine_missing: install one of\n"
            "  - pip install faster-whisper        (multilingual, has timestamps)\n"
            "  - pip install funasr                (Chinese/Cantonese, smaller models)"
        )

    if asr in ("faster-whisper", "whisper"):
        if not have["faster-whisper"]:
            raise RuntimeError("asr_engine_missing: pip install faster-whisper")
        return "faster-whisper"
    if asr in ("sensevoice", "paraformer", "funasr"):
        if not have["funasr"]:
            raise RuntimeError("asr_engine_missing: pip install funasr")
        return "paraformer" if asr == "paraformer" else "sensevoice"
    raise RuntimeError(f"asr_engine_unsupported: {asr}")


def transcribe(
    wav: str | Path,
    engine: str,
    lang: str | None = None,
    model: str | None = None,
) -> tuple[list[Block], dict]:
    lang = normalize_lang(lang)
    if engine == "faster-whisper":
        return _faster_whisper(wav, lang, model or "small")
    return _funasr(wav, lang, model or (PARAFORMER_ZH if engine == "paraformer" else SENSEVOICE))


# --------------------------------------------------------------------------- #
def _faster_whisper(wav, lang, model_size) -> tuple[list[Block], dict]:
    from faster_whisper import WhisperModel

    model = WhisperModel(model_size, device="cpu", compute_type="int8")
    segments, info = model.transcribe(
        str(wav),
        language=lang,
        vad_filter=True,
        beam_size=5,
        condition_on_previous_text=False,
    )
    blocks: list[Block] = []
    for seg in segments:
        text = (seg.text or "").strip()
        if not text:
            continue
        conf = None
        logprob = getattr(seg, "avg_logprob", None)
        if isinstance(logprob, (int, float)):
            # avg_logprob is a log-probability; map it into a 0..1 confidence.
            conf = max(0.0, min(1.0, 1.0 + float(logprob) / 5.0))
        blocks.append(
            Block(
                text=text,
                start=float(seg.start),
                end=float(seg.end),
                conf=conf,
                source="asr",
            )
        )
    meta = {
        "language": getattr(info, "language", lang),
        "language_probability": round(float(getattr(info, "language_probability", 0.0) or 0.0), 4),
        "timestamps": True,
        "model": f"faster-whisper:{model_size}",
    }
    return blocks, meta


def _funasr(wav, lang, model_id) -> tuple[list[Block], dict]:
    from funasr import AutoModel
    from funasr.utils.postprocess_utils import rich_transcription_postprocess

    model = AutoModel(
        model=model_id,
        vad_model="fsmn-vad",
        vad_kwargs={"max_single_segment_time": 30000},
        device="cpu",
        disable_update=True,
    )
    kwargs: dict = {
        "input": str(wav),
        "batch_size_s": 60,
        "use_itn": True,
    }
    if lang:
        kwargs["language"] = lang
    if "paraformer" in model_id:
        kwargs["sentence_timestamp"] = True

    result = model.generate(**kwargs)
    item = (result or [{}])[0] or {}
    blocks: list[Block] = []
    meta: dict = {"model": model_id, "timestamps": False}

    sentences = item.get("sentence_info") or []
    if sentences:
        meta["timestamps"] = True
        for s in sentences:
            raw = s.get("text") or ""
            text = strip_tags(_safe_rich(raw, rich_transcription_postprocess))
            if not text:
                continue
            start = s.get("start")
            end = s.get("end")
            blocks.append(
                Block(
                    text=text,
                    start=float(start) / 1000.0 if isinstance(start, (int, float)) else None,
                    end=float(end) / 1000.0 if isinstance(end, (int, float)) else None,
                    source="asr",
                )
            )
    else:
        raw = item.get("text") or ""
        text = strip_tags(_safe_rich(raw, rich_transcription_postprocess))
        if text:
            blocks.append(Block(text=text, source="asr"))

    return blocks, meta


def _safe_rich(raw: str, postprocess) -> str:
    try:
        return postprocess(raw)
    except Exception:
        return strip_tags(raw)
