---
name: caching-strategy
description: Designs a cache for a slow read path with the right layer, key, TTL, invalidation, and stampede protection, then measures hit rate. Use when adding Redis, HTTP, or in-memory caching.
---

# Detailed Instructions

A cache trades freshness for speed, so decide how stale each piece of data may be before writing
any code. Then pick the layer, build keys that include everything the result depends on, and plan
how entries become correct again: TTL, explicit invalidation, or both. Most cache bugs are not
slowness; they are one user seeing another user's data or a price that changed an hour ago.

## When to Use

- "Add caching to this endpoint / query" / "should we put Redis in front of this?"
- A read path that is slow or expensive and is read far more often than it changes
- Reviewing existing cache code for stale data, key collisions, or stampedes
- Setting `Cache-Control` headers for an API or static assets

**Don't use when:** you haven't measured where the time goes (use `performance-investigation`
first; a cache over an N+1 query hides the bug), or the data must be read-your-writes consistent
and can't tolerate any staleness (fix the query or add an index instead).

## Overview

The usual failures: caching before finding the real bottleneck, keys missing the user, tenant,
locale, or version, no plan for invalidation, every request rebuilding the same expired key at once
(a stampede), caching errors or empty results for hours, and no hit-rate metric so nobody knows if
it helps. This skill sets a staleness budget, chooses the layer, defines keys and TTLs,
designs invalidation and stampede protection, and verifies with a hit-rate and latency
before/after.

## Workflow Rules

### 1. Justify the cache

1. Measure the read path: p50/p95 latency, calls per second, and the read-to-write ratio. Caching
   pays off when reads dominate and the same keys repeat.
2. Write a **staleness budget** per data type with the product owner: "prices ≤ 60 s",
   "profile ≤ 5 min", "permissions: never stale — no cache or invalidate on write".

### 2. Pick the layer

| Layer | Good for | Watch out for |
|---|---|---|
| HTTP (`Cache-Control`, CDN) | Public, identical responses; static assets | Personalized data must be `private` or `no-store` |
| Shared cache (Redis, Memcached) | Results shared across app instances | Network hop; serialization; memory limits |
| In-process (LRU) | Hot, small, rarely changing data | Each instance has its own copy; invalidation is per instance |
| DB-level (materialized view) | Expensive aggregates | Refresh cost and schedule |

3. Prefer the layer closest to the user that the staleness budget and privacy allow.

### 3. Design keys

4. The key must include **every input that changes the result**: tenant or user id (if
   personalized), locale, currency, feature-flag variant, query params (normalized and sorted),
   and a schema version: `v3:product:{tenant}:{id}:{locale}`.
5. Bump the version prefix when the cached shape changes, so old entries are never deserialized
   into new code.

### 4. Plan freshness

6. Choose the pattern:
   - **Cache-aside with TTL** (default): read cache → miss → load → set with TTL.
   - **Invalidate on write**: delete the key after the DB write commits (delete, don't set, to
     avoid racing writers). Keep a TTL as a safety net.
   - **Stale-while-revalidate**: serve the stale value and refresh in the background.
7. Add ±10–20% jitter to TTLs so keys written together don't expire together.
8. Cache "not found" briefly (e.g. 30 s) to stop repeated misses from hitting the DB, but never
   cache errors or timeouts.

### 5. Prevent stampedes

9. For hot keys, let only one caller rebuild: a short lock (`SET key:lock NX PX 5000`) or
   single-flight in process; others wait briefly or get the stale value. Or refresh early when
   the TTL is nearly up.

### 6. Operate it

10. Set memory limits and an eviction policy (`allkeys-lru` for a pure cache in Redis).
11. Treat the cache as optional: if it's down, fall through to the source with a timeout, and
    make sure the source can survive a cold cache.
12. Emit hit rate, miss latency, and evictions per key prefix, as counters in the code you hand
    over, not as a follow-up. Compare p95 before and after.

## Checklist

```text
- [ ] Read path measured; reads dominate and keys repeat
- [ ] Staleness budget agreed per data type
- [ ] Layer chosen; personalized data never in a shared public cache
- [ ] Key includes tenant/user, locale, params, and a version
- [ ] Freshness pattern chosen; invalidation after commit; TTL jittered
- [ ] Not-found cached briefly; errors never cached
- [ ] Stampede protection on hot keys
- [ ] Cache failure falls through safely; memory limit and eviction set
- [ ] Hit rate and p95 before/after reported
```

## Red Flags

- "Let's just cache it" before anyone has profiled the endpoint.
- A key like `user_profile` with no id, or `products?{raw_query_string}`.
- `Cache-Control: public` on a response that includes the user's name.
- No one can say how a changed record leaves the cache.
- Hit rate unknown months after launch.

## Common Rationalizations

| Excuse | Reality |
|---|---|
| "A 1-hour TTL is fine." | Only if the owner agreed that data may be an hour stale. |
| "We'll add invalidation later." | Users report the wrong price first. |
| "Redis is fast, so more caching is better." | Low hit rates add a network hop to every miss. |
| "Cache misses are rare." | After a deploy or a flush, every request misses at once. |

## Anti-Patterns (What NOT to do)

* **Caching over a slow query you haven't fixed** — the first miss is still slow and the bug stays.
* **Keys missing tenant or user** — leaks one customer's data to another.
* **Setting the cache before the DB transaction commits** — a rollback leaves bad data cached.
* **Caching exceptions** — a 2-second blip becomes an hour of errors.
* **Identical TTLs on bulk-loaded keys** — they all expire in the same second.

## Examples

### Example 1: product page API

**User:** "GET /products/:id takes 420 ms p95, called 900 rps. Products change a few times a day.
Add Redis."

**Expected output:**

```text
Measure: 420 ms is 3 queries (product, price, stock). Reads ≈ 900 rps vs ~20 writes/day.
Staleness (agreed with Merch): details 10 min; price 60 s; stock not cached (checked at cart).

Layer: Redis (shared across 12 pods). Response varies by tenant, locale, currency.
Key:   v1:product:{tenant}:{id}:{locale}:{currency}
TTL:   600 s ±15% jitter for details; price cached separately, 60 s.
Writes: after the admin update commits → DEL v1:product:{tenant}:{id}:* via a tracked key set
        (no KEYS/SCAN in the hot path).
Missing product: cache "not found" for 30 s. Errors: not cached.
Stampede: SET v1:product:...:lock NX PX 3000 on miss; others wait up to 100 ms, then read DB.
Failure: Redis timeout 50 ms → read from DB.
Expected: if 95% of reads hit at ~4 ms and 5% miss at ~420 ms, mean ≈ 0.95×4 + 0.05×420 ≈ 25 ms.
Report actual hit rate and p95 after one day.
```

### Example 2: wrong user's data

**User:** "Some users see someone else's dashboard after we added caching."

**Expected output:**

```text
Likely causes, in order:
1. Key without user id: `dashboard:{org_id}` caches per org, but the response includes per-user
   data. Fix: `v2:dashboard:{org_id}:{user_id}` (bumping the version drops the bad entries).
2. HTTP layer: response sent `Cache-Control: public, max-age=300`, so the CDN shared it.
   Fix: `private, no-store` on personalized responses.
Purge now: bump the key version and purge the CDN path. Treat this as a data exposure —
involve security to check what was shown to whom.
```

## Quick Reference

| Decision | Default |
|---|---|
| Should we cache? | Only after measuring; reads ≫ writes |
| Staleness | Agreed per data type, in writing |
| Key | Version + every input that changes the result |
| Freshness | Cache-aside + TTL with jitter; delete after commit |
| Misses | Cache not-found briefly; never cache errors |
| Hot keys | Lock or single-flight on rebuild |
| Success metric | Hit rate and p95 before/after |
