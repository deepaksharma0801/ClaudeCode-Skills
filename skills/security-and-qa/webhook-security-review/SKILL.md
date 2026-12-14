---
name: webhook-security-review
description: Reviews webhook receivers and senders for raw-body signature checks, replay windows, idempotency, fast acks, and SSRF-safe delivery. Use when building webhooks or when a signature check keeps failing.
---

# Detailed Instructions

A webhook endpoint is a public URL that changes your data when anyone sends it the right JSON. Before
doing anything with an event, verify the sender's signature over the **exact raw bytes** with a
constant-time compare, and reject old timestamps so captured requests can't be replayed. Process
each event idempotently, because providers retry. Acknowledge quickly and do the work in a job. If
you *send* webhooks, sign them, and make sure customer-supplied URLs can't be pointed at your
internal network.

## When to Use

- Receiving webhooks from Stripe, GitHub, Shopify, Twilio, Slack, or any internal service
- Building a webhook delivery system for your own customers
- "Verify the webhook signature", "we got duplicate webhook events", "webhook endpoint keeps timing out"
- Reviewing a PR that adds or changes a webhook handler

**Don't use when:** reviewing general authentication and sessions (use `auth-code-review`), or
a broad review of untrusted input across the app (use `injection-review`).

## Overview

Webhook code fails in recurring ways:
- No signature check, or a check against re-serialized JSON, so it never matches and gets "temporarily" disabled.
- `==` string comparison, which leaks timing.
- No timestamp tolerance, so replays work.
- Handlers that process the same event twice on retry.
- Slow handlers that time out, so the provider retries again and again.
- Trusting the payload's data instead of fetching the object.
- Outbound delivery to `http://169.254.169.254/` because a customer set that as their URL.

This skill checks the receiver step by step, then the sender.

## Workflow Rules

### Receiving

1. **Read the raw body before any JSON parsing**: `express.raw({ type: "application/json" })` on
   that route, `request.get_data()` in Flask, `request.body` in Django. Verify against those bytes.
   A parsed and re-serialized body won't match.
2. **Verify the signature** with the provider's SDK when one exists
   (`stripe.webhooks.constructEvent`, `@octokit/webhooks` `verify`, `svix`). Otherwise compute
   HMAC-SHA256 over the documented string (often `timestamp + "." + body`) with the shared secret.
   Compare in constant time (`crypto.timingSafeEqual`, `hmac.compare_digest`).
3. **Reject stale requests**: check the signed timestamp is within a tolerance (e.g. 5 minutes).
   Without a signed timestamp, rely on event-ID dedupe (step 5).
4. **Fail closed**: an invalid or missing signature returns 400/401 and the request is never processed.
   Log it without the secret or full payload. Never skip verification "in staging" by default.
5. **Idempotency**: store the event ID with a unique constraint (`processed_events(event_id)`). If it
   already exists, return 200 and do nothing. Providers deliver at least once and retry on any non-2xx.
6. **Ack fast**: validate, store or enqueue, and return 2xx within a few seconds. Do the work in a
   background job (`background-job-design`).
7. **Don't trust the event body for important state**: for payments, subscriptions, or permissions,
   fetch the current object from the provider's API by ID before acting. Events can be out of
   order or stale.
8. **Handle ordering**: compare the object's `updated` time or version with what you've stored, and
   ignore older events.
9. **Secrets**: store per-endpoint secrets in a secret manager, support two active secrets during
   rotation, and restrict the endpoint to POST. Optional allowlisting of provider IPs is defense
   in depth, not a replacement for signatures.

### Sending (if you deliver webhooks)

10. Sign every delivery: `X-Signature: t=<unix>,v1=<hex HMAC-SHA256(secret, t + "." + body)>`, plus an
    event ID header. Document how to verify, and give customers a per-endpoint secret they can
    rotate.
11. **SSRF protection** on customer URLs: require HTTPS, resolve DNS and block private, loopback,
    link-local, and metadata ranges (10/8, 172.16/12, 192.168/16, 127/8, 169.254/16, ::1, fc00::/7),
    re-check after redirects (or don't follow redirects), and send from egress that can't reach
    internal services.
12. Retry with backoff for up to ~24–72 hours, then disable the endpoint and notify the customer.
    Set a short timeout (e.g. 10 s) per attempt.

## Checklist

```text
Receiving
- [ ] Raw body captured before parsing; signature verified on it
- [ ] Provider SDK or HMAC with constant-time compare
- [ ] Timestamp tolerance; invalid → 4xx, not processed
- [ ] Event ID dedupe with unique constraint
- [ ] 2xx within seconds; work in a background job
- [ ] Critical state re-fetched from provider API; out-of-order events ignored
- [ ] Secret in a manager; rotation with two active secrets
Sending
- [ ] Signed with timestamp; per-endpoint secrets; verification docs
- [ ] SSRF: HTTPS, private/metadata IPs blocked after DNS and redirects
- [ ] Backoff retries, timeout, disable + notify after exhaustion
```

## Red Flags

- `JSON.stringify(req.body)` used to compute the HMAC.
- `if (signature === expected)`.
- `// TODO: verify signature`.
- The handler sends emails and charges cards before returning 200.
- A customer webhook URL of `http://localhost:8080/admin` is accepted.

## Common Rationalizations

| Excuse | Reality |
|---|---|
| "The URL is secret, nobody will find it." | URLs leak through logs, referrers, and screenshots; signatures are the auth. |
| "Signature verification keeps failing, so we turned it off." | It fails because the body was parsed first; fix the raw-body capture. |
| "Providers send each event once." | They retry on timeouts and errors; duplicates are normal. |
| "We allowlist their IPs." | IP ranges change and can be shared; keep signatures as the control. |

## Anti-Patterns (What NOT to do)

* **Verifying parsed JSON:** key order and whitespace change, and the check fails or gets bypassed.
* **Non-constant-time comparison:** leaks the signature byte by byte.
* **Processing before dedupe:** retries cause double fulfillment.
* **Long synchronous handlers:** timeouts trigger retry storms.
* **Unrestricted outbound URLs:** webhooks become an SSRF tool against your cloud metadata.

## Examples

### Example 1: Stripe receiver in Express

**User:** "Review our Stripe webhook route."

```js
app.use(express.json());
app.post("/webhooks/stripe", async (req, res) => {
  const event = req.body;
  if (event.type === "checkout.session.completed") await fulfillOrder(event.data.object);
  res.sendStatus(200);
});
```

**Expected output:**

```js
// Mount BEFORE express.json() so this route gets the raw body
app.post("/webhooks/stripe", express.raw({ type: "application/json" }), async (req, res) => {
  let event;
  try {
    event = stripe.webhooks.constructEvent(
      req.body, req.headers["stripe-signature"], process.env.STRIPE_WEBHOOK_SECRET, 300);
  } catch {
    return res.sendStatus(400);                      // invalid signature or too old: not processed
  }
  const inserted = await db.processedEvents.insertIfAbsent({ id: event.id });
  if (!inserted) return res.sendStatus(200);         // duplicate delivery
  await queue.add("stripe-event", { eventId: event.id, type: event.type });
  res.sendStatus(200);                               // ack within milliseconds
});
// Worker: re-fetch the Checkout Session via stripe.checkout.sessions.retrieve(id) and
// fulfill only if payment_status === "paid".
```

```text
Findings fixed: (1) CRITICAL no signature check, so anyone could mark orders paid; (2) HIGH duplicates
fulfilled twice on retry; (3) MEDIUM fulfillment inside the request risks timeouts and retries;
(4) MEDIUM trusted the event body instead of the current session state.
```

### Example 2: outbound webhooks to customer URLs

**User:** "Customers can set any URL for our order webhooks. Anything to worry about?"

**Expected output:**

```text
Yes, SSRF. A customer can set http://169.254.169.254/latest/meta-data/ or an internal hostname, and
your delivery worker will fetch it from inside your network.
Fix: allow https only; resolve the host and reject private, loopback, link-local, and metadata IPs;
connect to the resolved IP (to stop DNS rebinding); don't follow redirects; run delivery from an
egress-only subnet with no route to internal services; 10 s timeout. Also sign deliveries
(t + body HMAC with a per-endpoint secret) so customers can verify them.
```

## Quick Reference

| Concern | Rule |
|---|---|
| Auth | Signature over raw bytes; constant-time compare |
| Replay | Signed timestamp within ~5 min; event-ID dedupe |
| Retries | Idempotent processing; 2xx fast; work in a job |
| Trust | Re-fetch critical objects; ignore older versions |
| Secrets | Secret manager; two active during rotation |
| Sending | Sign deliveries; block private IPs; backoff then disable |
