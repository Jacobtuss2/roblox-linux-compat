# Roblox Linux Compatibility — Raspberry Pi 5

An experimental, personal-use project to determine whether Roblox Player can be run safely and realistically from a Raspberry Pi 5.

## Current status (23 December 2026)

**There is not currently a supported Roblox Player runtime for ARM64 Linux that this project can install.** The old Wine instructions in this repository were not viable:

- Roblox's Hyperion anti-cheat is incompatible with Wine for Roblox Player. The upstream Vinegar FAQ says Wine-based Player support remains blocked. This is not fixed by installing DXVK, VKD3D, Box64, or a different Wine build.
- Sober is the best-known Linux Player runtime, but its published Linux requirements are x86-64. Its maintainers state that ARM support is no longer being developed as of September 2026.
- A Raspberry Pi 5 uses an ARM64 processor, so the repository must not tell Pi users to install Wine or Sober as though either were a working Player solution.

This project will not attempt to disable, bypass, patch, or evade Roblox anti-cheat.

## A plausible route to investigate

The most credible local-on-Pi experiment is a **separate Android boot** rather than a Windows/Wine compatibility layer inside Raspberry Pi OS.

KonstaKANG publishes an Android 17 AOSP build for Raspberry Pi 5. Its release notes list hardware-accelerated V3D graphics, OpenGL, and Vulkan, and document booting from USB or NVMe. The build is unofficial and intended for advanced users.

That is only a candidate platform. This repository has **not** verified that Roblox installs, signs in, or runs acceptably on that Android image. Google Play services, device compatibility, graphics, controls, thermals, and game performance still need real testing.

Important: Android is a separate operating system. Testing it requires spare boot media. Do not overwrite the Raspberry Pi OS card, your existing Seagate drive, or any project partition.

## First step: read-only compatibility report

The report does not install packages, change settings, launch Roblox, modify Wine prefixes, or access account credentials.

~~~bash
python3 src/runtime/compat_report.py
~~~

JSON output:

~~~bash
python3 src/runtime/compat_report.py --json
~~~

Optional: save a report to a path you choose:

~~~bash
python3 src/runtime/compat_report.py --output "$HOME/roblox-pi-compat-report.txt"
~~~

The report checks CPU architecture and features, Linux version, memory, Vulkan tooling, and whether relevant utilities are present. It labels Wine and Sober accurately instead of treating their presence as proof that Roblox Player can run.

## Repository layout

- install/ — optional diagnostic-tool installation
- src/runtime/ — read-only host report and retired Wine runner guard
- src/scripts/ — safe entry points for diagnostics and legacy-command warnings
- src/input/ — early input-mapping experiments
- docs/ — platform status, setup, and troubleshooting
- tests/ — offline tests for platform assessment

## Development checks

~~~bash
python3 -m unittest discover -s tests -v
python3 -m compileall -q src
bash -n install/*.sh src/scripts/*.sh
~~~

## Roadmap

1. **Platform reality check** — prevent unsupported Wine instructions and report the actual host capabilities. (This milestone.)
2. **Android boot-media evaluation** — prepare a reversible test on separate USB/NVMe or a spare SD card; do not automate disk writing.
3. **Roblox validation** — check installation, sign-in, graphics, input, temperature, stability, and performance on the Android build. No success is assumed in advance.
4. **Launcher work** — only build a user-facing launcher once a working and maintainable runtime has been demonstrated.

## References

- [Vinegar FAQ: Roblox Player and the Wine block](https://vinegarhq.org/Home/rol_faq.html)
- [Sober system requirements](https://vinegarhq.org/Sober/Installation.html)
- [Sober FAQ: ARM64 support](https://vinegarhq.org/Sober/FAQ/)
- [KonstaKANG Android 17 for Raspberry Pi 5](https://konstakang.com/devices/rpi5/AOSP17/)

This project is unofficial, is not affiliated with or endorsed by Roblox, and cannot guarantee continued compatibility with Roblox services.
