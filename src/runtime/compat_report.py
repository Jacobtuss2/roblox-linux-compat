#!/usr/bin/env python3
"""Read-only Raspberry Pi / Cordial ARM64 compatibility preflight."""

from __future__ import annotations

import argparse
import json
import os
import platform
import re
import shutil
import subprocess
import sys
from pathlib import Path


CORDIAL_REPO = "https://github.com/luohoa97/cordial"
CORDIAL_MULTIARCH = "https://github.com/luohoa97/cordial/blob/main/docs/multiarch.md"
CORDIAL_PI5_REPORT = "https://github.com/luohoa97/cordial/issues/123"
SOBER_INSTALLATION = "https://vinegarhq.org/Sober/Installation.html"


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


def get_page_size() -> int | None:
    try:
        return int(os.sysconf("SC_PAGE_SIZE"))
    except (ValueError, OSError, AttributeError):
        return None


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
        if re.search(
            r"deviceName|apiVersion|driverName|driverInfo|error|failed",
            line,
            re.IGNORECASE,
        ):
            selected.append(line.strip())
        if len(selected) >= 8:
            break
    if selected:
        return selected
    return [line.strip() for line in output.splitlines()[:5] if line.strip()]


def assess_platform(
    architecture: str,
    model: str,
    cordial_installed: bool = False,
    page_size: int | None = None,
) -> dict[str, object]:
    is_pi5 = "raspberry pi 5" in model.lower()

    if architecture == "arm64":
        cordial_status = "installed" if cordial_installed else "arm64_package_available"
        if is_pi5:
            overall = "CORDIAL_ARM64_PI5_COMMUNITY_TESTED"
        else:
            overall = "CORDIAL_ARM64_HARDWARE_NOT_CONFIRMED"
    elif architecture == "x86_64":
        cordial_status = "x86_64_package_available"
        overall = "CORDIAL_X86_64_PATH"
    else:
        cordial_status = "unsupported_architecture"
        overall = "NO_CORDIAL_PACKAGE_FOR_HOST_ARCHITECTURE"

    return {
        "cordial": {
            "status": cordial_status,
            "detail": (
                "Cordial provides a native ARM64 Linux runtime for Roblox's Android ARM64 engine. "
                "A Raspberry Pi 5 user reported that the Debian package signed in and rendered a 3D game. "
                "This is unofficial community evidence, not a Roblox-supported configuration."
                if is_pi5 and architecture == "arm64"
                else "Cordial publishes an ARM64 package. The detected hardware has not been confirmed by this project."
                if architecture == "arm64"
                else "Cordial also publishes an x86-64 build; this repository's primary target is Raspberry Pi 5."
                if architecture == "x86_64"
                else "Cordial publishes x86-64 and ARM64 packages only."
            ),
            "reference": CORDIAL_REPO,
            "pi5_report": CORDIAL_PI5_REPORT,
        },
        "sober": {
            "status": "unsupported_architecture" if architecture == "arm64" else "not_targeted",
            "detail": (
                "Sober's published Linux build does not support ARM processors. Use the ARM64 Cordial package instead."
                if architecture == "arm64"
                else "Sober is not the runtime selected by this Raspberry Pi project."
            ),
            "reference": SOBER_INSTALLATION,
        },
        "wine_roblox_player": {
            "status": "blocked_by_hyperion",
            "detail": "The old Wine Player path is retired; this project will not attempt an anti-cheat bypass.",
        },
        "page_size_warning": (
            "16 KiB pages detected. Cordial's ARM64 notes currently describe an unresolved "
            "engine memory-protection concern on the 16 KiB linker path."
            if page_size == 16384
            else None
        ),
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
    page_size = get_page_size()
    session_type = os.environ.get("XDG_SESSION_TYPE", "unset")
    wayland_display = os.environ.get("WAYLAND_DISPLAY", "unset")

    vulkan_path = shutil.which("vulkaninfo")
    if vulkan_path:
        vulkan_probe = probe([vulkan_path, "--summary"])
        vulkan_summary = summarize_vulkan(str(vulkan_probe["output"]))
        vulkan_status = "probe_succeeded" if vulkan_probe["returncode"] == 0 else "probe_not_confirmed"
    else:
        vulkan_probe = {"available": False, "returncode": None, "output": "vulkaninfo not installed"}
        vulkan_summary = []
        vulkan_status = "tool_missing"

    cordial_path = shutil.which("cordial")
    cordial_version = probe([cordial_path, "--version"]) if cordial_path else {
        "available": False,
        "returncode": None,
        "output": "Cordial not installed",
    }
    dpkg_path = shutil.which("dpkg")
    dpkg_arch = probe([dpkg_path, "--print-architecture"]) if dpkg_path else {
        "available": False,
        "returncode": None,
        "output": "dpkg not installed",
    }

    report = {
        "schema_version": 2,
        "system": {
            "model": model,
            "architecture": architecture,
            "machine": platform.machine(),
            "os_name": os_release.get("PRETTY_NAME", os_release.get("NAME", "Unknown")),
            "os_version": os_release.get("VERSION_ID", "Unknown"),
            "kernel": kernel,
            "memory_gib": memory_gib,
            "kernel_page_size_bytes": page_size,
            "session_type": session_type,
            "wayland_display": wayland_display,
        },
        "graphics": {
            "vulkan_status": vulkan_status,
            "vulkan_summary": vulkan_summary,
            "vulkan_probe_output": vulkan_probe["output"],
        },
        "tools": {
            "cordial_installed": bool(cordial_path),
            "cordial_path": cordial_path,
            "cordial_version_output": cordial_version["output"],
            "dpkg_architecture": dpkg_arch["output"],
            "vulkaninfo_installed": bool(vulkan_path),
        },
        "assessment": assess_platform(
            architecture,
            model,
            cordial_installed=bool(cordial_path),
            page_size=page_size,
        ),
        "report_is_read_only": True,
    }
    return report


def format_report(report: dict[str, object]) -> str:
    system = report["system"]
    graphics = report["graphics"]
    tools = report["tools"]
    assessment = report["assessment"]
    memory = system["memory_gib"]
    memory_text = f"{memory} GiB" if memory is not None else "unknown"
    page_size = system["kernel_page_size_bytes"]
    page_text = f"{page_size} bytes" if page_size else "unknown"

    lines = [
        "Roblox Linux compatibility preflight — Raspberry Pi 5",
        "=====================================================",
        f"Device: {system['model']}",
        f"Architecture: {system['architecture']} ({system['machine']})",
        f"OS: {system['os_name']} {system['os_version']}",
        f"Kernel: {system['kernel']}",
        f"Memory: {memory_text}",
        f"Kernel page size: {page_text}",
        f"Desktop session: {system['session_type']}",
        f"Wayland display: {system['wayland_display']}",
        "",
        "Runtime assessment",
        "-------------------",
        f"Cordial: {assessment['cordial']['status']}",
        f"  {assessment['cordial']['detail']}",
        f"Sober: {assessment['sober']['status']} — {assessment['sober']['detail']}",
        "Wine Roblox Player: retired / blocked; not used.",
        f"Overall: {assessment['overall']}",
        "",
        "Installed tools",
        "---------------",
        f"Cordial path: {tools['cordial_path'] or 'not installed'}",
        f"Cordial version: {tools['cordial_version_output']}",
        f"Debian package architecture: {tools['dpkg_architecture']}",
        f"Vulkan info installed: {tools['vulkaninfo_installed']}",
        f"Vulkan probe: {graphics['vulkan_status']}",
    ]
    if graphics["vulkan_summary"]:
        lines.extend(f"  {line}" for line in graphics["vulkan_summary"])
    elif graphics["vulkan_probe_output"]:
        lines.append(f"  {graphics['vulkan_probe_output']}")

    if assessment["page_size_warning"]:
        lines.extend(["", "UPSTREAM CORDIAL CAVEAT", "----------------------", assessment["page_size_warning"]])

    lines.extend([
        "",
        "Cordial is unofficial and its maintainers warn of account-ban risk.",
        "This report did not install software, change settings, or launch Roblox.",
    ])
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Read-only Raspberry Pi / Cordial compatibility report")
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
