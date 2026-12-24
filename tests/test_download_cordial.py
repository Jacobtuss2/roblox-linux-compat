import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src" / "runtime"))

from download_cordial import DownloadError, select_arm64_deb, verify_file


class CordialReleaseTests(unittest.TestCase):
    def release(self, assets=None):
        return {
            "tag_name": "v0.37.2",
            "draft": False,
            "prerelease": False,
            "assets": assets if assets is not None else [
                {
                    "name": "cordial_0.37.2-1_arm64.deb",
                    "digest": "sha256:" + "a" * 64,
                    "browser_download_url": (
                        "https://github.com/luohoa97/cordial/releases/download/"
                        "v0.37.2/cordial_0.37.2-1_arm64.deb"
                    ),
                }
            ],
        }

    def test_selects_only_arm64_deb(self):
        selected = select_arm64_deb(self.release())
        self.assertEqual(selected["name"], "cordial_0.37.2-1_arm64.deb")
        self.assertEqual(selected["tag"], "v0.37.2")
        self.assertEqual(selected["digest"], "a" * 64)

    def test_rejects_missing_arm64_deb(self):
        with self.assertRaisesRegex(DownloadError, "found 0"):
            select_arm64_deb(self.release(assets=[]))

    def test_rejects_duplicate_arm64_deb_assets(self):
        asset = self.release()["assets"][0]
        with self.assertRaisesRegex(DownloadError, "found 2"):
            select_arm64_deb(self.release(assets=[asset, asset]))

    def test_rejects_invalid_digest(self):
        asset = self.release()["assets"][0].copy()
        asset["digest"] = "sha1:" + "a" * 40
        with self.assertRaisesRegex(DownloadError, "SHA-256"):
            select_arm64_deb(self.release(assets=[asset]))

    def test_rejects_untrusted_download_host(self):
        asset = self.release()["assets"][0].copy()
        asset["browser_download_url"] = "https://evil.example/cordial.deb"
        with self.assertRaisesRegex(DownloadError, "expected Cordial release"):
            select_arm64_deb(self.release(assets=[asset]))

    def test_verify_file(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "package.deb"
            path.write_bytes(b"test package data")
            import hashlib
            expected = hashlib.sha256(path.read_bytes()).hexdigest()
            self.assertTrue(verify_file(path, expected))
            self.assertFalse(verify_file(path, "0" * 64))


if __name__ == "__main__":
    unittest.main()
