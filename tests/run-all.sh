#!/usr/bin/env bash
# Run every check. Used by CI and by the monthly refresh.
set -uo pipefail
cd "$(dirname "$0")/.." || exit 1
rc=0
run() { echo "== $*"; "$@" || rc=1; }

run bash tests/test-kits-cli.sh
run python3 scripts/check-drift.py --lint
run python3 tests/validate.py
if command -v shellcheck >/dev/null; then
  run shellcheck -S warning scripts/check-update.sh kits/*/skills/*/scripts/*.sh tests/*.sh
else
  echo "== shellcheck not installed; skipped"
fi
echo; [ $rc = 0 ] && echo "ALL CHECKS PASSED" || echo "SOME CHECKS FAILED"
exit $rc
