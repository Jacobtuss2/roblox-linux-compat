# Troubleshooting

## Start with diagnostics

Run the read-only platform report:

```bash
python3 src/runtime/compat_report.py
```

Then run Cordial's own diagnostic command:

```bash
cordial --doctor
```

The first report does not change the system. Cordial's doctor command is maintained by the Cordial project.

## Wrong package architecture

On Raspberry Pi OS 64-bit, the package architecture should be `arm64`:

```bash
uname -m
dpkg --print-architecture
```

Expected: `aarch64` and `arm64`. Do not install an `amd64`, `x86_64`, or x86-64 AppImage build on the Pi.

## Use the Debian package, not the AppImage

Cordial's installation guide recommends starting with the `.deb` on ARM if the distribution can install it. A Raspberry Pi 5 test report found the ARM64 AppImage failed to create the display/WebView correctly, while the Debian package worked with Wayland and Mesa V3D and rendered a 3D game.

Download again with:

```bash
python3 src/runtime/download_cordial.py
```

The downloader checks the GitHub release asset digest and stores the package under this repository's `Downloads/Cordial/` folder.

## Session and display

Cordial's primary backend is Wayland. The project supports X11 as a rougher alternative. Check:

```bash
printf 'Session: %s\nWayland display: %s\n' "$XDG_SESSION_TYPE" "$WAYLAND_DISPLAY"
```

If sign-in windows are blank or the UI fails to render, run `cordial --doctor` and include its output when reporting the issue upstream.

## 16 KiB kernel pages

Run:

```bash
getconf PAGESIZE
```

If this returns `16384`, the Pi uses 16 KiB pages. Cordial's ARM64 documentation currently describes a loader path on 16 KiB kernels that leaves the Roblox engine's text mapping writable and executable. This is an upstream memory-protection concern, not a missing graphics package. Do not try random kernel or linker patches; check Cordial's current ARM64 documentation and issue tracker first.

## Roblox account or integrity errors

Cordial is unofficial and not supported by Roblox; Cordial itself warns of account-ban risk. Do not use an account you cannot afford to lose while testing.

If an individual experience rejects the device because it cannot satisfy Roblox's device-integrity requirements, use a supported device. This project will not alter the client or bypass the check.

## Vulkan probe

```bash
vulkaninfo --summary
```

If this command is missing, install the optional diagnostic tool:

```bash
sudo apt install vulkan-tools
```

A failed Vulkan probe does not by itself prove the V3D GPU is unsupported; it can also be a driver, loader, or display-session problem.

## Report a reproducible problem

Attach:
- the output of `python3 src/runtime/compat_report.py`;
- the output of `cordial --doctor`;
- the Cordial version;
- the exact Roblox game/experience and error;
- whether the session is Wayland or X11;
- temperature and throttling state if the failure occurs during gameplay.

Remove usernames, local paths containing personal information, and other private data before posting logs publicly.
