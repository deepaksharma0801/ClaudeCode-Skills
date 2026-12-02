---
name: dead-code-removal
description: Finds and safely deletes unused code, files, dependencies, endpoints, and flags, checking dynamic and external callers before removing anything. Use when cleaning up a codebase or deleting a feature.
---

# Detailed Instructions

Deleting code is the cheapest way to make a codebase easier to change, but "my editor shows no
references" is not proof that code is unused. Before deleting, check the callers a static search
misses: reflection, string-based lookups, templates, config, cron jobs, other repositories, and
external clients hitting an endpoint. Then delete in small, separately revertible commits. For
anything with outside callers, prove it's unused in production first.

## When to Use

- "Clean up unused code", "remove the old v1 path", "delete feature X"
- After a feature flag reached 100% (the old branch is now dead)
- Before a refactor or upgrade, so you stop maintaining code nobody runs
- Dependency bloat: packages in the manifest that nothing imports

**Don't use when:** the goal is to restructure code that is still used (use `safe-refactor`), or
you're removing a public API that other people depend on (announce it first with
`deprecation-notice-writer`, then come back to delete).

## Overview

Dead-code cleanups break things in predictable ways:
- A function looks unused but is called by name from a config file.
- An "unused" endpoint is still hit by a mobile app version from 2023.
- A handler is registered through a decorator, so nothing references it directly.
- One commit deletes 40 files, so a single bad deletion can't be reverted alone.

This skill finds candidates with tools and then checks the dynamic callers they miss. Where outside callers could exist, it checks production usage. It deletes in small batches with tests run after each, and it removes the leftovers too: tests, config, docs, and dependencies.

## Workflow Rules

### 1. Find candidates with tools

1. Use the language's dead-code tooling as a starting list, not as a verdict:
   - TypeScript/JS: `npx knip` (unused files, exports, and dependencies), `ts-prune`
   - Python: `vulture . --min-confidence 80`; unused deps: `deptry .`
   - Go: `staticcheck ./...` (U1000), `go mod tidy`
   - Java/Kotlin: IDE inspections or the compiler's unused warnings
   - Coverage reports and production profiling also help: code with 0% coverage that never runs in prod is a strong candidate.
2. For features and endpoints, start from the entry point (route, CLI command, job, flag) rather
   than from individual functions.

### 2. Check what static tools miss

3. For each candidate, search for:
   - The name as a **string**: `rg -n "'handle_refund'|\"handle_refund\""`, used by reflection,
     `getattr`, dependency injection, or serializer registries
   - Registrations through decorators, plugins, entry points (`pyproject.toml`), Spring beans, or
     routes built from config
   - Templates, SQL, YAML, cron/scheduler definitions, Terraform, Helm values
   - Other repositories that import this package, and shared libraries
4. Everything public needs production evidence: HTTP endpoints, queue consumers, scheduled jobs,
   and exported library functions. Check access logs or metrics for 30–90 days (cover month-end and
   quarter-end jobs), and check client versions still in use.

### 3. When unsure, make it loud before making it gone

5. If evidence is weak, add a log line or metric ("deprecated path hit"), or return a warning
   header, and wait. A week with zero hits on a daily path is good evidence. A monthly job needs at least a month.

### 4. Delete in small, revertible steps

6. Delete one feature or area per commit (or PR). Include the code, its tests, fixtures, config keys,
   feature flag definitions, docs, and dependencies that become unused.
7. After each step, run the build, the type checker, and the full test suite. A test that
   only tested the deleted code gets deleted with it. A test that now fails reveals a caller you missed.
8. Keep database schema changes (dropping tables or columns) as a separate, later step that follows
   `db-migration-safety`. Delete the code that reads and writes them first.

### 5. Record it

9. In the PR, list what was removed, the evidence it was unused (tool output, log counts and their
   date range), and how to restore it (the commit to revert).

## Checklist

```text
- [ ] Candidates from tools and coverage, starting at entry points
- [ ] String, decorator, config, template, and cross-repo usages searched
- [ ] Production usage checked for endpoints, jobs, consumers, exports (30–90 days)
- [ ] Uncertain paths instrumented first and waited on
- [ ] Deleted in small commits with tests, config, flags, docs, deps
- [ ] Build, types, and full tests pass after each step
- [ ] Schema drops deferred to a separate migration
- [ ] PR lists evidence and revert path
```

## Red Flags

- "No references in my IDE, so it's dead."
- One PR that deletes 6,000 lines across unrelated areas.
- Deleting an endpoint without looking at access logs.
- Dropping the table in the same PR that removes the code using it.
- Tests deleted because "they were failing after the cleanup".

## Common Rationalizations

| Excuse | Reality |
|---|---|
| "We can always restore it from git." | Only if you notice before the outage, and only if the deletion was isolated enough to revert. |
| "The tool says it's unused." | Tools don't see reflection, config, or other repos. |
| "Nobody uses v1 anymore." | Check the logs; old mobile clients live for years. |
| "It's just one big cleanup PR." | Nobody can review it, and nobody can revert just part of it. |

## Anti-Patterns (What NOT to do)

* **Trusting static analysis alone:** dynamic dispatch and config-driven code look unused.
* **Commenting code out instead of deleting it:** it rots and confuses readers; git keeps the history.
* **Deleting schema together with code:** rolling back the code then fails against the missing columns.
* **Short log windows for periodic jobs:** a quarterly report won't show up in a week of logs.
* **Leaving orphaned tests, flags, and config:** the next person can't tell what is still live.

## Examples

### Example 1: removing a v1 API

**User:** "We moved everyone to /v2. Delete the /v1 endpoints."

**Expected output:**

```text
Evidence (access logs, 2026-09-01 to 2026-11-30, 91 days):
  /v1/orders        0 requests
  /v1/customers     0 requests
  /v1/invoices      2,140 requests, all from user-agent "AcmeERP/3.2" (one customer)
→ Delete orders and customers now. Contact the account owner for /v1/invoices first.

Static check: knip lists v1/serializers.ts and 3 helpers as unused after removing the routes.
String search found "v1.invoices.export" in jobs/schedule.yaml, a monthly job, so keep it until the
invoices endpoint goes.

Commits:
1. Remove /v1/orders routes, handlers, tests, OpenAPI entries (−1,120 lines)
2. Remove /v1/customers (−840 lines)
3. Remove now-unused helpers and the `legacy-pagination` dependency
Each commit: build + typecheck + full suite green.
Later: /v1/invoices after the customer migrates; drop `orders_v1_shadow` table via a migration.
```

### Example 2: a "dead" function that wasn't

**User:** "vulture says `send_digest` is unused. Delete it?"

**Expected output:**

```text
Not yet. rg found "send_digest" as a string in celery_beat.py:
  {"task": "notifications.tasks.send_digest", "schedule": crontab(day_of_week=1)}
Celery calls it by name every Monday. It's live. If you do want to retire the digest, remove the
beat entry first, confirm nothing runs for two Mondays, then delete the task, its template, and tests.
```

## Quick Reference

| Step | Rule |
|---|---|
| Find | Tools + coverage, starting at entry points |
| Verify | Strings, decorators, config, templates, other repos |
| Public surfaces | Production logs over a full business cycle |
| Unsure | Instrument first, then delete |
| Delete | Small commits including tests, config, flags, docs, deps |
| Schema | Separate, later migration |
| PR | Evidence + revert path |
