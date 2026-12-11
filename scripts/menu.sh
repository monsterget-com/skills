#!/usr/bin/env bash
# menu.sh — print the MonsterGet home menu (the first message), verbatim.
#
#   bash ~/.monsterget/menu.sh        # installed copy
#   bash scripts/menu.sh              # from the repo
#
# The text lives in ONBOARDING.md between <!-- menu:start --> and
# <!-- menu:end -->, so the menu and the doc can never drift apart. This script
# is what "首页 / 回到首页 / menu / help" should run.
#
# If ONBOARDING.md cannot be found, the compact fallback below is printed instead
# and the exit code stays 0 — the home page must never come back empty.
set -u

SELF_DIR="$(cd "$(dirname "$0")" && pwd)"
ONBOARDING=""
for f in \
  "${MONSTERGET_MENU_SRC:-}" \
  "${MONSTERGET_HOME:-$HOME/.monsterget}/ONBOARDING.md" \
  "$SELF_DIR/../ONBOARDING.md" \
  "$SELF_DIR/ONBOARDING.md"
do
  if [ -n "$f" ] && [ -f "$f" ]; then ONBOARDING="$f"; break; fi
done

if [ -n "$ONBOARDING" ]; then
  awk '/<!-- menu:start -->/ { f = 1; next }
       /<!-- menu:end -->/   { f = 0 }
       f' "$ONBOARDING" \
    | sed 's/^```.*$//' \
    | awk 'NF { if (printed) for (i = 1; i <= blank; i++) print ""; blank = 0; print; printed = 1; next }
           { blank++ }'
  exit 0
fi

# Fallback: keep the five labels and the contact card identical to ONBOARDING.md.
# selftest.sh checks that the labels here still appear in the full menu.
cat <<'FALLBACK'
装好了 ✅ 现在能用这 5 件事（精简版菜单）：

1️⃣ 抓平台数据 — TikTok / X / LinkedIn / Upwork / App Store + Google Play
2️⃣ 听用户在说什么 — 评论/差评/应用商店评分 → 主题 + 原话 + 该改什么
3️⃣ 找选题、拆爆款、写内容 — 垂类解码 → 钩子 → 一周排期 → 文案标签
4️⃣ 接单 / 找活 — Upwork 岗位筛选 + 排名 + proposal 草稿 + 报价建议
5️⃣ 把本地图片/视频转成文字 — 截图 OCR、视频转文字稿、画面字幕

回复 1–5；不确定就回复「你推荐」。

—— 想直接找我 ——
TikTok：https://www.tiktok.com/@monsterget_mike
小红书：https://www.xiaohongshu.com/user/profile/6376799a000000001f01dd25

随时回复「首页」就能回到这个菜单。
FALLBACK
exit 0
