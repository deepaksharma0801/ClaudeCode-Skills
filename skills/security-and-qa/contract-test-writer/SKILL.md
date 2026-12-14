---
name: contract-test-writer
description: Writes and reviews consumer-driven contract tests (Pact or schema-based) that the provider verifies in CI before deploy. Use when services depend on another team's API or contract tests seem weak.
---

# Detailed Instructions

Integration bugs between services are usually contract bugs: a field gets renamed, a type changes, or
a nullable field arrives as null. A contract test records what the consumer **actually uses**, and the
provider runs it in CI against its real code. A breaking change then fails the provider's build
before it ships, without spinning up every service in a shared environment. Test only what the
consumer relies on. A contract that checks every field becomes as brittle as the shared
environment it was meant to replace.

## When to Use

- A frontend, mobile app, or service calls another team's API
- "Add contract tests", "set up Pact", "we keep breaking the mobile app with API changes"
- Replacing slow, flaky end-to-end tests across services
- Event-driven systems where producers and consumers share message schemas

**Don't use when:** you need to test the whole user journey through the UI (use
`e2e-test-writer`), you're reviewing the API's design itself (use `api-design-review`), or the "contract" is
about a dataset or event schema shared between data teams (use `data-contract-writer`).

## Overview

Contract testing goes wrong in a few ways:
- The consumer writes a mock that nobody on the provider side verifies, so the test only checks itself.
- Contracts assert every field and exact values, so harmless provider changes break them.
- Provider states ("user 42 exists") aren't set up, so verification is flaky.
- Nobody gates deploys on verification, so the tests exist but never stop anything.

This skill picks the approach, writes consumer tests for the interactions the consumer really
makes, verifies them in provider CI, and wires a `can-i-deploy` check into the deploy pipeline.

## Workflow Rules

### 1. Pick the approach

1. Choose:
   - **Consumer-driven (Pact)**: the default when teams own consumers and providers separately and
     you can run tests on both sides. Use a broker (Pact Broker or PactFlow) to share contracts.
   - **Schema-based**: OpenAPI with request and response validation, or JSON Schema/Avro/Protobuf
     with a schema registry for events. Use it when consumers are external or many, or when the
     provider owns a published spec. Check compatibility with tools like `oasdiff breaking` or
     registry compatibility modes.
2. Start with the one or two consumer–provider pairs that break most often.

### 2. Write consumer tests

3. List the interactions the consumer makes: method, path, query, and the response fields its code
   reads. Leave out fields it ignores.
4. Use matchers, not exact values: `like(...)` for type, `eachLike` for arrays, regex for formats
   (ISO dates, UUIDs). Use exact values only where the consumer branches on them (enum states).
5. Include the error cases the consumer handles: 404, 401, and 422 with the error body shape it reads.
6. Run the consumer's **real client code** against the Pact mock server in the test. Testing a
   hand-written fetch in the test file proves nothing about the app.

### 3. Verify on the provider

7. The provider's CI fetches contracts from the broker and replays them against the real app (with its
   real serializers), using **provider states** to set up data ("order 123 exists and is shipped").
   Keep state setup fast: seed a test DB or stub the layer below the controller.
8. Verify contracts for every consumer version that is currently deployed (main, plus each production
   environment tag), not just the latest.

### 4. Gate deploys

9. Publish verification results to the broker. Before deploying either side, run
   `pact-broker can-i-deploy --pacticipant <name> --version <sha> --to-environment production`.
   After deploying, record it with `pact-broker record-deployment`.
10. When a provider change breaks a contract, choose one: make the change additive (add a new field
    and keep the old one), coordinate a consumer release first, or version the endpoint.

### 5. Keep it lean

11. Remove interactions the consumer no longer makes. Keep provider states named and documented.
12. Contract tests don't check business logic ("discount computed correctly"). That belongs in the
    provider's own tests.

## Checklist

```text
- [ ] Approach chosen (Pact vs schema) for each pair
- [ ] Interactions and fields the consumer actually uses listed
- [ ] Matchers for type/format; exact values only where consumer branches
- [ ] Error responses the consumer handles included
- [ ] Consumer tests run the real client code
- [ ] Provider verifies in CI with provider states, for all deployed consumer versions
- [ ] Results published; can-i-deploy gates both deploys
- [ ] Breaking changes handled additively or coordinated
```

## Red Flags

- Consumer tests pass but no provider build ever verifies them.
- The contract asserts `"name": "Alice"` exactly.
- The contract includes all 60 fields of the response "to be safe".
- Provider verification fails randomly because state setup depends on shared data.
- Contracts exist, but deploys don't check `can-i-deploy`.

## Common Rationalizations

| Excuse | Reality |
|---|---|
| "Our E2E tests cover this." | They're slow, flaky, and run after the merge; contract tests fail in the provider's PR. |
| "We have an OpenAPI spec." | Only if the implementation is validated against it and changes are checked for breakage. |
| "Test every field to be thorough." | Then every harmless addition or rename of an unused field breaks the build. |
| "The provider team will notice." | Not without the consumer's contract in their CI. |

## Anti-Patterns (What NOT to do)

* **Unverified consumer mocks:** they test the mock, not the provider.
* **Exact-value matching:** it ties contracts to test data, so they break on irrelevant changes.
* **Testing business logic in contracts:** that's slow and duplicates the provider's unit tests.
* **Verifying only against `latest`:** the consumer version actually running in production may still break.
* **No deploy gate:** a failed verification is just a red badge someone ignores.

## Examples

### Example 1: web app → orders API with Pact (TypeScript)

**User:** "Our React app keeps breaking when the orders API changes. Add contract tests."

**Expected output:**

```ts
// web/src/api/orders.pact.test.ts
import { PactV4, MatchersV3 as M } from "@pact-foundation/pact";
import { getOrder } from "./orders"; // the app's real client

const pact = new PactV4({ consumer: "web-app", provider: "orders-api" });

test("get a shipped order", () =>
  pact.addInteraction()
    .given("order 123 exists and is shipped")
    .uponReceiving("a request for order 123")
    .withRequest("GET", "/orders/123", (b) => b.headers({ Accept: "application/json" }))
    .willRespondWith(200, (b) => b.jsonBody({
      id: M.like("123"),
      status: "shipped",                         // exact: the UI branches on it
      total_cents: M.integer(4599),
      shipped_at: M.datetime("yyyy-MM-dd'T'HH:mm:ssX", "2026-11-20T10:00:00Z"),
      items: M.eachLike({ sku: M.like("SKU-1"), qty: M.integer(1) }),
    }))
    .executeTest(async (server) => {
      const order = await getOrder("123", { baseUrl: server.url });
      expect(order.status).toBe("shipped");
    }));
```

```text
Provider (orders-api CI): verify contracts from the broker for consumer versions with
{ mainBranch: true } and { deployedOrReleased: true }; implement the state
"order 123 exists and is shipped" by seeding the test DB.
Deploy gate (both pipelines):
  pact-broker can-i-deploy --pacticipant web-app --version $GIT_SHA --to-environment production
Only the 6 fields the UI reads are in the contract; the other 30 response fields can change freely.
```

### Example 2: events with a schema registry

**User:** "Producers keep breaking consumers of the `order.created` Kafka topic."

**Expected output:**

```text
Use schema-based contracts: register the Avro schema for order.created in the schema registry with
BACKWARD_TRANSITIVE compatibility (new schemas must read data written with every older schema). Producer CI checks compatibility against the
registry before merging; a removed required field or changed type fails the build. Consumers ignore
unknown fields. Additive changes (new optional field with a default) pass; renames go through
add-new → migrate consumers → remove-old.
```

## Quick Reference

| Step | Rule |
|---|---|
| Approach | Pact for owned pairs; schema + compatibility checks for published/event APIs |
| Consumer | Only fields used; matchers; error cases; real client code |
| Provider | Verify in CI with provider states, for all deployed consumer versions |
| Gate | `can-i-deploy` before every deploy; record deployments |
| Changes | Additive first; coordinate or version breaking ones |
