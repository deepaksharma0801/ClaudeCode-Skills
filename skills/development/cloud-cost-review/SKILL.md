---
name: cloud-cost-review
description: Finds where a cloud bill (AWS, GCP, Azure) goes and ranks savings by dollars (idle resources, rightsizing, data transfer, commitments), with the math shown. Use when asked to cut cloud costs.
---

# Detailed Instructions

Start from the bill, not from a list of best practices. Break spend down by service, account,
and tag, and work on the few lines that make up most of it. Every recommendation carries a
monthly dollar figure computed from usage and list price, plus its risk and effort. "Use spot
instances" with no number attached is not a finding. Remove waste first (idle and orphaned
resources), then rightsize, then buy commitments for what's left. Buying commitments first locks
in paying for waste.

## When to Use

- "Our AWS/GCP/Azure bill doubled" / "help us cut cloud costs by 20%"
- A cost spike in one month that nobody can explain
- Reviewing an architecture or Terraform change for its cost
- Deciding on Savings Plans, Reserved Instances, or committed-use discounts
- Setting up cost allocation (tags, accounts, budgets, anomaly alerts)

**Don't use when:** the question is security posture of the same infrastructure (use
`terraform-security-review` or `iam-policy-review`), or slow performance with no cost question
(use `performance-investigation`; rightsizing a slow service makes it slower).

## Overview

Cost reviews go wrong when they start from generic advice, report "potential savings" that
assume rewriting the system, rightsize from average CPU and cause outages at peak, or buy
three-year commitments for capacity that's about to be deleted. This skill pulls the actual
breakdown, sorts by dollars, checks each top line for waste, sizing, pricing model, and data
transfer, computes the monthly saving for each change from real usage, and orders the work so
that cheap, safe changes come first and commitments come last.

## Workflow Rules

### 1. Get the breakdown

1. **Pull 3–6 months of cost by service, then by account/project and tag**: AWS Cost Explorer or
   the CUR (Cost and Usage Report) in Athena; GCP billing export to BigQuery; Azure Cost Management
   exports. Use amortized cost if commitments exist, so their spend lands on the month it covers.
2. **Pareto it**: list the lines that make up 80% of spend, usually 5–10 rows. Ignore the long
   tail until those are done.
3. **Explain any spike** by drilling into usage type (e.g. `DataTransfer-Out-Bytes`,
   `NatGateway-Bytes`, `TimedStorage-ByteHrs`) and the day it started, and match it to a deploy or
   config change.
4. **Check allocation**: what share of spend has an owner tag? Untagged spend is where waste
   hides; report the percentage.

### 2. Remove waste (no performance risk)

5. **Idle and orphaned resources**: unattached volumes, old snapshots and AMIs with no
   retention reason, idle load balancers, unassociated elastic IPs, stopped instances with
   attached storage, empty or abandoned clusters, dev/test environments running nights and
   weekends (schedule them: running 50 of 168 hours a week cuts their compute ~70%).
6. **Storage classes and lifecycle**: object storage with no lifecycle policy (move cold data to
   infrequent-access or archive tiers; expire temp and log data); gp2 → gp3 volumes on AWS (about
   20% cheaper per GB with equal or better baseline performance); log retention set to "never
   expire".

### 3. Rightsize (performance risk: measure peaks)

7. **Use p95/p99 utilization over at least 2–4 weeks**, CPU *and* memory (memory needs an agent
   on AWS EC2), never the average alone. Downsize one step when p95 is well under 40–50% and the
   workload isn't memory-bound. Also check the burst and seasonal pattern.
8. **Prefer newer generations and ARM** (e.g. Graviton, Tau T2A/Axion, Cobalt) where the stack
   supports it: same work, typically lower price. Benchmark one service first.
9. **Containers**: compare pod requests with actual usage. Over-requested pods force more nodes
   than needed; fix requests before shrinking nodes.
10. **Managed databases**: check CPU, memory, IOPS, and connections at peak; over-provisioned
    IOPS and idle read replicas are common.

### 4. Pricing model

11. **Spot/preemptible** for interruption-tolerant work (batch, CI runners, stateless workers
    behind a queue) with diversified instance types and graceful shutdown. Not for stateful
    singletons.
12. **Commitments last**: after waste and rightsizing, commit to the *floor* of steady usage
    (e.g. the lowest hourly compute spend over the last 30–60 days), not the average. Prefer
    flexible commitments (Compute Savings Plans, GCP flexible CUDs) unless the shape is stable for
    the whole term. Show coverage and the break-even.

### 5. Data transfer

13. Check inter-AZ traffic (chatty services across zones), NAT gateway processing (traffic to
    object storage or other cloud services through NAT instead of a free gateway or private
    endpoint), internet egress that a CDN would serve cheaper, and cross-region replication
    nobody uses.

### 6. Report and prevent

14. **Findings table, grouped by phase in the order they must happen**: waste removal first,
    then rightsizing, then pricing model and commitments, then data transfer; sort by monthly
    saving *within* each group. A commitment sized before cleanup locks in the waste, so never
    put it above the cleanup it depends on, even when its saving is larger. Columns: resource or
    line item, evidence (usage numbers), change, monthly saving with the arithmetic, risk
    (none / low / needs testing), effort, and owner. Mark one-time cleanups separately from
    recurring savings.
15. **Guardrails** so it doesn't come back: required owner tags enforced in IaC or policy,
    budgets with alerts per team, anomaly detection, and a cost estimate in Terraform reviews
    (e.g. Infracost).

## Checklist

```text
- [ ] 3–6 months of cost by service, account, tag (amortized)
- [ ] Top lines making up 80% of spend identified
- [ ] Spikes traced to usage type, date, and change
- [ ] Untagged spend percentage reported
- [ ] Idle/orphaned resources and schedules for non-prod checked
- [ ] Storage tiers, lifecycle, gp3, log retention checked
- [ ] Rightsizing from p95/p99 CPU and memory over 2–4 weeks
- [ ] Spot for tolerant workloads; commitments sized to the usage floor, last
- [ ] Data transfer: inter-AZ, NAT, egress, replication
- [ ] Findings sorted by $/month with arithmetic, risk, effort, owner
- [ ] Guardrails: tags, budgets, anomaly alerts, IaC cost checks
```

## Red Flags

- Savings quoted as a percentage with no dollar figure or usage behind it.
- Rightsizing based on average CPU.
- "Buy a 3-year reservation for everything we run today."
- No one can say who owns the largest untagged line.
- Recommending a re-architecture before the unattached volumes are deleted.

## Common Rationalizations

| Excuse | Reality |
|---|---|
| "Average CPU is 8%, halve everything." | Peaks decide capacity. Check p95/p99 and memory first. |
| "Commitments are the biggest discount." | On usage you'll keep. Committing before cleanup pays for waste for 1–3 years. |
| "Data transfer is a rounding error." | NAT processing and inter-AZ traffic are often a top-5 line in microservice setups. |
| "We'll tag things later." | Untagged spend has no owner, so no one cuts it. |
| "Dev environments need to be always on." | Usually only during working hours; schedule them. |

## Anti-Patterns (What NOT to do)

* **Generic best-practice lists** — they don't say which change saves the most on *this* bill.
* **Rightsizing from averages** — causes outages at peak, then everything gets scaled back up.
* **Commitments before cleanup** — locks in paying for waste.
* **Deleting "unused" resources without checking owners** — that snapshot may be the only
  backup; tag, notify, wait, then delete.
* **Savings without arithmetic** — numbers nobody can verify don't get approved.

## Examples

### Example 1: AWS bill up 40%

**User:** "Our AWS bill went from $34k to $48k a month. Where can we cut?"

**Expected output:**

```text
Breakdown (Cost Explorer, amortized, last 3 months): EC2 compute $19.8k, EC2-Other (NAT +
EBS) $9.6k, RDS $7.1k, S3 $4.2k, data transfer $3.9k, rest $3.4k. 23% of spend untagged.
Spike: NatGateway-Bytes rose from 4 TB to 64 TB/month on Oct 3, when the export job moved
into private subnets and now writes to S3 through NAT.

Findings, by monthly saving (us-east-1 list prices):
1. S3 gateway endpoint for the private subnets: NAT processing 60 TB x $0.045/GB
   = $2,700/mo saved. Risk: none (route table change). Effort: 1 h.        Owner: platform
2. Rightsize 20 x m5.2xlarge API nodes: p95 CPU 22%, p95 memory 41% over 4 weeks.
   -> m5.xlarge: 20 x ($0.384 - $0.192)/h x 730 h = $2,803/mo. Risk: low; canary 2 nodes
   for a week, autoscaling floor unchanged.                                 Owner: api team
3. 40 TB gp2 -> gp3: 40,000 GB x ($0.10 - $0.08) = $800/mo. Risk: none (online change).
4. 8 TB unattached gp2 volumes, detached > 90 days: 8,000 x $0.10 = $800/mo.
   Snapshot, tag owners, delete after 14 days if unclaimed.
Recurring total: $7,103/mo (~$85k/yr). Then size a Compute Savings Plan to the post-cleanup
hourly floor; revisit in 30 days.
Guardrails: required `team` tag in Terraform, per-team budgets, AWS Cost Anomaly Detection.
```

### Example 2: "buy reservations for everything"

**User:** "Finance wants us to buy 3-year RIs for all our EC2 to get the biggest discount."

**Expected output:**

```text
Not yet, and not for all of it:
- Part of today's EC2 spend is waste or oversized (in a typical review, rightsizing alone
  cuts compute 10-15%). Reserving it now pays for that waste for 3 years.
- After cleanup, compute's hourly floor over 60 days is $14/h vs a $21/h average. Commit to
  about the floor ($14/h) with a 1-year Compute Savings Plan (flexible across instance
  families and regions); cover the rest on demand and spot.
- Revisit at 6 months; move to 3-year only for capacity that's stable the whole term.
```

## Quick Reference

| Order | Lever | Risk |
|---|---|---|
| 1 | Explain spikes; tag and allocate | None |
| 2 | Delete idle/orphaned; schedule non-prod | None (with owner check) |
| 3 | Storage tiers, lifecycle, gp3, log retention | None to low |
| 4 | Data transfer: endpoints, AZ locality, CDN | Low |
| 5 | Rightsize from p95/p99 CPU + memory; ARM | Needs testing |
| 6 | Spot for interruption-tolerant work | Needs design |
| 7 | Commitments to the usage floor | Financial lock-in |
