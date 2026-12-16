---
name: backup-restore-drill
description: Runs timed restore drills that prove recovery within RPO and RTO and verify the restored data. Use when checking backups or disaster recovery, or whether successful backup jobs prove anything.
---

# Detailed Instructions

A backup that has never been restored is a hope, not a backup. The only proof is a timed restore
into an isolated environment, followed by checks that the data is complete and the app works
on it, and a comparison of the real recovery time and data loss against the targets the business
agreed to. Run it on a schedule, change something each time, and write down every manual step
you needed, because those are what fail during a real incident at 3 a.m.

## When to Use

- "Are our backups working?", "test disaster recovery", "how long would a restore take?"
- Before a SOC 2/ISO audit, a major migration, or after changing backup tooling
- After an incident where a restore was slow or failed
- Setting or checking RPO/RTO targets for a database, object storage, or a whole service

**Don't use when:** you're writing the general on-call procedure (use `runbook-writer`, and
link this drill's results), or you're recovering lost git work (use `git-recovery`).

## Overview

Backup failures are usually discovered during the emergency:
- Backups were silently failing for weeks.
- They're encrypted with a key nobody can find.
- They're in the same account an attacker or a bad script can delete.
- They're missing a database added last year.
- The restore takes 9 hours against a 1-hour RTO.
- The restored data is incomplete.

This skill sets targets, inventories what must be recoverable, runs a timed restore into
isolation, verifies the data, measures actual RPO/RTO, and turns every gap into an owned fix.

## Workflow Rules

### 1. Set targets

1. For each system, agree on **RPO** (the maximum data loss, e.g. 15 minutes) and **RTO** (the maximum time to
   restore service, e.g. 2 hours) with the business owner. Write them down. If no targets exist
   yet, propose concrete ones from the backup setup and the service's role (for example RPO 15
   min with point-in-time recovery, RTO 2 h for the primary database), labeled "proposed, confirm
   with the owner", so the drill has something to time against.

### 2. Inventory

2. List every data store that must be recovered: databases, object storage buckets, queues with
   durable state, search indexes (or how to rebuild them), secrets and keys, config, and
   infrastructure-as-code. Compare against what is actually backed up. Gaps are findings.
3. For each, note the backup method (snapshots, PITR/WAL archiving, logical dumps, versioning),
   frequency, retention, encryption key location, and **where the copies live**. You need at least
   one copy in a separate account or region, immutable or locked (S3 Object Lock, vault lock),
   so a compromised admin or a bad script can't delete it.

### 3. Plan the drill

4. Pick a scenario. Rotate it each drill:
   - Restore a database to a point in time (e.g. "just before 14:05 yesterday")
   - Recover a deleted bucket or table
   - Region loss: rebuild in the other region from IaC and backups
5. Restore into an **isolated environment** (separate account, VPC, or project), never over
   production. Make sure restored copies of production data are protected like production
   (access, encryption, deletion after the drill).
6. Assign roles: one person executes from the runbook only, one observes and times, and one
   records every deviation.

### 4. Run and time it

7. Start the clock at "decision to restore". Record timestamps for each step: locating the backup,
   provisioning, restore, catch-up and replay, app connected, verification passed.
8. The executor follows the written runbook. Every time they need knowledge that isn't in it,
   record it as a gap.

### 5. Verify the data

9. Check the restored data, don't just check that the restore "succeeded":
   - Row counts per key table compared with production at the restore point (or with a recorded
     snapshot of counts)
   - Latest record timestamp, giving the actual RPO
   - Checksums or sampled record comparisons on critical tables
   - The application starts against it and a smoke test passes (log in, read an order, write a record)
   - Encrypted fields decrypt with the available keys

### 6. Record and fix

10. Write the result: scenario, actual RTO vs target, actual RPO vs target, issues, and runbook
    changes. Every gap gets an owner and a date.
11. Update the runbook with what was learned, and schedule the next drill (quarterly for critical
    systems, at least annually for the rest). Alert on backup job failures and on backup age.

## Checklist

```text
- [ ] RPO/RTO agreed per system
- [ ] Inventory of all stores vs what's backed up
- [ ] Copies in a separate account/region, immutable; keys locatable
- [ ] Scenario chosen; isolated restore target; restored data protected
- [ ] Executor follows the runbook; observer times each step
- [ ] Counts, latest timestamp, checksums, app smoke test, decryption verified
- [ ] Actual RTO/RPO vs targets recorded; gaps owned and dated
- [ ] Runbook updated; next drill scheduled; backup failure/age alerts on
```

## Red Flags

- "The backup job shows green, so we're fine."
- Backups in the same AWS account and region, with delete permissions for the app role.
- The KMS key or GPG passphrase is in one person's head.
- No one has restored the database since it was created.
- The restored database "came up", but nobody checked its contents.

## Common Rationalizations

| Excuse | Reality |
|---|---|
| "Our provider handles backups." | They back up; you still have to prove you can restore what you need in time. |
| "A restore drill is risky." | Not when it goes into an isolated environment; the risky thing is the first restore being the real one. |
| "We tested it last year." | Schemas, sizes, tools, and people have changed since. |
| "Snapshots are enough." | Snapshots alone can't do point-in-time recovery and may be deletable with the source. |

## Anti-Patterns (What NOT to do)

* **Restoring over production to test:** a drill becomes an outage.
* **Success = job exit code:** silent corruption and missing tables go unnoticed.
* **Backups deletable by the same credentials:** ransomware or a bad script takes both.
* **Undocumented steps:** recovery depends on one person being awake.
* **Leaving restored prod data lying around:** a drill becomes a data exposure.

## Examples

### Example 1: Postgres point-in-time drill

**User:** "Run a restore drill for our main Postgres (RDS). Targets: RPO 15 min, RTO 2 h."

**Expected output:**

```text
Scenario: accidental DELETE on orders at 14:05 yesterday → restore to 14:04.
Target: isolated account `dr-drill`, using the snapshot shared via AWS Backup cross-account copy.

Timeline (decision at 10:00):
10:00  decision; executor opens runbook RB-12
10:18  located recovery point. Gap: runbook named the old backup vault (+12 min)
10:22  started PITR restore (db.r6g.2xlarge, 1.4 TB)
11:41  instance available (79 min)
11:52  app connected via drill config; smoke test: login, view order, create test order ✔
12:05  verification done
Actual RTO: 2 h 05 min vs 2 h target. MISSED by 5 min (12 of those minutes were the runbook gap).

Verification: row counts match the recorded 14:04 snapshot for 42/42 key tables; latest order at
14:03:51 (RPO ≈ 13 s ✔); 500 sampled orders checksum-identical; encrypted PII decrypts with the
KMS key in the DR account ✔.

Gaps:
1. Runbook vault name outdated. Owner: Priya, fix by Dec 10.
2. Restore alone takes 79 min; to hold a 2 h RTO with margin, pre-stage a warm standby or a smaller
   instance class for restore + upgrade. Owner: Platform, decision by Dec 20.
3. The search index wasn't covered; it takes 3 h to rebuild. Add to inventory and RTO plan.
Cleanup: drill instance deleted at 12:30; snapshot shared copy retained per policy.
Next drill: March, scenario = region loss.
```

### Example 2: "our backups are fine"

**User:** "We have nightly snapshots. Do we really need a drill?"

**Expected output:**

```text
Nightly snapshots give an RPO of up to 24 hours. Is that agreed with the business? Questions a drill
answers that the snapshot list can't:
- Can someone other than you find and restore the right snapshot from the runbook alone?
- How long does it take at today's data size?
- Are the snapshots in a separate account that the app's credentials can't delete?
- Does the restored data include everything (the 2 databases added this year, the S3 uploads)?
Plan a 2-hour drill into an isolated account this month. I can draft the scenario and checklist.
```

## Quick Reference

| Step | Rule |
|---|---|
| Targets | RPO/RTO per system, agreed with the owner |
| Inventory | Every store vs what's backed up; immutable, separate-account copies |
| Drill | Rotating scenario; isolated target; runbook-only execution; timed |
| Verify | Counts, latest timestamp, checksums, app smoke test, decryption |
| Results | Actual vs target; owned gaps; runbook updated |
| Cadence | Quarterly for critical; alerts on backup failure and age |
