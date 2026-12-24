# Project status

## Phase 1 — Native ARM64 runtime selection

<badge>Selected</badge> The project uses Cordial's ARM64 Android-client runtime on Raspberry Pi OS.

Cordial loads Roblox's Android ARM64 engine library directly and supplies the Linux-side compatibility layer for Android linker/JNI/framework calls. It does not emulate Android, boot a second OS, run Wine, or translate x86 instructions.

### Why this route

Cordial publishes an ARM64 Debian package. Its maintainers recommend the `.deb` on ARM. A Raspberry Pi 5 report describes successful sign-in and full 3D gameplay using the `.deb`; the AppImage failed on that hardware.

### Known caveats

- Cordial is unofficial and documents an account-ban risk.
- Cordial's ARM64 notes still flag an unresolved 16 KiB kernel-page-size memory-protection concern.
- Results may vary with kernel, graphics driver, display session, Roblox version, and individual experience.
- This repository has not yet run Cordial on the user's Pi 5.

## Phase 2 — Pi-specific tooling

- Read-only hardware preflight: implemented.
- Latest ARM64 `.deb` retrieval and GitHub release-asset SHA-256 verification: implemented.
- Launch and diagnostics entry points: implemented.
- Automated tests and GitHub CI: enabled.

## Phase 3 — On-device validation

Not yet completed. The next steps are:

1. Run the preflight on the Pi.
2. Download the ARM64 `.deb` to this project's external-drive folder.
3. Review and explicitly install it with APT.
4. Run Cordial's own doctor, sign in with a secondary test account, and try a simple 3D experience.
5. Record rendering, input, audio, frame rate, temperature, throttling, and stability.

A passing CI run validates only this repository's helper code and tests. It does not prove Roblox works on the user's hardware.
