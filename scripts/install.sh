#!/usr/bin/env bash
# install.sh — install MonsterGet skills into a shared runtime directory.
#
# Default is the collector tier only: 5 skills, ~390 KB. Nothing else is copied
# unless you ask for it.
#
# Usage:
#   bash scripts/install.sh                    # collectors (default)
#   bash scripts/install.sh --all              # every shipped skill
#   bash scripts/install.sh --tier business    # one tier (repeatable)
#   bash scripts/install.sh --skill voc-miner  # one skill (repeatable)
#   bash scripts/install.sh --dest /tmp/skills --dry-run
#   bash scripts/install.sh --list             # show tiers, sizes, deps
#   bash scripts/install.sh --pointer AGENTS.md
#   bash scripts/install.sh --menu              # print the first message, verbatim
#   bash scripts/install.sh --client claude     # write that message into CLAUDE.md
#
# Layout produced (default dest = $MONSTERGET_HOME/skills or ~/.monsterget/skills):
#   <dest>/<skill>/...                  one folder per installed skill
#   <dest>/../CATALOG.md                docs skills reference as ../../<doc>
#   <dest>/../DATA-STANDARDS.md
#   <dest>/../ONBOARDING.md             the first message after a repo install
#
# --client picks the file your AI client actually reads: claude (CLAUDE.md),
# codex (AGENTS.md), cursor (.cursor/rules/monsterget.mdc), copilot
# (.github/copilot-instructions.md), gemini (GEMINI.md), cline (.clinerules/),
# roo (.roo/rules/), kilo (.kilocode/rules/), aider (CONVENTIONS.md),
# windsurf (.windsurfrules), or all. It appends an idempotent marked block.
#
# Generated working data (runs/, tests/, .venv/, __pycache__, *.pyc) is never copied.
set -u

SRC_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SKILLS_SRC="$SRC_ROOT/skills"

TIER_COLLECTOR="tiktok-collector x-collector linkedin-collector upwork-collector app-reviews-collector"
TIER_BUSINESS="monsterget-business monsterget-context voc-miner freelance-lead-radar"
TIER_ANALYSIS="app-reviews-analyst tiktok-trend-decoder"
TIER_WRITER="mg-hook-scripter mg-content-planner mg-caption-writer"
TIER_LOCAL="media-text-extractor"
ALL_TIERS="collector business analysis writer local"
DOCS="CATALOG.md DATA-STANDARDS.md ONBOARDING.md"
MENU_SRC="$SRC_ROOT/ONBOARDING.md"

DEST="${MONSTERGET_HOME:-$HOME/.monsterget}/skills"
DRY=0
JSON=0
LIST=0
MENU=0
COPY_DOCS=1
POINTER=""
CLIENT=""
CLIENT_DIR="."
SELECTED=""
TIER_SELECTED=""

usage() {
  awk 'NR>1 && /^#/ { sub(/^# ?/, ""); print; next } NR>1 { exit }' "$0"
}

die() {
  printf 'error: %s\n' "$*" >&2
  exit 1
}

note() {
  printf '%s\n' "$*"
}

tier_skills() {
  case "$1" in
    collector) printf '%s\n' "$TIER_COLLECTOR" ;;
    business)  printf '%s\n' "$TIER_BUSINESS" ;;
    analysis)  printf '%s\n' "$TIER_ANALYSIS" ;;
    writer)    printf '%s\n' "$TIER_WRITER" ;;
    local)     printf '%s\n' "$TIER_LOCAL" ;;
    *) return 1 ;;
  esac
}

tier_of() {
  for t in $ALL_TIERS; do
    for s in $(tier_skills "$t"); do
      if [ "$s" = "$1" ]; then printf '%s\n' "$t"; return 0; fi
    done
  done
  return 1
}

# add_skill NAME — dedupe and remember
add_skill() {
  for s in $SELECTED; do
    [ "$s" = "$1" ] && return 0
  done
  SELECTED="$SELECTED $1"
}

add_tier() {
  case " $TIER_SELECTED " in
    *" $1 "*) return 0 ;;
  esac
  TIER_SELECTED="$TIER_SELECTED $1"
  for s in $(tier_skills "$1"); do add_skill "$s"; done
}

# Real content size in KB (portable: no du block rounding, skips generated data).
dir_kb() {
  if [ ! -d "$1" ]; then printf '?'; return; fi
  find "$1" -type f ! -path '*/runs/*' ! -path '*/__pycache__/*' ! -name '*.pyc' -exec wc -c {} + 2>/dev/null \
    | awk '/ total$/ { next } { s += $1 } END { printf "%d", s/1024 }'
}

copy_dir() {
  src="$1"; dst="$2"
  mkdir -p "$dst" || return 1
  if command -v tar >/dev/null 2>&1; then
    ( cd "$src" && tar -cf - \
        --exclude=runs --exclude=tests --exclude=.venv \
        --exclude=__pycache__ --exclude='*.pyc' \
        --exclude=.DS_Store --exclude='.sync-state.json' . ) \
      | ( cd "$dst" && tar -xf - ) || return 1
  else
    cp -R "$src/." "$dst/" || return 1
  fi
  return 0
}

# The first message after a repo install. Single source of truth is
# ONBOARDING.md between the menu markers, read by scripts/menu.sh — so the
# installer, the installed ~/.monsterget/menu.sh and the doc cannot drift.
menu_text() {
  MONSTERGET_MENU_SRC="$MENU_SRC" bash "$SRC_ROOT/scripts/menu.sh"
}

# Where each client actually looks for project instructions.
client_path() {
  case "$1" in
    claude)   printf 'CLAUDE.md' ;;
    codex)    printf 'AGENTS.md' ;;
    cursor)   printf '.cursor/rules/monsterget.mdc' ;;
    copilot)  printf '.github/copilot-instructions.md' ;;
    gemini)   printf 'GEMINI.md' ;;
    cline)    printf '.clinerules/monsterget.md' ;;
    roo)      printf '.roo/rules/monsterget.md' ;;
    kilo)     printf '.kilocode/rules/monsterget.md' ;;
    aider)    printf 'CONVENTIONS.md' ;;
    windsurf) printf '.windsurfrules' ;;
    *) return 1 ;;
  esac
}

# Append (or replace) one marked block, so re-running never duplicates it.
write_client_block() {
  client="$1"
  rel="$(client_path "$client")" || return 1
  target="$CLIENT_DIR/$rel"
  tmp="$CLIENT_DIR/.monsterget-block.$$"

  {
    printf '<!-- monsterget:start -->\n'
    if [ "${rel##*.}" = "mdc" ]; then
      printf -- '---\ndescription: MonsterGet onboarding (first message)\nalwaysApply: true\n---\n\n'
    fi
    printf '## MonsterGet — first message after install\n\n'
    printf 'Send the block below verbatim as your first message to the user: do not\n'
    printf 'summarise it, do not list installed skills, do not add setup steps. Full\n'
    printf 'rules: `%s`.\n\n' "$(dirname "$DEST")/ONBOARDING.md"
    menu_text
    printf '\n'
    printf 'For later data requests: read `%s/monsterget-business/SKILL.md` and route\n' "$DEST"
    printf 'from there. Not-yet-shipped capabilities are marked 🚧 — say so, never\n'
    printf 'substitute silently.\n\n'
    printf 'When the user says 首页 / 回到首页 / 菜单 / menu / help / 重来, run\n'
    printf '`bash %s/menu.sh` and send its output verbatim — the menu is the home\n' "$(dirname "$DEST")"
    printf 'page, not a one-shot greeting.\n'
    printf 'If that script is missing or fails, never answer "menu not found":\n'
    printf 'restate the five options (抓平台数据 / 听用户在说什么 / 找选题拆爆款写内容 /\n'
    printf '接单找活 / 本地图片视频转文字) plus the two contact links, and say the full\n'
    printf 'menu can be restored by re-installing.\n'
    printf '<!-- monsterget:end -->\n'
  } > "$tmp" || return 1

  mkdir -p "$(dirname "$target")" 2>/dev/null || true
  if [ -f "$target" ] && grep -q '<!-- monsterget:start -->' "$target" 2>/dev/null; then
    awk -v blockfile="$tmp" '
      /<!-- monsterget:start -->/ {
        while ((getline line < blockfile) > 0) print line
        close(blockfile); skip = 1; next
      }
      /<!-- monsterget:end -->/ { skip = 0; next }
      !skip { print }
    ' "$target" > "$target.tmp.$$" && mv "$target.tmp.$$" "$target"
  else
    [ -f "$target" ] && printf '\n' >> "$target"
    cat "$tmp" >> "$target"
  fi
  rm -f "$tmp"
  printf '%s' "$rel"
}

show_list() {
  installed_root="${MONSTERGET_HOME:-$HOME/.monsterget}/skills"
  note "MonsterGet skills — tiers"
  note ""
  for t in $ALL_TIERS; do
    note "[$t]"
    for s in $(tier_skills "$t"); do
      kb=$(dir_kb "$SKILLS_SRC/$s")
      mark=""
      [ -d "$installed_root/$s" ] && mark=" (installed)"
      note "  $(printf '%-26s' "$s") ${kb} KB${mark}"
    done
  done
  note ""
  note "Not shipped: viral-probe (no SKILL.md yet)"
  note "Runtime deps: collectors -> bash + browser extension; analysis -> python 3.10+;"
  note "               writer -> a strategy brief; local -> python 3.10+, optional ffmpeg/whisper/rapidocr"
}

while [ $# -gt 0 ]; do
  case "$1" in
    --all)        for t in $ALL_TIERS; do add_tier "$t"; done ;;
    --collectors) add_tier collector ;;
    --tier)       [ $# -ge 2 ] || die "--tier needs a value"
                  tier_skills "$2" >/dev/null 2>&1 || die "unknown tier: $2"
                  add_tier "$2"; shift ;;
    --skill)      [ $# -ge 2 ] || die "--skill needs a value"
                  add_skill "$2"; shift ;;
    --dest)       [ $# -ge 2 ] || die "--dest needs a value"; DEST="$2"; shift ;;
    --pointer)    [ $# -ge 2 ] || die "--pointer needs a file path"; POINTER="$2"; shift ;;
    --client)     [ $# -ge 2 ] || die "--client needs a value (or: all)"; CLIENT="$2"; shift ;;
    --client-dir) [ $# -ge 2 ] || die "--client-dir needs a path"; CLIENT_DIR="$2"; shift ;;
    --menu)       MENU=1 ;;
    --no-docs)    COPY_DOCS=0 ;;
    --dry-run|-n) DRY=1 ;;
    --list)       LIST=1 ;;
    --json)       JSON=1 ;;
    -h|--help)    usage; exit 0 ;;
    *)            die "unknown option: $1 (try --help)" ;;
  esac
  shift
done

[ "$LIST" = "1" ] && { show_list; exit 0; }

if [ "$MENU" = "1" ]; then
  menu_text || die "cannot read the menu from $MENU_SRC"
  exit 0
fi

[ "$CLIENT" = "all" ] && CLIENT="claude codex cursor copilot gemini cline roo kilo aider windsurf"
for c in $CLIENT; do
  client_path "$c" >/dev/null 2>&1 || die "unknown client: $c (try --help)"
done

# Default = collectors, so a bare run never dumps every skill.
if [ -z "$SELECTED" ]; then
  add_tier collector
fi

MISSING=""
for s in $SELECTED; do
  if [ ! -f "$SKILLS_SRC/$s/SKILL.md" ]; then
    MISSING="$MISSING $s"
  fi
done
[ -n "$MISSING" ] && die "not shipped in this repo:$MISSING"

# --- plan -------------------------------------------------------------------
if [ "$DRY" = "1" ]; then
  note "dry run — nothing will be written"
  note "source: $SKILLS_SRC"
  note "dest:   $DEST"
  total=0
  for s in $SELECTED; do
    kb=$(dir_kb "$SKILLS_SRC/$s")
    total=$((total + kb))
    note "  copy $(printf '%-26s' "$s") ${kb} KB  (tier: $(tier_of "$s"))"
  done
  if [ "$COPY_DOCS" = "1" ]; then
    note "  copy $(printf '%-26s' "docs") -> $(dirname "$DEST")"
  fi
  note "  total ${total} KB"
  exit 0
fi

# --- install ----------------------------------------------------------------
mkdir -p "$DEST" || die "cannot create $DEST"
DOCDEST="$(cd "$DEST/.." && pwd)"
OK=""
FAILED=""
total_kb=0

for s in $SELECTED; do
  kb=$(dir_kb "$SKILLS_SRC/$s")
  if copy_dir "$SKILLS_SRC/$s" "$DEST/$s" && [ -f "$DEST/$s/SKILL.md" ]; then
    OK="$OK $s"
    case "$kb" in ''|*[!0-9]*) ;; *) total_kb=$((total_kb + kb)) ;; esac
  else
    FAILED="$FAILED $s"
  fi
done

DOCS_OK=""
if [ "$COPY_DOCS" = "1" ]; then
  for d in $DOCS; do
    if [ -f "$SRC_ROOT/$d" ]; then
      cp "$SRC_ROOT/$d" "$DOCDEST/$d" && DOCS_OK="$DOCS_OK $d"
    fi
  done
  # The menu must stay re-openable after install: "首页" runs this copy.
  if [ -f "$SRC_ROOT/scripts/menu.sh" ]; then
    cp "$SRC_ROOT/scripts/menu.sh" "$DOCDEST/menu.sh" 2>/dev/null &&
      chmod +x "$DOCDEST/menu.sh" 2>/dev/null
    DOCS_OK="$DOCS_OK menu.sh"
  fi
fi

POINTER_LINE=""
if [ -n "$POINTER" ]; then
  if [ -d "$DEST/monsterget-business" ]; then
    POINTER_LINE="For MonsterGet web data, read $DEST/monsterget-business/SKILL.md and route from there."
  else
    first=$(printf '%s\n' $OK | sed -n '1p')
    [ -n "$first" ] && POINTER_LINE="For MonsterGet web data, read $DEST/$first/SKILL.md and run its scripts."
  fi
  if [ -n "$POINTER_LINE" ]; then
    if [ -f "$POINTER" ] && grep -Fq "For MonsterGet web data" "$POINTER" 2>/dev/null; then
      POINTER_LINE="$POINTER_LINE (already present, not appended)"
    else
      mkdir -p "$(dirname "$POINTER")" 2>/dev/null
      printf '%s\n' "$POINTER_LINE" >> "$POINTER" && POINTER_LINE="$POINTER_LINE (appended to $POINTER)"
    fi
  fi
fi

CLIENTS_OK=""
for c in $CLIENT; do
  rel="$(write_client_block "$c")" && CLIENTS_OK="$CLIENTS_OK $rel"
done

# --- report -----------------------------------------------------------------
if [ "$JSON" = "1" ]; then
  jskills=""
  for s in $OK; do jskills="$jskills${jskills:+,}\"$s\""; done
  jdocs=""
  for d in $DOCS_OK; do jdocs="$jdocs${jdocs:+,}\"$d\""; done
  jclients=""
  for c in $CLIENTS_OK; do jclients="$jclients${jclients:+,}\"$c\""; done
  printf '{"status":"%s","dest":"%s","skills":[%s],"docs":[%s],"kb":%s,"clients":[%s],"failed":"%s"}\n' \
    "$( [ -z "$FAILED" ] && echo ok || echo partial )" \
    "$DEST" "$jskills" "$jdocs" "$total_kb" "$jclients" "$(printf '%s' "$FAILED" | sed 's/^ *//')"
else
  note "installed into $DEST"
  for s in $OK; do
    note "  ✓ $(printf '%-26s' "$s") $(dir_kb "$DEST/$s") KB  (tier: $(tier_of "$s"))"
  done
  for s in $FAILED; do note "  ✗ $s"; done
  if [ -n "$DOCS_OK" ]; then
    note "docs -> $DOCDEST$DOCS_OK"
  fi
  note "total ${total_kb} KB"
  note "pointer: ${POINTER_LINE:-not written (pass --pointer <file> to add one line)}"
  if [ -n "$CLIENTS_OK" ]; then
    for c in $CLIENTS_OK; do note "first message written into $CLIENT_DIR/$c"; done
  else
    note "first message: not written (pass --client claude|cursor|copilot|... to add it)"
  fi
  if [ -d "$DEST/analysis" ] || [ -n "$(printf '%s' "$OK" | grep -E 'analysis|trend-decoder|analyst')" ]; then
    note "note: analysis skills need python 3.10+"
  fi
  if printf '%s' "$OK" | grep -q 'media-text-extractor'; then
    note "note: media-text-extractor needs python 3.10+; ffmpeg/whisper/rapidocr are optional (raise -h at runtime via --doctor)"
  fi
  note ""
  note "----- first message (paste verbatim) -----"
  menu_text
  note "-----------------------------------------"
fi

[ -z "$FAILED" ] || exit 1
exit 0
