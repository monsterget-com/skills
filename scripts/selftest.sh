#!/usr/bin/env bash
# selftest.sh — offline gate for this repo (local + CI). No network, no browser.
#
#   bash scripts/selftest.sh          # full run
#   bash scripts/selftest.sh --quick  # skip the installer exercises
#
# Checks the things that actually broke before: manifest drift, a broken
# installer, an update script with a syntax error, a pointer written twice.
set -u

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
QUICK=0
[ "${1:-}" = "--quick" ] && QUICK=1

PASS=0
FAIL=0

ok()  { printf 'ok    %s\n' "$1"; PASS=$((PASS + 1)); }
bad() { printf 'FAIL  %s\n' "$1"; FAIL=$((FAIL + 1)); }

PY=""
for c in python3 python; do
  # The Windows Store shim answers `command -v` but cannot run anything.
  if command -v "$c" >/dev/null 2>&1 && "$c" -c 'pass' >/dev/null 2>&1; then
    PY="$c"
    break
  fi
done

TMP=""
cleanup() { [ -n "$TMP" ] && rm -rf "$TMP"; }
trap cleanup EXIT
mktemp_d() { mktemp -d 2>/dev/null || { d="$HOME/.monsterget/selftest.$$"; mkdir -p "$d" && printf '%s\n' "$d"; }; }
TMP="$(mktemp_d)"

printf '== syntax ==\n'
SHELLS=0
while IFS= read -r f; do
  SHELLS=$((SHELLS + 1))
  if bash -n "$f" 2>/dev/null; then :; else bad "bash -n ${f#"$ROOT"/}"; fi
done < <(find "$ROOT" -name '*.sh' -not -path '*/.git/*' | sort)
[ "$FAIL" -eq 0 ] && ok "bash -n on $SHELLS shell scripts"

printf '\n== manifest ==\n'
if [ -z "$PY" ]; then
  bad "no python3/python on PATH (needed for the manifest checks)"
else
  if "$PY" -c 'import json,sys; json.load(open(sys.argv[1], encoding="utf-8"))' \
       "$ROOT/skills/index.json" 2>/dev/null; then
    ok "skills/index.json parses"
  else
    bad "skills/index.json does not parse"
  fi
  if "$PY" "$ROOT/scripts/validate-skills.py" >/dev/null 2>&1; then
    ok "validate-skills.py"
  else
    bad "validate-skills.py"
    "$PY" "$ROOT/scripts/validate-skills.py" 2>&1 | sed 's/^/      /'
  fi
  if "$PY" "$ROOT/scripts/check-capabilities.py" >/dev/null 2>&1; then
    ok "capability table matches the manifest (26 scrapers)"
  else
    bad "check-capabilities.py"
    "$PY" "$ROOT/scripts/check-capabilities.py" 2>&1 | sed 's/^/      /'
  fi
  CAP_MISSING=""
  for s in tiktok-collector x-collector linkedin-collector upwork-collector app-reviews-collector; do
    grep -q '能抓什么' "$ROOT/skills/$s/AGENTS.md" 2>/dev/null || CAP_MISSING="$CAP_MISSING $s"
  done
  if [ -z "$CAP_MISSING" ]; then
    ok "every collector can answer '能抓什么'"
  else
    bad "collector(s) without a capability table:$CAP_MISSING"
  fi
fi

if [ "$QUICK" = "1" ]; then
  printf '\n%d passed, %d failed (quick mode)\n' "$PASS" "$FAIL"
  [ "$FAIL" -eq 0 ] || exit 1
  exit 0
fi

printf '\n== installer ==\n'
LIST_OUT="$(bash "$ROOT/scripts/install.sh" --list 2>&1)"
MISSING=""
for s in $("$PY" -c 'import json,sys; d=json.load(open(sys.argv[1],encoding="utf-8")); print(" ".join(s["name"] for s in d["skills"]))' "$ROOT/skills/index.json" 2>/dev/null || true); do
  case "$LIST_OUT" in *"$s"*) ;; *) MISSING="$MISSING $s" ;; esac
done
if [ -z "$MISSING" ]; then ok "--list covers every manifest skill"; else bad "--list is missing:$MISSING"; fi

DEST="$TMP/all/skills"
bash "$ROOT/scripts/install.sh" --all --dest "$DEST" >"$TMP/all.log" 2>&1
if [ $? -eq 0 ]; then ok "--all exits 0"; else bad "--all failed"; sed 's/^/      /' "$TMP/all.log"; fi

COUNT="$(find "$DEST" -mindepth 1 -maxdepth 1 -type d 2>/dev/null | wc -l | tr -d ' ')"
if [ "$COUNT" = "15" ]; then ok "installed 15 skills"; else bad "installed $COUNT skills (expected 15)"; fi

for f in SKILL.md AGENTS.md INSTALL.md VERSION.json; do
  MISS="$(find "$DEST" -mindepth 2 -maxdepth 2 -type f -name "$f" | wc -l | tr -d ' ')"
  if [ "$MISS" = "15" ]; then ok "every skill ships $f"; else bad "$f present in $MISS/15 skills"; fi
done

for d in CATALOG.md DATA-STANDARDS.md; do
  if [ -f "$(dirname "$DEST")/$d" ]; then ok "docs copied: $d"; else bad "docs missing: $d"; fi
done

JUNK="$(find "$DEST" \( -name runs -o -name __pycache__ -o -name '*.pyc' -o -name tests \) 2>/dev/null | wc -l | tr -d ' ')"
if [ "$JUNK" = "0" ]; then ok "no runs/ __pycache__ *.pyc tests/ copied"; else bad "$JUNK generated paths leaked into the install"; fi

printf '\n== installer behaviour ==\n'
BARE="$TMP/bare/skills"
bash "$ROOT/scripts/install.sh" --dest "$BARE" >"$TMP/bare.log" 2>&1
BARE_N="$(find "$BARE" -mindepth 1 -maxdepth 1 -type d 2>/dev/null | wc -l | tr -d ' ')"
if [ "$BARE_N" = "5" ]; then ok "bare run installs the 5 collectors only"; else bad "bare run installed $BARE_N skills (expected 5)"; fi

DRY="$TMP/dry/skills"
bash "$ROOT/scripts/install.sh" --all --dest "$DRY" --dry-run >/dev/null 2>&1
if [ ! -d "$DRY" ]; then ok "--dry-run writes nothing"; else bad "--dry-run created $DRY"; fi

PTR="$TMP/ptr/AGENTS.md"
bash "$ROOT/scripts/install.sh" --all --dest "$TMP/ptr/skills" --pointer "$PTR" >/dev/null 2>&1
bash "$ROOT/scripts/install.sh" --all --dest "$TMP/ptr/skills" --pointer "$PTR" >/dev/null 2>&1
N="$(grep -c 'For MonsterGet web data' "$PTR" 2>/dev/null || echo 0)"
if [ "$N" = "1" ]; then ok "--pointer is idempotent"; else bad "--pointer wrote $N lines (expected 1)"; fi

if bash "$ROOT/scripts/install.sh" --skill no-such-skill --dest "$TMP/x" >/dev/null 2>&1; then
  bad "unknown --skill should exit non-zero"
else ok "unknown --skill exits non-zero"; fi
if bash "$ROOT/scripts/install.sh" --tier no-such-tier >/dev/null 2>&1; then
  bad "unknown --tier should exit non-zero"
else ok "unknown --tier exits non-zero"; fi
if bash "$ROOT/scripts/install.sh" --no-such-option >/dev/null 2>&1; then
  bad "unknown option should exit non-zero"
else ok "unknown option exits non-zero"; fi

if [ -n "$PY" ]; then
  JSON_OUT="$(bash "$ROOT/scripts/install.sh" --skill voc-miner --dest "$TMP/json/skills" --json 2>/dev/null)"
  if printf '%s' "$JSON_OUT" | "$PY" -c 'import json,sys; d=json.load(sys.stdin); assert d["status"]=="ok"' 2>/dev/null; then
    ok "--json emits a valid ok object"
  else
    bad "--json output is not valid JSON: $JSON_OUT"
  fi
fi

printf '\n== first message ==\n'
MENU="$(bash "$ROOT/scripts/install.sh" --menu 2>&1)"
MENU_LINES="$(printf '%s\n' "$MENU" | wc -l | tr -d ' ')"
MISSING_OPT=""
for label in "抓平台数据" "听用户在说什么" "找选题" "接单" "转成文字"; do
  case "$MENU" in *"$label"*) ;; *) MISSING_OPT="$MISSING_OPT $label" ;; esac
done
if [ -z "$MISSING_OPT" ] && [ "$MENU_LINES" -ge 20 ]; then
  ok "--menu prints the 5-option menu ($MENU_LINES lines)"
else
  bad "--menu is wrong (missing options:$MISSING_OPT, lines=$MENU_LINES)"
fi
case "$MENU" in *"还没开放"*) ok "--menu keeps the second-batch disclaimer" ;; *) bad "--menu dropped the second-batch line" ;; esac
case "$MENU" in *'```'*) bad "--menu leaked a code fence" ;; *) ok "--menu has no code fences" ;; esac
case "$MENU" in *"www.tiktok.com/@monsterget_mike"*) ok "--menu carries the TikTok contact" ;; *) bad "--menu lost the TikTok contact" ;; esac
case "$MENU" in *"xiaohongshu.com/user/profile/6376799a"*) ok "--menu carries the Xiaohongshu contact" ;; *) bad "--menu lost the Xiaohongshu contact" ;; esac
case "$MENU" in *"首页"*) ok "--menu tells the user how to come back (首页)" ;; *) bad "--menu has no 首页 hint" ;; esac
if printf '%s' "$MENU" | head -1 | grep -q '装好了'; then
  ok "--menu starts with the greeting (no leading blank line)"
else
  bad "--menu does not start with the greeting"
fi

case "$(cat "$ROOT/ONBOARDING.md")" in
  *"TikTok（11 类）"*"X（7 类）"*"LinkedIn（5 类）"*"Upwork（1 类）"*"应用商店（2 类）"*)
    ok "onboarding has all five platform blocks" ;;
  *) bad "onboarding lost a platform block" ;;
esac

PROJ="$TMP/proj"
mkdir -p "$PROJ"
bash "$ROOT/scripts/install.sh" --collectors --dest "$TMP/cli/skills" --client claude --client-dir "$PROJ" >/dev/null 2>&1
bash "$ROOT/scripts/install.sh" --collectors --dest "$TMP/cli/skills" --client claude --client-dir "$PROJ" >/dev/null 2>&1
if [ -f "$PROJ/CLAUDE.md" ] && grep -q 'monsterget:start' "$PROJ/CLAUDE.md"; then
  ok "--client claude writes CLAUDE.md"
else
  bad "--client claude did not write CLAUDE.md"
fi
START_N="$(grep -c 'monsterget:start' "$PROJ/CLAUDE.md" 2>/dev/null || echo 0)"
END_N="$(grep -c 'monsterget:end' "$PROJ/CLAUDE.md" 2>/dev/null || echo 0)"
if [ "$START_N" = "1" ] && [ "$END_N" = "1" ]; then
  ok "--client block is idempotent"
else
  bad "--client block duplicated ($START_N start / $END_N end)"
fi
if grep -q '装好了' "$PROJ/CLAUDE.md"; then
  ok "client file carries the menu text"
else
  bad "client file has no menu text"
fi
if bash "$ROOT/scripts/install.sh" --client no-such-client >/dev/null 2>&1; then
  bad "unknown --client should exit non-zero"
else
  ok "unknown --client exits non-zero"
fi

printf '\n== home menu stays reachable ==\n'
if [ -f "$TMP/all/menu.sh" ]; then
  ok "installer drops menu.sh next to the docs"
  if [ "$(bash "$TMP/all/menu.sh" 2>/dev/null)" = "$MENU" ]; then
    ok "installed menu.sh prints the same text as --menu"
  else
    bad "installed menu.sh prints different text"
  fi
else
  bad "installer did not copy menu.sh"
fi
case "$MENU" in
  *"想直接找我"*) ok "menu has the contact block" ;;
  *) bad "menu lost the contact block" ;;
esac

printf '\n== home menu fallback ==\n'
# menu.sh alone, with no ONBOARDING.md anywhere: must still return a usable menu.
LONE="$TMP/lone"
mkdir -p "$LONE"
cp "$ROOT/scripts/menu.sh" "$LONE/menu.sh"
FB="$(MONSTERGET_HOME="$TMP/nohome" bash "$LONE/menu.sh" 2>&1)"
FB_RC=$?
if [ "$FB_RC" = "0" ]; then ok "fallback exits 0 (never an error)"; else bad "fallback exits $FB_RC"; fi
FB_MISSING=""
for label in "抓平台数据" "听用户在说什么" "找选题" "接单" "转成文字"; do
  case "$FB" in *"$label"*) ;; *) FB_MISSING="$FB_MISSING $label" ;; esac
done
if [ -z "$FB_MISSING" ]; then
  ok "fallback keeps all five labels"
else
  bad "fallback is missing:$FB_MISSING"
fi
case "$FB" in
  *"www.tiktok.com/@monsterget_mike"*) ok "fallback keeps the contact links" ;;
  *) bad "fallback lost the contact links" ;;
esac
# drift guard: every label in the fallback must exist in the full menu too
DRIFT=""
for label in "抓平台数据" "听用户在说什么" "找选题" "接单" "转成文字"; do
  case "$MENU" in *"$label"*) ;; *) DRIFT="$DRIFT $label" ;; esac
done
if [ -z "$DRIFT" ]; then
  ok "fallback labels match the full menu"
else
  bad "fallback drifted from the full menu:$DRIFT"
fi

printf '\n== update scripts ==\n'
UPD=0
while IFS= read -r f; do
  UPD=$((UPD + 1))
  SKILL="$(basename "$(dirname "$(dirname "$f")")")"
  if grep -q "skills/$SKILL/VERSION.json" "$f"; then :; else bad "update-skill.sh in $SKILL points at another skill"; fi
done < <(find "$ROOT/skills" -name update-skill.sh | sort)
ok "$UPD update-skill.sh files point at their own VERSION.json"

printf '\n%d passed, %d failed\n' "$PASS" "$FAIL"
[ "$FAIL" -eq 0 ] || exit 1
exit 0
