"""
Power Automate + GitHub Actions Integration Demo
-------------------------------------------------
This script is triggered by Power Automate via a GitHub Actions workflow_dispatch event.
It simulates:
  1. Routing items to different "folders" (Approved / Pending / Rejected)
  2. An approval decision based on input payload
  3. Logging a timestamped result (mimicking the 10:30am daily trigger)

Power Automate sends a JSON payload via repository_dispatch or workflow_dispatch.
GitHub Actions passes it as an environment variable (PAYLOAD).
"""

import json
import os
import datetime

# ── Read payload from environment (set by GitHub Actions) ─────────────────────
raw = os.environ.get("PAYLOAD", "{}")
try:
    payload = json.loads(raw) if raw and raw != "null" else {}
except json.JSONDecodeError:
    payload = {}

# ── Demo data: simulate items to process ──────────────────────────────────────
items = payload.get("items", [
    {"id": 1, "name": "Invoice_001.pdf",  "amount": 450},
    {"id": 2, "name": "Invoice_002.pdf",  "amount": 12000},
    {"id": 3, "name": "Receipt_003.pdf",  "amount": 85},
])

APPROVAL_THRESHOLD = payload.get("threshold", 1000)  # Auto-approve below this amount

# ── Folder routing logic ───────────────────────────────────────────────────────
folders = {"approved": [], "pending_approval": [], "rejected": []}

for item in items:
    amount = item.get("amount", 0)
    if amount <= 0:
        folders["rejected"].append(item)
    elif amount < APPROVAL_THRESHOLD:
        folders["approved"].append(item)
    else:
        folders["pending_approval"].append(item)  # Needs human approval in Power Automate

# ── Build result summary ───────────────────────────────────────────────────────
now = datetime.datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC")
triggered_by = payload.get("triggered_by", "Power Automate (scheduled)")

result = {
    "run_timestamp": now,
    "triggered_by": triggered_by,
    "approval_threshold": APPROVAL_THRESHOLD,
    "summary": {
        "approved":         len(folders["approved"]),
        "pending_approval": len(folders["pending_approval"]),
        "rejected":         len(folders["rejected"]),
    },
    "folders": folders,
}

# ── Output result ──────────────────────────────────────────────────────────────
print("=" * 60)
print("  POWER AUTOMATE INTEGRATION — DEMO RESULT")
print("=" * 60)
print(json.dumps(result, indent=2))
print("=" * 60)

# Write to a file so GitHub Actions can upload it as an artifact
with open("result.json", "w") as f:
    json.dump(result, f, indent=2)

print("\n✅ result.json written — Power Automate can retrieve this via GitHub API.")
