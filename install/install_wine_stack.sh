#!/usr/bin/env bash

cat <<'EOF'
This installer is intentionally disabled for Roblox Player.

Roblox's Hyperion anti-cheat is incompatible with Wine for Roblox Player.
Installing Wine, DXVK, VKD3D, or Winetricks does not resolve that block.

No software or Wine prefix was changed.

See:
  docs/setup.md
  https://vinegarhq.org/Home/rol_faq.html
EOF

exit 2
