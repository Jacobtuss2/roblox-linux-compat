#!/usr/bin/env bash
set -euo pipefail

if ! command -v cordial >/dev/null 2>&1; then
  echo "Cordial is not installed."
  echo "Run the Pi compatibility report and download the ARM64 package:"
  echo "  python3 src/runtime/compat_report.py"
  echo "  python3 src/runtime/download_cordial.py"
  echo "Then review and install the downloaded .deb using APT."
  exit 127
fi

exec cordial "$@"
