---
name: data-dictionary-writer
description: Writes data dictionaries and dbt column docs from the real schema and data (grain, keys, meanings, units, allowed values, nulls). Use when documenting a table or filling in column descriptions.
---

# Detailed Instructions

A data dictionary should let an analyst use the table correctly without asking anyone. Most
mistakes with a table come from a few unknowns: what one row is, which columns are keys, what
units and timezones the values use, what NULL means, and which values are known to be broken.
Build the dictionary from the actual schema and actual data, not from column names. When the data
can't settle a meaning, write down the question instead of guessing.

## When to Use

- "Document this table / dataset / schema", "write a data dictionary", "add column descriptions"
- Sharing a dataset outside the team (export, data request, public release)
- dbt `schema.yml` descriptions that are empty or just repeat the column name
- Onboarding analysts to a warehouse with hundreds of undocumented tables

**Don't use when:** you're defining one business metric precisely (use
`metric-definition-writer`), or profiling a single CSV for a quick look (use
`csv-data-summarizer`).

## Overview

Typical dictionaries fail in a few ways:
- They restate the column name ("`created_at`: the created at date").
- They never say what one row represents.
- They skip units and timezones, so `amount` might be cents or dollars and `ts` might be UTC or local.
- They don't distinguish "NULL = unknown" from "NULL = not applicable".
- They leave out the quirks everybody "just knows".

This skill reads the schema, profiles each column, confirms the grain and keys with queries, writes
precise descriptions, and lists open questions for the owner.

## Workflow Rules

### 1. Gather the facts

1. Pull the schema: column names, types, nullability, constraints, and comments
   (`information_schema.columns`, `\d+ table`, dbt `schema.yml`, the producing code).
2. Find the source: which job, service, or model writes the table, and how often. Who owns it.

### 2. Confirm grain and keys

3. State the grain in one sentence ("one row per order line item") and prove it:
   `SELECT key_cols, COUNT(*) FROM t GROUP BY key_cols HAVING COUNT(*) > 1` returns 0 rows.
   If you can't run it, put the query right under the grain line for the user to run.
4. List the primary key, foreign keys (and what they join to), and any soft-delete or versioning
   columns (`deleted_at`, `valid_from`/`valid_to`, `is_current`).

### 3. Profile each column

5. For each column, run: null %, distinct count, min/max, and the top values or a sample. That
   reveals units (values like 1999 suggest cents), enum sets, sentinel values (`1900-01-01`, `-1`,
   `'N/A'`), and timezone (compare timestamps against known events).

### 4. Write each entry

6. Each column entry contains:
   - **Meaning:** what it represents in business terms, in a sentence that doesn't just repeat the name
   - **Type and unit:** `integer, cents (USD)`, `timestamp, UTC`
   - **Allowed values:** the enum set with meanings, or the valid range
   - **Nulls:** null % and what NULL means
   - **Source/derivation:** if computed, how
   - **Quirks:** known bad ranges, backfills, changed definitions ("before 2025-04 includes tax")
7. Mark PII and sensitive columns (email, phone, address, IP, free text) and their access rule,
   with a **PII** tag in that column's row of the table, not only in prose.

### 5. Write the table header

8. The header covers the purpose, grain, keys, refresh schedule and latency, owner, row count and date
   range, typical joins with example SQL, and common mistakes ("filter `is_test = false`").

### 6. Close the gaps

9. Collect everything you couldn't determine from data into **Open questions**, each addressed to the owner.
   Don't present a guess as fact.
10. Put the dictionary where people query the data: dbt descriptions (`persist_docs` to the warehouse),
    database comments, or the catalog. Prefer that over a doc that drifts.

## Checklist

```text
- [ ] Schema and producing job/owner found
- [ ] Grain stated and verified with a duplicate-key query
- [ ] PK, FKs, soft-delete/versioning columns listed
- [ ] Every column profiled (nulls, distinct, min/max, top values)
- [ ] Meaning, type+unit, allowed values, null meaning, quirks per column
- [ ] PII marked with access rules
- [ ] Header: purpose, refresh, owner, joins, common mistakes
- [ ] Open questions listed, not guessed
- [ ] Published next to the data (dbt docs, column comments, catalog)
```

## Red Flags

- "`status`: the status."
- No statement of what one row is.
- `amount` with no unit or currency.
- Timestamps with no timezone.
- A guess about meaning written as fact because the owner wasn't asked.

## Common Rationalizations

| Excuse | Reality |
|---|---|
| "The column names are self-explanatory." | `revenue` could be gross or net, cents or dollars, with or without tax and refunds. |
| "Everyone knows test accounts are in there." | New analysts don't, and they'll report inflated numbers. |
| "We'll document it in Confluence." | Docs away from the data go stale; put them in the warehouse or dbt. |
| "Profiling every column takes too long." | One query per table covers it, and it catches the cents-vs-dollars mistake. |

## Anti-Patterns (What NOT to do)

* **Descriptions that repeat the name:** they add nothing.
* **Inferring meaning from names alone:** `is_active` may mean "logged in within 30 days" or "not deleted".
* **Ignoring sentinel values:** `1900-01-01` and `-1` skew averages and date filters.
* **One NULL explanation for all columns:** "unknown" and "not applicable" lead to different analysis choices.
* **Leaving PII unmarked:** the table gets shared, then the email column leaks.

## Examples

### Example 1: orders table

**User:** "Write a data dictionary for `analytics.orders`."

**Expected output:**

```markdown
## analytics.orders
One row per order (checkout). Grain verified: `order_id` unique across 4,812,330 rows.
Rows from 2021-03-01 to the present. Rebuilt hourly by `dbt run -s orders`. Data arrives up to 70 minutes late.
Owner: Commerce Data (#commerce-data).

Joins: `customers ON orders.customer_id = customers.customer_id` (many-to-one);
`order_items ON order_id` (one-to-many, so aggregate items before joining to avoid fan-out).
Common mistakes: include `is_test = false`; revenue is in cents.

| Column | Type / unit | Meaning | Values / nulls | Notes |
|---|---|---|---|---|
| order_id | text | Order identifier from the checkout service | unique, never null | PK |
| customer_id | bigint | Buyer; FK to customers | 0.4% null = guest checkout | |
| status | text | Current fulfillment state | placed, paid, shipped, delivered, cancelled, refunded | Updated in place, so it shows only the latest state |
| total_cents | bigint, cents in `currency` | Amount charged incl. tax and shipping, after discounts | ≥ 0 | Before 2022-06 excludes shipping |
| currency | char(3), ISO 4217 | Currency of total_cents | USD 81%, EUR 12%, GBP 7% | |
| placed_at | timestamp, UTC | When checkout completed | never null | |
| email | text | Contact email at checkout | 0.4% null (guest without email) | **PII**, restricted role only |
| is_test | boolean | Internal test order | 0.3% true | Exclude in all reporting |

**Open questions (owner: Commerce Data)**
1. Are refunded orders' `total_cents` gross or net of the refund?
2. 212 rows have `placed_at = 1970-01-01`. Should they be null?
```

### Example 2: guessing avoided

**User:** "Just fill in descriptions for these 40 columns from the names."

**Expected output:**

```text
I can draft them, but a name alone can't tell me units, null meaning, or enum values.
I'll profile each column first (one query) and mark anything the data doesn't settle.
For example, `score` ranges 0–1 for rows before 2024-02 and 0–100 after, so the scale changed and
the description needs to say so. I've listed 6 columns like this as open questions for the owner.
```

## Quick Reference

| Element | Must include |
|---|---|
| Table header | Purpose, grain (verified), keys, refresh, owner, joins, common mistakes |
| Column | Meaning, type + unit/timezone, allowed values, null meaning, quirks |
| Sensitive data | PII marked with access rule |
| Unknowns | Open questions to the owner, never guesses |
| Location | dbt docs / column comments / catalog, next to the data |
