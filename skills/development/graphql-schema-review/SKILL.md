---
name: graphql-schema-review
description: Reviews a GraphQL schema and resolvers for naming, nullability, pagination, mutation design, N+1 queries, query cost limits, and breaking changes. Use when designing or changing a GraphQL API.
---

# Detailed Instructions

A GraphQL schema is a contract that clients query in ways you can't predict. Review it for three
things:
- **Shape:** can clients evolve against it without breaking?
- **Cost:** can one query fetch the whole database?
- **Execution:** does each resolver batch its lookups, or run one query per item?

Nullability, pagination, and mutation payloads are the hardest decisions to reverse, so get them
right before the first client ships.

## When to Use

- Designing a new GraphQL schema or adding types, fields, or mutations
- Reviewing a PR that changes `.graphql` SDL or code-first schema definitions
- Slow GraphQL endpoints, database load spikes from one client, or "query too complex" incidents
- Planning a field rename or removal in a schema with live clients

**Don't use when:** the API is REST (use `api-design-review`), or you're testing compatibility
between specific services (use `contract-test-writer`).

## Overview

GraphQL schemas tend to go wrong in these ways:
- Fields are non-null everywhere, so one failing resolver nulls out the entire response.
- Lists have no pagination, so a single query can return 100,000 nodes.
- Mutations take long argument lists and return a bare `Boolean`.
- Resolvers make one database call per parent object (N+1).
- Nothing limits query depth or cost.
- Fields are removed without deprecation.

This skill checks the schema in a fixed order: naming, nullability, pagination, mutations, errors, then
execution (DataLoader) and protection (depth and cost limits, persisted queries). It then checks the
diff against the previous schema for breaking changes.

## Workflow Rules

### 1. Naming and types

1. Types are `PascalCase`, fields and arguments `camelCase`, enum values `SCREAMING_SNAKE_CASE`.
   Name things for the domain, not for database tables (`Order.customer`, not `Order.customerId` plus a lookup).
2. Use `ID` for identifiers. Prefer globally unique, opaque IDs if clients cache by ID (Relay).
3. Use custom scalars for structured strings (`DateTime`, `URL`, `Email`), and document their format.

### 2. Nullability

4. Default to **nullable** for fields that hit another service or can fail independently. A
   non-null field that errors makes its parent null too, and the error keeps rising until it reaches a nullable
   ancestor.
5. Use non-null (`!`) for fields that are always present and come from the same record (`id`,
   `createdAt`), and for list items: `[OrderItem!]!` is usually right.
6. Arguments are non-null when required. Making an optional argument required later is a breaking change.

### 3. Pagination

7. Every list that can grow gets cursor pagination (`first`/`after`, Connection with `edges`,
   `node`, `pageInfo`), or at minimum `limit` with a server-side maximum (e.g. 100).
8. Return `totalCount` only when it's cheap. On big tables it's a full count on every request.

### 4. Mutations

9. One mutation per user intent (`cancelOrder`, not `updateOrder(status: CANCELLED)` for everything).
10. A single `input` argument, with an `...Input` type, so fields can be added without breaking callers.
11. Return a payload type with the changed object and user-facing errors:
    `CancelOrderPayload { order: Order, userErrors: [UserError!]! }`. That lets clients update their
    cache and show validation errors without parsing exception strings.
12. Make retried mutations safe: accept a `clientMutationId` or idempotency key for payments and orders.

### 5. Errors

13. Return expected failures (validation, not found, permission) as typed data in payloads or
    union results. Keep top-level `errors` for unexpected failures. Never leak stack traces or SQL in
    error messages.

### 6. Execution

14. Look at every resolver that loads related data for each parent. Batch it with DataLoader (or the
    framework's equivalent) so 50 orders → 1 customer query, not 50.
15. Check authorization in resolvers or the domain layer for every field that exposes another
    user's data, not only at the top-level query.

### 7. Protection

16. Set a max query depth (e.g. 10) and a cost limit (each list field multiplied by its `first`). For
    first-party clients, consider allowing only persisted queries. Turn off introspection in
    production if the API is private.
17. Log query cost and resolver timing, so expensive queries are visible.

### 8. Evolution

18. Diff against the published schema (`graphql-inspector diff old.graphql new.graphql`, or Apollo
    `rover graph check`). Removing a field, changing a type, making a field non-null → nullable in
    output (this can break typed clients), or adding a required argument are all breaking changes.
19. Deprecate first (`@deprecated(reason: "Use totalPrice")`), track usage of the old field, and remove it only
    once usage is zero.

## Checklist

```text
- [ ] Naming conventions; domain-shaped fields; ID and custom scalars
- [ ] Nullable where a field can fail on its own; non-null list items
- [ ] Every growable list paginated with a server-side max
- [ ] Intent-named mutations with one input and a payload with userErrors
- [ ] Expected errors typed; no internals in messages
- [ ] DataLoader for per-parent lookups; field-level authorization
- [ ] Depth/cost limits; persisted queries or introspection off if private
- [ ] Schema diff checked; deprecate before removing
```

## Red Flags

- `users: [User!]!` with no arguments.
- Every field marked `!`.
- `updateUser(id: ID!, name: String, email: String, role: String, ...)` returning `Boolean`.
- A resolver with a database call inside `Order.customer` and no loader.
- A field deleted in the same release that added its replacement.

## Common Rationalizations

| Excuse | Reality |
|---|---|
| "Non-null makes clients simpler." | Until one service hiccups and the entire page comes back null. |
| "Clients only ask for what they need." | Any client can ask for everything, 10 levels deep. |
| "We'll add pagination when lists get big." | Adding it later changes the field's type, which breaks every client. |
| "It's internal, so breaking changes are fine." | Internal mobile apps stay installed for months. |

## Anti-Patterns (What NOT to do)

* **Database-shaped schemas:** clients have to know foreign keys and join on their side.
* **Generic `update` mutations:** intent and validation get lost in a pile of optional fields.
* **Booleans as mutation results:** the client can't update its cache or show what went wrong.
* **Unbounded lists and no cost limit:** a single query can take the database down.
* **Removing fields without deprecation:** old clients break silently.

## Examples

### Example 1: reviewing a new schema

**User:** "Review this schema before we ship it."

```graphql
type Query { orders: [Order]! }
type Order { id: ID! customerId: Int! customer: Customer! items: [Item] total: Float! }
type Mutation { updateOrder(id: ID!, status: String, address: String): Boolean }
```

**Expected output:**

```text
1. HIGH — `orders` has no pagination. Use `orders(first: Int = 20, after: String): OrderConnection!`
   with a server max of 100.
2. HIGH — `updateOrder` mixes intents and returns Boolean. Split into
   `cancelOrder(input: CancelOrderInput!): CancelOrderPayload!` and
   `updateShippingAddress(input: ...): ...Payload!`, each returning `order` and `userErrors`.
3. MEDIUM — `customer: Customer!` is resolved from the Customers service. Make it nullable, so an
   outage there doesn't null out every order. Drop `customerId`; clients use `customer { id }`.
4. MEDIUM — `total: Float!` for money. Use `totalPrice: Money!` (amount in minor units plus currency).
5. MEDIUM — `status: String` → `enum OrderStatus { PLACED PAID SHIPPED CANCELLED }`.
6. LOW — `items: [Item]` → `[OrderItem!]!`.
Execution: Order.customer must use a DataLoader keyed by customer ID. Add depth limit 10 and cost
limit 1,000 (list fields cost `first` × child cost).
```

### Example 2: renaming a field safely

**User:** "Rename `Product.price` to `Product.unitPrice`."

**Expected output:**

```graphql
type Product {
  unitPrice: Money!
  price: Money! @deprecated(reason: "Use unitPrice. Removal after 2027-03-01.")
}
```

```text
Both resolve to the same value. Track field usage (Apollo field metrics or resolver logs); remove
`price` once usage has been 0 for 30 days and the oldest supported app version no longer queries it.
graphql-inspector diff marks the removal as BREAKING, so do it in its own release.
```

## Quick Reference

| Area | Default |
|---|---|
| Nullability | Nullable if it can fail independently; `[T!]!` for lists |
| Lists | Cursor connection, server-side max |
| Mutations | Intent name, one `input`, payload with `userErrors` |
| Errors | Expected = typed data; unexpected = `errors` without internals |
| Execution | DataLoader; field-level authorization |
| Protection | Depth + cost limits; persisted queries for first-party |
| Change | Diff the schema; deprecate, measure, then remove |
