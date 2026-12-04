# EXAM PULSE

**Discover. Verify. Qualify. Apply.**

EXAM PULSE is an Android-first government recruitment discovery app for India-wide and Tamil Nadu opportunities.

## Product principles

- Official recruitment notifications are authoritative.
- Uncertain information must be marked for review, never presented as verified.
- Local-first operation and cached browsing.
- No account required in v1.
- English and Tamil.
- Target: ₹0 recurring infrastructure cost, subject to platform limits.

## Current implementation

- Phase 1 — repository foundation and documentation.
- Phase 2 — responsive app interface, navigation, English/Tamil and themes.
- Phase 3 — recruitment data schema, official-source registry, discovery, review queue, duplicate checks, validation and publication gate.
- Phase 4 — verified-only feed integration, search and filters, job details, preliminary eligibility matching, saved jobs, application tracker, exam calendar, local reminders and backup import/export.
- Android packaging — Capacitor Android project generation and debug APK build through GitHub Actions.

## Build Android APK

The repository includes `capacitor.config.json` with `webDir: app` and the Android build workflow at:

`.github/workflows/build-android.yml`

To build:
1. Open the repository's **Actions** tab.
2. Select **Build EXAM PULSE Android APK**.
3. Select **Run workflow** (or wait for a push to the app/build files).
4. Open the completed workflow run.
5. Under **Artifacts**, download `EXAM-PULSE-Android-debug`.
6. Extract the ZIP and install `app-debug.apk` on an Android device. Allow installation from that source if Android asks.

The debug APK is for testing and direct installation. It is not a signed Google Play release. A production release requires a protected signing key and release configuration; never commit signing credentials to this public repository.

## Recruitment data status

The published feed remains intentionally empty until vacancies pass official-source verification and the publication process. No fake or unverified vacancies are displayed. Eligibility matching is preliminary; the recruiting authority makes the final decision.

## Repository independence

EXAM PULSE is a clean, separate project. Do not copy, move, or reuse files, credentials, signing keys, or build artifacts from DAYKIT.
