---
name: data-backfill-planner
description: Plans and runs a data backfill or reprocessing job that is idempotent, batched, resumable, and checked against counts. Use when rebuilding a table, fixing bad historical data, or filling a new column.
---

# Detailed Instructions

A backfill rewrites history, often more rows in an hour than production writes in a month. Make it
idempotent so a rerun produces the same result, run it in small resumable batches so a failure
costs one batch, and decide up front how you'll prove it worked: row counts, totals, and a sample
compared before and after. Snapshot first, because the bug you're fixing may not be the last one.

## When to Use

- "Backfill the new `region` column for 400M rows"
- Recomputing a derived table after a logic bug (wrong currency conversion, bad dedup)
- Reprocessing a date range in a pipeline (dbt, Airflow, Spark) after late or corrupt data
- Replaying events into a new service or index

**Don't use when:** the change is a schema change itself (use `db-migration-safety` for the
`ALTER`; come back here for the data fill), or you only need checks on an ongoing pipeline (use
`data-quality-checks`).

## Overview

Backfills fail by running one giant `UPDATE` that locks the table, by appending so a rerun
doubles the data, by overwriting the only copy of the old values, by competing with the live
pipeline writing the same rows, and by "finishing" with no check that the numbers are right. This
skill scopes the rows, snapshots them, writes an idempotent batch step, tests it on a slice, runs
it throttled with a checkpoint, and verifies with reconciliation queries before telling
downstream users.

## Workflow Rules

### 1. Scope it

1. Define exactly which rows change: table, partitions or date range, and the predicate. Count
   them: `SELECT COUNT(*) ... WHERE <predicate>`.
2. List downstream consumers (dashboards, exports, ML features, other jobs) and whether they need
   to rerun or be told.
3. Decide whether the live pipeline keeps writing during the backfill. If it does, the backfill
   must not overwrite newer rows (use `WHERE updated_at < :backfill_start` or a version check).

### 2. Protect the old data

4. Snapshot what you'll change: `CREATE TABLE orders_bak_20261126 AS SELECT ... WHERE <predicate>`,
   a warehouse clone/time-travel point, or a copy of the partitions. Record how to restore.

### 3. Make each batch idempotent

5. Each batch must give the same result if run twice:
   - Warehouses: **overwrite the partition** (`INSERT OVERWRITE`, dbt `insert_overwrite`,
     `MERGE` on the key), never plain `INSERT INTO`.
   - OLTP: `UPDATE ... WHERE id BETWEEN :lo AND :hi AND <not already done>`, or upsert on the key.
6. Batch on an indexed, monotonic key (primary key range or date partition), not `OFFSET`.
7. Size batches so each finishes in seconds (OLTP: 1k–10k rows) or one partition (warehouse).

### 4. Test on a slice

8. Run one batch on a small, representative range (include edge cases: nulls, old records, the
   tenant that caused the bug). Compare the changed rows to expectations by hand.
9. Time it, then multiply to estimate the full run and plan the window.

### 5. Run it safely

10. Record progress in a checkpoint table or file (`last_id_done`), so a restart resumes instead
    of starting over.
11. Throttle: pause between batches, watch replication lag, lock waits, and warehouse queue or
    cost; stop automatically if lag passes a threshold.
12. Log per batch: range, rows changed, duration. Run it in a session that survives a closed
    laptop (a job runner, `tmux`, or the orchestrator), not an IDE tab.

### 6. Verify, then announce

13. Reconcile: row count unchanged (or changed by the expected amount), no duplicate keys,
    totals match an independent source, null count in the new column is 0 (or the expected
    number), and a 20-row sample checked before vs after.
14. Rerun downstream jobs in dependency order, then tell consumers what changed, for which dates,
    and why their historical numbers moved.
15. Keep the snapshot for an agreed period (e.g. 14 days), then drop it.

## Checklist

```text
- [ ] Predicate and row count defined; consumers listed
- [ ] Interaction with the live pipeline handled
- [ ] Snapshot taken; restore steps written
- [ ] Batch step idempotent (overwrite/merge/upsert)
- [ ] Batched on an indexed key; batch size sane
- [ ] Tested on a slice with edge cases; runtime estimated
- [ ] Checkpoint, throttle, and per-batch logging in place
- [ ] Reconciliation: counts, duplicates, totals, nulls, sample
- [ ] Downstream rerun; consumers told; snapshot retention set
```

## Red Flags

- One `UPDATE orders SET ...` with no `WHERE` on a range.
- `INSERT INTO ... SELECT` in a job that might be retried.
- "We'll check the numbers if someone complains."
- No backup because "it's just a derived table" (that 3 teams read).
- Running it from a laptop over VPN at 6 pm.

## Common Rationalizations

| Excuse | Reality |
|---|---|
| "It's a one-time script." | One-time scripts get rerun after the first failure, and then duplicate data. |
| "The table is derived, we can rebuild it." | Only if the source still has the history and someone knows how. |
| "Batching is slower." | A single huge statement that fails at 90% has to start over and may lock the table. |
| "The job succeeded, so the data is right." | Success means no exception, not correct numbers. |

## Anti-Patterns (What NOT to do)

* **Append-only backfills** — any retry doubles the rows.
* **`OFFSET` pagination** — gets slower each batch and skips rows when data changes.
* **Overwriting without a snapshot** — no way back if the new logic is also wrong.
* **Racing the live pipeline** — the backfill overwrites fresh rows with stale ones.
* **Silent history changes** — dashboards move and people lose trust in the data.

## Examples

### Example 1: fixing a currency bug in the warehouse

**User:** "Our fx conversion used the wrong rate table for EUR orders from 2026-03-01 to
2026-10-31. Fix `fct_orders`, which is date-partitioned in BigQuery."

**Expected output:**

```text
Scope: fct_orders partitions 2026-03-01..2026-10-31 (245 days), EUR orders only, but rebuilding
whole partitions is simpler and idempotent. 1.84M rows in range, 212k EUR.
Consumers: revenue dashboard, finance export, LTV model → rerun export, tell Finance.

Snapshot: CREATE TABLE backups.fct_orders_20261126 CLONE analytics.fct_orders;

Step: dbt model with incremental_strategy='insert_overwrite', partition_by order_date;
run per month: dbt run -s fct_orders --vars '{"start": "2026-03-01", "end": "2026-03-31"}'
Slice test: 2026-03-01 only; 870 EUR orders; spot-check 10 against the ECB rate → match.

Reconcile per month:
- row count before = after (conversion doesn't add or drop rows)
- SUM(amount_local) unchanged; SUM(amount_usd) for non-EUR unchanged
- EUR SUM(amount_usd) changes by the expected ≈ +1.9% (old rate table was stale)
- no duplicate order_id
Then rerun downstream, and post a note: "EUR revenue Mar–Oct restated +$1.2M; cause and fix …"
```

### Example 2: filling a new column in Postgres

**User:** "We added nullable `users.country_code`. Fill it from `addresses` for 30M users."

**Expected output:**

```sql
-- batch step, idempotent: only touches rows still NULL; loop until :last_id passes MAX(id)
-- (don't stop at 0 rows updated: a range can be empty while later ranges aren't)
UPDATE users u
SET country_code = a.country_code
FROM addresses a
WHERE a.user_id = u.id AND a.is_primary
  AND u.id > :last_id AND u.id <= :last_id + 5000
  AND u.country_code IS NULL;
```

```text
Driver: loop on id ranges of 5,000, store last_id in backfill_progress after each batch,
sleep 100 ms, pause if replica lag > 5 s. 30M / 5,000 = 6,000 batches at ~0.2 s ≈ 20 min, plus 10 min of sleeps.
App already writes country_code on new signups, so the IS NULL guard avoids overwriting them.
Verify: SELECT COUNT(*) FROM users WHERE country_code IS NULL → only users with no primary
address (expected 41,200 from a pre-count). Then add the NOT NULL constraint, if wanted, via
db-migration-safety.
```

## Quick Reference

| Step | Rule |
|---|---|
| Scope | Predicate + count + consumers |
| Safety net | Snapshot before writing |
| Idempotency | Overwrite partition / merge / upsert / `IS NULL` guard |
| Batching | Indexed key ranges; seconds per batch |
| Running | Checkpoint, throttle, log, durable session |
| Done means | Counts, duplicates, totals, nulls, sample all check out |
| After | Downstream rerun, announcement, snapshot retention |
