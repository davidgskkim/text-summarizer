"""
Quick smoke test — run this to verify the API is working end-to-end.

Usage:
    python test_api.py

Make sure the server is running first:
    uvicorn main:app --reload
"""

import json
import sys

import requests

BASE_URL = "http://localhost:8000"

SAMPLE_TEXT = """
Our Q3 planning session covered three major initiatives. First, the mobile team
needs to ship the new onboarding flow by the end of the month — the current
drop-off rate is 42% and it's blocking growth targets. Second, the backend team
agreed to migrate the user-service to PostgreSQL before the next sprint; Redis
will stay for caching but the primary store needs to move. Finally, we've been
approved to experiment with an AI-assisted code review tool — engineering leads
should evaluate three options (CodeRabbit, Cursor, and a custom Claude integration)
and bring a recommendation to the next all-hands.
"""


def run():
    print("→ Checking server health...")
    health = requests.get(f"{BASE_URL}/health", timeout=5)
    health.raise_for_status()
    print(f"  ✓ Status: {health.json()['status']}\n")

    print("→ Sending analysis request...")
    response = requests.post(
        f"{BASE_URL}/analyze",
        json={"text": SAMPLE_TEXT.strip()},
        timeout=30,
    )
    response.raise_for_status()

    result = response.json()
    print("  ✓ Response received\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    try:
        run()
    except requests.exceptions.ConnectionError:
        print("✗ Could not connect to server. Is `uvicorn main:app --reload` running?")
        sys.exit(1)
    except requests.exceptions.HTTPError as e:
        print(f"✗ HTTP error: {e.response.status_code} — {e.response.text}")
        sys.exit(1)
