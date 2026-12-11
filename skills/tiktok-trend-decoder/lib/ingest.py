"""Read and normalize MonsterGet TikTok collector CSVs.

The collector's headers are localized (zh/en) and can change between catalog
releases, so every field is resolved through an alias list instead of a fixed
column name. A job can also pass ``options.column_map`` to pin a header.
"""
from __future__ import annotations

import csv
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path

# ---------------------------------------------------------------------------
# header aliases (lowercase, stripped)
# ---------------------------------------------------------------------------

ALIASES: dict[str, list[str]] = {
    "url": ["url", "video_url", "video url", "share_url", "share_link", "video_link", "link",
            "视频链接", "作品链接", "链接", "视频地址"],
    "id": ["id", "video_id", "aweme_id", "item_id", "作品id", "视频id"],
    "title": ["title", "desc", "description", "caption", "text", "video_desc", "desc_text",
              "标题", "视频标题", "文案", "描述", "内容"],
    "author": ["author", "username", "user", "nickname", "handle", "unique_id",
               "作者", "用户名", "昵称", "博主", "达人"],
    "followers": ["followers", "follower_count", "fans", "fans_count", "author_fans",
                  "follower_num", "粉丝数", "粉丝量", "粉丝"],
    "plays": ["plays", "play_count", "play_num", "views", "view_count", "video_views",
              "播放量", "播放数", "播放"],
    "likes": ["likes", "like_count", "like_num", "digg_count", "digg",
              "点赞数", "点赞量", "点赞"],
    "comments": ["comments", "comment_count", "comment_num", "评论数", "评论量", "评论"],
    "shares": ["shares", "share_count", "share_num", "forward_count", "分享数", "分享量", "分享", "转发数"],
    "saves": ["saves", "save_count", "collect_count", "收藏数", "收藏量", "收藏"],
    "posted_at": ["posted_at", "create_time", "create_time_iso", "create_date", "publish_time",
                  "date", "published_at", "发布时间", "发布日期", "时间"],
    "duration": ["duration", "duration_sec", "video_duration", "时长", "视频时长", "秒数", "视频时长(秒)"],
    "sound": ["sound", "music", "music_name", "audio", "音乐", "背景音乐", "音乐名称", "原声"],
    "hashtags": ["hashtags", "tags", "tag", "标签", "话题", "话题标签"],
    "transcript": ["transcript", "subtitle", "captions", "转录", "字幕", "文案转录"],
    "is_ad": ["is_ad", "ad", "sponsored", "is_sponsored", "是否广告", "投流", "推广"],
}

COMMENT_ALIASES: dict[str, list[str]] = {
    "text": ["text", "content", "comment", "评论", "评论内容", "内容"],
    "likes": ["likes", "like_count", "digg_count", "点赞数", "点赞", "赞"],
    "date": ["date", "create_time", "time", "时间", "发布时间"],
    "video_url": ["video_url", "url", "视频链接", "作品链接", "来源链接"],
    "author": ["author", "username", "user", "用户", "用户名", "昵称"],
    "replies": ["replies", "reply_count", "回复数", "回复"],
}

TRUE_VALUES = {"1", "true", "yes", "y", "是", "广告", "投流", "sponsored"}

STOPWORDS = {
    # en
    "the", "and", "for", "you", "that", "this", "with", "have", "from", "your",
    "are", "was", "were", "but", "not", "all", "can", "just", "out", "get",
    "how", "why", "what", "when", "who", "will", "one", "too", "its", "it's",
    "they", "them", "then", "than", "into", "about", "like", "really", "very",
    "more", "most", "some", "any", "did", "does", "doing", "done", "been",
    # zh
    "这个", "那个", "就是", "真的", "可以", "什么", "怎么", "为什么", "我们",
    "你们", "他们", "一个", "没有", "不是", "还是", "但是", "所以", "因为",
    "如果", "已经", "现在", "自己", "感觉", "觉得", "知道", "时候", "东西",
}


def _norm(value) -> str:
    return str(value or "").strip().lower()


def _pick(row: dict, names: list[str]) -> object:
    """Return the first non-empty value matching one of the alias names."""
    lowered = {_norm(k): v for k, v in row.items() if k is not None}
    for name in names:
        if name in lowered and str(lowered[name] or "").strip() != "":
            return lowered[name]
    return ""


def parse_number(value) -> int | None:
    """Parse 1234, "1,234", "1.2K", "1.2万", "2.4亿", "3M" into an int."""
    if value is None:
        return None
    if isinstance(value, (int, float)):
        return int(value)
    s = str(value).strip().replace(",", "").replace(" ", "").replace("+", "")
    if not s or s in {"-", "—", "N/A", "n/a", "null", "None"}:
        return None
    s = s.replace("，", "")
    m = re.fullmatch(r"([0-9]+(?:\.[0-9]+)?)\s*([kKmM万億亿bBwW]?)", s)
    if not m:
        # last resort: first number in the string
        m2 = re.search(r"([0-9]+(?:\.[0-9]+)?)", s)
        if not m2:
            return None
        return int(float(m2.group(1)))
    num = float(m.group(1))
    unit = m.group(2).lower()
    mult = {
        "": 1, "k": 1_000, "m": 1_000_000, "b": 1_000_000_000,
        "万": 10_000, "w": 10_000, "亿": 100_000_000, "億": 100_000_000,
    }[unit]
    return int(num * mult)


_REL_ZH = re.compile(r"(\d+)\s*(秒|分钟|小时|天|周|个月|月|年)前")
_REL_EN = re.compile(r"(\d+)\s*(second|minute|hour|day|week|month|year)s?\s+ago", re.I)
_UNIT_SECONDS = {
    "秒": 1, "分钟": 60, "小时": 3600, "天": 86400, "周": 604800,
    "个月": 2592000, "月": 2592000, "年": 31536000,
    "second": 1, "minute": 60, "hour": 3600, "day": 86400,
    "week": 604800, "month": 2592000, "year": 31536000,
}


def parse_datetime(value, now: datetime | None = None) -> datetime | None:
    if value is None or isinstance(value, datetime):
        return value
    s = str(value).strip()
    if not s:
        return None
    now = now or datetime.now(timezone.utc)
    if re.fullmatch(r"\d{10}", s):
        return datetime.fromtimestamp(int(s), tz=timezone.utc)
    if re.fullmatch(r"\d{13}", s):
        return datetime.fromtimestamp(int(s) / 1000, tz=timezone.utc)
    m = _REL_ZH.search(s) or _REL_EN.search(s)
    if m:
        return now - timedelta(seconds=int(m.group(1)) * _UNIT_SECONDS[m.group(2).lower()])
    s2 = s.replace("Z", "+00:00").replace("/", "-")
    try:
        dt = datetime.fromisoformat(s2)
    except ValueError:
        dt = None
        for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d", "%Y-%m-%dT%H:%M:%S"):
            try:
                dt = datetime.strptime(s2, fmt)
                break
            except ValueError:
                continue
        if dt is None:
            return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def video_id(url: str, fallback: str = "") -> str:
    m = re.search(r"/video/(\d+)", str(url or ""))
    if m:
        return m.group(1)
    m = re.search(r"/(?:t|v)/([A-Za-z0-9]+)/?", str(url or ""))
    if m:
        return m.group(1)
    return str(fallback or url or "")


def _is_true(value) -> bool:
    return _norm(value) in TRUE_VALUES


def read_csv(path: Path) -> list[dict]:
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


def _apply_map(row: dict, column_map: dict) -> dict:
    """Map a user-pinned header onto the canonical name."""
    if not column_map:
        return row
    out = dict(row)
    for canonical, header in column_map.items():
        if header in row:
            out[canonical] = row[header]
        else:
            for key, val in row.items():
                if _norm(key) == _norm(header):
                    out[canonical] = val
                    break
    return out


def normalize_video(raw: dict, now: datetime | None = None) -> dict:
    url = str(_pick(raw, ALIASES["url"]) or "").strip()
    vid = video_id(url, str(_pick(raw, ALIASES["id"]) or ""))
    title = str(_pick(raw, ALIASES["title"]) or "").strip()
    hashtags = str(_pick(raw, ALIASES["hashtags"]) or "").strip()
    return {
        "id": vid,
        "url": url,
        "title": title,
        "author": str(_pick(raw, ALIASES["author"]) or "").strip(),
        "followers": parse_number(_pick(raw, ALIASES["followers"])),
        "plays": parse_number(_pick(raw, ALIASES["plays"])),
        "likes": parse_number(_pick(raw, ALIASES["likes"])) or 0,
        "comments": parse_number(_pick(raw, ALIASES["comments"])) or 0,
        "shares": parse_number(_pick(raw, ALIASES["shares"])) or 0,
        "saves": parse_number(_pick(raw, ALIASES["saves"])),
        "posted_at": parse_datetime(_pick(raw, ALIASES["posted_at"]), now),
        "duration": parse_number(_pick(raw, ALIASES["duration"])),
        "sound": str(_pick(raw, ALIASES["sound"]) or "").strip(),
        "hashtags": hashtags,
        "transcript": str(_pick(raw, ALIASES["transcript"]) or "").strip(),
        "is_ad": _is_true(_pick(raw, ALIASES["is_ad"])),
        "_raw": raw,
    }


def normalize_comment(raw: dict, now: datetime | None = None) -> dict:
    text = str(_pick(raw, COMMENT_ALIASES["text"]) or "").strip()
    return {
        "text": text,
        "likes": parse_number(_pick(raw, COMMENT_ALIASES["likes"])) or 0,
        "posted_at": parse_datetime(_pick(raw, COMMENT_ALIASES["date"]), now),
        "video_url": str(_pick(raw, COMMENT_ALIASES["video_url"]) or "").strip(),
        "author": str(_pick(raw, COMMENT_ALIASES["author"]) or "").strip(),
        "replies": parse_number(_pick(raw, COMMENT_ALIASES["replies"])) or 0,
    }


def load_videos(path: Path, column_map: dict | None = None, now: datetime | None = None) -> list[dict]:
    return [normalize_video(_apply_map(r, column_map or {}), now) for r in read_csv(path)]


def load_comments(path: Path, column_map: dict | None = None, now: datetime | None = None) -> list[dict]:
    return [normalize_comment(_apply_map(r, column_map or {}), now) for r in read_csv(path)]


def describe_csv(path: Path) -> dict:
    """Inspect a CSV without assuming headers — used by ``decode.py --inspect``."""
    rows = read_csv(path)
    headers = list(rows[0].keys()) if rows else []
    mapped: dict[str, str] = {}
    for canonical, names in ALIASES.items():
        for header in headers:
            if _norm(header) in names:
                mapped[canonical] = header
                break
    return {"path": str(path), "rows": len(rows), "headers": headers, "mapped": mapped,
            "unmapped": [h for h in headers if h not in mapped.values()]}
