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
