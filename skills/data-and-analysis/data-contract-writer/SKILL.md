---
name: data-contract-writer
description: Writes a data contract between a producing team and its consumers covering schema, semantics, freshness, quality checks, ownership, and how changes are made. Use when pipelines keep breaking upstream.
---

# Detailed Instructions

Most broken dashboards trace back to an upstream team renaming a column or changing what a field
means, without knowing anyone depended on it. A data contract is the written agreement: what the
dataset contains (schema and meaning), how fresh and complete it will be, which checks enforce that,
who owns it, and how breaking changes are announced. Keep it in the producer's repo, as a file that
CI checks, so the contract can't silently drift from reality.

## When to Use

- "Our pipeline broke because the app team changed a column", "define a contract for this table"
- Events or tables that analytics, ML, or finance depend on
- Moving from a shared database to published datasets or event streams
- Setting up schema checks in CI for a producer

**Don't use when:** documenting every column of an existing warehouse for analysts (use
`data-dictionary-writer`), writing checks inside a dbt project you own (use `data-quality-checks`), or testing that
two services agree on an HTTP or message API (use `contract-test-writer`).

## Overview

Without contracts:
- Producers change schemas without warning.
- Consumers rely on fields nobody promised to keep.
- "Amount" means cents in one place and dollars in another.
- Late or partial loads look like real drops.
- Nobody knows who to call.

This skill writes a contract with schema and semantics, service levels, quality rules, ownership, and a change process, and connects it to CI.

## Workflow Rules

1. **Scope**: one dataset or event (e.g. `orders` table export, `checkout_completed` event). Name the
   producer team, owner, and the known consumers with their use.
2. **Schema**: every field with type, nullability, allowed values or format, and primary key. Use a
   machine-readable format (JSON Schema, Avro, Protobuf, or the Open Data Contract Standard YAML).
3. **Semantics**: what each field means in plain words, units (cents, UTC), how it's computed, and
   edge cases (refunds as negative rows? test orders excluded?). This is where most breakages hide.
4. **Service levels**: freshness (e.g. landed by 06:00 UTC daily, or < 15 min lag for streams),
   completeness (expected volume range), retention, and availability.
5. **Quality rules**: checks that run on every load (unique key, not null, accepted values, row count
   within ±30% of the 7-day average, referential integrity). Say what happens when one fails:
   block publish, or publish and alert.
6. **Privacy and access**: PII fields marked, who may access, masking rules (`privacy-data-review`).
7. **Change process**: additive changes (new nullable field) are allowed with notice; breaking changes
   (rename, type change, meaning change, removal) need a new version, a deprecation period (e.g. 30
   days) with both versions published, and notice to listed consumers.
8. **Enforce in CI**: the producer's CI compares schema changes to the contract and fails on breaking
   changes without a version bump. Quality checks run in the pipeline.
9. **Review and sign-off**: producer and main consumers approve; the contract has a version and a changelog.

## Checklist

```text
- [ ] Dataset, producer owner, consumers and uses listed
- [ ] Machine-readable schema with keys, types, nullability
- [ ] Semantics: meaning, units, time zone, edge cases
- [ ] Freshness, completeness, retention SLAs
- [ ] Quality checks with failure behavior
- [ ] PII marked; access rules
- [ ] Versioned change process with deprecation window
- [ ] CI checks schema against the contract
```

## Red Flags

- "amount" with no unit.
- A dashboard depends on a column the producer considers internal.
- A field renamed in a Friday deploy breaks finance reports on Monday.
- "Data is usually there by morning."
- No owner listed, or the owner is a person who left.

## Common Rationalizations

| Excuse | Reality |
|---|---|
| "We'll just tell people when we change things." | You don't know all consumers; the contract lists them and CI enforces it. |
| "The schema is the contract." | Types don't capture meaning, units, freshness, or edge cases. |
| "Contracts slow us down." | Additive changes stay fast; only breaking changes need a version. |
| "Consumers should handle bad data." | Every consumer re-implementing checks costs more than one producer check. |

## Anti-Patterns (What NOT to do)

* **Wiki-only contract:** drifts from reality with no enforcement.
* **Schema without semantics:** consumers misread units and edge cases.
* **Breaking changes in place:** no version, no overlap period.
* **No failure behavior:** checks fail and nobody knows if data is published.
* **Owner-less datasets:** issues have nowhere to go.

## Examples

### Example 1: orders export contract

**User:** "Write a data contract for the orders table the checkout team exports to the warehouse."

**Expected output:**

```yaml
dataset: checkout.orders
version: 1.0.0
owner: checkout-team (#checkout-data, on-call: checkout-oncall)
consumers:
  - finance: daily revenue reporting
  - growth-analytics: funnel and LTV models
schema:
  order_id:     {type: string, format: uuid, required: true, primary_key: true}
  customer_id:  {type: string, format: uuid, required: true}
  status:       {type: string, enum: [pending, paid, refunded, cancelled], required: true}
  total_cents:  {type: integer, minimum: 0, required: true,
                 description: "Order total after discounts, before tax, in cents"}
  currency:     {type: string, pattern: "^[A-Z]{3}$", required: true}
  created_at:   {type: timestamp, timezone: UTC, required: true}
  email:        {type: string, pii: true, access: restricted}
semantics:
  - Test orders (is_test in source) are excluded.
  - Refunds update status to refunded; no negative rows.
sla:
  freshness: "previous day's orders loaded by 06:00 UTC"
  volume: "daily rows within ±30% of trailing 7-day average"
quality:
  - unique(order_id); not_null(order_id, customer_id, status, total_cents, created_at)
  - on_failure: block publish, alert #checkout-data
changes:
  additive: "new nullable fields with 7 days' notice in #data-announcements"
  breaking: "new major version; v1 and v2 published in parallel for 30 days"
```

### Example 2: unannounced rename

**User:** "The app team renamed `amount` to `total` and our revenue dashboard broke. How do we stop this?"

**Expected output:**

```text
Short term: ask them to restore `amount` as an alias for 30 days while consumers migrate.
Long term: a contract for that table listing the fields consumers rely on, with a CI check in the
app repo that fails when a contracted field is renamed or removed without a version bump, plus a
30-day deprecation window for breaking changes. List your dashboard as a consumer so you're notified.
```

## Quick Reference

| Section | Contents |
|---|---|
| Ownership | Producer owner, consumers and uses |
| Schema | Types, keys, nullability, formats (machine-readable) |
| Semantics | Meaning, units, time zone, edge cases |
| SLAs | Freshness, volume, retention |
| Quality | Checks on load + failure behavior |
| Change | Additive with notice; breaking = new version + overlap; CI enforced |
