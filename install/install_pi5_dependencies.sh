#!/usr/bin/env bash
set -euo pipefail

if ! command -v apt-get >/dev/null 2>&1; then
  echo "This helper currently supports Debian/Raspberry Pi OS package management only."
  exit 2
fi

echo "Installing optional diagnostic tools only."
echo "This does not install Wine, Winetricks, DXVK, VKD3D, or Roblox."

sudo apt-get update
sudo apt-get install -y python3 vulkan-tools

echo
echo "Diagnostic tools installed."
echo "Run: python3 src/runtime/compat_report.py"
