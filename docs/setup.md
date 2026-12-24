# Raspberry Pi 5 setup — native ARM64 Cordial

This setup keeps Raspberry Pi OS running directly on the Pi 5. It does not install a second Android operating system, Waydroid, Wine, or CPU translation.

## 1. Run the read-only preflight

From the repository root:

```bash
python3 src/runtime/compat_report.py
```

It checks the device model, architecture, OS, kernel page size, memory, display session, Vulkan availability, and whether Cordial is already installed. It does not run Roblox or change the machine.

Cordial's primary Linux display backend is Wayland. X11 is supported but rougher. The report prints the active session so you can see which one the Pi is using.

## 2. Download the native ARM64 package

From the repository root:

```bash
python3 src/runtime/download_cordial.py
```

The downloader:
- queries Cordial's latest stable GitHub release;
- selects only its ARM64 Debian `.deb`;
- downloads it into `Downloads/Cordial/` inside this repository;
- verifies the file against the SHA-256 digest published in GitHub's release-asset metadata;
- never installs the package unless you separately choose to do so.

It checks that the host and Debian package architecture are ARM64. Do not use the x86-64 package or AppImage on the Pi.

For stronger release verification, Cordial also publishes a signed `SHA256SUMS` and Sigstore cosign bundle on each release. Follow the current [Cordial download-verification instructions](https://github.com/luohoa97/cordial/blob/main/docs/install.md#check-what-you-downloaded) if you want to verify the release workflow signature before installation.

## 3. Review and install

The downloader prints the exact APT command for the specific version it verified. Review the package in `Downloads/Cordial/`, then copy that command into the terminal. For example, for release 0.37.2:

```bash
sudo apt install ./Downloads/Cordial/cordial_0.37.2-1_arm64.deb
```

Use the exact filename shown by your downloader if a newer release is available. Avoid wildcards if multiple package versions are in the folder.

This is an explicit system installation. The project downloader never invokes APT by itself.

**Account warning:** Cordial is unofficial and says that using a third-party client carries some risk of a Roblox account ban. Test with a secondary account first. The project cannot guarantee account safety.

## 4. Start Cordial and obtain Roblox

Launch Cordial from the desktop application menu, or from the repository root:

```bash
bash src/scripts/start_roblox.sh
```

On first run, use Cordial's **Download Roblox** action. Cordial fetches the official Android build and verifies Roblox's signing certificate before keeping it. It does not ship Roblox's proprietary client in its own package.

Do not download modified clients or use instructions that claim to bypass Roblox's anti-cheat or integrity checks.

## 5. Run Cordial diagnostics

```bash
cordial --doctor
```

The project's read-only report is also available:

```bash
python3 src/runtime/compat_report.py --output "$PWD/pi5-report.txt"
```

## 6. Pi 5-specific caveats

- Cordial's maintainers recommend the ARM64 `.deb` as the first package to try on ARM. Do not start with the AppImage: a Pi 5 report found the AppImage failed to create the expected display and WebView, while the `.deb` succeeded on the same Mesa V3D setup.
- A Raspberry Pi 5 user reported signing in and playing a 3D experience using the `.deb`. This proves the route can work on at least one setup; it does not guarantee the same result on every Pi, kernel, monitor, or game.
- Cordial's current ARM64 documentation flags an unresolved 16 KiB page-size memory-protection concern. The preflight report checks the page size and calls this out. Review the upstream notes before using the runtime.
- Roblox may enforce additional device-integrity checks in individual experiences. A runtime that can launch the client may still be rejected by a particular game.
- Measure temperature and throttling during an actual session. Do not assume a particular frame rate on Pi 5.

## 7. What this project will not do

It will not overwrite boot media, switch the Pi to Android, install Waydroid, create a Wine prefix, download a Windows Roblox executable, patch Roblox, or bypass Hyperion. Cordial is the maintained runtime; this repository stays a small Pi-specific integration and test layer.
