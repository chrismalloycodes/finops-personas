#!/usr/bin/env python3
import json
import random
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

MIN_REPLICAS = 2
MAX_REPLICAS = 12
QUEUE_PER_REPLICA = 80

lock = threading.Lock()
state = {
    "events_received": 0,
    "events_processed": 0,
    "queue_depth": 0,
    "replicas": MIN_REPLICAS,
    "p99_latency_ms": 72,
    "cost_index": 100,
    "attributed_cost_pct": 82,
    "orphaned_storage_pct": 12,
}


def autoscale():
    while True:
        time.sleep(1)
        with lock:
            desired = max(
                MIN_REPLICAS,
                min(MAX_REPLICAS, (state["queue_depth"] + QUEUE_PER_REPLICA - 1) // QUEUE_PER_REPLICA),
            )
            state["replicas"] = desired
            processed = min(state["queue_depth"], desired * 35)
            state["queue_depth"] -= processed
            state["events_processed"] += processed

            queue_ratio = state["queue_depth"] / max(desired * QUEUE_PER_REPLICA, 1)
            state["p99_latency_ms"] = round(68 + queue_ratio * 52 + random.uniform(-4, 4), 1)
            utilization = min(100, queue_ratio * 100)
            state["cost_index"] = round(
                min(100, 52 + state["replicas"] * 4.1 + state["queue_depth"] / 18),
                1,
            )
            state["attributed_cost_pct"] = 82
            state["orphaned_storage_pct"] = 12
            state["_utilization_pct"] = round(utilization, 1)


class Handler(BaseHTTPRequestHandler):
    def send_json(self, status, payload):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/":
            content = (Path(__file__).with_name("index.html")).read_text()
            body = content.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if path == "/health":
            self.send_json(200, {"status": "ok"})
            return
        if path == "/api/metrics":
            with lock:
                payload = dict(state)
            payload["cost_target_index"] = 78
            payload["latency_target_ms"] = 100
            payload["attribution_target_pct"] = 95
            payload["orphan_target_pct"] = 2
            payload["timestamp"] = time.time()
            self.send_json(200, payload)
            return
        self.send_json(404, {"error": "not found"})

    def do_POST(self):
        path = urlparse(self.path).path
        if path != "/api/events":
            self.send_json(404, {"error": "not found"})
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            payload = json.loads(self.rfile.read(length) or b"{}")
            count = max(1, min(int(payload.get("count", 1)), 5000))
        except (ValueError, json.JSONDecodeError):
            self.send_json(400, {"error": "count must be a positive integer"})
            return
        with lock:
            state["events_received"] += count
            state["queue_depth"] += count
        self.send_json(202, {"accepted": count})

    def log_message(self, format, *args):
        return


if __name__ == "__main__":
    threading.Thread(target=autoscale, daemon=True).start()
    server = ThreadingHTTPServer(("0.0.0.0", 8080), Handler)
    print("Engineering case-study demo listening on http://0.0.0.0:8080", flush=True)
    server.serve_forever()
