#!/usr/bin/env python3
"""Read-only platform assessment for Roblox/Linux compatibility research."""

from __future__ import annotations

import argparse
import json
import platform
import re
import shutil
import subprocess
import sys
from pathlib import Path


VINEGAR_WINE_FAQ = "https://vinegarhq.org/Home/rol_faq.html"
SOBER_INSTALLATION = "https://vinegarhq.org/Sober/Installation.html"
SOBER_FAQ = "https://vinegarhq.org/Sober/FAQ/"
ANDROID_PI5 = "https://konstakang.com/devices/rpi5/AOSP17/"


def read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def parse_os_release(contents: str) -> dict[str, str]:
    values: dict[str, str] = {}
    for line in contents.splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in {"'", '"'}:
            value = value[1:-1]
        values[key] = value
    return values


def parse_cpu_flags(contents: str) -> set[str]:
    for line in contents.splitlines():
        key, separator, value = line.partition(":")
        if separator and key.strip().lower() in {"flags", "features"}:
            return set(value.strip().lower().split())
    return set()


def normalize_architecture(machine: str) -> str:
    value = machine.strip().lower()
    if value in {"aarch64", "arm64"}:
        return "arm64"
    if value in {"x86_64", "amd64"}:
        return "x86_64"
    return value or "unknown"


def parse_memory_gib(contents: str) -> float | None:
    match = re.search(r"^MemTotal:\s+(\d+)\s+kB", contents, re.MULTILINE)
    if not match:
        return None
    return round(int(match.group(1)) / (1024 * 1024), 1)


def probe(command: list[str], timeout: int = 8) -> dict[str, object]:
    try:
        result = subprocess.run(
            command,
            check=False,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
    except FileNotFoundError:
        return {"available": False, "returncode": None, "output": "Command not found"}
    except subprocess.TimeoutExpired:
        return {"available": True, "returncode": None, "output": f"Timed out after {timeout}s"}
    except OSError as error:
        return {"available": True, "returncode": None, "output": str(error)}

    output = (result.stdout or "").strip()
    if not output:
        output = (result.stderr or "").strip()
    return {
        "available": True,
        "returncode": result.returncode,
        "output": output[:4000],
    }


def summarize_vulkan(output: str) -> list[str]:
    selected = []
    for line in output.splitlines():
        if re.search(r"deviceName|apiVersion|driverName|driverInfo|error|failed", line, re.IGNORECASE):
            selected.append(line.strip())
        if len(selected) >= 8:
            break
    if selected:
        return selected
    return [line.strip() for line in output.splitlines()[:5] if line.strip()]


def assess_platform(architecture: str, cpu_flags: set[str], model: str) -> dict[str, object]:
    if architecture != "x86_64":
        sober_status = "unsupported_architecture"
        sober_detail = "Sober's published Linux build targets x86-64; ARM support is not currently developed."
    elif "sse4_1" not in cpu_flags:
        sober_status = "missing_sse4_1"
        sober_detail = "The minimum published CPU feature requirement (SSE4.1) was not detected."
    else:
        sober_status = "cpu_minimum_met_graphics_unverified"
        sober_detail = "The CPU architecture and minimum SSE4.1 feature are present; graphics and runtime compatibility still need testing."

    is_pi5 = "raspberry pi 5" in model.lower()
    android_status = "candidate_not_tested" if is_pi5 and architecture == "arm64" else "not_assessed_for_this_device"

    if is_pi5 and architecture == "arm64":
        overall = "ANDROID_EXTERNAL_BOOT_CANDIDATE_NOT_TESTED"
    elif architecture == "arm64":
        overall = "NO_SUPPORTED_ARM64_LINUX_PLAYER_PATH_DETECTED"
    elif sober_status == "cpu_minimum_met_graphics_unverified":
        overall = "SOBER_CPU_MINIMUM_MET_GRAPHICS_UNVERIFIED"
    else:
        overall = "NO_SUPPORTED_PLAYER_PATH_CONFIRMED"

    return {
        "wine_roblox_player": {
            "status": "blocked_by_hyperion",
            "detail": "Roblox Player is not supported through Wine; this project will not attempt an anti-cheat bypass.",
            "reference": VINEGAR_WINE_FAQ,
        },
        "sober": {
            "status": sober_status,
            "detail": sober_detail,
            "reference": SOBER_INSTALLATION,
            "arm_status_reference": SOBER_FAQ,
        },
        "android_pi5": {
            "status": android_status,
            "detail": (
                "Android 17 has an unofficial Raspberry Pi 5 build with documented hardware graphics and USB/NVMe boot. "
                "Roblox installation, sign-in, and gameplay on it have not been verified by this project."
                if android_status == "candidate_not_tested"
                else "This project has not assessed the Android-on-Pi 5 candidate for the detected device."
            ),
            "reference": ANDROID_PI5,
        },
        "overall": overall,
    }


def collect_report(root: Path | str = Path("/")) -> dict[str, object]:
    root = Path(root)
    os_release = parse_os_release(read_text(root / "etc/os-release"))
    cpu_info = read_text(root / "proc/cpuinfo")
    model = read_text(root / "proc/device-tree/model").replace("\x00", "").strip() or "Unknown"
    architecture = normalize_architecture(platform.machine())
    cpu_flags = parse_cpu_flags(cpu_info)
    kernel = platform.release()
    memory_gib = parse_memory_gib(read_text(root / "proc/meminfo"))

    vulkan_path = shutil.which("vulkaninfo")
    if vulkan_path:
        vulkan_probe = probe([vulkan_path, "--summary"])
        vulkan_summary = summarize_vulkan(str(vulkan_probe["output"]))
        vulkan_status = "probe_succeeded" if vulkan_probe["returncode"] == 0 else "probe_not_confirmed"
    else:
        vulkan_probe = {"available": False, "returncode": None, "output": "vulkaninfo not installed"}
        vulkan_summary = []
        vulkan_status = "tool_missing"

    wine_path = shutil.which("wine")
    wine_version = probe([wine_path, "--version"]) if wine_path else {
        "available": False,
        "returncode": None,
        "output": "Wine not installed",
    }

    flatpak_path = shutil.which("flatpak")
    sober_arch = probe([flatpak_path, "info", "--show-arch", "org.vinegarhq.Sober"]) if flatpak_path else {
        "available": False,
        "returncode": None,
        "output": "Flatpak not installed",
    }
    sober_installed = sober_arch["returncode"] == 0

    return {
        "schema_version": 1,
        "system": {
            "model": model,
            "architecture": architecture,
            "machine": platform.machine(),
            "os_name": os_release.get("PRETTY_NAME", os_release.get("NAME", "Unknown")),
            "kernel": kernel,
            "memory_gib": memory_gib,
            "cpu_sse4_1": "sse4_1" in cpu_flags,
            "cpu_sse4_2": "sse4_2" in cpu_flags,
        },
        "graphics": {
            "vulkan_status": vulkan_status,
            "vulkan_summary": vulkan_summary,
            "vulkan_probe_output": vulkan_probe["output"],
        },
        "tools": {
            "python": sys.version.split()[0],
            "wine_installed": bool(wine_path),
            "wine_version_output": wine_version["output"],
            "flatpak_installed": bool(flatpak_path),
            "sober_flatpak_installed": sober_installed,
            "sober_flatpak_arch_output": sober_arch["output"],
            "adb_installed": shutil.which("adb") is not None,
        },
        "assessment": assess_platform(architecture, cpu_flags, model),
        "report_is_read_only": True,
    }


def format_report(report: dict[str, object]) -> str:
    system = report["system"]
    graphics = report["graphics"]
    tools = report["tools"]
    assessment = report["assessment"]
    memory = system["memory_gib"]
    memory_text = f"{memory} GiB" if memory is not None else "unknown"
    lines = [
        "Roblox Linux compatibility preflight",
        "====================================",
        f"Device: {system['model']}",
        f"Architecture: {system['architecture']} ({system['machine']})",
        f"OS: {system['os_name']}",
        f"Kernel: {system['kernel']}",
        f"Memory: {memory_text}",
        f"CPU SSE4.1 / SSE4.2: {system['cpu_sse4_1']} / {system['cpu_sse4_2']}",
        "",
        "Runtime assessment",
        "-------------------",
        "Roblox Player through Wine: BLOCKED by Hyperion (not a missing DXVK setting).",
        f"Sober: {assessment['sober']['status']} — {assessment['sober']['detail']}",
        f"Android on Raspberry Pi 5: {assessment['android_pi5']['status']}",
        f"Overall: {assessment['overall']}",
        "",
        "Host diagnostics",
        "----------------",
        f"Wine installed: {tools['wine_installed']} ({tools['wine_version_output']})",
        f"Flatpak installed: {tools['flatpak_installed']}",
        f"Sober Flatpak installed: {tools['sober_flatpak_installed']} ({tools['sober_flatpak_arch_output']})",
        f"ADB installed: {tools['adb_installed']}",
        f"Vulkan probe: {graphics['vulkan_status']}",
    ]
    if graphics["vulkan_summary"]:
        lines.extend(f"  {line}" for line in graphics["vulkan_summary"])
    elif graphics["vulkan_probe_output"]:
        lines.append(f"  {graphics['vulkan_probe_output']}")
    lines.extend([
        "",
        "No packages were installed, no settings were changed, and Roblox was not launched.",
        "An Android candidate is not proof that Roblox will install or run on this device.",
    ])
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Read-only Roblox/Linux compatibility report")
    parser.add_argument("--json", action="store_true", help="print machine-readable JSON")
    parser.add_argument("--output", type=Path, help="save the report to this explicitly chosen path")
    args = parser.parse_args(argv)

    report = collect_report()
    rendered = json.dumps(report, indent=2, sort_keys=True) if args.json else format_report(report)

    if args.output:
        destination = args.output.expanduser()
        try:
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_text(rendered + "\n", encoding="utf-8")
        except OSError as error:
            print(f"Unable to write report: {error}", file=sys.stderr)
            return 1
        print(f"Report saved to {destination}")
    else:
        print(rendered)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
