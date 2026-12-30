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

## Submit a job URL and publish it

1. Open EXAM PULSE and go to **Profile & settings → Admin tools → Submit job URL**.
2. Paste the official recruiting-authority vacancy page or notification PDF URL. HTTPS is required.
3. Continue to GitHub and submit the prefilled **AI Intake** issue while signed in as the repository owner.
4. Wait for the **EXAM PULSE - AI Job URL Intake** workflow. It fetches the page and linked official PDFs, then posts an extraction preview with source evidence and warnings to the issue. The complete JSON draft is available as a workflow artifact and is also saved in the repository review queue path. The repository is public, so submitted URLs, extracted drafts and issue comments are visible to repository visitors.
5. Check the notification number, vacancy count, qualification, dates, official notification PDF and official Apply destination against the source. Never approve an unrelated Apply URL or missing required detail.
6. If every required field and evidence item is correct, add the exact issue comment `/approve` as the repository owner. The approval workflow validates duplicates, source allowlist, evidence, dates and application destination before rebuilding the public feed.
7. If validation fails, the public feed remains unchanged. Read the workflow error, correct the source details and submit a new intake issue.

The Android app contains no GitHub access token. GitHub sign-in is required for secure intake, and only the repository owner can trigger extraction or approve publication. A submitted URL alone never publishes a vacancy. Unverified domains remain pending, and expired vacancies are not published as open applications.

## Recruitment data status

The published feed contains only records that pass the manual official-notification verification gate. The feed is refreshed centrally; reachability or a discovered link alone never proves a vacancy. Eligibility matching is preliminary; the recruiting authority makes the final decision.

## Repository independence

EXAM PULSE is a clean, separate project. Do not copy, move, or reuse files, credentials, signing keys, or build artifacts from DAYKIT.


## Daily official source checks

The workflow `.github/workflows/official-source-monitor.yml` checks enabled official recruitment portals daily (and can be run manually). It records HTTP reachability, check time and a content hash in `data/source-checks.json` and `app/data/source-checks.json`.

**Important:** a reachable or changed portal does not prove that a vacancy exists. The monitor never extracts or publishes vacancies. A human must inspect the original official notification, confirm dates and eligibility, and pass the existing verification/publication gate before a record appears in the app.

## Launch and monetization readiness

- Recruitment cards distinguish upcoming applications from open applications and expired applications using official start/end dates.
- Play Store submissions from 31 August 2026 require target API 36 or higher; Android packaging sets compile and target SDK to API 36.
- No advertising SDK is active yet. Do not use placeholder IDs or treat test ads as revenue. Add the real AdMob App ID, ad-unit IDs and updated privacy disclosures only after account setup.
- The privacy page is included at app/privacy.html. Publish it at a public HTTPS URL and add the same URL to Play Console before submission.
- The current workflow creates a debug APK only. Production needs a signed Android App Bundle, Play Console declarations and review.

## Stage 6.3 app experience

- The Updates screen separates verified result notices, admit cards and answer keys.
- Source Health displays the latest portal reachability result, region, HTTP status and categorized diagnostic. Reachability is not proof of an active vacancy.
- Profile → Admin tools → Review drafts opens a read-only AI intake queue. Draft approval still requires the repository owner to inspect evidence and comment `/approve` on the GitHub issue; the workflow independently validates the draft.
- The admin review page is cached in the service-worker shell. It needs an internet connection to read the public GitHub issue queue and saved draft JSON.

## Stage 6.4 Android behaviour

- The Android debug build uses API 36 compile/target settings and WorkManager for best-effort background feed refresh.
- Android periodic work is subject to OS scheduling and network/battery constraints; it is not an exact-time notification service.
- Native status-bar safe-area spacing and app icon generation are included in the build script.
- Physical-device verification is still required for hardware back, notification permission, offline behaviour and responsive layouts.

## Signed Android App Bundle workflow

A manual workflow is provided at `.github/workflows/build-android-release.yml`. Before running it, create a private Android upload/release keystore and configure these GitHub Actions repository secrets:

- `ANDROID_KEYSTORE_BASE64` — base64-encoded keystore file.
- `ANDROID_KEYSTORE_PASSWORD` — keystore password.
- `ANDROID_KEY_ALIAS` — key alias.
- `ANDROID_KEY_PASSWORD` — key password.

Keep the original keystore and passwords in a secure offline backup. Never commit the keystore or put passwords in workflow files. The workflow writes the decoded key only to its temporary runner, builds version 0.8.4 (versionCode 4), and uploads the signed AAB as a short-retention artifact. Do not run the release workflow until the signing secrets are configured and the debug build has passed physical-device testing.

The signed AAB is only a build artifact; it does not submit the app to Google Play. Play Console listing, privacy policy hosting, Data Safety declarations, target audience/content declarations, and any AdMob account/ad-unit configuration still require owner review and setup. Ads remain disabled unless a valid AdMob configuration is supplied.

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

- The daily cloud discovery workflow is scheduled for **13:00 IST**. It updates the single public published-jobs feed for every installation.
- The Android build includes a native WorkManager task that fetches that same feed in the background. Android enforces a 15-minute minimum periodic interval and may delay execution because of Doze, battery optimization, network availability, or force-stop; it is not an exact 13:00 device timer.
- When the app is opened or returns to the foreground, it refreshes the live feed and updates the native offline cache. If the network is unavailable, the last cached feed is used.
- Optional Firebase Cloud Messaging topic alerts use the topic `exam_pulse_all_users`. Users opt in from Profile & settings after Firebase is configured.
- To enable FCM, add two GitHub Actions repository secrets:
  1. `FIREBASE_ANDROID_CONFIG_JSON`: the complete Android `google-services.json` file contents for package `in.exampulse.app`.
  2. `FIREBASE_SERVICE_ACCOUNT_JSON`: a Firebase service-account JSON with permission to send Firebase Cloud Messaging messages for the same project. Keep this secret private; never commit it.
- Without those secrets, background feed polling still builds, but push alerts remain disabled.
- Push notifications are sent only when new job IDs enter the published feed. Discovery links in the review queue are not announced as verified vacancies.
- This is background feed refresh, not background recruitment crawling on user devices. The cloud workflow scans sources once centrally; all users consume the same feed.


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
