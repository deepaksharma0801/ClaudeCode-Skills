---
name: css-layout-debugging
description: Fixes the cause of CSS layout bugs (horizontal scroll on mobile, flex/grid items that won't shrink, z-index or sticky not working). Use whenever asked for CSS to fix or hide a layout problem.
---

# Detailed Instructions

Find the CSS rule that causes the layout, by reading computed values in the browser, before
changing any CSS. Layout bugs come from a small set of mechanisms: the box model, flex/grid
minimum sizes, stacking contexts, containing blocks, and margin collapsing. Guessing with
`!important`, `z-index: 9999`, or `overflow: hidden` usually moves the bug somewhere else, or
hides content for some users. Name the mechanism, prove it in DevTools, then fix it at the
element that causes it.

## When to Use

- Horizontal scrollbar on mobile; content wider than the screen
- A flex or grid child that won't shrink, so long text or a table pushes the layout wide
- `z-index` that "doesn't work"; a dropdown or modal appears under other content
- `position: sticky` that doesn't stick; `position: absolute` placed relative to the wrong element
- Unexpected gaps: margins that collapse or leak out of a parent, inline-block whitespace
- Layout differs between browsers or breaks at one viewport width

**Don't use when:** the component logic or state is wrong (use `frontend-component-review`), the
problem is keyboard or screen reader support (use `accessibility-audit`), or the page renders
correctly but slowly (use `performance-investigation`).

## Overview

CSS fixes made without a diagnosis pile up: a `max-width: 100vw` here, an `overflow-x: hidden`
on `body` there, a `z-index: 99999` on a dropdown. Each hides one symptom and makes the next bug
harder to find. This skill reproduces the bug at an exact viewport, isolates the element that
causes it, identifies which of the layout mechanisms is involved, and applies the smallest fix
at the cause, then checks the neighboring breakpoints.

## Workflow Rules

### 1. Reproduce exactly

1. **Pin the viewport and browser**: device mode at the exact width (e.g. 375 px), zoom level,
   and browser where it breaks. Many layout bugs exist at one range of widths.
2. **Get the real content** that breaks it: a long unbroken word, URL, or email; a wide table or
   code block; a translated string 40% longer than English; a missing image.

### 2. Isolate the element

3. **Find the culprit, not the victim.** For overflow, find the element wider than the viewport:

   ```js
   // Paste in the DevTools console: lists elements wider than the viewport
   [...document.querySelectorAll("*")].filter(e => e.getBoundingClientRect().right >
     document.documentElement.clientWidth + 1).map(e => [e, e.getBoundingClientRect().width])
   ```

   The innermost element in that list is usually the cause; its ancestors are just stretched.
4. **Read the Computed tab, not the Styles tab.** Computed shows the final `width`, `min-width`,
   `position`, `z-index`, `display`, and `overflow`, and which rule set each one. The Layout
   panel shows flex and grid overlays.

### 3. Identify the mechanism

5. **Flex/grid items won't shrink:** flex items default to `min-width: auto` (their content's
   minimum width), and grid `1fr` tracks behave like `minmax(auto, 1fr)`. A long word or `<pre>`
   inside keeps the item wide. Fix on the item: `min-width: 0` (flex), `minmax(0, 1fr)` (grid),
   then `overflow-wrap: anywhere` or `overflow: auto` on the content that's too wide.
6. **`z-index` doesn't work:** `z-index` only compares elements within the same **stacking
   context**. A parent with `transform`, `filter`, `opacity < 1`, `will-change`, `isolation:
   isolate`, `contain: paint`, or `position` plus a `z-index` creates a new context, and children
   can never escape it. Find the ancestor that creates the context (the DevTools Layers panel or
   checking ancestors' computed styles). Then change the stacking at that level, or render the
   overlay in a portal at the end of `<body>`. Raising the child's number never helps.
7. **`position: sticky` doesn't stick:** an ancestor between the element and the scroller has
   `overflow: hidden/auto/scroll` (it becomes the scroll container), the parent is no taller than
   the sticky element, or no `top`/`bottom` is set.
8. **`position: absolute`/`fixed` is in the wrong place:** absolute positions against the nearest
   ancestor with `position` other than `static`. `fixed` positions against the viewport, *unless*
   an ancestor has `transform`, `filter`, or `perspective`, which makes that ancestor the
   containing block.
9. **Unexpected spacing:** vertical margins between siblings, or between a parent and its first
   or last child, collapse into one when no border, padding, or flex/grid context separates them.
   Gaps between `inline-block` elements come from the whitespace in the HTML. Prefer `gap` in
   flex/grid over margins.
10. **`100vh` too tall on mobile:** browser toolbars change the viewport height. Use `100dvh`
    (or `svh` for the smallest size), with `100vh` as a fallback for older browsers.
11. **Width plus padding overflows:** the element uses `box-sizing: content-box`. Set
    `box-sizing: border-box` (usually globally).

### 4. Fix at the cause and verify

12. **Apply the smallest fix on the culprit element**, in the stylesheet that owns it. Test the
    fix live in DevTools first.
13. **Verify across the range**: the failing width, the breakpoints on either side, the longest
    real content, 200% zoom, and the other engines (Chromium, Firefox, WebKit/Safari) the product
    supports.
14. **Report**: the culprit selector, the mechanism, the evidence (computed values), the fix,
    and the widths and browsers checked. When you can't see the page, give the user the
    verification list to run themselves (e.g. 320, 375, 414, 768, and 1280 px, plus 200% zoom)
    instead of skipping it. Don't offer `overflow: hidden` or `overflow: clip` on `html`/`body`
    as a "stopgap" either: it ships, stays, and hides the next overflow bug too.

## Checklist

```text
- [ ] Reproduced at an exact viewport, zoom, and browser with real content
- [ ] Culprit element found (not just the stretched ancestor)
- [ ] Computed values read; mechanism named
- [ ] Fix applied at the culprit, smallest change, tested in DevTools
- [ ] No overflow-x: hidden on body/html, no z-index escalation, no !important
- [ ] Verified at neighboring breakpoints, long content, 200% zoom, other engines
- [ ] Report: selector, mechanism, evidence, fix, what was checked
```

## Red Flags

- "Add `overflow-x: hidden` to `body`." (It hides the overflow and also breaks `position:
  sticky` on everything inside.)
- "Bump the z-index to 9999."
- Adding `!important` to beat a rule you haven't found.
- Fixing at the `<body>` or page wrapper when one card is too wide.
- Testing only at 1440 px and 375 px.

## Common Rationalizations

| Excuse | Reality |
|---|---|
| "`overflow: hidden` fixes it." | It clips content (often a dropdown or focus ring) and disables sticky children. The wide element is still wide. |
| "z-index is just buggy." | z-index follows stacking contexts exactly. Find the ancestor that creates one. |
| "It's a Safari bug." | Sometimes. First check `min-width: auto`, `100vh`, and flex `gap` support in that version. |
| "We'll add a media query for that width." | A breakpoint for one device hides a mechanism that will break at another width. |

## Anti-Patterns (What NOT to do)

* **Global `overflow-x: hidden`** — hides the symptom and breaks `position: sticky` site-wide.
* **z-index escalation** — every new overlay needs a bigger number, and none of them fix a
  stacking-context problem.
* **Fixed pixel widths to "hold" a layout** — break at the next screen size and with longer
  translations.
* **`!important` to win specificity** — the next fix then needs `!important` too.
* **Negative margins to cancel unexplained gaps** — the gap comes back when the content changes.

## Examples

### Example 1: horizontal scroll on mobile

**User:** "On iPhone the page scrolls sideways a bit. Should I add overflow-x hidden to body?"

**Expected output:**

```text
Don't add it yet: it would also break the sticky header. Reproduced at 375 px with the
"Order #…" page. Console filter shows the widest innermost element:
  .order-summary .tracking-url  width 512px
Mechanism: .order-summary is a flex item; its min-width: auto equals the longest unbroken
string, the 48-character tracking URL, so the item can't shrink below 512 px.
Fix (order-summary.css):
  .order-summary { min-width: 0; }
  .tracking-url  { overflow-wrap: anywhere; }
Checked: 320, 375, 414, 768 px; 200% zoom; Safari iOS 17 and Chrome Android. No sideways
scroll, and the sticky header still sticks.
```

### Example 2: dropdown under the table

**User:** "Our dropdown has z-index 1000 but still shows under the next table row. Setting it to
99999 didn't help."

**Expected output:**

```text
The number doesn't matter: the dropdown is inside .row, which has `transform: translateZ(0)`
(added for a hover animation). That creates a stacking context, so the dropdown's z-index only
competes with other children of the same .row. The next .row paints later in document order, so
it covers the dropdown.
Fix options, best first:
1. Render the dropdown menu in a portal (end of <body>) and position it from the trigger.
2. Remove the transform from .row (animate a child instead).
3. Give the open row `position: relative; z-index: 1` so its whole context paints above
   siblings.
Revert z-index to a token from the scale (e.g. --z-dropdown: 1000).
```

## Quick Reference

| Symptom | Mechanism | Fix at the culprit |
|---|---|---|
| Sideways scroll | Flex/grid `min-width: auto` with long content | `min-width: 0` / `minmax(0, 1fr)` + `overflow-wrap: anywhere` |
| z-index ignored | Ancestor creates a stacking context | Change stacking at that ancestor, or portal |
| Sticky not sticking | Ancestor with `overflow` other than `visible` | Remove it, or make that ancestor the scroller on purpose |
| `fixed` in wrong place | Ancestor with `transform`/`filter` | Move element out or remove the transform |
| Extra vertical gap | Margin collapsing | `gap` in flex/grid, or padding on parent |
| Mobile height wrong | `100vh` includes browser UI | `100dvh` with `100vh` fallback |
| Width + padding overflows | `content-box` sizing | `box-sizing: border-box` |
