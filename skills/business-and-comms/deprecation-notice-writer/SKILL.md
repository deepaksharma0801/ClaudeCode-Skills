---
name: deprecation-notice-writer
description: Writes deprecation and sunset notices for APIs, features, or plans with dates, who's affected, a migration path, and a reminder schedule. Use when retiring an API version, endpoint, SDK, or feature.
---

# Detailed Instructions

A deprecation notice exists to get every affected user migrated before the cutoff, with no
surprises on shutdown day. So it must answer four questions in the first screen: what is going
away, when exactly, does this affect me, and what do I do instead. Then repeat it on a schedule
through every channel users actually read, because one announcement reaches a fraction of them.

## When to Use

- Retiring an API version, endpoint, field, SDK version, integration, or product feature
- Ending a pricing plan or changing a default that breaks existing setups
- "Write the deprecation email / changelog entry / docs banner for X"
- Planning the communication timeline for a sunset

**Don't use when:** the change is a normal release with no removal (use `release-notes-writer`),
or it's an outage or incident update (use `incident-postmortem` or a status page update).

## Overview

Deprecations go wrong when the notice is vague ("will be deprecated soon"), buries the date,
doesn't say how to tell whether you're affected, links to a migration guide that doesn't exist yet,
goes out once in a blog post nobody reads, and is followed by a hard cutoff with no warning
signals in the product. This skill fixes the timeline first, identifies affected users from data,
writes a notice that leads with the four answers, adds in-product signals (headers, warnings,
brownouts), and schedules reminders down to the cutoff.

## Workflow Rules

### 1. Settle the facts before writing

1. Write down: what is removed (exact versions, endpoints, fields), the replacement, and three
   dates — **announce**, **deprecated** (still works, warnings on), and **sunset** (stops working).
   Typical notice periods: 6–12 months for public APIs and SDKs, 30–90 days for minor features,
   longer for contractual enterprise customers.
2. Pull the list of affected accounts from usage data (calls to the old endpoint in the last 30
   days). This drives who gets direct email and lets the notice say "you're receiving this because…".
3. The migration guide must exist and be tested before announcing.

### 2. Write the notice

4. Lead with the four answers, in this order:
   - **What's changing:** one sentence, with exact names.
   - **When:** the sunset date, with a timezone ("June 30, 2027, 17:00 UTC").
   - **Am I affected?** how to tell (a log line, a header, a dashboard page, "you used v1 in the
     last 30 days").
   - **What to do:** the migration steps or link, and the effort estimate if known.
5. Then, briefly: why (one or two sentences, honest), what happens at sunset (errors? data
   deleted? read-only?), and how to get help or request an extension.
6. Plain language, no "we're excited". If something is being removed with no replacement, say so
   directly and offer what alternatives exist.

### 3. Signal in the product

7. For APIs: return `Deprecation` and `Sunset` headers (RFC 9745 / RFC 8594) and a `Link` to the
   guide; log warnings in SDKs; show a dashboard banner for affected accounts.
8. Consider scheduled **brownouts** before sunset (e.g. the old version returns errors for 1 hour
   at announced times) so users who missed every email find out while there's still time.

### 4. Schedule the reminders

9. Plan the cadence against the sunset date, through every channel (email to account owners and
   technical contacts, changelog, docs banner, in-app, status page for brownouts):

| When | Message |
|---|---|
| Announce (T−6 mo) | Full notice |
| T−3 mo | Reminder + "you still made N calls last week" to affected accounts |
| T−1 mo | Reminder + brownout schedule |
| T−1 wk | Final reminder |
| Sunset | "This is now retired" + what errors look like |

10. Re-pull usage before each reminder; only email accounts still affected, and escalate the top
    remaining accounts to their account managers.

## Checklist

```text
- [ ] Exact scope, replacement, and announce/deprecated/sunset dates (with timezone)
- [ ] Affected accounts identified from usage data
- [ ] Migration guide written and tested
- [ ] Notice leads with what, when, am I affected, what to do
- [ ] What happens at sunset; how to get help or an extension
- [ ] Deprecation/Sunset headers, SDK warnings, dashboard banner
- [ ] Brownouts considered and scheduled
- [ ] Reminder cadence across channels; targeted to still-affected accounts
```

## Red Flags

- "Will be deprecated in the near future."
- A date with no year or timezone.
- The migration guide link says "coming soon".
- The only announcement is a blog post.
- Sunset day arrives and the top 10 callers of the old API never heard about it.

## Common Rationalizations

| Excuse | Reality |
|---|---|
| "We announced it on the blog." | Most affected users don't read the blog; email them by usage. |
| "The reason is obvious." | One honest sentence of why reduces angry replies a lot. |
| "Brownouts will upset people." | Less than a surprise permanent shutdown. |
| "We can decide the date later." | A notice without a date is not acted on. |

## Anti-Patterns (What NOT to do)

* **Burying the date** — readers skim; the date must be in the first lines.
* **"Deprecated" without saying what happens** — users can't plan if they don't know whether it errors, slows, or deletes data.
* **Emailing everyone the same message** — unaffected users learn to ignore you; affected ones get no specifics.
* **Moving the sunset date quietly** — if you extend it, announce the new date as clearly as the first.
* **Marketing tone** — "exciting improvements" reads as hiding a removal.

## Examples

### Example 1: API version sunset

**User:** "We're retiring API v1 in favor of v2. Write the announcement email."

**Expected output:**

```markdown
Subject: API v1 stops working on June 30, 2027 — action needed

Your account made 48,200 calls to API v1 in the last 30 days, so this affects you.

**What's changing:** API v1 (`https://api.example.com/v1/*`) is being retired. API v2 replaces it.
**When:** v1 stops responding on **June 30, 2027 at 17:00 UTC**. After that, v1 requests return
`410 Gone`.
**Am I affected?** Yes if your requests go to `/v1/`. Responses from v1 now include a
`Sunset: Wed, 30 Jun 2027 17:00:00 GMT` header, and the Usage page lists your v1 calls by key.
**What to do:** follow the migration guide (example.com/docs/v1-to-v2). Most integrations need
two changes: the base URL and the new pagination cursor. Typical effort: under a day.

**Why:** v2 supports idempotency keys and webhooks that v1 can't, and running both slows fixes
for everyone.

**Before the cutoff:** we'll run 1-hour brownouts on May 12 and June 9, 2027 (15:00 UTC), when v1
returns 503, so you can find any calls you missed.

Need more time? Reply to this email before May 1, 2027 to discuss an extension.
```

### Example 2: removing a feature with no replacement

**User:** "We're removing the legacy PDF report builder; there's no replacement. 3% of accounts use it."

**Expected output:**

```text
Lead plainly: "The PDF report builder will be removed on March 31, 2027. There is no direct
replacement."
Then what users can do: export to CSV and use the Looker template we provide; scheduled PDFs
already sent stay in your email; saved report definitions can be downloaded as JSON until March 31.
At sunset: the menu item disappears and saved definitions are deleted on April 30, 2027.
Send directly only to the 3% who used it in the last 90 days, with their saved-report count; add
a banner in the builder itself; reminders at T−60, T−30, T−7 days.
```

## Quick Reference

| Element | Rule |
|---|---|
| First lines | What, when (date + tz), am I affected, what to do |
| Dates | Announce → deprecated → sunset, stated exactly |
| Audience | Usage-based list; personalize with their numbers |
| Migration guide | Written and tested before announcing |
| In product | Deprecation/Sunset headers, SDK warnings, banners, brownouts |
| Cadence | T−6 mo, −3 mo, −1 mo, −1 wk, sunset |
| Tone | Plain, honest why, no marketing |
