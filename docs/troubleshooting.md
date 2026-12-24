# Troubleshooting

## Wine starts, but Roblox Player does not

This is an expected platform limitation, not a missing DXVK setting. Roblox's Hyperion anti-cheat is incompatible with Wine for Roblox Player. Do not keep reinstalling Wine, DXVK, VKD3D, or Winetricks in an attempt to fix it.

The legacy install/start scripts now stop with an explanation rather than launching the unsupported path.

## Sober says the architecture is unsupported

Sober's current published Linux requirements specify x86-64. Its maintainers state that ARM support is no longer being developed as of September 2026. Raspberry Pi 5 is ARM64, so the standard Flathub build is not a Pi 5 solution.

## Android image verification fails

Use the repository verifier:

~~~bash
bash src/scripts/verify_android_image.sh /path/to/AOSP17-20261208-KonstaKANG-rpi5.zip
~~~

A checksum mismatch means the downloaded archive does not match the currently pinned upstream release. Do not flash or extract it. Delete the incomplete or mismatched download, download the file again from the official KonstaKANG page, and retry. If the upstream page publishes a newer release, the project verifier must be updated to that release's exact filename and digest before the new image is treated as verified.

The verifier checks the ZIP and SHA-256 only. It does not flash media or prove that Android or Roblox will run.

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

The upstream image page lists SELinux in permissive mode and userdata encryption as unsupported. Treat it as a test OS and avoid putting sensitive data on it.

Official project page: https://konstakang.com/devices/rpi5/AOSP17/

## Create a report

~~~bash
python3 src/runtime/compat_report.py --output "$HOME/roblox-pi-compat-report.txt"
~~~

The report is read-only unless you explicitly provide an output path.
