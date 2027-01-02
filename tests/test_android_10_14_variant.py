from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]


class Android1014VariantConfigTests(unittest.TestCase):
    def test_minimum_and_target_sdk_are_android_10_to_14(self):
        gradle = (ROOT / "app/build.gradle.kts").read_text(encoding="utf-8")
        self.assertRegex(gradle, r"minSdk\s*=\s*29\b")
        self.assertRegex(gradle, r"targetSdk\s*=\s*34\b")
        self.assertRegex(gradle, r"compileSdk\s*=\s*34\b")

    def test_application_id_is_isolated_from_current_release(self):
        gradle = (ROOT / "app/build.gradle.kts").read_text(encoding="utf-8")
        match = re.search(r'applicationId\s*=\s*"([^"]+)"', gradle)
        self.assertIsNotNone(match)
        self.assertEqual(match.group(1), "com.voxellive.independent.android1014")
        self.assertNotEqual(match.group(1), "com.voxellive.independent")

    def test_only_arm64_payload_is_declared(self):
        gradle = (ROOT / "app/build.gradle.kts").read_text(encoding="utf-8")
        self.assertIn('abiFilters += listOf("arm64-v8a")', gradle)

    def test_dedicated_manifest_label(self):
        manifest = (ROOT / "app/src/main/AndroidManifest.xml").read_text(encoding="utf-8")
        self.assertIn('android:label="VoxelLive Android 10-14"', manifest)


if __name__ == "__main__":
    unittest.main()
