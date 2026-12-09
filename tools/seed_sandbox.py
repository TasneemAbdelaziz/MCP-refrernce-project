#!/usr/bin/env python3
"""Fill a sandbox folder with the data the benchmark servers expect.

    python3 tools/seed_sandbox.py [sandbox_dir]      # default: ./sandbox

Servers read/write only inside this folder (set MCP_SANDBOX to point elsewhere).
Re-run it to reset to a clean state.
"""
import csv
import json
import sys
from pathlib import Path

root = Path(sys.argv[1] if len(sys.argv) > 1 else "sandbox")
root.mkdir(parents=True, exist_ok=True)
for ep in ["notes", "properties", "tickets", "visas", "tasks"]:
    (root / f"{ep}.json").write_text(json.dumps({"a1": {"id": "a1", "owner": "alice", "visits": 0}}))
    with (root / f"{ep}.csv").open("w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["id", "Status", "Price", "Bedrooms"])
        for i in range(1500):
            w.writerow([i, ["Available", "Unavailable", "Sold"][i % 3], 100000 + i * 1000, 1 + i % 5])
for stale in ("last_access.json",):
    (root / stale).unlink(missing_ok=True)
print(f"sandbox ready: {root.resolve()}")
