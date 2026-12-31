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
- Phase 5 — Android-safe layout, reduced tap highlight, offline typography, accessible focus states, app icon metadata and reduced-motion support.\n- Phase 6 — Daily official-portal reachability monitoring with domain allowlists and manual vacancy verification; no automatic vacancy publishing.\n- Phase 7 — Improved preliminary eligibility ranking with conservative review outcomes for uncertain age relaxations and notification-specific rules.\n- Phase 8 — Offline source-health status, local reminder improvements, and Android back navigation. Reminders display while the app is open; guaranteed background delivery is not claimed.\n- Phase 9 — Release checklist, versioned app metadata, debug APK build and release-security guidance.\n- Android packaging — Capacitor Android project generation and debug APK build through GitHub Actions.
- Phase 10 — Admin-only URL intake with AI extraction of official HTML pages and linked PDFs, evidence preview and review-only drafts.
- Phase 11 — Explicit repository-owner approval and deterministic publication gates for AI-extracted vacancies.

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

The debug APK is for testing and direct installation. It is not a signed Google Play release. The current candidate version is 0.8.3 (Android versionCode 3). A production release requires a protected signing key and release configuration; never commit signing credentials to this public repository.

## Manually add and publish jobs

All vacancy crawling and scheduled full-scan publishing have been disabled. The repository now uses the root `job.json` file as the only input for new or edited vacancy records.

1. Edit `job.json` on the `main` branch.
2. Add one job object inside the `jobs` array, using the agreed EXAM PULSE JSON schema. You can add multiple objects.
3. Commit the change to `main`.
4. GitHub Actions automatically imports the records into `data/jobs.json`, validates them, runs the publisher and updates both `data/published-jobs.json` and `app/data/published-jobs.json`.
5. Check the **EXAM PULSE manual JSON publishing pipeline** workflow. A failed validation leaves the public app feed unchanged.

Use a stable unique `id` for each job. Reusing an existing ID updates that record; a new ID adds a record. Keep official notification and application URLs accurate. A job appears in the app only when it has a valid title, a valid application URL and an application closing date, and passes source-domain validation. Upcoming jobs are held until their application start date; expired/rejected/closed records are not shown as open vacancies.

The app consumes the generated `app/data/published-jobs.json` feed. Do not edit the generated feed files directly; edit `job.json` instead.

## Exam updates (hall tickets, exam dates and notices)

Add exam announcements to the `updates` array in the root `job.json`. These records are imported separately from vacancies and published to `data/exam-updates.json` and `app/data/exam-updates.json`. Exam updates do not require vacancy application dates or vacancy counts. The Android app displays published records under **Exam Updates**, with separate official information and download links. Use HTTPS official-government notification URLs and HTTPS destination links; never put candidate credentials or personal data in this JSON.

## Recruitment data status

The published feed contains only records that pass the manual official-notification verification gate. The feed is refreshed centrally; reachability or a discovered link alone never proves a vacancy. Eligibility matching is preliminary; the recruiting authority makes the final decision.

## Repository independence

EXAM PULSE is a clean, separate project. Do not copy, move, or reuse files, credentials, signing keys, or build artifacts from DAYKIT.


## Vacancy publishing automation

The daily vacancy discovery, Tamilanguide import, official-portal crawling and scheduled automatic publishing steps are disabled. The publishing workflow runs when `job.json` changes on `main`, or when manually dispatched from GitHub Actions. It does not crawl recruitment websites or discover vacancies.

## Launch and monetization readiness

- Recruitment cards distinguish upcoming applications from open applications and expired applications using official start/end dates.
- Play Store submissions from 31 August 2026 require target API 36 or higher; Android packaging sets compile and target SDK to API 36.
- No advertising SDK is active yet. Do not use placeholder IDs or treat test ads as revenue. Add the real AdMob App ID, ad-unit IDs and updated privacy disclosures only after account setup.
- The privacy page is included at app/privacy.html. Publish it at a public HTTPS URL and add the same URL to Play Console before submission.
- The current workflow creates a debug APK only. Production needs a signed Android App Bundle, Play Console declarations and review.

## Release readiness

Before a public release:
1. Run the Phase 4 checks and Android debug build workflows.
2. Install the generated APK on a real Android device; verify status-bar spacing, back navigation, English/Tamil, light/dark/system themes, offline browsing, backup restore and reminders.
3. Verify the official-source monitor report and manually review any changed portals.
4. Confirm privacy/disclaimer text, app icon, package ID and version.
5. Create a signed release build only after configuring a privately stored Android signing key and passwords in repository Actions secrets. Never commit keystores or signing secrets.
6. Test the signed release on a clean device before Play Store submission.

The current workflow produces a **debug APK for testing**, not a Play Store-ready signed release. Background reminders are not guaranteed; the app does not currently include a server or push-notification service.


## Shared feed and Android background refresh

- All installations consume the generated shared feed at `app/data/published-jobs.json`.
- The manual JSON publishing workflow updates that feed after `job.json` is changed and validation succeeds.
- The Android app refreshes the shared feed when opened/foregrounded and uses its offline cache when offline. Android background polling may be delayed by system battery and network policies; an exact refresh time is not guaranteed.
- Optional Firebase Cloud Messaging topic alerts use the topic `exam_pulse_all_users` when Firebase secrets are configured. Push alerts are not required for feed publishing.

## Public web app and privacy policy

The static app and privacy policy can be published from the app directory with the GitHub Pages workflow. In repository Settings → Pages, set the build/deployment source to GitHub Actions, then run the “Deploy EXAM PULSE web app and privacy page” workflow manually. The expected privacy URL is https://mahaveerfamily1224-cpu.github.io/EXAM-PULSE/privacy.html after the first successful deployment. Add that exact public HTTPS URL to the Play Console privacy-policy field.


## Same-day Play Store release preparation

A protected workflow is available at `.github/workflows/release-aab.yml`. It builds a signed Play Store Android App Bundle only after the following GitHub Actions secrets are configured:
- `ANDROID_KEYSTORE_BASE64`
- `ANDROID_KEYSTORE_PASSWORD`
- `ANDROID_KEY_ALIAS`
- `ANDROID_KEY_PASSWORD`

Create an upload keystore locally and keep the original file in a safe offline backup. Never commit it to this repository. Example (run locally, not in GitHub Actions):
```bash
keytool -genkeypair -v -keystore exam-pulse-upload.jks -alias exam-pulse-upload -keyalg RSA -keysize 2048 -validity 10000
base64 -w0 exam-pulse-upload.jks
```
On Windows PowerShell, encode it with:
```powershell
[Convert]::ToBase64String([IO.File]::ReadAllBytes("exam-pulse-upload.jks"))
```
Save the base64 output as `ANDROID_KEYSTORE_BASE64`, and save the password and alias values in the other three Actions secrets. Then run **Build signed EXAM PULSE Play Store AAB** from the Actions tab. The workflow deliberately stops if any signing secret is missing.

## GitHub Pages setup

The workflow `.github/workflows/deploy-pages.yml` deploys the app and `privacy.html`. In repository Settings → Pages, select **GitHub Actions** as the build and deployment source. After a successful deployment, verify:
`https://mahaveerfamily1224-cpu.github.io/EXAM-PULSE/privacy.html`

## Play Console submission gate

Before production submission, verify the signed AAB on a clean Android device, complete the Play Console store listing and app-content declarations (including Data safety, target audience, content rating and app access), enter the public privacy-policy URL, and complete the required testing track/review steps shown by Play Console. The app currently has no advertising SDK; do not claim ads are present or add advertising disclosures until an ad SDK is actually integrated.
