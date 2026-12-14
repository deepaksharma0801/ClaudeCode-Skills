---
name: frontend-component-review
description: Reviews and fixes React, Vue, or Svelte components (state and effect bugs, wrong list keys, slow re-renders, memo/useCallback questions, missing loading states). Use whenever component code is shared.
---

# Detailed Instructions

Review a component by asking where each piece of state lives and what makes it change, before
looking at markup or styling. Most UI bugs come from state in the wrong place: copied props that
go stale, effects that sync one state into another, or server data treated as local state. These
bugs pass code review because the happy path renders correctly. They show up as flicker, stale
values after navigation, and race conditions on slow networks.

## When to Use

- "Review this component" / "why does this re-render so much" / "this value is stale"
- A PR that adds or changes React, Vue, or Svelte components
- A component with several `useEffect`/`watch` calls, or state that mirrors props
- A list that loses input focus or shows the wrong item after reordering or deleting
- A data-fetching component with no visible loading, error, or empty state

**Don't use when:** the question is keyboard, screen reader, or contrast support (use
`accessibility-audit`), the layout is broken visually (use `css-layout-debugging`), or the page is
slow and nobody has measured where the time goes yet (use `performance-investigation` and profile
first).

## Overview

Component reviews usually comment on naming and formatting while missing the defects that reach
users: derived state stored and then out of sync, effects that run on every render or never clean
up, fetches that race and show an older response, array-index keys that attach state to the wrong
row, and screens that are blank while loading or when the list is empty. This skill walks the
component in a fixed order (state, effects, data fetching, lists, rendering cost, UI states) and
gives each finding a concrete failure scenario and a fix in the component's own framework.

## Workflow Rules

### 1. Map the state

1. **List every piece of state** (`useState`, `useReducer`, `ref`/`reactive`, stores, context,
   URL params) and write down who owns it and what changes it. This map is the review. Each
   later step checks one part of it.
2. **Derived values are computed, not stored.** If a value can be calculated from props or other
   state (`fullName`, `filteredItems`, `total`), compute it during render (`useMemo` only if it is
   measurably expensive; `computed` in Vue). Storing it means it goes stale when an input
   changes.
3. **Props copied into state go stale.** `useState(props.value)` reads the prop once. Either make
   the component controlled (use the prop directly), or reset it deliberately with a `key` when
   the identity changes (`<Editor key={doc.id} />`).
4. **Server data is a cache, not local state.** Fetched data copied into `useState` has no
   refetch, dedupe, or invalidation. Prefer the app's data layer (TanStack Query, SWR, RTK Query,
   Apollo, loaders) if one exists.
5. **State lives in the lowest common owner.** Lift it only as far as the components that read it.
   Global stores for one component's toggle cause app-wide re-renders.

### 2. Check effects

6. **Every effect must sync with something outside React/Vue** (network, subscriptions, timers,
   DOM APIs, browser storage). An effect that sets state from other state is derived state in
   disguise (rule 2), and it costs an extra render with a stale frame.
7. **Dependencies are complete.** Missing dependencies give stale closures; don't silence
   `react-hooks/exhaustive-deps`. If including a function re-runs the effect too often, move the
   function inside the effect or stabilize it.
8. **Everything started is cleaned up**: listeners, intervals, subscriptions, observers, and
   in-flight requests (`AbortController`). Without cleanup you get leaks and "set state on
   unmounted component" bugs. React StrictMode runs effects twice in development precisely to
   expose missing cleanup.
9. **Event-driven work goes in event handlers**, not in an effect that watches a flag
   (`useEffect(() => { if (submitted) post() }, [submitted])`). Handlers run once per user action
   and have the data at hand.

### 3. Check data fetching

10. **Races:** when the input changes quickly (typing in search, switching tabs), an older
    response can arrive last and overwrite the newer one. Abort the previous request or ignore
    responses whose input is no longer current.
11. **All four states are rendered:** loading, error (with a retry), empty ("No invoices yet"
    plus the next action), and success. A blank area is never an acceptable loading or empty
    state.
12. **Waterfalls:** a child that fetches only after its parent's fetch resolves doubles latency.
    Start independent requests together, or fetch at the route level.

### 4. Check lists

13. **Keys are stable IDs from the data**, never the array index when items can be inserted,
    removed, or reordered. Index keys attach input text, focus, and animation state to the wrong
    row. `Math.random()` keys remount every row on every render.

### 5. Check rendering cost (only what matters)

When the request is "it's slow", this section comes first, and the answer leads with the
profiling steps, before any code change.

14. **Find what re-renders and why** before optimizing: React DevTools Profiler ("why did this
    render"), Vue DevTools. Name the measured cost in the finding. When you can't run the app,
    a likely cause read from the code is a hypothesis: give the user the exact profiler steps
    and the numbers to compare before and after (commit duration, components rendered per
    keystroke), so the fix is confirmed by measurement and not assumed.
15. Common real causes: a context value created inline (`value={{ user, setUser }}`) re-renders
    every consumer; a new object, array, or function passed to a memoized child defeats the memo;
    a large list rendered without virtualization (more than a few hundred rows).
16. Don't recommend `memo`/`useMemo`/`useCallback` everywhere. They add complexity and only help
    when a measured render is expensive and the inputs are stable.

### 6. Report

17. Each finding: **severity** (bug / risk / cleanup), `file:line`, the **failure scenario** in
    user terms ("type fast in search: results for 'ap' replace 'apple'"), and the **fix** as code in
    the component's framework. Every finding needs the scenario, including leaks and cleanups
    ("open and close the card 20 times: each resize now runs 20 stale handlers and the page
    stutters"). If you can't name what a user would see, it's a cleanup, not a bug. Order by
    severity. End with what was checked and found fine.

## Checklist

```text
- [ ] State map: each piece of state, its owner, what changes it
- [ ] No stored derived values; no stale prop copies
- [ ] Server data in the data layer, not ad-hoc useState
- [ ] Every effect syncs with an external system, has full deps, cleans up
- [ ] Event-driven work in handlers, not flag-watching effects
- [ ] Fetch races handled (abort or ignore stale)
- [ ] Loading, error (with retry), empty, and success states all render
- [ ] List keys are stable data IDs
- [ ] Re-render findings backed by a profiler measurement
- [ ] Findings: severity, file:line, user-visible scenario, code fix
```

## Red Flags

- `useEffect(() => setX(f(y)), [y])`: derived state with an extra render.
- `useState(props.something)` with no `key` reset and no comment explaining why.
- `// eslint-disable-next-line react-hooks/exhaustive-deps`
- `key={index}` on a list that can be filtered, sorted, or edited.
- A fetch in an effect with no abort and no "is this still the current request" check.
- `{data && <List items={data} />}` with nothing rendered while loading or on error.
- "Wrap it in useMemo" with no profiler numbers.

## Common Rationalizations

| Excuse | Reality |
|---|---|
| "It works on my machine." | Races and stale closures need slow networks or fast typing to show up. Throttle the network in DevTools. |
| "The lint rule is too noisy." | Each missing dependency is a stale value waiting to happen. Restructure instead of silencing. |
| "Index keys are fine, the list is static." | Until someone adds sorting or delete. Use the ID now, it costs nothing. |
| "We'll add error states later." | Users see a blank screen in production today. |
| "Memoize everything to be safe." | It hides real problems and makes every render compare more props. |

## Anti-Patterns (What NOT to do)

* **Reviewing style before state** — formatting comments crowd out the bug that ships.
* **Syncing state with effects** — every sync is an extra render and a window of inconsistency.
* **Fixing a stale closure by adding a ref everywhere** — it hides the dependency instead of
  modeling it.
* **Recommending a rewrite to another state library** — fix the ownership problem in the tools
  the codebase already uses.
* **Optimization advice without a profile** — guesses about re-renders are usually wrong.

## Examples

### Example 1: search box with stale results

**User:** "Review this component; users say search sometimes shows the wrong results."

```tsx
function Search({ initialQuery }) {
  const [query, setQuery] = useState(initialQuery);
  const [results, setResults] = useState([]);
  const [count, setCount] = useState(0);
  useEffect(() => {
    fetch(`/api/search?q=${query}`).then(r => r.json()).then(setResults);
  }, [query]);
  useEffect(() => setCount(results.length), [results]);
  return (<>
    <input value={query} onChange={e => setQuery(e.target.value)} />
    <p>{count} results</p>
    {results.map((r, i) => <Row key={i} item={r} />)}
  </>);
}
```

**Expected output:**

```text
BUG  Search.tsx:5  Fetch race. Typing "apple" fires 5 requests; if "ap" returns last, its
     results replace "apple". Fix: abort the previous request.
       useEffect(() => {
         const ctrl = new AbortController();
         fetch(`/api/search?q=${encodeURIComponent(query)}`, { signal: ctrl.signal })
           .then(r => r.json()).then(setResults)
           .catch(e => { if (e.name !== "AbortError") setError(e); });
         return () => ctrl.abort();
       }, [query]);
     (Also: query wasn't URL-encoded, so "a&b" searched for "a".)
BUG  Search.tsx:12  key={i}: rows keep the previous item's internal state when results
     change. Fix: key={r.id}.
RISK Search.tsx:8  count is derived state; it renders one frame with the old number.
     Fix: delete the effect and the state; render {results.length}.
RISK Search.tsx:2  useState(initialQuery) ignores later changes to the prop (e.g. back button
     updates the URL). If the URL is the source of truth, read the query from it directly.
RISK No loading, error, or empty state: blank while fetching, blank on failure, and
     "0 results" with no hint. Add all three.
Checked and fine: no subscriptions or timers to clean up; list size small (≤ 50), no
virtualization needed.
```

### Example 2: "it re-renders too much"

**User:** "Our settings page is sluggish. Should we wrap everything in React.memo?"

**Expected output:**

```text
Not yet. Profiled first (React DevTools, typing in the display-name field):
each keystroke renders 214 components in 38 ms. Cause: <SettingsContext.Provider
value={{ settings, update }}> builds a new object every render, so all 40 consumers
re-render, including the 150-row <AuditLog>.
Fix 1: const value = useMemo(() => ({ settings, update }), [settings, update]);
       and make update stable with useCallback.
Fix 2: keep the draft display name in local state in <NameField>; write to context on blur.
After: 6 components, 2.1 ms per keystroke. No blanket React.memo needed.
```

## Quick Reference

| Question | Default answer |
|---|---|
| Can it be calculated from props/state? | Compute during render; don't store |
| Prop copied into state? | Controlled component, or reset with `key` |
| Fetched data? | Data layer (Query/SWR/loader), not `useState` |
| Effect sets state from state? | Delete it; derive instead |
| Effect starts something? | Clean it up; abort fetches |
| User action triggers work? | Event handler, not effect |
| List key | Stable ID from data |
| Async UI | Loading, error + retry, empty, success |
| Re-render worry | Profile first, then fix the measured cause |
