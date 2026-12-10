---
name: state-machine-design
description: Models a workflow such as an order, payment, or ticket as an explicit state machine with allowed transitions, guards, and side effects, enforced in code and storage. Use when status fields get messy.
---

# Detailed Instructions

When an entity has a `status` column and a dozen `if` checks scattered around the code, the real rules
live nowhere. Write them down as a state machine: the list of states, the events that move between
them, the guard that must be true for each move, and the side effects that run after. Enforce it in
one place, make updates atomic so two requests can't both move the same record, and log every
transition. Then illegal moves like "refund an unpaid order" become impossible instead of a bug report.

## When to Use

- Orders, payments, subscriptions, tickets, documents, deployments, or onboarding flows with a status
- "Orders end up in weird states", "a cancelled order got shipped", "add a new status"
- Designing a workflow before building it
- Reviewing code that sets `status = ...` from many places

**Don't use when:** the work is a series of background steps with retries (use
`background-job-design`), or it's UI-only view state that isn't stored.

## Overview

Status bugs come from:
- No list of allowed transitions, so any code can set any status.
- Check-then-update races where two workers both "ship" an order.
- Side effects (emails, charges) that run even when the transition failed.
- Booleans (`is_paid`, `is_shipped`, `is_cancelled`) that can contradict each other.
- New states added without deciding what can move into and out of them.

This skill designs the states and transitions, picks where to enforce them, and makes them atomic and auditable.

## Workflow Rules

1. **List the states** an entity can be in, as one enum column, not several booleans. Each
   state should mean something a person would say ("awaiting payment", "shipped"). Mark the
   initial state and terminal states.
2. **List events and transitions** as a table: `from state + event → to state`. Anything not in the
   table is illegal. Draw it (Mermaid `stateDiagram-v2`) and review it with the product owner.
3. **Guards**: conditions a transition requires (payment captured, all items in stock, actor has
   permission). Guards read data; they don't change it.
4. **Side effects run after the transition commits**: write an outbox row in the same transaction
   and let a worker send the email or call the API. Never charge a card, then fail to save the state.
5. **Enforce in one place**: a `transition(entity, event, actor)` function or a library (XState,
   `transitions` in Python, AASM in Ruby). No other code writes the status column directly.
6. **Make it atomic**: `UPDATE orders SET status = 'shipped' WHERE id = $1 AND status = 'packed'` and
   check the affected row count, or use optimistic locking with a version column. Zero rows means
   someone else moved it first.
7. **Record history**: a transitions table (entity, from, to, event, actor, at, metadata). It answers
   "how did this get here?" and feeds metrics like time in each state.
8. **Handle stuck states**: every non-terminal state needs a timeout or an owner (e.g. "awaiting
   payment for 24 h → expired").
9. **Changing the machine**: adding a state means deciding its transitions in and out, migrating
   existing rows, and updating any code or reports that list states.

## Checklist

```text
- [ ] One status enum; initial and terminal states marked
- [ ] Transition table; everything else illegal; diagram reviewed
- [ ] Guards defined per transition
- [ ] Side effects via outbox after commit
- [ ] Single transition function; no direct status writes
- [ ] Atomic compare-and-set or version check
- [ ] Transition history recorded
- [ ] Timeouts or owners for non-terminal states
```

## Red Flags

- `order.status = "refunded"` in five different files.
- `is_paid`, `is_shipped`, and `is_cancelled` all true on one row.
- `if order.status != "cancelled": ship(order)` with no lock.
- An email that says "your order shipped" for an order that's still packing.
- Orders sitting in `pending` for months.

## Common Rationalizations

| Excuse | Reality |
|---|---|
| "It's just a status string." | It encodes business rules; without a transition table they live in scattered ifs. |
| "Races are rare." | Retries, double-clicks, and parallel workers make them routine at scale. |
| "A state machine library is overkill." | A table and one function is enough; the point is one enforcement point. |
| "We'll clean up bad states with a script." | Each cleanup hides the bug that made them. |

## Anti-Patterns (What NOT to do)

* **Boolean soup:** several flags that can contradict each other.
* **Status writes everywhere:** no single place enforces the rules.
* **Effects before commit:** customers get emails for transitions that rolled back.
* **Check-then-set without a lock:** two workers make the same transition.
* **Dead-end states:** non-terminal states with no exit or timeout.

## Examples

### Example 1: order lifecycle

**User:** "Design the order states for our shop. We take payment, pack, ship, and allow cancel and refund."

**Expected output:**

```text
States: pending_payment (initial) → paid → packed → shipped → delivered (terminal),
cancelled (terminal), refunded (terminal).

| From            | Event      | To        | Guard                          | Effect (outbox)        |
|-----------------|------------|-----------|--------------------------------|------------------------|
| pending_payment | pay        | paid      | payment captured               | receipt email          |
| pending_payment | expire     | cancelled | 24 h passed                    | —                      |
| pending_payment | cancel     | cancelled | actor = customer or staff      | —                      |
| paid            | pack       | packed    | all items reserved             | —                      |
| paid            | cancel     | refunded  | staff or customer within 1 h   | refund + email         |
| packed          | ship       | shipped   | tracking number present        | shipped email          |
| shipped         | deliver    | delivered | carrier webhook                | —                      |
| delivered       | refund     | refunded  | within 30 days; staff          | refund + email         |

Not allowed: cancel after packed (staff must unpack first: packed → paid via "unpack").
Atomic: UPDATE ... WHERE id = $1 AND status = <from>; 0 rows → 409 Conflict.
History: order_transitions table.
```

### Example 2: double-ship bug

**User:** "Two warehouse workers both clicked Ship and we sent two shipments."

**Expected output:**

```text
The handler reads status, checks "packed", then updates. Both requests passed the check.
Fix: one conditional update.
  UPDATE orders SET status = 'shipped', version = version + 1
  WHERE id = $1 AND status = 'packed' RETURNING id;
If no row comes back, return 409 "already shipped". Create the shipment from an outbox row written in
the same transaction, so the second click never reaches the carrier API.
```

## Quick Reference

| Concept | Rule |
|---|---|
| States | One enum; initial and terminal marked |
| Transitions | Explicit table; all else illegal |
| Guards | Conditions read, never write |
| Effects | Outbox after commit |
| Enforcement | One transition function; atomic compare-and-set |
| Audit | Transition history; timeouts for stuck states |
