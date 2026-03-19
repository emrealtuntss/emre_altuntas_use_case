#!/bin/zsh

set -euo pipefail

REPORT_DIR="${REPORT_DIR:-html-report}"
REPORT_FILE="${REPORT_FILE:-$REPORT_DIR/locust-report.html}"
USERS="${USERS:-1}"
SPAWN_RATE="${SPAWN_RATE:-1}"
DURATION="${DURATION:-1m}"

mkdir -p "$REPORT_DIR"

uv run locust -f locustfile.py \
  --headless \
  -u "$USERS" \
  -r "$SPAWN_RATE" \
  -t "$DURATION" \
  --html "$REPORT_FILE"

echo "HTML report generated: $REPORT_FILE"
