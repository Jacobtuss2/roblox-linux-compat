#!/usr/bin/env python3
"""Fetch the latest Cordial ARM64 Debian package and verify GitHub's asset SHA-256."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import re
import subprocess
import sys
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any


RELEASE_API = "https://api.github.com/repos/luohoa97/cordial/releases/latest"
RELEASE_PREFIX = "https://github.com/luohoa97/cordial/releases/download/"
PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_DOWNLOAD_DIR = PROJECT_ROOT / "Downloads" / "Cordial"
MAX_PACKAGE_BYTES = 250 * 1024 * 1024


class DownloadError(RuntimeError):
    pass


def select_arm64_deb(release: dict[str, Any]) -> dict[str, str]:
    if release.get("draft") or release.get("prerelease"):
        raise DownloadError("GitHub returned a draft or prerelease, not a stable release.")

    tag = release.get("tag_name")
    if not isinstance(tag, str) or not re.fullmatch(r"v\d+\.\d+\.\d+", tag):
        raise DownloadError("Release tag is missing or has an unexpected format.")

    assets = release.get("assets")
    if not isinstance(assets, list):
        raise DownloadError("Release response does not contain an asset list.")

    matches = [
        item for item in assets
        if isinstance(item, dict)
        and isinstance(item.get("name"), str)
        and item["name"].endswith("_arm64.deb")
    ]
    if len(matches) != 1:
        raise DownloadError(
            f"Expected exactly one ARM64 Debian package in {tag}; found {len(matches)}."
        )

    asset = matches[0]
    name = asset["name"]
    digest = asset.get("digest")
    url = asset.get("browser_download_url")

    if not re.fullmatch(r"cordial_[0-9]+\.[0-9]+\.[0-9]+-[0-9]+_arm64\.deb", name):
        raise DownloadError(f"Unexpected ARM64 Debian package name: {name}")
    if not isinstance(digest, str) or not re.fullmatch(r"sha256:[0-9a-fA-F]{64}", digest):
        raise DownloadError("GitHub did not publish a usable SHA-256 digest for the package.")
    if not isinstance(url, str) or not url.startswith(f"{RELEASE_PREFIX}{tag}/"):
        raise DownloadError("Package download URL does not point to the expected Cordial release.")

    parsed = urllib.parse.urlparse(url)
    if parsed.scheme != "https" or parsed.netloc != "github.com":
        raise DownloadError("Package download URL is not a trusted HTTPS GitHub URL.")

    return {
        "tag": tag,
        "name": name,
        "digest": digest.removeprefix("sha256:").lower(),
        "url": url,
    }


def sha256_file(path: Path, chunk_size: int = 8 * 1024 * 1024) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(chunk_size), b""):
            digest.update(chunk)
    return digest.hexdigest()


def verify_file(path: Path, expected_sha256: str) -> bool:
    if not re.fullmatch(r"[0-9a-f]{64}", expected_sha256.lower()):
        raise ValueError("Expected SHA-256 must contain exactly 64 hexadecimal characters.")
    return sha256_file(path).lower() == expected_sha256.lower()


def fetch_json(url: str) -> dict[str, Any]:
    request = urllib.request.Request(
        url,
        headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": "roblox-linux-compat-pi5",
            "X-GitHub-Api-Version": "2022-11-28",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            payload = response.read(4 * 1024 * 1024 + 1)
    except Exception as error:
        raise DownloadError(f"Could not query Cordial's GitHub release API: {error}") from error
    if len(payload) > 4 * 1024 * 1024:
        raise DownloadError("GitHub release metadata exceeded the expected size.")
    try:
        parsed = json.loads(payload)
    except json.JSONDecodeError as error:
        raise DownloadError(f"GitHub returned invalid release JSON: {error}") from error
    if not isinstance(parsed, dict):
        raise DownloadError("GitHub release response was not a JSON object.")
    return parsed


def download_asset(url: str, destination: Path, expected_sha256: str) -> None:
    temporary = destination.with_name(destination.name + ".part")
    request = urllib.request.Request(
        url,
        headers={"User-Agent": "roblox-linux-compat-pi5"},
    )
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            final_url = urllib.parse.urlparse(response.geturl())
            if final_url.scheme != "https" or final_url.netloc not in {
                "github.com",
                "release-assets.githubusercontent.com",
            }:
                raise DownloadError("GitHub redirected the package to an unexpected download host.")

            content_length = response.headers.get("Content-Length")
            if content_length and int(content_length) > MAX_PACKAGE_BYTES:
                raise DownloadError("Package download is larger than the safety limit.")

            digest = hashlib.sha256()
            total = 0
            with temporary.open("wb") as output:
                while True:
                    chunk = response.read(1024 * 1024)
                    if not chunk:
                        break
                    total += len(chunk)
                    if total > MAX_PACKAGE_BYTES:
                        raise DownloadError("Package download exceeded the safety limit.")
                    digest.update(chunk)
                    output.write(chunk)

        actual = digest.hexdigest()
        if actual != expected_sha256:
            raise DownloadError(
                f"SHA-256 mismatch for downloaded package. Expected {expected_sha256}, got {actual}. "
                "The file was not kept."
            )
        temporary.replace(destination)
    except Exception:
        try:
            temporary.unlink(missing_ok=True)
        except OSError:
            pass
        raise


def check_arm64_debian() -> None:
    machine = platform.machine().lower()
    if machine not in {"aarch64", "arm64"}:
        raise DownloadError(
            f"This package is for ARM64 Debian. Detected machine architecture: {machine or 'unknown'}."
        )

    dpkg = shutil_which("dpkg")
    if not dpkg:
        raise DownloadError("dpkg was not found; this installer targets Debian/Raspberry Pi OS.")
    result = subprocess.run(
        [dpkg, "--print-architecture"],
        capture_output=True,
        text=True,
        timeout=10,
        check=False,
    )
    if result.returncode != 0 or result.stdout.strip() != "arm64":
        raise DownloadError(
            "The Debian package architecture is not arm64. "
            f"dpkg reported: {(result.stdout or result.stderr).strip() or 'unknown'}."
        )


def shutil_which(command: str) -> str | None:
    import shutil
    return shutil.which(command)


def install_package(path: Path) -> int:
    print()
    print("IMPORTANT: Cordial is unofficial and its maintainers warn that using a third-party")
    print("client carries some risk of a Roblox account ban. Test with a secondary account.")
    print(f"Package: {path}")
    confirmation = input('Type "INSTALL CORDIAL" to install this verified package: ').strip()
    if confirmation != "INSTALL CORDIAL":
        print("Installation cancelled. The verified package remains in Downloads/Cordial.")
        return 0

    command = ["apt-get", "install", "-y", str(path)]
    if os.geteuid() != 0:
        command.insert(0, "sudo")
    try:
        return subprocess.run(command, check=False).returncode
    except OSError as error:
        print(f"Could not start APT: {error}", file=sys.stderr)
        return 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Download and SHA-256 verify Cordial's ARM64 Debian package."
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=DEFAULT_DOWNLOAD_DIR,
        help="download directory (default: Downloads/Cordial inside this repository)",
    )
    parser.add_argument(
        "--install",
        action="store_true",
        help="after verification, ask for explicit confirmation before APT installation",
    )
    args = parser.parse_args(argv)

    try:
        check_arm64_debian()
        release = fetch_json(RELEASE_API)
        asset = select_arm64_deb(release)

        output_dir = args.output_dir.expanduser().resolve()
        output_dir.mkdir(parents=True, exist_ok=True)
        destination = output_dir / asset["name"]

        print(f"Cordial release: {asset['tag']}")
        print(f"ARM64 package:   {asset['name']}")
        print(f"Expected SHA256: {asset['digest']}")
        print(f"Destination:     {destination}")

        if destination.exists():
            if not verify_file(destination, asset["digest"]):
                raise DownloadError(
                    f"{destination} already exists but does not match the release digest. "
                    "It was left untouched; inspect or remove it manually before retrying."
                )
            print("Existing package already matches the release digest.")
        else:
            download_asset(asset["url"], destination, asset["digest"])
            print("Download verified against GitHub's release asset SHA-256.")

        if args.install:
            return install_package(destination)

        print()
        print("No software was installed. Review the file, then install it explicitly with:")
        print(f"  sudo apt install ./{destination.relative_to(PROJECT_ROOT) if destination.is_relative_to(PROJECT_ROOT) else destination}")
        print()
        print("Cordial also publishes a cosign-signed SHA256SUMS file. See:")
        print("  https://github.com/luohoa97/cordial/blob/main/docs/install.md#check-what-you-downloaded")
        return 0

    except (DownloadError, OSError, subprocess.TimeoutExpired) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
