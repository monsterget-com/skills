#!/usr/bin/env bash
# menu.sh — print the MonsterGet home menu (the first message), verbatim.
#
#   bash ~/.monsterget/menu.sh        # installed copy
#   bash scripts/menu.sh              # from the repo
#
# The text lives in ONBOARDING.md between <!-- menu:start --> and
# <!-- menu:end -->, so the menu and the doc can never drift apart. This script
# is what "首页 / 回到首页 / menu / help" should run.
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

if [ -z "$ONBOARDING" ]; then
  printf 'menu_not_found: ONBOARDING.md is not installed.\n' >&2
  printf 'Re-install with: bash scripts/install.sh --all --client <your-client>\n' >&2
  exit 1
fi

awk '/<!-- menu:start -->/ { f = 1; next }
     /<!-- menu:end -->/   { f = 0 }
     f' "$ONBOARDING" \
  | sed 's/^```.*$//' \
  | awk 'NF { if (printed) for (i = 1; i <= blank; i++) print ""; blank = 0; print; printed = 1; next }
         { blank++ }'
