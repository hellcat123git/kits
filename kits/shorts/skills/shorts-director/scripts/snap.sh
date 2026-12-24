#!/usr/bin/env bash
# Fast preview without a render: exact frames + a contact sheet from the project's pinned HyperFrames.
# Usage: snap.sh <project> <t1,t2,...> [outdir]     (default outdir: <project>/sheets/snaps)
set -euo pipefail
p="${1:?project}"; at="${2:?comma-separated seconds}"; out="${3:-$p/sheets/snaps}"
export HYPERFRAMES_NO_TELEMETRY=1 HYPERFRAMES_SKIP_SKILLS=1
rm -rf "$out"; mkdir -p "$out"
( cd "$p" && ./node_modules/.bin/hyperframes snapshot --at "$at" --no-end -o "$(cd "$out" && pwd)" ) | tail -3
