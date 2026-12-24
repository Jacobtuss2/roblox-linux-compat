#!/usr/bin/env bash
set -euo pipefail

if ! command -v cordial >/dev/null 2>&1; then
  echo "Cordial is not installed. Follow docs/setup.md first."
  exit 127
fi

echo "Opening Cordial. Use its Download Roblox action to obtain the official client."
echo "Cordial verifies the Roblox signing certificate before keeping the build."
echo "This project does not download APKs, modify Roblox, or bypass integrity checks."

exec cordial "$@"
