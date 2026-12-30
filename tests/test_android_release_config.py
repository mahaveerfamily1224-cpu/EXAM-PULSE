import base64
import importlib.util
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("configure_android_release", ROOT / "scripts/configure_android_release.py")
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class AndroidReleaseConfigurationTests(unittest.TestCase):
    def test_signing_config_is_attached_to_release_build_type(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            gradle = root / "build.gradle"
            keystore = root / "exam-pulse-release.keystore"
            gradle.write_text("""android {
    defaultConfig {
        versionCode 3
        versionName "0.8.3"
    }
    buildTypes {
        release {
            minifyEnabled false
        }
        debug {
        }
    }
}
""", encoding="utf-8")
            secrets = {
                "ANDROID_KEYSTORE_BASE64": base64.b64encode(b"x" * 2048).decode("ascii"),
                "ANDROID_KEYSTORE_PASSWORD": "test-store-password",
                "ANDROID_KEY_ALIAS": "exam-pulse",
                "ANDROID_KEY_PASSWORD": "test-key-password",
            }
            with patch.object(MODULE, "APP_GRADLE", gradle), patch.object(MODULE, "KEYSTORE", keystore), patch.dict(os.environ, secrets, clear=False):
                MODULE.main()
            result = gradle.read_text(encoding="utf-8")
            self.assertTrue(keystore.is_file())
            self.assertIn("versionCode 4", result)
            self.assertIn('versionName "0.8.4"', result)
            self.assertIn('storeFile file("exam-pulse-release.keystore")', result)
            self.assertIn("signingConfig signingConfigs.release", result)
            signing_block = result.index("signingConfigs {")
            build_types = result.index("buildTypes {")
            self.assertLess(signing_block, build_types)
            release_type = result.index("release {", build_types)
            self.assertGreater(result.index("signingConfig signingConfigs.release"), release_type)

    def test_missing_secrets_fail_before_keystore_creation(self):
        with tempfile.TemporaryDirectory() as tmp:
            gradle = Path(tmp) / "build.gradle"
            gradle.write_text("android { buildTypes { release { } } }", encoding="utf-8")
            key = Path(tmp) / "missing.keystore"
            with patch.object(MODULE, "APP_GRADLE", gradle), patch.object(MODULE, "KEYSTORE", key), patch.dict(os.environ, {}, clear=True):
                with self.assertRaises(SystemExit):
                    MODULE.main()
            self.assertFalse(key.exists())


if __name__ == "__main__":
    unittest.main()
