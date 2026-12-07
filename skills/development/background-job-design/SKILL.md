---
name: background-job-design
description: Designs background jobs and queue workers that are idempotent, retried with limits, dead-lettered, and observable. Use when moving work off the request path or adding a queue or cron job.
---

# Detailed Instructions

A background job runs at least once, not exactly once. Workers crash mid-task, queues redeliver,
and deploys kill running jobs. Design every job so running it twice gives the same result. Keep
the payload small (IDs, not data). Give retries a limit, and send jobs that keep failing to a
dead-letter queue that someone watches. Treat queue depth and job age as production metrics,
because a stuck queue is an outage nobody sees.

## When to Use

- Moving slow work off a request (emails, exports, PDF generation, webhooks, image processing)
- Adding a queue (Sidekiq, Celery, BullMQ, SQS, RabbitMQ) or a scheduled/cron job
- "Jobs are running twice", "the queue is backed up", "emails sent three times"
- Reviewing worker code or job configuration

**Don't use when:** the question is timeouts and retries on a single outbound call (use
`retry-timeout-design`), or a one-off data fix across many rows (use `data-backfill-planner`).

## Overview

Job systems fail in a few common ways:
- The job isn't idempotent, so a redelivery double-charges or double-emails.
- Whole objects go in the payload and are stale by the time the job runs.
- Retries are infinite and hammer a broken dependency.
- Nothing has a dead-letter queue, so failures disappear.
- One queue for everything, where a flood of exports delays password-reset emails.
- Cron jobs overlap when a run takes longer than the interval.
- Deploys kill jobs halfway through.

This skill defines each job's contract, makes it idempotent, sets retries and the DLQ, splits queues by priority, prevents overlap, handles shutdown, and adds the metrics that show a stuck queue.

## Workflow Rules

### 1. Define the job contract

1. For each job, write down the trigger, the payload, what it changes (DB rows, emails, external calls), the
   expected duration, and how fresh the result must be ("within 1 minute" vs "by morning").
2. Keep the payload to IDs plus a version or timestamp. The job loads current data when it runs. Keep payloads
   small (most brokers have size limits, e.g. SQS 256 KB).

### 2. Make it idempotent

3. Choose one:
   - **Natural idempotency:** the write is an upsert or a set ("status = sent"), not an increment.
   - **Idempotency key:** store `job_key` (e.g. `invoice-email:{invoice_id}`) with a unique
     constraint. Insert the key in the same transaction as the work, and skip if it already exists.
   - **External calls:** pass an idempotency key to the provider (payments, email APIs).
4. Check state before acting: "if invoice.emailed_at is set, return." Re-read inside the
   transaction or with a lock if two workers could race.

### 3. Retries and dead letters

5. Retry transient errors with exponential backoff and jitter, capped (e.g. 5–10 attempts over a
   few hours). Don't retry permanent errors (validation, not found). Fail them straight to the DLQ.
6. Send exhausted jobs to a **dead-letter queue** with the error and attempt count. Alert when the DLQ
   has entries, and keep a documented way to inspect, fix, and replay them.

### 4. Queues and priority

7. Separate queues by urgency: `critical` (password resets, payments), `default`, `bulk` (exports,
   reports). Give each its own worker capacity, so bulk work can't starve critical work.
8. Set a per-job timeout shorter than the broker's visibility timeout. Otherwise a slow job is
   redelivered while it's still running.

### 5. Scheduled jobs

9. Prevent overlapping runs with a lock (`SET lock:nightly-report NX EX 3600`, or the scheduler's
   own option). Run on one instance or through a leader, not on every pod.
10. Make scheduled jobs catch up safely: process "everything not yet processed", not "the last 24 hours".
    A missed run then doesn't lose data.

### 6. Deploys and shutdown

11. Handle SIGTERM: stop taking new jobs, finish or re-queue the current one within the grace
    period. Long jobs should checkpoint progress so a restart resumes them.
12. Version payloads when their shape changes. New workers must accept old payloads that are still
    in the queue.

### 7. Observe

13. Emit queue depth, the **age of the oldest job**, processing time, and success/failure/retry
    counts per job type. Alert on oldest-job age compared with the freshness requirement, not just depth.
14. Log the job ID, the attempt number, and the idempotency key on every run.

## Checklist

```text
- [ ] Contract per job: trigger, payload, effects, duration, freshness
- [ ] Payload = IDs + version; data loaded at run time
- [ ] Idempotent via upsert, unique job key, or provider idempotency key
- [ ] Capped retries with backoff and jitter; permanent errors not retried
- [ ] DLQ with alerting and a replay procedure
- [ ] Queues split by priority; job timeout < visibility timeout
- [ ] Scheduled jobs locked against overlap and catch up safely
- [ ] SIGTERM handled; long jobs checkpoint; payloads versioned
- [ ] Metrics: depth, oldest-job age, duration, outcomes; alerts on age
```

## Red Flags

- `send_email(user)` with the whole user object pickled into the payload.
- `max_retries = None`.
- A single `default` queue for every job.
- A cron job "every 5 minutes" that sometimes takes 7.
- Nobody knows how many jobs are in the DLQ.

## Common Rationalizations

| Excuse | Reality |
|---|---|
| "The queue guarantees exactly-once." | Almost none do end to end; workers crash after the work but before the ack. |
| "Retrying forever means it eventually succeeds." | It means a permanent bug becomes permanent load. |
| "Queue depth is fine, so we're healthy." | 10 jobs that have been stuck for 6 hours is an outage. |
| "Deploys are quick, jobs will be fine." | A job killed halfway leaves partial state behind. |

## Anti-Patterns (What NOT to do)

* **Increment-style writes in jobs:** each redelivery adds again.
* **Fat payloads:** stale data and size-limit failures.
* **Infinite retries without a DLQ:** failures are invisible and costly.
* **Shared queues across priorities:** bulk work delays urgent work.
* **Time-window cron logic:** one missed run means data never processed.

## Examples

### Example 1: invoice emails

**User:** "Move invoice emails off the request into a Celery job."

**Expected output:**

```python
@app.task(bind=True, queue="critical", acks_late=True, max_retries=8,
          autoretry_for=(TransientEmailError,), retry_backoff=30, retry_backoff_max=3600,
          retry_jitter=True, time_limit=60)
def send_invoice_email(self, invoice_id: int):
    with transaction.atomic():
        inv = Invoice.objects.select_for_update().get(id=invoice_id)
        if inv.emailed_at:                      # already sent: redelivery is a no-op
            return
        email_api.send(to=inv.customer.email, template="invoice", data={"id": inv.id},
                       idempotency_key=f"invoice-email:{inv.id}")
        inv.emailed_at = timezone.now()
        inv.save(update_fields=["emailed_at"])
```

```text
Enqueue with on_commit so the job never sees an uncommitted invoice:
  transaction.on_commit(lambda: send_invoice_email.delay(invoice.id))
Permanent errors (invalid address) raise a non-retried exception → logged and moved to the DLQ
table `failed_jobs`, alert if > 0 for 15 min. time_limit 60 s < broker visibility timeout 300 s.
Metrics: critical queue oldest-job age alert at 2 min (invoices must go out within 5).
Note: if the process dies between the provider call and saving emailed_at, the retry repeats the
call. The provider's idempotency key prevents a second email.
```

### Example 2: overlapping nightly job

**User:** "Our nightly sync sometimes runs twice and creates duplicate records."

**Expected output:**

```text
Causes found: the scheduler runs on all 3 pods (3 triggers), and the sync inserts rows instead of
upserting. Fix:
1. Lock: SET lock:nightly-sync NX EX 7200 at start; exit if not acquired.
2. Upsert on (source_id) instead of insert. Reruns are now harmless.
3. Process "records with synced_at IS NULL or updated_at > synced_at" instead of "last 24 h".
4. Clean existing duplicates with a one-off dedupe (keep the earliest per source_id).
5. Alert if the job hasn't succeeded in 26 hours.
```

## Quick Reference

| Concern | Default |
|---|---|
| Delivery | At least once, so idempotent jobs |
| Payload | IDs + version |
| Retries | Capped, backoff + jitter; no retry on permanent errors |
| Failures | DLQ with alert and replay |
| Priority | Separate queues and workers |
| Cron | Lock against overlap; catch-up logic |
| Health | Oldest-job age vs freshness requirement |
