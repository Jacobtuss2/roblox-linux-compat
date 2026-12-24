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

## 3. Download and verify the Android candidate

KonstaKANG publishes an unofficial Android 17 AOSP image for Raspberry Pi 5:

https://konstakang.com/devices/rpi5/AOSP17/

The currently documented release is dated 8 December 2026:

- File: `AOSP17-20261208-KonstaKANG-rpi5.zip`
- Published SHA-256: `8f309be7cd7c6ad54f1dd2c2d09133ea508f8636bf611a1ae5f7e17584552a1c`
- Hardware acceleration listed upstream: V3D, OpenGL, and Vulkan
- USB and NVMe boot are documented upstream
- Minimum device: Raspberry Pi 5 with at least 2 GB RAM

Download only from the upstream release page. Verify the archive from the repository root before writing it to any media:

~~~bash
bash src/scripts/verify_android_image.sh /path/to/AOSP17-20261208-KonstaKANG-rpi5.zip
~~~

The verifier checks that the file is a valid ZIP and that its SHA-256 matches the published digest. It does not extract or flash anything. If verification fails, stop and download a fresh copy.

The upstream image contains components licensed under CC BY-NC-SA 4.0, so this build is for non-commercial use only. The upstream page also lists SELinux in permissive mode and userdata encryption as unsupported. Treat it as an experimental test OS.

## 4. Prepare separate boot media

The Android build is a separate operating system, not an app inside Debian. Follow the official Raspberry Pi instructions linked from the upstream image page.

**Do not write the image to your current Raspberry Pi OS card, your Seagate drive, or any existing project/backup partition.** Use only spare, backed-up media whose model and capacity you have positively identified.

The upstream page documents USB/NVMe boot by changing the Android image's own `/boot/config.txt` to use the matching `android-usb` or `android-nvme` overlay. Be careful not to edit the Raspberry Pi OS boot partition by mistake. The project deliberately does not automate block-device writes.

See [the hardware test protocol](hardware-test.md) for the pre-flash safety checklist and observations to record.

## 5. Google apps and Roblox

The AOSP image does not include Google Apps by default. The upstream page documents a recovery-based GApps add-on process for Android 17, followed by a factory reset and Google Services Framework Android ID registration. Follow only the current instructions on the upstream page if you decide to add Google Apps; understand that this changes the Android test installation.

The project has not verified that Roblox installs, signs in, or launches on this image. Roblox may use device-backed remote attestation and may reject unofficial Android builds or devices that cannot satisfy its security checks. Do not modify the Roblox client or attempt to bypass those checks. Use a secondary test account until the OS's security properties and app compatibility have been evaluated.

## 6. Validation checklist

Only after booting the separate Android medium:

- Confirm Android finishes booting and hardware acceleration is active.
- Confirm the Roblox app is offered for this device and installs from a trusted source.
- Confirm sign-in and a normal game session work without modifying or bypassing anti-cheat.
- Test keyboard, mouse, controller, audio, and network.
- Record CPU temperature, throttling, frame rate, crashes, and memory pressure.
- Repeat after a reboot to check reliability.

Do not treat a successful boot of Android as proof that Roblox works.
