"""Merge manually researched official recruitment notices into the review queue."""
import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def merge_seed_leads(queue, seeds):
    existing = {item["id"]: item for item in queue.get("leads", [])}
    added = 0
    refreshed = 0
    for seed in seeds:
        prior = existing.get(seed["id"])
        if prior:
            # Never downgrade an already reviewed decision.
            if prior.get("status") in {"verified", "published", "rejected", "expired"}:
                continue
            merged = {**prior, **seed}
            merged["reviewer_notes"] = prior.get("reviewer_notes", "")
            existing[seed["id"]] = merged
            refreshed += 1
        else:
            existing[seed["id"]] = {**seed}
            added += 1
    queue["leads"] = sorted(
        existing.values(),
        key=lambda item: (item.get("last_seen_at") or "", item["id"]),
        reverse=True,
    )
    queue["manual_review_seed"] = {"added": added, "refreshed": refreshed}
    queue["generated_at"] = datetime.now(timezone.utc).isoformat()
    return queue, added, refreshed


def main():
    queue_path = ROOT / "data/discovery-queue.json"
    seed_path = ROOT / "data/manual-review-seeds.json"
    queue = json.loads(queue_path.read_text(encoding="utf-8")) if queue_path.exists() else {"leads": []}
    seeds = json.loads(seed_path.read_text(encoding="utf-8")).get("leads", [])
    queue, added, refreshed = merge_seed_leads(queue, seeds)
    queue_path.write_text(json.dumps(queue, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Official-notice review seeds: {added} added, {refreshed} refreshed; no records auto-published.")


if __name__ == "__main__":
    main()
