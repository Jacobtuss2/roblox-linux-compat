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
    def test_pi5_arm64_does_not_recommend_wine_or_sober(self):
        result = compat_report.assess_platform(
            "arm64", {"asimd"}, "Raspberry Pi 5 Model B Rev 1.1"
        )
        self.assertEqual(result["wine_roblox_player"]["status"], "blocked_by_hyperion")
        self.assertEqual(result["sober"]["status"], "unsupported_architecture")
        self.assertEqual(result["android_pi5"]["status"], "candidate_not_tested")
        self.assertEqual(result["overall"], "ANDROID_EXTERNAL_BOOT_CANDIDATE_NOT_TESTED")

    def test_x86_needs_sse41(self):
        result = compat_report.assess_platform("x86_64", {"sse2"}, "Desktop PC")
        self.assertEqual(result["sober"]["status"], "missing_sse4_1")

    def test_x86_sse41_only_passes_cpu_minimum_not_full_runtime(self):
        result = compat_report.assess_platform("x86_64", {"sse4_1"}, "Desktop PC")
        self.assertEqual(result["sober"]["status"], "cpu_minimum_met_graphics_unverified")
        self.assertEqual(result["android_pi5"]["status"], "not_assessed_for_this_device")

    def test_wine_block_is_architecture_independent(self):
        for architecture in ("arm64", "x86_64", "unknown"):
            result = compat_report.assess_platform(architecture, set(), "Test device")
            self.assertEqual(result["wine_roblox_player"]["status"], "blocked_by_hyperion")


if __name__ == "__main__":
    unittest.main()
