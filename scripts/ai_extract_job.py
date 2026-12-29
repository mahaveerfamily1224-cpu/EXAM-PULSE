"""Fetch one official recruitment URL and create an evidence-backed AI draft. Never publishes.

NOTE: Full script temporarily truncated. Restore by running the workflow
.github/workflows/restore-ai-extract.yml (Actions → Restore AI extract script → Run workflow)
or:
  git show ca5f521a5e06ad8efef2d42ced1ff9a0ce5a5440:scripts/ai_extract_job.py > scripts/ai_extract_job.py
"""
import argparse
import sys


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", required=True)
    parser.add_argument("--source-id", default="")
    parser.add_argument("--out", default="ai-draft.json")
    args = parser.parse_args()
    sys.stderr.write(
        "FATAL: scripts/ai_extract_job.py was truncated during an automated repair.\n"
        "Restore it by running workflow 'Restore AI extract script' in GitHub Actions,\n"
        "or checkout the file from commit ca5f521a5e06ad8efef2d42ced1ff9a0ce5a5440.\n"
    )
    sys.exit(2)


if __name__ == "__main__":
    main()
