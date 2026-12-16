---
name: customer-support-reply
description: Drafts customer support replies that answer the actual question, give clear next steps, and follow policy without overpromising. Use for tickets, complaints, refunds, or angry customers.
---

# Detailed Instructions

Answer the question the customer asked, in the first lines, with steps they can follow. Be warm
without padding, honest about what you don't know, and never promise what policy or the product
can't deliver.
An upset customer judges the reply by whether it answers their question and whether the promises
in it come true. A warm reply that answers the wrong question, or promises an unconfirmed refund,
makes things worse.

## When to Use

- Drafting replies to support tickets, emails, chats, or app-store reviews
- Angry or escalated customers, refund and billing disputes
- Saying no to a feature request or out-of-policy ask
- Rewriting a draft reply that's too long, too vague, or too defensive

**Don't use when:** it's a public incident announcement (use `explain-for-stakeholders`), or the
ticket involves legal threats or a security breach (draft only a holding reply and escalate).

## Overview

Support replies go wrong by opening with three sentences of apology, answering a different
question, burying the steps, or promising a fix date nobody committed to. This skill reads the
ticket for the real need and emotion, checks the facts and policy available, and drafts a reply
that resolves it or sets an honest expectation.

## Workflow Rules

1. **Read the whole thread** and identify: the customer's actual question or goal, what they
   already tried, their emotional state, and their plan or account details if relevant. Never
   ask them to repeat a step they say they've done ("I've checked spam" means no spam step,
   not even a variant like "search your spam for our sender").
2. **Check facts** against what you have: help docs, policy (refunds, SLAs), account data, known
   incidents. If a fact isn't available, mark it `[CHECK: …]` for the agent instead of guessing.
   Keep those markers out of the customer's steps where you can: when a standard workaround very
   likely exists (CSV export that opens in Excel, a manual reset by the agent), write it as
   concrete numbered steps and put "confirm this path exists" in the agent notes.
3. **Structure the reply:**
   - One line of acknowledgment that is specific to their situation (not generic "sorry for any
     inconvenience").
   - The answer or resolution, up front.
   - Numbered steps if they need to do something; exact button and menu names.
   - What happens next and when, only with commitments that are real ("I've escalated this to our
     billing team; they reply within 1 business day" if that is the SLA).
   - A short close; offer one specific follow-up.
4. **Tone:** match formality to the customer; calm and direct with angry customers; no blame on
   the customer or other teams; no internal jargon or ticket codes.
5. **Policy limits:** if the answer is "no", say so clearly, explain why briefly, and offer the
   best available alternative.
6. **Length:** as short as solves it. Most replies fit in 60–150 words.
7. **Flag for the agent** anything risky: legal threats, security or data concerns, chargebacks,
   requests outside policy that need approval.

## Output shape

```text
Hi <name>,
<1 line: specific acknowledgment of their situation>
<the answer or resolution, up front>
<numbered steps, with exact button/menu names, if they need to act>
<what happens next and when — only real commitments>
<short close with one specific offer>

Agent notes: <facts to check ([CHECK: …]), risks, escalation needs>
```

## Checklist

```text
- [ ] Whole thread read; real question and emotion identified
- [ ] Facts and policy checked, or marked [CHECK: …]
- [ ] Answer in the first lines
- [ ] Steps numbered with exact UI names
- [ ] Only commitments that are real (SLA, confirmed actions)
- [ ] "No" stated clearly with the best alternative
- [ ] 60–150 words; tone matches the customer
- [ ] Agent notes for risks (chargebacks, legal, security, approvals)
```

## Anti-Patterns (What NOT to do)

* Do not promise refunds, credits, fix dates, or features that are not confirmed.
* Do not open with paragraphs of apology before the answer.
* Do not paste the knowledge-base article instead of answering their specific case.
* Do not blame the customer ("as clearly stated in our docs") or other teams.
* Do not invent account details, order status, or policy; mark them for checking.
* Do not ask for information they already gave in the thread.

## Examples

### Example 1: a double charge

**User:** "Draft a reply." *(ticket: "This is the THIRD time I'm writing. I was charged twice for my annual plan on Nov 3 ($240 each). Nobody has answered. I want my money back or I'm disputing it with my bank.")*

**Expected output:**

```text
Hi Maria,

You're right — you were charged twice for your annual plan on November 3, and you should have
heard back from us long before a third message. I'm sorry about that.

I've refunded the duplicate $240 charge today. Refunds take 5–10 business days to appear on
your statement, depending on your bank [CHECK: refund processed in Stripe]. Your annual plan stays
active through November 3, 2027 — nothing changes there.

You don't need to contact your bank; if you've already opened a dispute, reply here and I'll
make sure the two don't overlap.

I'll check back on November 18 to confirm the refund has landed.

Best,
Sam
```

```text
Agent notes: customer mentioned a bank dispute → if a chargeback is already open, a refund can
double-credit; check in Stripe before sending. Earlier two tickets (#48121, #48233) were unassigned
— worth a look for the queue.
```

### Example 2: saying no

**User:** "Customer wants a refund for 8 months of an annual plan they didn't use. Policy: refunds within 30 days only. Draft a reply."

**Expected output:**

```text
Hi Jordan,

Thanks for explaining — I can see the account hasn't been used since March.

I'm not able to refund the unused months: annual plans can be refunded within 30 days of purchase,
and this one renewed on January 12. What I can do today is turn off auto-renewal, so you won't be
charged again in January, and downgrade you to the free plan now so your projects stay available
to export.

If you'd like either of those, just reply "yes" and I'll make the change.

Best,
Sam

Agent notes: if the customer pushes back, a pro-rated credit needs team-lead approval
[CHECK: current exception policy]. Don't offer it unprompted.
```

## Quick Reference

| Situation | Do |
|---|---|
| Angry customer | Specific acknowledgment, then the fix — no paragraph of apologies |
| Unknown fact | `[CHECK: …]` for the agent |
| Must say no | Clear no + reason + best alternative |
| Timeline | Only SLAs or confirmed dates |
| Legal / security / chargeback | Agent note + escalate |
| Length | 60–150 words |
