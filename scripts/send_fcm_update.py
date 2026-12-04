"""Send one FCM topic notification when newly verified jobs enter the public feed."""
import json
import os
import subprocess
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FEED = ROOT / "app/data/published-jobs.json"
SERVICE_ACCOUNT = os.environ.get("FIREBASE_SERVICE_ACCOUNT_JSON", "").strip()

def load_previous():
    try:
        raw = subprocess.check_output(
            ["git", "show", "HEAD:app/data/published-jobs.json"],
            cwd=ROOT, stderr=subprocess.DEVNULL, text=True
        )
        return json.loads(raw)
    except Exception:
        return {"jobs": []}

def main():
    if not SERVICE_ACCOUNT:
        print("FIREBASE_SERVICE_ACCOUNT_JSON is not configured; push step skipped.")
        return
    current = json.loads(FEED.read_text(encoding="utf-8"))
    previous = load_previous()
    old_ids = {job.get("id") for job in previous.get("jobs", [])}
    new_jobs = [job for job in current.get("jobs", []) if job.get("id") not in old_ids]
    if not new_jobs:
        print("No newly published job IDs; no push notification needed.")
        return

    try:
        from google.oauth2 import service_account
        from google.auth.transport.requests import Request
    except ImportError as exc:
        raise SystemExit("Install google-auth[requests] before sending FCM.") from exc

    info = json.loads(SERVICE_ACCOUNT)
    credentials = service_account.Credentials.from_service_account_info(
        info, scopes=["https://www.googleapis.com/auth/firebase.messaging"]
    )
    credentials.refresh(Request())
    project_id = info.get("project_id")
    if not project_id:
        raise SystemExit("Firebase service account JSON is missing project_id.")

    count = len(new_jobs)
    title = "New government jobs on EXAM PULSE"
    body = f"{count} new verified recruitment notice(s) added. Open EXAM PULSE to view details."
    message = {
        "message": {
            "topic": "exam_pulse_all_users",
            "notification": {"title": title, "body": body},
            "data": {"type": "new_jobs", "count": str(count),
                     "feed_url": "https://raw.githubusercontent.com/mahaveerfamily1224-cpu/EXAM-PULSE/main/app/data/published-jobs.json"},
            "android": {"priority": "HIGH", "notification": {"channel_id": "exam_pulse_jobs"}}
        }
    }
    url = f"https://fcm.googleapis.com/v1/projects/{project_id}/messages:send"
    request = urllib.request.Request(
        url, data=json.dumps(message).encode("utf-8"),
        headers={"Authorization": f"Bearer {credentials.token}",
                 "Content-Type": "application/json"},
        method="POST"
    )
    with urllib.request.urlopen(request, timeout=20) as response:
        result = response.read().decode("utf-8", "replace")
        print(f"Sent FCM topic notification for {count} new job(s): {result[:500]}")

if __name__ == "__main__":
    main()
