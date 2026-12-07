# Source Verification Policy

## Source priority
1. Official recruiting organization / government department website.
2. Official notification PDF hosted by that organization.
3. Official corrigendum, extension, admit-card, result or exam-schedule notice.
4. Government bulletin (for example Employment News) as corroboration.
5. Aggregators and news sites are discovery hints only; never final verification.

## Seeded official source directory
The initial registry covers UPSC, SSC, IBPS, SBI Careers, RBI Opportunities, central RRB portal, RRB Chennai, TNPSC, TNUSRB, TRB Tamil Nadu, MRB Tamil Nadu and Employment News. Portal URLs are starting points, not proof that a current vacancy exists. Each notification URL must be checked individually before publishing.

## Record states
- **Detected:** a possible recruitment update has been found.
- **Needs review:** source or extracted fields are incomplete, conflicting or ambiguous.
- **Verified:** required fields have been checked against the official source by a reviewer.
- **Published:** approved record available in app data.
- **Rejected/Expired:** unsuitable, duplicate, withdrawn or no longer actionable.

## Minimum verification checklist
- Recruiting organization and exact post title.
- Official notification/source URL and notification/reference number where present.
- Application start/end dates and official application URL.
- Qualification, age rules and category relaxations.
- Vacancy count only when explicitly stated.
- Corrigenda or deadline extensions checked.
- Last checked timestamp and reviewer.

Automated extraction is only a discovery/review aid. It must never set `verified` or `published`. Conflicts and ambiguous rules require human review.


## National and district source coverage
The source registry includes central recruitment bodies, state public service commissions, major PSUs, banks, defence, education, health and research institutions. It also tracks each of Tamil Nadu's 38 district recruitment pages individually. The Government of Tamil Nadu / Lok Bhavan district directory is the canonical directory reference. A source entry means a portal is configured for discovery; it does not guarantee the portal is reachable on every run or that every notice has been extracted. Every vacancy still passes the notification-level verification gate.

## Deadline enforcement
The publisher uses India Standard Time. A verified record whose application_end is earlier than today's IST date is changed to expired and excluded from the Active Vacancies feed. Records with missing or invalid closing dates fail closed rather than being published.
