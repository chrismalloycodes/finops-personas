# Runnable Engineering Case Study Demo

This demo implements the right-sizing scenario from [`../engineering.md`](../engineering.md). It includes a local event-ingestion service, autoscaling dashboard, Kubernetes HPA, CI policy check, and reclamation dry-run.

## Run with Docker Compose

```bash
cd engineering
docker compose up --build
```

Open <http://localhost:8080>. Use **Send 250 events** or **Send 5,000 events**, or run the sustained load generator:

```bash
python3 scripts/load-generator.py --url http://localhost:8080 --duration 45
```

The load-generator service starts automatically for 45 seconds when Compose starts.

## Run locally

```bash
cd engineering
python3 app.py
```

Open <http://localhost:8080>. Send a load burst:

```bash
python3 scripts/load-generator.py --url http://localhost:8080 --duration 30
```

## Test and policy checks

```bash
make test
make policy
make reclaim
```

The reclaim command is a safe dry run. It reports expired non-stateful resources and never deletes them unless a future implementation wires `--apply` to an approved infrastructure API.

## Kubernetes

The demo manifests show deployment metadata and autoscaling policy:

```bash
kubectl apply -f k8s/deployment.yaml
kubectl apply -f k8s/hpa.yaml
```

The HPA is designed for a cluster where metrics-server is installed. Build and publish `finops-event-ingestion:local` to a registry reachable by the cluster before deployment.

## Metrics

- Queue depth
- Ingestion replicas
- p99 latency
- Cost index
- Attributed cost
- Orphaned storage

The sample baseline and targets are illustrative. Replace them with observed cost and service telemetry before production use.
