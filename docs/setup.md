# Setup and first checks

## 1. Run the read-only report

From the repository root:

~~~bash
python3 src/runtime/compat_report.py
~~~

This runs without sudo and does not install software or modify the machine. To save a copy, explicitly choose an output path:

~~~bash
python3 src/runtime/compat_report.py --output "$HOME/roblox-pi-compat-report.txt"
~~~

The optional diagnostic dependencies are Python 3 and, for Vulkan details, vulkan-tools.

## 2. Understand the current runtime limits

Do not use the legacy Wine installation flow for Roblox Player. Roblox's Hyperion anti-cheat is incompatible with Wine for Player. Installing DXVK, VKD3D, Winetricks components, or CPU translation does not make that supported.

Sober is not a current ARM64 option. Its published requirements specify x86-64, and the maintainers state that ARM support stopped being developed in September 2026.

## 3. Candidate: Android on separate boot media

KonstaKANG publishes an unofficial Android 17 AOSP image for Raspberry Pi 5:

https://konstakang.com/devices/rpi5/AOSP17/

The published page is dated 8 December 2026, lists hardware-accelerated V3D/OpenGL/Vulkan, and includes USB/NVMe boot instructions. It also documents optional Google Apps installation. The build is for advanced users and contains components under a non-commercial license.

This repository does not distribute or modify that image. Follow the upstream instructions and download only from the upstream page.

**Do not write an image to your current Raspberry Pi OS card or any existing hard-drive partition.** Use media that is definitely spare and backed up. The Android build is a separate OS, not an app inside Debian. The project has not yet proven that Roblox itself will work on it.

## 4. Validation checklist

Only after booting the separate Android medium:

- Confirm Android finishes booting and hardware acceleration is active.
- Confirm the Roblox app is offered for this device and installs from a trusted source.
- Confirm sign-in and a normal game session work without modifying or bypassing anti-cheat.
- Test keyboard, mouse, controller, audio, and network.
- Record CPU temperature, throttling, frame rate, crashes, and memory pressure.
- Repeat after a reboot to check reliability.

Do not treat a successful boot of Android as proof that Roblox works.
