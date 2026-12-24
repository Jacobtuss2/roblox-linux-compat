import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src" / "runtime"))

import compat_report


class ParseTests(unittest.TestCase):
    def test_parse_os_release(self):
        values = compat_report.parse_os_release(
            'NAME="Raspberry Pi OS"\nVERSION_ID="13"\n# ignored\nID=debian\n'
        )
        self.assertEqual(values["NAME"], "Raspberry Pi OS")
        self.assertEqual(values["VERSION_ID"], "13")
        self.assertEqual(values["ID"], "debian")

    def test_parse_arm_cpu_features(self):
        features = compat_report.parse_cpu_flags(
            "processor : 0\nFeatures : fp asimd aes pmull sha1 sha2 crc32\n"
        )
        self.assertIn("asimd", features)
        self.assertNotIn("sse4_1", features)

    def test_parse_x86_cpu_flags(self):
        features = compat_report.parse_cpu_flags("flags : fpu sse4_1 sse4_2 avx\n")
        self.assertIn("sse4_1", features)
        self.assertIn("sse4_2", features)

    def test_parse_memory(self):
        self.assertEqual(compat_report.parse_memory_gib("MemTotal: 8388608 kB\n"), 8.0)
        self.assertIsNone(compat_report.parse_memory_gib("MemFree: 1024 kB\n"))


class AssessmentTests(unittest.TestCase):
    def test_pi5_arm64_selects_cordial(self):
        result = compat_report.assess_platform(
            "arm64", "Raspberry Pi 5 Model B Rev 1.1", page_size=16384
        )
        self.assertEqual(result["cordial"]["status"], "arm64_package_available")
        self.assertEqual(result["sober"]["status"], "unsupported_architecture")
        self.assertEqual(result["overall"], "CORDIAL_ARM64_PI5_COMMUNITY_TESTED")
        self.assertIn("16 KiB pages", result["page_size_warning"])

    def test_cordial_installed_state(self):
        result = compat_report.assess_platform(
            "arm64", "Raspberry Pi 5 Model B Rev 1.1", cordial_installed=True
        )
        self.assertEqual(result["cordial"]["status"], "installed")

    def test_arm64_unknown_board_does_not_claim_pi5_validation(self):
        result = compat_report.assess_platform("arm64", "Unknown ARM Board")
        self.assertEqual(result["cordial"]["status"], "arm64_package_available")
        self.assertEqual(result["overall"], "CORDIAL_ARM64_HARDWARE_NOT_CONFIRMED")

    def test_x86_64_is_not_mislabeled_as_arm(self):
        result = compat_report.assess_platform("x86_64", "Desktop PC")
        self.assertEqual(result["cordial"]["status"], "x86_64_package_available")
        self.assertEqual(result["overall"], "CORDIAL_X86_64_PATH")

    def test_unsupported_architecture_is_reported(self):
        result = compat_report.assess_platform("riscv64", "Test board")
        self.assertEqual(result["cordial"]["status"], "unsupported_architecture")
        self.assertEqual(result["overall"], "NO_CORDIAL_PACKAGE_FOR_HOST_ARCHITECTURE")

    def test_wine_block_is_architecture_independent(self):
        for architecture in ("arm64", "x86_64", "unknown"):
            result = compat_report.assess_platform(architecture, "Test device")
            self.assertEqual(result["wine_roblox_player"]["status"], "blocked_by_hyperion")


if __name__ == "__main__":
    unittest.main()
