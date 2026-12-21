#!/usr/bin/env python3
import argparse
import json
import time
import urllib.request

parser = argparse.ArgumentParser()
parser.add_argument("--url", default="http://localhost:8080")
parser.add_argument("--duration", type=int, default=30)
parser.add_argument("--rate", type=int, default=500)
args = parser.parse_args()

deadline = time.time() + args.duration
sent = 0
while time.time() < deadline:
    batch = args.rate if int(time.time()) % 10 < 7 else args.rate * 6
    request = urllib.request.Request(
        f"{args.url}/api/events",
        data=json.dumps({"count": batch}).encode(),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=5) as response:
        if response.status != 202:
            raise RuntimeError(f"unexpected status: {response.status}")
    sent += batch
    time.sleep(1)

print(f"Sent {sent:,} events over {args.duration} seconds")
