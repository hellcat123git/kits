#!/usr/bin/env bash
# Run the review queue. Uses FSRS (py-fsrs, pinned) through uv when available, so nothing is installed
# into the project; if uv is missing or can't get the package (offline), falls back to plain python3 with
# the built-in Leitner schedule. Set LEARN_NO_FSRS=1 to force the fallback.
set -uo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
FSRS_PIN="fsrs==6.3.4"   # pinned; bump via the monthly refresh (pins.json id: py-fsrs)
if command -v uv >/dev/null 2>&1 && [ "${LEARN_NO_FSRS:-0}" != 1 ]; then
  if uv run --quiet --no-project --with "$FSRS_PIN" python -c "import fsrs" >/dev/null 2>&1; then
    exec uv run --quiet --no-project --with "$FSRS_PIN" python "$HERE/review.py" "$@"
  fi
  echo "review: fsrs unavailable (offline?), using the Leitner fallback" >&2
fi
exec python3 "$HERE/review.py" "$@"
