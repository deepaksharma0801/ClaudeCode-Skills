---
name: retry-timeout-design
description: Adds timeouts, bounded retries with backoff and jitter, idempotency keys, and circuit breaking to calls to other services. Use when code calls an API, queue, or DB that can fail or hang.
---

# Detailed Instructions

Every call across a network can fail, hang, or succeed without you hearing about it. Give each one
a deadline, retry only failures that are both transient and safe to repeat, and cap the total work
so retries can't multiply an outage. A retry policy that ignores idempotency charges cards twice;
one without jitter and a budget turns a 30-second blip into a self-inflicted DDoS.

## When to Use

- Writing or reviewing code that calls an HTTP API, gRPC service, database, cache, or queue
- "Add retries to this client" / "this call sometimes hangs" / "we got double charges"
- Incidents where a slow dependency took down callers (thread or connection pool exhaustion)
- Choosing settings for an SDK's retry or timeout options

**Don't use when:** the failure is a bug that fails every time (use `root-cause-debugging`;
retrying a deterministic error just delays it), you're reviewing error handling broadly (use
`error-handling-review` to find the problems, then this skill to design the retry policy), or the question is how much load a service can
take (use `load-test-planner`).

## Overview

The common failures: no timeout at all (the default for many HTTP clients and DB drivers), retries
on non-idempotent POSTs, retries on 4xx errors that will never succeed, fixed-delay retries that
arrive in synchronized waves, and retries stacked at every layer so one user request becomes 27
backend calls. This skill sets a deadline per call, classifies errors, retries with capped
exponential backoff and full jitter inside an overall budget, makes writes idempotent, and adds a
circuit breaker where a dependency can go hard down.

## Workflow Rules

### 1. Inventory the calls

1. List each outbound call: target, operation, whether it's a read or a write, the caller's own
   deadline (e.g. the HTTP request it serves), and the dependency's normal p99 latency.
2. Find the client library's **actual** defaults. Many have none: Python `requests` waits forever,
   Node `fetch` has no timeout, the Go `http.Client{}` zero value never times out.

### 2. Set timeouts

3. Set a connect timeout (short: 1–3 s) and a total/read timeout (about 2–3× the dependency's p99,
   and always less than the caller's remaining deadline).
4. Pass the deadline down. If the caller has 2 s left, don't start a 5 s call. Use the language's
   context or cancellation mechanism (`context.WithTimeout`, `AbortSignal.timeout`, gRPC deadlines).

### 3. Decide what to retry

5. Retry only when the error is **transient** and the operation is **safe to repeat**:

| Error | Retry? |
|---|---|
| Connection refused/reset, DNS failure, timeout before the request was sent | Yes |
| 502, 503, 504 | Yes |
| 429 | Yes, after `Retry-After` if present |
| Timeout after the request was sent | Only if idempotent |
| 500 | Only if idempotent, and at most once or twice |
| 400, 401, 403, 404, 409, 422 | No — it will fail again |

6. **Make writes idempotent** before retrying them: send an `Idempotency-Key` (a UUID generated
   once per logical operation, reused on every retry), or use a natural unique key with upsert.
   GET, PUT, and DELETE are idempotent by spec; POST is not unless you make it so.

### 4. Back off with jitter, inside a budget

7. Use capped exponential backoff with full jitter:
   `sleep = random(0, min(cap, base * 2**attempt))`, e.g. base 100 ms, cap 5 s, 3 retries.
8. Bound the **total** time (retries included) by the caller's deadline, not just the count.
9. Retry at **one** layer only, usually the one closest to the failing dependency. If the SDK
   retries, don't wrap it in another retry loop.
10. For high-traffic clients, add a retry budget (e.g. retries ≤ 10% of requests) so a full outage
    doesn't triple traffic.

### 5. Fail fast when the dependency is down

11. Add a circuit breaker for dependencies that can fail hard: open after N failures or a failure
    rate in a window, fail immediately while open, probe with one request after a cooldown.
12. Give each dependency its own connection pool or concurrency limit (a bulkhead) so one slow
    service can't hold every worker thread.
13. Decide the fallback: cached value, default, degraded response, or a clear error. Never a
    silent success.

### 6. Make it visible and test it

14. Log and count each attempt with the attempt number and error class; alert on retry rate and
    breaker state, not just final failures.
15. Test with a fake that hangs, returns 503 twice then 200, and returns 400, and assert the
    attempt count and total elapsed time for each.

## Checklist

```text
- [ ] Every outbound call has connect and total timeouts
- [ ] Timeouts fit inside the caller's deadline; deadline propagated
- [ ] Errors classified; 4xx (except 429) not retried
- [ ] Writes retried only with an idempotency key or upsert
- [ ] Exponential backoff with full jitter, capped; total time bounded
- [ ] Retries at one layer only
- [ ] Circuit breaker / bulkhead for hard-failing dependencies
- [ ] Fallback behavior defined
- [ ] Attempts logged and counted; tests for hang, transient, permanent errors
```

## Red Flags

- "Just wrap it in a retry loop."
- `while True:` or a retry count with no total time limit.
- `time.sleep(1)` between retries (fixed delay, no jitter).
- Retrying a payment, email, or order POST with no idempotency key.
- The SDK retries 3 times and the code around it retries 3 times.

## Common Rationalizations

| Excuse | Reality |
|---|---|
| "The API is fast, it doesn't need a timeout." | It's fast until it isn't; a hang with no timeout holds the thread forever. |
| "Retries make it more reliable." | Unbounded retries make outages longer and bigger. |
| "The POST failed, so it's safe to resend." | A timeout means you don't know whether it succeeded. |
| "Jitter is a micro-optimization." | Without it, every client retries at the same instant. |

## Anti-Patterns (What NOT to do)

* **No timeout** — one slow dependency exhausts your pool and you go down with it.
* **Retrying 4xx** — wastes calls and can trip rate limits; the request is wrong, not unlucky.
* **Retries at every layer** — 3 × 3 × 3 = 27 calls per user request during an outage.
* **New idempotency key per attempt** — defeats the point; the server sees separate operations.
* **Swallowing the final failure** — callers think the write happened.

## Examples

### Example 1: payment client

**User:** "Add retries to our Stripe-like charge call. It's in a request handler with a 10 s budget."

**Expected output:**

```python
import random, time, uuid
import requests

RETRYABLE_STATUS = {429, 502, 503, 504}

def create_charge(session, payload, deadline):
    key = str(uuid.uuid4())                      # once per logical charge, reused on retries
    for attempt in range(4):                     # 1 try + 3 retries
        remaining = deadline - time.monotonic()
        if remaining <= 0.5:
            break
        try:
            resp = session.post(
                "https://api.payments.example/v1/charges",
                json=payload,
                headers={"Idempotency-Key": key},
                timeout=(2, min(5, remaining)),  # (connect, read)
            )
        except (requests.ConnectionError, requests.Timeout):
            pass                                  # safe: same idempotency key
        else:
            if resp.status_code not in RETRYABLE_STATUS:
                resp.raise_for_status()           # 4xx fails immediately
                return resp.json()
        sleep = random.uniform(0, min(5, 0.2 * 2 ** attempt))
        if attempt < 3 and time.monotonic() + sleep < deadline:
            time.sleep(sleep)
    raise TimeoutError("charge not confirmed; safe to retry with the same idempotency key")
```

Notes: worst case is 4 attempts at up to 5 s each, but the deadline check stops it at the 10 s
budget. Backoff caps are 0.2, 0.4, 0.8 s. Store `key` with the order so a later retry (or a user
clicking again) reuses it.

### Example 2: retries making an outage worse

**User:** "When the inventory service is slow, our API falls over too. We retry 3 times."

**Expected output:**

```text
Findings
1. The inventory client has no read timeout; slow calls hold all 50 worker threads.
2. Retries happen in both the SDK (3) and our wrapper (3): up to 16 calls per request
   (1 + 3 wrapper retries, each running 1 + 3 SDK attempts).
3. Fixed 1 s sleep; all clients retry in sync.

Fix
- Read timeout 800 ms (inventory p99 is 300 ms); connect 1 s.
- Remove the wrapper loop; keep SDK retries at 2 with full jitter, cap 2 s.
- Circuit breaker: open at 50% failures over 20 calls in 10 s, 15 s cooldown.
- Fallback: show "availability unknown" instead of failing the page.
- Separate pool of 10 connections for inventory so other calls keep working.
```

## Quick Reference

| Rule | Why |
|---|---|
| Timeout every call | Hangs exhaust pools |
| Timeout < caller's remaining deadline | No wasted work |
| Retry transient + idempotent only | Avoids duplicates and pointless calls |
| Idempotency key reused across retries | Server dedupes the operation |
| Exponential backoff, full jitter, cap | Spreads load during recovery |
| One retry layer, bounded total time | Prevents retry storms |
| Circuit breaker + bulkhead | Fail fast, contain damage |
