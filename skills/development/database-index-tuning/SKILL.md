---
name: database-index-tuning
description: Finds and fixes slow queries with the right index, using EXPLAIN plans and column order, then measures. Use when a query is slow, a table scan shows up, or an index isn't being used.
---

# Detailed Instructions

Indexes are the cheapest big speedup in most databases. They also slow down every write and can be
ignored by the planner. Start from the real slow query and its `EXPLAIN (ANALYZE, BUFFERS)` plan, not
a guess. Design the index around the query's equality filters first, then range or sort columns,
then any extra columns needed to make it covering. Create it without locking the table, re-run the
plan, and keep it only if the numbers improve. Drop indexes nothing uses.

## When to Use

- "This query is slow", "add an index", "why is it doing a seq scan?"
- A slow-query log or APM trace points at one SQL statement
- A table grew and a query that used to be fast isn't
- Reviewing a migration that adds or removes indexes

**Don't use when:** the slow part isn't the database (use `performance-investigation` first),
or you're reviewing a query's correctness and style (use `sql-query-reviewer`).

## Overview

Index work goes wrong in familiar ways:
- An index on each column separately instead of one composite index.
- The right columns in the wrong order.
- Functions or casts on the column (`WHERE lower(email) = ...`) that block the index.
- Leading wildcards (`LIKE '%foo'`).
- `CREATE INDEX` on a big table during business hours, which locks writes.
- Duplicate and unused indexes that slow every insert.

This skill reads the plan, designs one index for the query, deploys it safely, and proves the gain.

## Workflow Rules

1. **Get the real query and parameters** from the slow log, `pg_stat_statements`, or APM, with
   how often it runs and its p95 time. Optimize the queries with the most total time first
   (calls × mean time).
2. **Read the plan**: `EXPLAIN (ANALYZE, BUFFERS)` in Postgres, `EXPLAIN ANALYZE` in MySQL 8. Look for
   sequential scans on big tables, rows estimated vs actual far apart (stale stats: run `ANALYZE`),
   sorts spilling to disk, and nested loops over many rows.
3. **Design a composite index in this order**: columns compared with `=` first, then one range or
   `ORDER BY` column, matching the sort direction. Put the most selective equality column first only
   if other queries also lead with it.
4. **Make it covering when it's cheap**: add the selected columns with `INCLUDE (...)` (Postgres 11+)
   so the query becomes an index-only scan.
5. **Use partial indexes** for queries that always filter the same way
   (`WHERE status = 'pending'`, `WHERE deleted_at IS NULL`).
6. **Make the query able to use it**: no function on the indexed column unless there's a matching
   expression index, no implicit casts (`varchar` column compared with a number), and no leading
   wildcard (use trigram or full-text indexes for that).
7. **Check the cost**: each index adds write work and storage. Look for existing indexes that already
   cover a prefix of the new one, and for unused indexes (`pg_stat_user_indexes.idx_scan = 0` over a
   full business cycle) to drop.
8. **Deploy safely**: `CREATE INDEX CONCURRENTLY` (Postgres) or online DDL (`ALGORITHM=INPLACE, LOCK=NONE`
   in MySQL) in its own migration, outside a transaction, with a check for invalid indexes afterwards
   (`db-migration-safety`).
9. **Measure**: re-run the same plan and compare time, buffers read, and rows. Watch p95 and write latency
   in production for a day.

When you can't reach the database, don't skip steps 2 and 9: give the exact
`EXPLAIN (ANALYZE, BUFFERS)` statement to run before the change, the plan nodes you expect to see
(and what would prove the diagnosis wrong), and the same statement to re-run afterwards with the
numbers to compare. A recommended index is a hypothesis until the plan confirms it.

## Checklist

```text
- [ ] Real query, parameters, frequency, and p95 collected
- [ ] EXPLAIN ANALYZE read; stats fresh
- [ ] Composite order: equality → range/sort; sort direction matches
- [ ] INCLUDE columns or partial index considered
- [ ] Query can use the index (no function, cast, or leading wildcard)
- [ ] Overlapping and unused indexes checked
- [ ] Created concurrently/online; invalid index check
- [ ] Before/after plan and production p95 compared
```

## Red Flags

- Five single-column indexes on one table and the slow query still scans.
- `WHERE created_at::date = '2026-12-01'` on an indexed timestamp.
- `CREATE INDEX` without `CONCURRENTLY` on a 200 M-row table in a normal migration.
- An index added "just in case" with no query behind it.
- Two indexes where one is a prefix of the other.

## Common Rationalizations

| Excuse | Reality |
|---|---|
| "Indexes are free, add one per column." | Every index costs write time and memory; single-column indexes rarely help multi-column filters. |
| "The planner will figure it out." | Only if the index fits the query's shape and stats are current. |
| "It's fast on my laptop." | Small dev tables fit in memory; test with production-sized data or the real plan. |
| "We'll add the index in the next deploy, normally." | A blocking build on a big table is an outage; use the concurrent form. |

## Anti-Patterns (What NOT to do)

* **Guess-driven indexing:** adding indexes without reading a plan.
* **Wrong column order:** range column first, so the equality columns can't narrow the scan.
* **Function-wrapped filters:** the index exists but can't be used.
* **Blocking DDL:** locking writes on a hot table.
* **Never dropping:** unused indexes pile up and slow every write.

## Examples

### Example 1: orders list endpoint

**User:** "This takes 2.4 s: `SELECT id, total, created_at FROM orders WHERE customer_id = $1 AND status = 'paid' ORDER BY created_at DESC LIMIT 20`. orders has 80 M rows; there's an index on customer_id and one on status."

**Expected output:**

```text
Plan: Bitmap Heap Scan via orders_customer_id_idx, 41,000 rows for this customer, then filter on
status and a top-N sort. 2,412 ms, 38,000 buffers read.

Index: equality columns first, then the sort column, covering the selected columns:
  CREATE INDEX CONCURRENTLY orders_cust_status_created_idx
    ON orders (customer_id, status, created_at DESC) INCLUDE (total);

After: Index Only Scan, 20 rows read, 0.9 ms, 5 buffers.
orders_customer_id_idx is now a prefix of the new index; check idx_scan for other queries and drop
it if unused after a week. Keep the status index only if something else filters by status alone.
```

### Example 2: case-insensitive email lookup

**User:** "`WHERE lower(email) = lower($1)` does a seq scan even though email has an index."

**Expected output:**

```text
The index is on email, but the query filters on lower(email), so it can't use it. Options:
1. Expression index: CREATE UNIQUE INDEX CONCURRENTLY users_email_lower_idx ON users (lower(email));
2. Or store emails normalized (lowercased on write) and query email = lower($1) with the plain index.
Option 2 also enforces case-insensitive uniqueness through the existing unique index after a backfill.
```

## Quick Reference

| Step | Rule |
|---|---|
| Find | Highest total time (calls × mean) first |
| Read | EXPLAIN ANALYZE; fix stale stats |
| Design | Equality → range/sort; INCLUDE for covering; partial when fixed filter |
| Usable | No functions, casts, leading wildcards on the column |
| Deploy | CONCURRENTLY / online DDL; check invalid indexes |
| Prove | Before/after plan; production p95; drop unused |
