# Recruitment Data Schema v1.0

Each record in `data/jobs.json` represents one recruitment notification, not a generic exam coaching event.

## Required fields
- `id`: stable unique identifier.
- `organization`, `post_title`: recruiting body and advertised post.
- `region`: `IN` for India-wide or `TN` for Tamil Nadu.
- `category`: ID from `data/categories.json`.
- `source_id`: ID from `sources/sources.json`.
- `official_notification_url`: HTTPS URL to the original notice/PDF.
- `status`: detected, needs_review, verified, published, rejected, expired.

## Optional structured fields
`notification_number`, `notification_date`, `vacancies`, `application_start`, `application_end`, `exam_date`, `application_url`, `qualification_summary`, `age_min`, `age_max`, `age_relaxation_summary`, `salary_summary`, `selection_process`, `application_fee_summary`, `last_checked_at`, `verified_at`, `reviewed_by`, `source_type`, `verification_checklist`, `notes`.

Dates use ISO 8601 (`YYYY-MM-DD`) where a date-only value is known. Unknown facts remain null or absent; never guess them. Vacancy counts must be integers only when the notice explicitly states them.

## Publication gate
A verified/published record must include an official source, notification date, last checked time, verification time, reviewer identity, and a completed verification checklist. Ambiguous or conflicting information remains in `needs_review`.

## Trust states
- detected: link or possible update found.
- needs_review: human inspection required.
- verified: official notice checked by a reviewer.
- published: passed the publisher gate and is in app data.
- rejected / expired: not suitable or no longer actionable.
