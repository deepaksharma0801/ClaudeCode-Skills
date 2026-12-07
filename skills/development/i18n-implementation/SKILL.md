---
name: i18n-implementation
description: Internationalizes an app with message keys, ICU plurals, locale-aware dates, numbers, and currency, RTL support, and checks for hard-coded strings. Use when adding languages or localizing UI.
---

# Detailed Instructions

Internationalization means separating every user-facing string and format from the code. Then
adding a language is a translation task, not an engineering project. Use the platform's
standard libraries (ICU MessageFormat, `Intl`, CLDR data) instead of hand-written rules, because
plurals, dates, and currencies differ in ways nobody guesses correctly. Build sentences as whole
messages with placeholders, never by joining fragments. Test with pseudo-localization before
real translations arrive.

## When to Use

- "Add Spanish / German / Arabic support", "make the app translatable"
- Strings hard-coded in components, or dates and money formatted by hand
- Reviewing i18n code: plurals, concatenation, RTL, fallbacks
- Choosing an i18n library or translation workflow

**Don't use when:** the task is writing the translated marketing copy itself, or accessibility
(use `accessibility-audit`; related but separate).

## Overview

i18n goes wrong in predictable ways:
- Concatenated sentences ("You have " + n + " items") that can't be translated.
- `n === 1 ? "item" : "items"` plurals that break in Polish, Arabic, or Russian.
- Dates formatted as `MM/DD/YYYY` everywhere.
- Currency symbols glued onto numbers.
- Strings inside images.
- Layouts that break with 30% longer German text or right-to-left Arabic.
- Missing keys that show raw key names to users.

This skill extracts strings into keyed ICU messages, formats with `Intl`/CLDR, supports RTL with logical CSS, handles locale detection and fallback, and adds CI checks and pseudo-localization.

## Workflow Rules

### 1. Pick the library and file format

1. Use the standard for the stack: `react-intl`/FormatJS or `i18next` (ICU plugin) on the web,
   Android string resources, iOS String Catalogs, Python `babel`/`gettext`, Java `ResourceBundle` + ICU4J.
   Store messages in one source locale file per namespace (`en/checkout.json`).

### 2. Extract strings

2. Move every user-visible string into a message with a **semantic key**
   (`checkout.summary.itemCount`), not the English text as the key, and not `msg42`.
3. Include whatever is user-visible: buttons, errors, emails, push notifications, `alt` text,
   `aria-label`, page titles, and validation messages. Don't extract logs and internal identifiers.
4. Give translators context: a description per message ("Button that submits payment; max ~20
   characters").

### 3. Write translatable messages

5. Use whole sentences with named placeholders: `"Hi {name}, your order ships {date}."`. Never join
   fragments. Word order changes between languages.
6. Plurals and select through ICU, never ternaries:
   `"{count, plural, one {# item} other {# items}}"`. Translators add `few`/`many` as their
   language needs.
7. Don't reuse one message in different contexts. "Open" (a verb) and "Open" (a status) need
   separate keys.

### 4. Format with the locale

8. Dates and times: `Intl.DateTimeFormat(locale, { dateStyle: "medium" })`. Store UTC, display in
   the user's time zone.
9. Numbers and money: `Intl.NumberFormat(locale, { style: "currency", currency })`, where the
   currency comes from the data, not from the locale. Store money in minor units.
10. Lists, relative times, units: `Intl.ListFormat`, `Intl.RelativeTimeFormat`,
    `Intl.NumberFormat` with `unit`.
11. Sort with `Intl.Collator(locale)`, not by code points.

### 5. Layout and direction

12. Set `<html lang dir>`. Use logical CSS (`margin-inline-start`, `padding-inline-end`,
    `text-align: start`) instead of left/right, so RTL works. Mirror directional icons.
13. Allow about 30–40% text expansion. No fixed-width buttons sized to English text.

### 6. Locale selection and fallback

14. Order of preference: the user's saved setting > the `Accept-Language` header or device locale >
    the default. Put the locale in the URL for public pages (`/de/...`) for SEO and sharing.
15. Fall back from region to language to the default (`pt-BR → pt → en`). Log missing keys. Never show a
    raw key to users.

### 7. Check it

16. **Pseudo-localization**: a fake locale that adds accents and ~35% length
    (`[Ŝîĝñ îñ·········]`). It shows hard-coded strings, truncation, and concatenation before real
    translations exist.
17. In CI: a linter for hard-coded JSX strings (`eslint-plugin-i18next` or FormatJS lint
    rules), a check that every key exists in all shipped locales, and ICU syntax validation.
18. Screenshot critical flows in the longest language and one RTL language.

## Checklist

```text
- [ ] Standard library chosen; source-locale files per namespace
- [ ] All user-visible strings (incl. aria, alt, emails, errors) extracted with semantic keys
- [ ] Translator descriptions on messages
- [ ] Whole-sentence messages with named placeholders; ICU plural/select
- [ ] Intl/CLDR for dates, numbers, currency, lists, sorting; UTC stored
- [ ] Logical CSS, lang/dir attributes, room for expansion
- [ ] Locale preference order and fallback chain; missing keys logged
- [ ] Pseudo-locale; CI checks for hard-coded strings, missing keys, ICU syntax
```

## Red Flags

- `"Hello " + name + "!"`
- `count === 1 ? "file" : "files"`
- `date.toLocaleDateString("en-US")` everywhere.
- `margin-left` throughout the stylesheet.
- English text used as the message key.

## Common Rationalizations

| Excuse | Reality |
|---|---|
| "We only need English and Spanish." | The patterns that break are the same; fix them once. |
| "Plural rules are just one/other." | Arabic has six forms, Polish four. Use ICU. |
| "Translators can handle fragments." | Fragments can't be reordered. The result is ungrammatical. |
| "We'll do RTL later." | Retrofitting left/right CSS later touches every file. |

## Anti-Patterns (What NOT to do)

* **Concatenation:** word order and grammar break in most languages.
* **Hand-rolled formatting:** wrong separators, date order, and currency placement.
* **Locale-derived currency:** a German user buying in USD sees euros.
* **Text in images:** it can't be translated without a designer.
* **Silent missing keys:** users see `checkout.summary.title`.

## Examples

### Example 1: fixing a cart summary (React + FormatJS)

**User:** "Make this translatable: `<p>You have {items.length} {items.length === 1 ? 'item' : 'items'}
in your cart, total ${total.toFixed(2)}</p>`"

**Expected output:**

```json
// en/checkout.json
{
  "checkout.summary.cartLine": {
    "defaultMessage": "You have {count, plural, one {# item} other {# items}} in your cart, total {total}.",
    "description": "Cart summary line; total is a formatted currency amount"
  }
}
```

```tsx
const intl = useIntl();
<p>
  {intl.formatMessage(
    { id: "checkout.summary.cartLine" },
    { count: items.length,
      total: intl.formatNumber(totalMinor / 100, { style: "currency", currency: cart.currency }) }
  )}
</p>
```

```text
de-DE renders: "Sie haben 3 Artikel im Warenkorb, Summe 1.234,50 €" (after translation).
The currency comes from the cart, not the locale. Pseudo-locale check: the line grows ~35%, and the
summary box wraps correctly.
```

### Example 2: adding Arabic

**User:** "We're adding Arabic. What breaks?"

**Expected output:**

```text
1. Direction: set <html dir="rtl" lang="ar">; replace left/right CSS properties with logical ones
   (stylelint `liberty/use-logical-spec` with --fix handles most); mirror arrows and progress icons.
2. Plurals: Arabic has zero/one/two/few/many/other. Search for ternary plurals; every one must move to ICU.
3. Numbers: decide Arabic-Indic vs Latin digits (`ar-EG` vs `ar-u-nu-latn`) with the product team.
4. Mixed text: wrap user-entered names and order IDs in <bdi> so they don't scramble the line.
5. Test: screenshot checkout and onboarding in ar and the pseudo-locale before release.
```

## Quick Reference

| Topic | Rule |
|---|---|
| Strings | Semantic keys, descriptions, whole sentences |
| Plurals/gender | ICU `plural` / `select` |
| Formats | `Intl` with the user's locale; currency from data |
| Layout | Logical CSS, `dir`, room for +35% |
| Fallback | region → language → default; log misses |
| Checks | Pseudo-locale, lint hard-coded strings, key parity in CI |
