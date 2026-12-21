#!/usr/bin/env bash
# Persistent hourly loop wrapper for SocrateAI V2 Automatic Cross-Verification.
# Usage:
#   ./v2_hourly_loop.sh [interval_seconds]     (default: 3600 = 1 hour)
#   ./v2_hourly_loop.sh --once [--force]       (single cycle)
set -euo pipefail

WATCH_DIR="${V2_WATCH_DIR:-/home/antigravity/v2_hourly_watch}"
SCRIPT="$WATCH_DIR/v2_auto_verifier.py"

if [ "${1:-}" = "--once" ]; then
  shift
  exec python3 -u "$SCRIPT" --watch-dir "$WATCH_DIR" --once "$@"
fi

INTERVAL="${1:-3600}"
exec python3 -u "$SCRIPT" --watch-dir "$WATCH_DIR" --interval "$INTERVAL"
