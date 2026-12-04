# EXAM PULSE

**Discover. Verify. Qualify. Apply.**

EXAM PULSE is an India-wide and Tamil Nadu government recruitment discovery app. It is built as a guest-first, offline-capable web app with English and Tamil support.

## Product principles

- Official recruitment notifications are the authority.
- Uncertain eligibility or source information must be marked for review, never presented as verified.
- Local-first operation and cached browsing.
- No account required in v1.
- Target: ₹0 recurring infrastructure cost (subject to GitHub/platform limits).
- English and Tamil; system theme with Light/Dark controls.

## Current implementation

- Phase 1 — repository foundation and documentation: complete.
- Phase 2 — responsive interface, navigation, language and theme controls: implemented.
- Phase 3 — recruitment data schema, official-source registry, candidate discovery, review queue, duplicate checks, validation and publication gate: implemented.
- Phase 4 — verified-only feed integration, search and filters, job details, preliminary eligibility matching, saved jobs, application tracker, exam calendar, local reminders and backup import/export: implemented.
- Web deployment — GitHub Actions workflow publishes the `app/` directory to the `gh-pages` branch: configured.
- Android packaging and release automation: not yet configured.

## Important data status

The published recruitment feed is intentionally empty until vacancies pass the official-source verification and publication process. The app does not invent vacancies or treat aggregator listings as official confirmation. Eligibility matching is preliminary; the recruiting authority makes the final decision.

## Deploy the web app

1. Open **Settings → Pages** in this repository.
2. Under **Build and deployment**, choose **Deploy from a branch**.
3. Select branch **gh-pages** and folder **/(root)**, then save.
4. Open **Actions** and confirm the **Deploy EXAM PULSE web app** workflow completes successfully.
5. The public site will be available at:

   `https://mahaveerfamily1224-cpu.github.io/EXAM-PULSE/`

The workflow validates the app entry point and bundled JSON files, then publishes only the `app/` folder. Future changes under `app/` automatically trigger another deployment. A manual run is also available through Actions → Deploy EXAM PULSE web app → Run workflow.

## Planned technology

HTML, CSS, JavaScript, Capacitor, Python utility scripts and GitHub Actions.

## Independence

This repository is independent. Do not copy, move, or reuse files, credentials, signing keys, or assets from DAYKIT.
