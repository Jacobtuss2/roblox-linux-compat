#!/usr/bin/env bash

cat <<'EOF'
Roblox Player cannot currently be launched through this repository's old
Wine path. Roblox's Hyperion anti-cheat is incompatible with Wine.

This script will not start Wine or attempt to bypass anti-cheat.
See docs/setup.md for the current Raspberry Pi 5 investigation path.
EOF

exit 2
