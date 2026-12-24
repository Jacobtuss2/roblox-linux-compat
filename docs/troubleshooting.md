# Troubleshooting

## Wine starts, but Roblox Player does not

This is an expected platform limitation, not a missing DXVK setting. Roblox's Hyperion anti-cheat is incompatible with Wine for Roblox Player. Do not keep reinstalling Wine, DXVK, VKD3D, or Winetricks in an attempt to fix it.

The legacy install/start scripts now stop with an explanation rather than launching the unsupported path.

## Sober says the architecture is unsupported

Sober's current published Linux requirements specify x86-64. Its maintainers state that ARM support is no longer being developed as of September 2026. Raspberry Pi 5 is ARM64, so the standard Flathub build is not a Pi 5 solution.

## Vulkan is missing or cannot be queried

Run:

~~~bash
vulkaninfo --summary
~~~

If the command is missing, the optional diagnostic package can be installed with:

~~~bash
sudo apt install vulkan-tools
~~~

A failed Vulkan probe does not by itself prove the GPU is unsupported; it can also mean the driver, display session, or loader is not configured. The compatibility report preserves the probe output for diagnosis.

## Investigating the Android route

The Android 17 image for Raspberry Pi 5 is an unofficial, separate operating system. If Android boots but Roblox does not install or launch, record the exact Android build, Roblox app version, installation source, and error. Do not disable security checks or use anti-cheat bypasses.

Official project page: https://konstakang.com/devices/rpi5/AOSP17/

## Create a report

~~~bash
python3 src/runtime/compat_report.py --output "$HOME/roblox-pi-compat-report.txt"
~~~

The report is read-only unless you explicitly provide an output path.
