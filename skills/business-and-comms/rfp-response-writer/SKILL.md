---
name: rfp-response-writer
description: Writes RFP and security-questionnaire answers that address every requirement, track compliance, never overclaim, and carry win themes. Use when answering an RFP, tender, or questionnaire item.
---

# Detailed Instructions

Evaluators score RFP responses with a checklist, so a response wins by being easy to score: every
requirement answered in the order and format asked, in a compliance matrix that maps each one to
where it is answered. Start every answer with a direct yes, partial, or no. Back it with specifics,
and never claim a capability the product doesn't have today. Weave in two or three win themes tied
to what the buyer said they care about. Treat the deadline and format rules as pass/fail.

## When to Use

- "Help us respond to this RFP", "answer this vendor questionnaire", "draft our tender response"
- RFIs, RFQs, security questionnaires (SIG, CAIQ), and procurement forms
- Reusing past answers from an answer library for a new bid
- Reviewing a draft response before submission

**Don't use when:** writing an internal decision or business case (use `decision-memo`), or
describing what to build (use `prd-writer`).

## Overview

Bids are lost for avoidable reasons:
- Missed requirements.
- Answers that don't say yes or no.
- Late or wrongly formatted submissions.
- Copy-pasted answers naming another customer.
- Claims the delivery team can't meet, which become contractual obligations.

This skill breaks down the RFP, builds the compliance matrix, decides bid/no-bid, writes
direct answers with proof, and runs a final compliance check.

## Workflow Rules

1. **Shred the RFP**: extract every requirement into a matrix (ID, section, requirement text,
   mandatory/desirable, owner, answer status, response location). Include instructions:
   deadline (with time zone), page limits, file format, naming, required forms, and Q&A deadline.
2. **Bid/no-bid**: check mandatory requirements you can't meet, fit with the evaluation criteria,
   relationship, competition, and effort. A clear no-bid saves weeks.
3. **Find win themes**: 2–3 differentiators tied to the buyer's stated goals and scoring weights,
   each with proof (metric, reference customer, certification). Repeat them in the summary and in
   relevant answers.
4. **Answer every requirement in order**, using their numbering. Open with a direct
   **Yes / Partial / No / Roadmap (date)**, then how, then proof. Mirror their words so
   evaluators can find the match.
5. **No overclaiming**: Partial and roadmap items are stated as such, with workarounds or
   dates confirmed by product. Everything you write may become part of the contract. Legal
   reviews exceptions to terms.
6. **Reuse carefully**: library answers are a starting point. Update versions, figures, and
   certifications, and remove other customers' names.
7. **Ask clarifying questions** through the official Q&A channel before its deadline. Don't contact
   evaluators outside it.
8. **Executive summary last**: the buyer's problem, your solution, win themes, and proof on one page.
9. **Pricing** follows their template exactly, with assumptions stated. Make sure it matches
   scope in the technical response.
10. **Final compliance check**: every matrix row answered and cross-referenced, page limits and
    formatting met, forms signed, no placeholders or other customers' names, submitted before
    the deadline with confirmation saved.

## Checklist

```text
- [ ] Compliance matrix with every requirement and instruction
- [ ] Deadline (with TZ), format, page limits, forms captured
- [ ] Bid/no-bid decided against mandatory requirements
- [ ] 2–3 win themes with proof, tied to scoring criteria
- [ ] Every answer opens Yes / Partial / No / Roadmap, then how and proof
- [ ] No overclaims; roadmap dates confirmed; legal reviewed exceptions
- [ ] Reused answers updated and de-identified
- [ ] Exec summary; pricing matches scope; final compliance pass; submitted early
```

## Red Flags

- "Our platform is highly flexible and can be configured to meet this need" in answer to a yes/no question.
- A requirement skipped because "it's covered elsewhere".
- "Acme Corp" appears in a response to Globex.
- Submission planned for 4:55 p.m. with a 5:00 p.m. deadline.
- A roadmap feature described in the present tense.

## Common Rationalizations

| Excuse | Reality |
|---|---|
| "We'll build it if we win." | Then say Roadmap with a date; a false Yes becomes a contract breach. |
| "Evaluators will find the answer elsewhere." | Unanswered rows score zero; answer in place or cross-reference. |
| "Our standard answer is fine." | Generic answers lose to ones that use the buyer's language and goals. |
| "Formatting rules are minor." | Non-compliant submissions are often disqualified before scoring. |

## Anti-Patterns (What NOT to do)

* **Evasive answers:** no clear yes or no, so evaluators score low.
* **Overclaiming:** promises that delivery can't keep.
* **Copy-paste leaks:** another customer's name or outdated certifications.
* **Feature dumps:** capabilities with no link to the buyer's goals.
* **Last-minute upload:** portal issues miss the deadline.

## Examples

### Example 1: answering requirements

**User:** "Draft answers. Req 4.2: 'The solution MUST support SAML 2.0 SSO.' Req 4.3: 'The solution SHOULD
provide data residency in the EU.' We support SAML; EU hosting launches in Q3 (confirmed by product)."

**Expected output:**

```text
4.2 SAML 2.0 SSO (Mandatory). Yes.
The solution supports SAML 2.0 SSO with any compliant IdP, including Okta, Microsoft Entra ID, and
Google Workspace, with SP- and IdP-initiated login and just-in-time provisioning. SCIM 2.0 is
available for automated deprovisioning. Setup guide: Appendix C.

4.3 EU data residency (Desirable). Roadmap, Q3 2027.
EU hosting (Frankfurt) is scheduled for general availability in Q3 2027. Until then, data is hosted
in the US under Standard Contractual Clauses, with encryption at rest (AES-256) and in transit
(TLS 1.2+). Customers can migrate to EU hosting at no additional cost when it launches.

Matrix: 4.2 → Compliant, §4 p.12; 4.3 → Partial/Roadmap, §4 p.12.
```

### Example 2: final compliance check

**User:** "We submit tomorrow. Anything to check?"

**Expected output:**

```text
Run these before upload:
1. Matrix: every requirement answered with location. 117/120 done; 3 open (6.4, 9.1, 11.2).
2. Limits: the technical volume is 31 pages against a 30-page cap; trim §5.
3. Search for other customer names, "TBD", "[", and old product names.
4. Forms: Attachment B signed by an authorized officer; pricing in their XLSX template.
5. Deadline: 2:00 p.m. ET. Upload by 10:00 a.m. and save the portal confirmation.
```

## Quick Reference

| Step | Rule |
|---|---|
| Shred | Every requirement and instruction into a matrix |
| Decide | Bid/no-bid on mandatory fit and odds |
| Themes | 2–3 differentiators with proof, tied to scoring |
| Answer | Yes / Partial / No / Roadmap first; their numbering and words |
| Honesty | No overclaims; dates confirmed; legal reviews exceptions |
| Submit | Final compliance pass; upload early; keep confirmation |
