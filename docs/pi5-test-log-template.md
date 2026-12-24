# Raspberry Pi 5 Cordial test record

Use this template after installing Cordial from its official ARM64 Debian package. Keep the completed report on the project's external drive.

## Host

- Date:
- Raspberry Pi 5 model / RAM:
- Raspberry Pi OS version:
- Kernel:
- Kernel page size (`getconf PAGESIZE`):
- Desktop session (Wayland/X11):
- Display resolution:
- Mesa / V3D driver:
- Cordial version:
- Cordial package name and SHA-256:

## Compatibility

- Did Cordial open:
- Did its sign-in window render:
- Did sign-in complete:
- Which test account type was used (do not write credentials):
- Did the selected experience load:
- Did 3D graphics render:
- Keyboard / mouse:
- Controller:
- Audio:
- Network:
- Crashes or error messages:

## Performance and thermals

- Experience tested:
- Approximate frame rate and resolution:
- Idle temperature:
- In-game temperature:
- Throttling flags before:
- Throttling flags after:
- RAM / swap pressure:
- Session duration:
- Reboot and repeat result:

## Logs

Attach redacted output from:

```bash
python3 src/runtime/compat_report.py
cordial --doctor
```

Do not include passwords, session cookies, authentication tokens, or private account details.

## Conclusion

- [ ] Runs and renders
- [ ] Launches but does not render
- [ ] Sign-in blocked
- [ ] Game-specific integrity requirement blocked entry
- [ ] Crashes
- [ ] Not yet tested

Notes:
