import hashlib
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src" / "runtime"))

from verify_android_image import verify_archive


class VerifyAndroidImageTests(unittest.TestCase):
    def make_zip(self, path: Path) -> str:
        with zipfile.ZipFile(path, "w") as archive:
            archive.writestr("boot.img", b"test boot image")
            archive.writestr("system.img", b"test system image")
        return hashlib.sha256(path.read_bytes()).hexdigest()

    def test_accepts_zip_with_matching_hash(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "android.zip"
            expected = self.make_zip(path)
            valid, actual, message = verify_archive(path, expected)
            self.assertTrue(valid)
            self.assertEqual(actual, expected)
            self.assertIn("matches", message)

    def test_rejects_hash_mismatch(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "android.zip"
            self.make_zip(path)
            valid, actual, message = verify_archive(path, "0" * 64)
            self.assertFalse(valid)
            self.assertIsNotNone(actual)
            self.assertIn("mismatch", message)

    def test_rejects_non_zip_file(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "not-a-zip.zip"
            path.write_text("not a zip", encoding="utf-8")
            valid, actual, message = verify_archive(path)
            self.assertFalse(valid)
            self.assertIsNone(actual)
            self.assertIn("valid ZIP", message)

    def test_rejects_missing_file(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "missing.zip"
            valid, actual, message = verify_archive(path)
            self.assertFalse(valid)
            self.assertIsNone(actual)
            self.assertIn("regular file", message)


if __name__ == "__main__":
    unittest.main()
