"""Configure a signed Android App Bundle build from protected GitHub Actions secrets."""
import base64
import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
APP_GRADLE = ROOT / "android/app/build.gradle"
KEYSTORE = ROOT / "android/app/exam-pulse-release.keystore"


def main():
    encoded = os.environ.get("ANDROID_KEYSTORE_BASE64", "").strip()
    values = {
        "ANDROID_KEYSTORE_PASSWORD": os.environ.get("ANDROID_KEYSTORE_PASSWORD", ""),
        "ANDROID_KEY_ALIAS": os.environ.get("ANDROID_KEY_ALIAS", ""),
        "ANDROID_KEY_PASSWORD": os.environ.get("ANDROID_KEY_PASSWORD", ""),
    }
    missing = [name for name, value in {"ANDROID_KEYSTORE_BASE64": encoded, **values}.items() if not value]
    if missing:
        raise SystemExit("Missing protected signing secrets: " + ", ".join(missing))
    if not APP_GRADLE.is_file():
        raise SystemExit("Generated Android app build.gradle is missing.")
    try:
        raw = base64.b64decode(encoded, validate=True)
    except Exception as exc:
        raise SystemExit("ANDROID_KEYSTORE_BASE64 is not valid base64.") from exc
    if len(raw) < 1024:
        raise SystemExit("Decoded Android keystore is unexpectedly small.")
    KEYSTORE.write_bytes(raw)
    text = APP_GRADLE.read_text(encoding="utf-8")
    if "signingConfigs {" in text:
        raise SystemExit("Signing configuration already exists; refusing to duplicate it.")
    block = """    signingConfigs {
        release {
            storeFile file("exam-pulse-release.keystore")
            storePassword System.getenv("ANDROID_KEYSTORE_PASSWORD")
            keyAlias System.getenv("ANDROID_KEY_ALIAS")
            keyPassword System.getenv("ANDROID_KEY_PASSWORD")
        }
    }

"""
    match = re.search(r"(?m)^\s*buildTypes\s*\{", text)
    if not match:
        raise SystemExit("Could not locate Android buildTypes block.")
    text = text[:match.start()] + block + text[match.start():]
    build_types = re.search(r"(?m)^\s*buildTypes\s*\{", text)
    release = re.compile(r"(?m)^(\s*)release\s*\{").search(text, build_types.end()) if build_types else None
    if not release:
        raise SystemExit("Could not locate Android release build type.")
    indent = release.group(1) + "    "
    text = text[:release.end()] + "\n" + indent + "signingConfig signingConfigs.release" + text[release.end():]
    text, code_count = re.subn(r"(?m)^\s*versionCode\s+\d+", "        versionCode 4", text, count=1)
    text, name_count = re.subn(r'(?m)^\s*versionName\s+[^\n]+', '        versionName "0.8.4"', text, count=1)
    if code_count != 1 or name_count != 1:
        raise SystemExit("Could not safely set release versionCode/versionName.")
    APP_GRADLE.write_text(text, encoding="utf-8")
    print("Signed AAB configuration prepared (version 0.8.4, code 4). Keystore remains on the ephemeral runner.")


if __name__ == "__main__":
    main()
