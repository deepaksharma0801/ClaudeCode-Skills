---
name: help-center-article
description: Writes help center and knowledge base articles that answer one task, with a searchable title, numbered steps, exact UI labels, and troubleshooting. Use when documenting a feature for customers.
---

# Detailed Instructions

People open a help article in the middle of a task, usually after something didn't work. They scan,
they don't read. So each article covers one task, has a title phrased the way customers search
("How to export your invoices"), says up front who it applies to, and gives numbered steps that use
the exact button and menu names on screen. End with what to do if it didn't work. Write it from
the support tickets and the actual product, not from the spec.

## When to Use

- "Write a help article for the new export feature", "update our KB", "turn this ticket answer into a doc"
- Recurring support questions that deserve a self-serve answer
- Feature launches that change customer-facing steps
- Rewriting long, outdated, or confusing articles

**Don't use when:** replying to one customer's ticket (use `customer-support-reply`), or
writing developer setup docs for a repo (use `readme-writer`).

## Overview

Weak help articles:
- Titled with internal names ("Using the Ledger Module").
- Cover five tasks in one page.
- Start with marketing copy.
- Say "go to settings" when the button is labeled "Workspace preferences".
- Skip plan or permission requirements, so customers fail at step 4.
- Go stale after the next UI change.

This skill writes one-task, scannable, accurate articles tied to how customers search.

## Workflow Rules

1. **One task per article**: if the title needs "and", split it. Link related tasks instead.
2. **Title in the customer's words**: start with a verb or "How to…", using terms from tickets and
   search logs, not internal feature names. Add common synonyms in the first paragraph for search.
3. **First lines say who and what**: one sentence on what this does, then requirements: plan, role or
   permission, platform (web, iOS, Android), and anything needed beforehand.
4. **Numbered steps, one action each**: start with the verb; use exact UI labels in **bold**
   (**Settings** > **Billing** > **Download invoices**). Say what the user should see after key steps.
5. **Walk through it in the product** before publishing. Every label and path must match the current UI.
6. **Screenshots sparingly**: only where the location is hard to find; crop tightly, annotate, and
   don't rely on them alone (alt text, and the steps must work without the images).
7. **Variants**: if steps differ by platform or plan, use clearly labeled sections or tabs, not
   interleaved "if you're on iOS…" sentences.
8. **Troubleshooting**: the 2–4 most common failures from tickets, each as "symptom → cause → fix",
   and how to contact support with what information to include.
9. **Maintain**: owner, last-verified date, and a link to the feature's release so the article gets
   updated when the UI changes. Track search terms with no results and articles followed by tickets.

## Checklist

```text
- [ ] One task; title in customer words with a verb
- [ ] Opening line + requirements (plan, role, platform)
- [ ] Numbered single-action steps with exact bold UI labels
- [ ] Walked through in the current product
- [ ] Screenshots only where needed, with alt text
- [ ] Platform/plan variants separated
- [ ] Troubleshooting from real tickets; contact info
- [ ] Owner and last-verified date
```

## Red Flags

- "Our powerful new Ledger Module empowers teams to…" as the first line.
- Step 3: "Configure your settings as needed."
- Screenshots of a UI that changed two releases ago.
- Requirements mentioned only at the end ("Note: this is available on Pro plans").
- One article titled "Billing".

## Common Rationalizations

| Excuse | Reality |
|---|---|
| "Customers can figure out the details." | They opened the article because they couldn't. |
| "One long article is easier to maintain." | Long pages don't match searches and are hard to scan. |
| "Screenshots explain it better." | They go stale fastest and are useless to screen readers. |
| "The spec says how it works." | The shipped UI often differs; walk through the product. |

## Anti-Patterns (What NOT to do)

* **Internal jargon titles:** customers search different words.
* **Multi-task pages:** the answer is buried.
* **Vague steps:** "go to settings" without the path.
* **Hidden requirements:** customers fail late.
* **No owner:** articles rot after UI changes.

## Examples

### Example 1: invoice export

**User:** "Write a help article for downloading invoices. It's under Settings > Billing, admins only, PDF or CSV."

**Expected output:**

```markdown
# How to download your invoices

Download past invoices as PDF or CSV for your records or accounting software.

**Who can do this:** workspace admins on any paid plan. **Where:** web app only.

1. Click your workspace name in the top-left corner, then select **Settings**.
2. Select **Billing**.
3. Under **Invoice history**, find the invoice you need. Use **Filter by date** to narrow the list.
4. Click **Download** next to the invoice and choose **PDF** or **CSV**.
   To download several, select their checkboxes and click **Download selected** (CSV only).

The file downloads to your browser's default folder.

## Troubleshooting

- **I don't see Billing.** Only admins can see it. Ask an admin, or check your role under
  **Settings** > **Members**.
- **An invoice is missing.** Invoices appear within 24 hours of payment. Older invoices from a
  previous workspace aren't transferred.
- **The CSV opens in one column.** Your spreadsheet app may expect semicolons; use **Import** and choose comma as the separator.

Still stuck? Contact support with your workspace name and the invoice date.

_Owner: Billing team · Last verified: 2026-12-09_
```

### Example 2: rewriting a vague article

**User:** "Our article 'Integrations' covers Slack, Jira, and GitHub setup and gets lots of follow-up tickets."

**Expected output:**

```text
Split it into three task articles customers would search for:
- "How to connect Slack to get notifications"
- "How to link Jira issues to tasks"
- "How to connect GitHub to show pull requests"
Keep "Integrations" as a short overview page that links to each. For each article, add requirements
(admin role, which plans), exact steps from the current UI, and troubleshooting from the top
ticket reasons (e.g. "Slack channel not listed → the app isn't invited to private channels").
```

## Quick Reference

| Element | Rule |
|---|---|
| Scope | One task per article |
| Title | Customer's words; verb or "How to…" |
| Top | What it does + plan/role/platform requirements |
| Steps | Numbered, one action, exact bold UI labels |
| Media | Screenshots only where needed; alt text |
| Upkeep | Troubleshooting from tickets; owner; last-verified date |
