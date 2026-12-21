#!/usr/bin/env python3
import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("--inventory", default="engineering/data/inventory.json")
parser.add_argument("--apply", action="store_true")
args = parser.parse_args()

inventory = json.loads(Path(args.inventory).read_text())
now = datetime.now(timezone.utc)
candidates = []

for resource in inventory:
    if resource.get("stateful"):
        continue
    expires = datetime.fromisoformat(resource["expires_at"].replace("Z", "+00:00"))
    if expires < now:
        candidates.append(resource)

print(json.dumps({
    "mode": "apply" if args.apply else "dry-run",
    "candidate_count": len(candidates),
    "monthly_savings_index_points": sum(r["cost_index"] for r in candidates),
    "resources": [r["id"] for r in candidates],
}, indent=2))
