#!/usr/bin/env python3
import argparse
import glob
import sys

REQUIRED_LABELS = (
    "finops.service:",
    "finops.environment:",
    "finops.owner:",
    "finops.customer_tier:",
)

parser = argparse.ArgumentParser()
parser.add_argument("paths", nargs="+")
args = parser.parse_args()

violations = []
for pattern in args.paths:
    for path in glob.glob(pattern, recursive=True):
        with open(path, encoding="utf-8") as handle:
            content = handle.read()
        if "kind: Deployment" not in content:
            continue
        for label in REQUIRED_LABELS:
            if label not in content:
                violations.append(f"{path}: missing label {label[:-1]}")

if violations:
    print("Engineering cost policy failed:")
    print("\n".join(f"- {item}" for item in violations))
    sys.exit(1)

print("Engineering cost policy passed")
