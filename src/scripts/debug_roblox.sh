#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd -- "$SCRIPT_DIR/../.." && pwd)"

echo "=== Raspberry Pi / Cordial preflight ==="
python3 "$PROJECT_ROOT/src/runtime/compat_report.py"

echo
if command -v cordial >/dev/null 2>&1; then
  echo "=== Cordial diagnostics ==="
  cordial --doctor
else
  echo "Cordial is not installed; Cordial's doctor command is unavailable."
fi
