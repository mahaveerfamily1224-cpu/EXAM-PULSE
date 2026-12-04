# EXAM PULSE — Architecture

## Product baseline
- Coverage: India-wide and Tamil Nadu government recruitment.
- Audience: general public; eligibility matching is optional.
- Access: guest-only in v1; no account system.
- Languages: English and Tamil.
- Theme: system default with Light/Dark override.
- Offline: cache previously downloaded data; browsing cached records must remain possible.
- Cost target: ₹0 recurring infrastructure cost.

## Planned repository layout
```text
app/
  index.html
  manifest.json
  assets/
  styles/
    main.css
    components.css
    themes.css
  src/
    app.js
    router.js
    storage.js
    jobs.js
    eligibility.js
    calendar.js
    notifications.js
    translations.js
    backup.js
data/
  jobs.json
  categories.json
  exam-calendar.json
sources/
  sources.json
scripts/
  source_checker.py
  extractor.py
  duplicate_checker.py
  validator.py
  publisher.py
.github/workflows/
  daily-source-check.yml
  build-android.yml
docs/
  architecture.md
  data-policy.md
  source-verification.md
```

## Planned technology
- Frontend: HTML, CSS and JavaScript.
- Mobile packaging: Capacitor.
- Data: version-controlled public JSON plus device-local storage/cache.
- Automation: Python scripts and GitHub Actions.

## Phase boundaries
1. Repository foundation and documentation.
2. UI/navigation, approved visual direction, English/Tamil and themes.
3. Recruitment data model, source registry, extraction and validation.
4. Search, job details, eligibility, saved jobs, calendar and tracker.
5. Best-effort scheduled source checks and review workflow.
6. Offline caching and local export/import backup.
7. Android packaging and release automation.
8. Device, language, eligibility, offline and release testing.

## Important constraints
- Official notification PDFs and recruitment-board pages are authoritative.
- Aggregators may help discovery but cannot independently establish a verified vacancy.
- Ambiguous eligibility must display a review-needed state.
- Local reminders are supported by the plan; instant server push is not part of the zero-cost v1 design.
- No cloud account or multi-device sync in v1; local export/import is the backup route.
- GitHub scheduled workflows are best-effort and subject to platform limits.
- iOS source compatibility may be retained, but App Store distribution has separate paid-program requirements.

## Independence
EXAM PULSE is a clean project. DAYKIT source, credentials, assets, signing keys and build artifacts are out of scope.
