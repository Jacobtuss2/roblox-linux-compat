#!/usr/bin/env bash
set -euo pipefail

if ! command -v apt-get >/dev/null 2>&1; then
  echo "This optional helper currently supports Debian/Raspberry Pi OS only." >&2
  exit 2
fi

echo "Installing optional diagnostic tools only."
echo "This does not install Cordial, Roblox, Wine, Waydroid, or another operating system."

sudo apt-get update
sudo apt-get install -y python3 ca-certificates vulkan-tools

echo
echo "Optional diagnostics installed."
echo "Run: python3 src/runtime/compat_report.py"
