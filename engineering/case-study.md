# Engineering Case Study: Right-Sizing Event Ingestion Without Dropping Peaks

> **Status:** Implementation draft
> **Scope:** Platform, observability, and cost optimization

## Business context

A platform team operates a high-throughput telemetry pipeline for multiple customer tiers. Compute cost rose 34% month over month while the active account count was nearly flat. The team needs to reduce unit cost without weakening ingestion reliability during traffic spikes.

The initial analysis points to over-provisioned static compute pools, redundant telemetry processing, underused development environments, and missing cost ownership metadata.

## Objectives

- Reduce cost per deployed ingestion service.
- Preserve event delivery and p99 ingestion latency during peak traffic.
- Attribute compute and storage to service and customer tier.
- Make cost checks part of normal engineering workflows.
- Measure optimization progress with shared, repeatable metrics.

## Hypothetical baseline

| Metric | Baseline | Target |
| --- | ---: | ---: |
| Monthly compute and storage cost | 100 index points | <= 78 |
| Cost per deployed ingestion service | 100 index points | <= 78 |
| p99 ingestion latency | 100 ms | <= 100 ms |
| Unassigned compute cost | 18% | <= 5% |
| Orphaned storage volume | 12% | <= 2% |

The baseline is illustrative. Teams should replace these values with observed data before implementation.

## Architecture principles

- Keep capacity on demand rather than permanently sized for rare peaks.
- Separate mandatory telemetry from lower-priority debug telemetry.
- Use customer tier and service identifiers to create cost attribution.
- Optimize every layer only when it preserves availability and delivery objectives.
- Prefer reversible changes with automated rollback.

## Implementation

### 1. Establish cost and usage attribution

Add service and customer-tier dimensions to workloads and infrastructure resources. Recommended labels or tags:

```text
finops.service=event-ingestion
finops.environment=production
finops.owner=telemetry-platform
finops.customer_tier=enterprise
```

For resources that cannot carry tags directly, export identifiers through the billing integration or workload metadata and join them in the cost reporting pipeline.

**Acceptance criteria**

- Production ingestion resources have required cost metadata.
- Missing metadata fails CI policy checks for deployable workloads.
- At least 95% of compute cost is attributable to a service and customer tier.

**Responsible roles:** Platform and DevOps Engineers, FinOps Practitioner

### 2. Replace static pools with demand-based scaling

Move ingestion workers from fixed-size pools to autoscaling capacity driven by queue depth and sustained CPU or memory utilization. Retain a minimum warm capacity for the service's recovery and latency requirements.

Recommended controls:

- Scale from queue backlog and age, not average CPU alone.
- Use a sustained scale-down delay to avoid thrash.
- Maintain an availability reserve for peak traffic.
- Separate critical and debug ingestion paths.
- Rehearse scale-out and scale-in behavior in load tests.

**Acceptance criteria**

- Load testing preserves p99 latency during peak traffic.
- Scale-in cannot remove required warm capacity.
- Capacity automatically returns to baseline after a test peak.

**Responsible roles:** Platform and DevOps Engineers, Software Architects

### 3. Reclassify and tier telemetry storage

Route non-critical debug traces to lower-cost storage tiers and stop duplicate log-shipping agents. Keep production audit and required recovery data in the appropriate retention tier.

**Acceptance criteria**

- Duplicate agents are removed only after data completeness is verified.
- Retention rules match compliance and troubleshooting requirements.
- Cold data follows the cheapest approved lifecycle.

**Responsible roles:** Software Architects, Systems Engineers

### 4. Schedule interruptible batch processing

Move cold data rewrites, scheduled inference, and ETL workloads away from peak GPU capacity onto batch queues. Add time and cost constraints so each job has a finite retry and completion policy.

**Acceptance criteria**

- Batch jobs do not consume reserved peak-performance capacity.
- Failed jobs stop retrying after the configured budget or deadline.
- Output freshness and model-quality objectives remain within agreed limits.

**Responsible roles:** Data and AI Engineers

### 5. Add an engineering cost gate

Add cost metadata and resource-policy checks to CI/CD. Use an advisory stage for existing workloads and enforce the check for new production services.

The gate should report:

- Missing required tags or labels.
- Unexpectedly large instance or cluster requests.
- New autoscaling policies without load-test evidence.
- Storage volumes and idle environments without an owner or expiration.

**Acceptance criteria**

- New services cannot deploy without service ownership metadata.
- Policy exceptions require an owner and expiration date.
- The workflow produces an actionable report instead of a generic policy failure.

**Responsible roles:** DevOps Engineers, FinOps Practitioner

### 6. Reclaim idle infrastructure

Inventory unattached storage, stale snapshots, orphaned load balancers, and expired development environments. Reclaim low-risk resources automatically and require approval for potentially stateful resources.

**Acceptance criteria**

- Development environments expire outside approved use windows.
- Stateful resources require identity and usage verification before deletion.
- Reclaimed capacity and storage are attributed to the optimization initiative.

**Responsible roles:** Systems Engineers and SysAdmins

## Rollout plan

1. **Observe:** Establish 30 days of baseline cost and service telemetry.
2. **Pilot:** Apply autoscaling and storage changes to one non-critical ingestion partition.
3. **Validate:** Compare reliability, throughput, and cost with the baseline.
4. **Expand:** Promote the approved configuration to additional partitions.
5. **Automate:** Add cost metadata and policy gates to CI/CD.
6. **Institutionalize:** Review the cost and reliability dashboard with Engineering and FinOps monthly.

## Success metrics

Track the following after rollout:

- Cost per deployed service
- Cost per million ingested events
- Utilization of compute pools
- p99 and p95 ingestion latency
- Queue backlog and event delivery success
- Percentage of attributed cost
- Orphaned storage volume and idle environment cost
- Number of policy exceptions and time to close

## Hypothetical result

The team reduces cost per deployed service by 22%, keeps p99 ingestion latency flat during traffic spikes, and gives product leads credible unit economics before the next launch.

This case study is a draft and intentionally separates the example target from the metrics of a real environment. A production implementation should use observed baselines and validate every rollback criterion before rollout.
