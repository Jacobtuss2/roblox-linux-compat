# Raspberry Pi 5 Android feasibility test

This checklist is for a controlled test of the unofficial KonstaKANG AOSP 17 image. It is not an installation script and does not automate writes to storage devices.

## Release under evaluation

- Image: `AOSP17-20261208-KonstaKANG-rpi5.zip`
- Release page: https://konstakang.com/devices/rpi5/AOSP17/
- Published SHA-256: `8f309be7cd7c6ad54f1dd2c2d09133ea508f8636bf611a1ae5f7e17584552a1c`
- Minimum hardware listed upstream: Raspberry Pi 5 with at least 2 GB RAM
- Upstream feature list includes V3D, OpenGL, Vulkan, Wi-Fi, Bluetooth, USB, and HDMI.
- Upstream caveats include SELinux permissive mode and unsupported userdata encryption.
- The image includes components under a non-commercial license. It is suitable only for personal/educational use under the published terms.

## Before writing any media

1. Download the archive from the upstream release page. Do not use mirrors.
2. Verify it from the repository root:

   ```bash
   bash src/scripts/verify_android_image.sh /path/to/AOSP17-20261208-KonstaKANG-rpi5.zip
   ```

3. If verification fails, stop. Do not extract or flash the archive.
4. Use only a spare, backed-up SD card or USB/NVMe device. Do not overwrite the Raspberry Pi OS card or any drive/partition that contains existing projects or backups.
5. Identify the target device by model and capacity in Raspberry Pi Imager before writing. The project deliberately does not provide a block-device flashing command.

## First-boot observations

Record:
- exact Pi 5 model and RAM;
- target media type (spare SD, USB, or NVMe);
- Android build date and Android security patch level;
- first-boot result and time to reach the launcher;
- display resolution and whether hardware acceleration is reported;
- Wi-Fi, Bluetooth, keyboard, mouse, and audio behavior;
- idle and in-game temperature, throttling state, memory pressure, and observed frame rate.

For USB/NVMe boot, follow the current upstream instructions. They require selecting the appropriate boot overlay in the Android image's own `/boot/config.txt`. Do not edit the Raspberry Pi OS boot partition by mistake.

## Roblox validation

1. Check whether Google Apps are needed for the current Roblox distribution. The upstream image does not include Google Apps by default; its page documents a recovery-based add-on process and Google Services Framework registration.
2. Install Roblox only from a trusted official app store when available.
3. Record the exact Roblox version, install source, and any message shown during sign-in or when joining an experience.
4. Test a simple experience first, then a few representative experiences. Record launch failures separately from in-game integrity restrictions.
5. Do not root the image, modify the Roblox client, or attempt to bypass device-integrity or anti-cheat checks.

Roblox may reject unofficial Android builds or devices that cannot satisfy device-backed attestation. A successful Android boot or Roblox install does not prove that games will accept the device. See https://en.help.roblox.com/hc/en-us/articles/49648939984916-Android-Remote-Attestation.

Because the upstream image is unofficial and documents SELinux permissive mode and no userdata encryption, treat it as a test OS. Do not assume it provides the same security properties as a supported, locked Android phone.
