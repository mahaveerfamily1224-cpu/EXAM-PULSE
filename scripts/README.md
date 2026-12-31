# Phase 3 data scripts

Most scripts use Python's standard library. Install extraction dependencies first:

```bash
python -m pip install -r requirements.txt
```

Run from the repository root:

```bash
python scripts/source_checker.py
python scripts/extractor.py
python scripts/duplicate_checker.py
python scripts/validator.py
python scripts/publisher.py
```

The source checker fetches official portals and detects possible links. The extractor moves detected links to a review queue without inventing job facts. Duplicate detection only reports possible matches. The validator enforces required fields and publication rules. The publisher exports only manually verified records.

No script bypasses human review. Network access may fail because a portal is unavailable, blocks automated requests, changes its layout, or has temporary downtime. A failed check is recorded as a failure, not as proof that no vacancies exist.
