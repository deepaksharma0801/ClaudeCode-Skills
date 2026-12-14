# Checklist item → WCAG 2.2 success criterion

Use this to put the right criterion number and level on each finding. Most legal and procurement
targets are **WCAG 2.2 Level AA**, which includes every A and AA criterion below. Criteria marked
*(2.2)* are new in WCAG 2.2, so older audits and some tools won't report them.

## Keyboard and focus

| Finding | Criterion | Level |
|---|---|---|
| Element can't be reached or operated with the keyboard | 2.1.1 Keyboard | A |
| Focus gets stuck (modal, widget, embedded player) | 2.1.2 No Keyboard Trap | A |
| Single-key shortcuts can't be turned off or remapped | 2.1.4 Character Key Shortcuts | A |
| Tab order doesn't follow the visual and reading order; focus not returned after a dialog closes | 2.4.3 Focus Order | A |
| No visible focus indicator (`outline: none` without a replacement) | 2.4.7 Focus Visible | AA |
| Focused element hidden behind a sticky header, footer, or cookie banner | 2.4.11 Focus Not Obscured (Minimum) *(2.2)* | AA |
| No skip link or landmarks to bypass repeated navigation | 2.4.1 Bypass Blocks | A |

"Escape closes the dialog" is expected behavior from the WAI-ARIA Authoring Practices, not a
success criterion on its own. Report it under 2.1.1 if the dialog can't be dismissed with the
keyboard at all. Otherwise report it as a best-practice issue.

## Semantics and names

| Finding | Criterion | Level |
|---|---|---|
| Image without a text alternative; decorative image not marked `alt=""` | 1.1.1 Non-text Content | A |
| Headings, lists, tables, or form groupings shown visually but not in markup | 1.3.1 Info and Relationships | A |
| DOM order makes no sense when read linearly | 1.3.2 Meaningful Sequence | A |
| Personal-data inputs lack `autocomplete` (name, email, tel, address) | 1.3.5 Identify Input Purpose | AA |
| Custom control (`div` button, toggle, tab) has no role, name, or state | 4.1.2 Name, Role, Value | A |
| Icon-only button with no accessible name | 4.1.2 Name, Role, Value (also 1.1.1) | A |
| Visible label text isn't contained in the accessible name (`aria-label` differs) | 2.5.3 Label in Name | A |
| Link text like "click here" with no context | 2.4.4 Link Purpose (In Context) | A |
| Missing or duplicate page `<title>` | 2.4.2 Page Titled | A |
| No `lang` on `<html>` | 3.1.1 Language of Page | A |
| Headings or labels don't describe their content | 2.4.6 Headings and Labels | AA |

"One `h1`, no skipped heading levels" is good practice, not a WCAG requirement. Report it as a
moderate issue under 1.3.1 only when the heading structure misrepresents the content.

## Visual

| Finding | Criterion | Level |
|---|---|---|
| Text below 4.5:1 (or below 3:1 for large text: 24px, or 18.66px bold) | 1.4.3 Contrast (Minimum) | AA |
| Input borders, icons, focus rings, or chart lines below 3:1 against adjacent colors | 1.4.11 Non-text Contrast | AA |
| Color is the only way to convey meaning (red = error, no icon or text) | 1.4.1 Use of Color | A |
| Text clipped or overlapping at 200% zoom | 1.4.4 Resize Text | AA |
| Horizontal scrolling at 320 CSS px width (400% zoom) | 1.4.10 Reflow | AA |
| Layout breaks with increased letter, word, or line spacing | 1.4.12 Text Spacing | AA |
| Tooltip or popover can't be dismissed, hovered, or kept open | 1.4.13 Content on Hover or Focus | AA |

## Motion, timing, and pointer

| Finding | Criterion | Level |
|---|---|---|
| Auto-playing carousel or animation over 5s with no pause | 2.2.2 Pause, Stop, Hide | A |
| Session timeout with no warning or extension | 2.2.1 Timing Adjustable | A |
| Click or tap target smaller than 24×24 CSS px without enough spacing | 2.5.8 Target Size (Minimum) *(2.2)* | AA |
| Drag-only interaction (sortable list, slider) with no single-pointer alternative | 2.5.7 Dragging Movements *(2.2)* | AA |
| Ignores `prefers-reduced-motion` for interaction-triggered animation | 2.3.3 Animation from Interactions | AAA |

Target size is AA in 2.2. Reduced motion is AAA, so it's a recommendation unless the target is
AAA. Flashing more than 3 times a second is 2.3.1 (A) and is always a blocker.

## Forms and dynamic content

| Finding | Criterion | Level |
|---|---|---|
| Input has no label or instructions | 3.3.2 Labels or Instructions | A |
| Error shown only by color or not described in text | 3.3.1 Error Identification | A |
| Error doesn't suggest a fix when one is known | 3.3.3 Error Suggestion | AA |
| Error, toast, or "saved" message not announced (`role="status"`, `aria-live`) | 4.1.3 Status Messages | AA |
| Changing a select or checkbox navigates or submits unexpectedly | 3.2.2 On Input | A |
| User must re-enter information already given in the same flow | 3.3.7 Redundant Entry *(2.2)* | A |
| Login requires a cognitive test (transcribe, puzzle) and blocks paste or password managers | 3.3.8 Accessible Authentication (Minimum) *(2.2)* | AA |

## Removed or not applicable

- **4.1.1 Parsing** is obsolete in WCAG 2.2 and always satisfied in 2.1. Don't report HTML
  validation errors under it. Report the real effect under 4.1.2 or 1.3.1.
- **Accessibility overlays** don't satisfy any criterion. Findings stay open until the source is
  fixed.
