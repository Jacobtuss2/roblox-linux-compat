# Roblox Linux Compatibility — Raspberry Pi 5

A Raspberry Pi 5-focused setup, diagnostic, and validation project for running Roblox as natively as current Linux options allow.

## Chosen runtime: Cordial (ARM64)

The project now targets **Cordial's native ARM64 Android-client runtime** on Raspberry Pi OS. It keeps the Pi on its normal Linux installation and uses Cordial's Linux launcher/runtime. It does not boot another operating system, run an Android emulator/container, use Wine, or translate x86 machine code.

Cordial loads Roblox's official Android ARM64 engine library directly on ARM64 Linux and supplies the Android linker/JNI/framework compatibility pieces it needs. This is not an official Roblox Linux client, but it is substantially more native to the Pi than running a full Android OS or a Windows compatibility stack.

**Use Cordial's ARM64 Debian `.deb` package.** Cordial's maintainers specifically recommend starting with the `.deb` on ARM. A Raspberry Pi 5 user reported successful sign-in and full 3D gameplay using that package; the AppImage failed on the same hardware. This is encouraging community evidence, not a guarantee for every Pi or Roblox experience.

## Important account and security warning

Cordial is unofficial and not supported by Roblox. Its own project warns that use of a third-party client carries some risk of an account ban. Use a secondary test account first, and do not use an account you cannot afford to lose.

Cordial's current ARM64 notes also document an unresolved 16 KiB kernel-page-size memory-protection concern. Recent Raspberry Pi 5 kernels commonly use 16 KiB pages. The preflight report checks the actual page size and warns when it finds 16 KiB. Review Cordial's current ARM64 notes before proceeding.

This project does not modify Roblox, bypass Hyperion, evade integrity checks, or inject scripts.

## Quick start

From the repository root:

1. Run the read-only Pi compatibility report:

   ```bash
   python3 src/runtime/compat_report.py
   ```

2. Download the latest Cordial ARM64 Debian package to this project folder and verify its SHA-256 against GitHub's release metadata:

   ```bash
   python3 src/runtime/download_cordial.py
   ```

   Downloads are stored under `Downloads/Cordial/` inside this repository. The command does not install anything. It prints the exact APT command for the package version it downloaded.

3. Review the downloaded package, then copy and run the exact `sudo apt install ./Downloads/Cordial/...` command printed by the downloader. Avoid a wildcard if you have more than one release in that folder.

4. Launch Cordial from the desktop menu, or:

   ```bash
   bash src/scripts/start_roblox.sh
   ```

5. In Cordial, use its **Download Roblox** action. Cordial checks the Roblox signing certificate before keeping the build.

## Useful commands

- Preflight: `python3 src/runtime/compat_report.py`
- Download verified ARM64 package: `bash src/scripts/download_cordial.sh`
- Save report: `python3 src/runtime/compat_report.py --output "$PWD/pi5-report.txt"`
- Cordial's own diagnostics: `cordial --doctor`
- Launch: `bash src/scripts/start_roblox.sh`

## Project boundary

Cordial is the actual Linux launcher and runtime. This repository does not fork or reimplement its engine. It provides Raspberry Pi 5-specific preflight checks, verified ARM64 package retrieval, safe launch/diagnostic entry points, and a repeatable hardware test record. That avoids duplicating a much larger upstream runtime and lets Cordial maintain the compatibility layer.

## Repository layout

- `install/` — optional diagnostic packages; no runtime or emulator installation
- `src/runtime/` — read-only platform report and Cordial ARM64 package downloader
- `src/scripts/` — launch and diagnostic entry points; legacy Wine scripts are disabled
- `src/input/` — early input notes; Cordial handles the actual input pipeline
- `docs/` — setup, caveats, status, and Pi 5 test-log template
- `tests/` — offline tests for platform assessment and release verification

## Development checks

```bash
python3 -m unittest discover -s tests -v
python3 -m compileall -q src
bash -n install/*.sh src/scripts/*.sh
```

## Roadmap

1. **Native ARM64 runtime selection** — use Cordial, not Wine, Sober-on-x86, Waydroid, or a second Android OS. (Selected.)
2. **Verified package delivery** — fetch the ARM64 `.deb` and validate the GitHub release asset digest. (Implemented.)
3. **Pi 5 runtime validation** — install on the existing Debian system, confirm Cordial launches and signs in, and measure game rendering, input, audio, heat, and stability.
4. **Pi-specific fixes** — report reproducible issues upstream and only add local workarounds when they do not compromise account or system security.
5. **Native integration** — improve desktop integration and performance reporting without duplicating Cordial's runtime.

## References

- [Cordial source and README](https://github.com/luohoa97/cordial)
- [Cordial installation instructions](https://github.com/luohoa97/cordial/blob/main/docs/install.md)
- [Cordial ARM64 / Pi 5 notes](https://github.com/luohoa97/cordial/blob/main/docs/multiarch.md)
- [Cordial Raspberry Pi 5 test report](https://github.com/luohoa97/cordial/issues/123)
- [Cordial releases](https://github.com/luohoa97/cordial/releases)

This project is unofficial, is not affiliated with or endorsed by Roblox or Cordial, and cannot guarantee continued compatibility with Roblox services.
