#!/usr/bin/env bash
# e2e.sh — thin wrapper so the whole flow is one command on macOS/Linux.
#
#   bash scripts/e2e.sh --query espresso --source tag --count 200
#   bash scripts/e2e.sh --fixtures examples --query espresso --out runs/demo
set -euo pipefail
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
exec python3 "$DIR/e2e.py" "$@"
