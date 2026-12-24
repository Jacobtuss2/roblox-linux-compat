#!/usr/bin/env python3
"""Verify the pinned KonstaKANG AOSP 17 Raspberry Pi 5 archive without flashing it."""

from __future__ import annotations

import argparse
import hashlib
import hmac
import sys
import zipfile
from pathlib import Path


RELEASE_PAGE = "https://konstakang.com/devices/rpi5/AOSP17/"
EXPECTED_FILENAME = "AOSP17-20261208-KonstaKANG-rpi5.zip"
EXPECTED_SHA256 = "8f309be7cd7c6ad54f1dd2c2d09133ea508f8636bf611a1ae5f7e17584552a1c"


def sha256_file(path: Path, chunk_size: int = 8 * 1024 * 1024) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(chunk_size), b""):
            digest.update(chunk)
    return digest.hexdigest()


def verify_archive(
    archive_path: str | Path,
    expected_sha256: str = EXPECTED_SHA256,
) -> tuple[bool, str | None, str]:
    path = Path(archive_path).expanduser()

    if not path.is_file():
        return False, None, f"Not a readable regular file: {path}"

    if not zipfile.is_zipfile(path):
        return False, None, "The selected file is not a valid ZIP archive."

    try:
        actual = sha256_file(path)
    except OSError as error:
        return False, None, f"Could not read the archive: {error}"

    if not hmac.compare_digest(actual.lower(), expected_sha256.lower()):
        return (
            False,
            actual,
            "SHA-256 mismatch. Do not flash or extract this archive; "
            "download a fresh copy from the official release page.",
        )

    return True, actual, "Archive matches the pinned SHA-256 from the official release page."


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Verify the official Raspberry Pi 5 Android 17 archive; does not flash media."
    )
    parser.add_argument("archive", type=Path, help="Path to the downloaded ZIP archive")
    args = parser.parse_args(argv)

    valid, actual, message = verify_archive(args.archive)
    print(f"File: {args.archive.expanduser()}")
    print(f"Expected release: {EXPECTED_FILENAME}")
    print(f"Expected SHA-256: {EXPECTED_SHA256}")
    if actual:
        print(f"Actual SHA-256:   {actual}")
    print(message)
    if valid:
        print("Verification passed. No files were extracted and no storage devices were modified.")
        return 0

    print(f"Official release page: {RELEASE_PAGE}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
