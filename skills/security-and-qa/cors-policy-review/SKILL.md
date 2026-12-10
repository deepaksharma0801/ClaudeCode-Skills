---
name: cors-policy-review
description: Reviews CORS configuration for reflected origins, wildcard with credentials, null origin, loose regexes, and missing Vary headers, then writes an exact allowlist. Use for setting up or debugging CORS.
---

# Detailed Instructions

CORS doesn't protect your API. It decides which other websites' JavaScript may *read* your responses
in a user's browser. Configured loosely, with credentials allowed, it lets any site read a logged-in
user's data. Review it by finding where the `Access-Control-Allow-Origin` header is set and checking
the logic against a fixed list of trusted origins, especially when cookies are involved. The fix is
almost always an exact allowlist, `Vary: Origin`, and credentials only where needed.

## When to Use

- "Fix this CORS error", "allow our frontend to call the API", "is our CORS config safe?"
- Reviewing `cors()` middleware, Spring `@CrossOrigin`, nginx/CloudFront headers, or API gateway CORS settings
- APIs that use cookie sessions and are called from other origins
- After a scanner flags "CORS misconfiguration"

**Don't use when:** reviewing the rest of the response headers like CSP and HSTS (use
`security-headers-check`), or session and token handling (use `auth-code-review`).

## Overview

CORS mistakes repeat:
- Reflecting whatever `Origin` the request sends.
- `*` combined with credentials (browsers block that, so people "fix" it by reflecting).
- Allowing the `null` origin, which sandboxed iframes and local files can send.
- Regexes like `/example\.com/` that match `example.com.evil.net`.
- Allowing every subdomain while one of them hosts user content.
- Missing `Vary: Origin`, so a CDN serves one origin's headers to another.

People also "fix" CORS errors by turning on a proxy or disabling checks, when the real issue was a missing preflight response.

## Workflow Rules

1. **Find every place CORS headers are set**: app middleware, framework annotations, reverse proxy,
   CDN, API gateway, object storage bucket policies. Conflicting layers cause both bugs and holes.
2. **Does the endpoint need cross-origin access at all?** Same-origin frontends (or ones behind the same
   domain via a path proxy) need no CORS. Server-to-server calls aren't affected by CORS.
3. **Credentials decide severity**: if responses depend on cookies or HTTP auth and
   `Access-Control-Allow-Credentials: true` is set, any origin you allow can read user data.
   Token-in-header APIs with no cookies are lower risk but still shouldn't be open without reason.
4. **Use an exact allowlist**: compare the full origin string (scheme + host + port) against a set like
   `{"https://app.example.com", "https://admin.example.com"}`. If a pattern is unavoidable, anchor it:
   `^https://([a-z0-9-]+\.)?example\.com$`.
5. **Never**: reflect the request origin without checking it, allow `null`, or allow `http://` origins in
   production. `*` is acceptable only for truly public, non-credentialed resources (public fonts, a
   public read-only API).
6. **Subdomain trust**: allowing `*.example.com` trusts every subdomain, including ones serving user
   uploads or third-party tools. List specific hosts.
7. **Preflight**: respond to `OPTIONS` with the allowed methods and headers (only those needed), and
   `Access-Control-Max-Age` (e.g. 600). Don't run auth on preflight requests.
8. **Caching**: whenever the allowed origin varies, send `Vary: Origin` so CDNs and browsers don't reuse
   the header for a different origin.
9. **Test**: send requests with `Origin: https://evil.example`, `Origin: null`, and
   `Origin: https://app.example.com.evil.net`. None should get an allow header.

## Checklist

```text
- [ ] All layers setting CORS headers found; one source of truth
- [ ] Cross-origin access actually needed
- [ ] Credentials: only with an exact allowlist
- [ ] Exact origin match or anchored regex; https only
- [ ] No reflection, no null, no blanket subdomain wildcard
- [ ] Preflight: minimal methods/headers; Max-Age; no auth on OPTIONS
- [ ] Vary: Origin when the header varies
- [ ] Negative tests with evil, null, and suffix-trick origins
```

## Red Flags

- `res.setHeader("Access-Control-Allow-Origin", req.headers.origin)` with credentials true.
- `origin: true` in the Express `cors` package with `credentials: true`.
- `if (origin.includes("example.com"))`.
- `Access-Control-Allow-Origin: null`.
- CORS errors "fixed" with a browser extension or a `no-cors` fetch.

## Common Rationalizations

| Excuse | Reality |
|---|---|
| "CORS is just a browser annoyance." | It's what stops other sites reading your users' data with their cookies. |
| "We need * because there are many frontends." | List them, or load them from config; * can't be used with credentials anyway. |
| "Only our subdomains are allowed." | A single subdomain with user content or an XSS exposes everything. |
| "The API has auth, so CORS doesn't matter." | With cookies, the browser sends the auth for the attacker's page. |

## Anti-Patterns (What NOT to do)

* **Origin reflection:** echoing any origin with credentials.
* **Substring or unanchored regex checks:** `example.com.evil.net` passes.
* **Allowing null:** sandboxed iframes get access.
* **Missing Vary: Origin:** cache poisoning across origins.
* **CORS on everything:** cross-origin access granted to endpoints that never need it.

## Examples

### Example 1: Express API with cookies

**User:** "Review this: `app.use(cors({ origin: true, credentials: true }))`. Our app is at app.example.com."

**Expected output:**

```text
HIGH: origin: true reflects any Origin and credentials: true sends cookies, so any website can read
logged-in users' API responses (e.g. GET /api/me) from their browsers.

Fix:
const allowed = new Set(["https://app.example.com", "https://admin.example.com"]);
app.use(cors({
  origin: (origin, cb) => cb(null, !origin || allowed.has(origin) ? origin : false),
  credentials: true,
  methods: ["GET", "POST", "PUT", "DELETE"],
  allowedHeaders: ["Content-Type", "X-CSRF-Token"],
  maxAge: 600,
}));
// The cors package sets Vary: Origin when origin is a function.

Test: curl -H "Origin: https://evil.example" -I https://api.example.com/api/me
→ no Access-Control-Allow-Origin header.
```

### Example 2: regex check

**User:** "We allow origins matching `/example\.com/`. Is that OK?"

**Expected output:**

```text
No. It matches https://example.com.attacker.net and https://notexample.com. Anchor it and require https:
  ^https://(app|admin)\.example\.com$
Better: an exact set of allowed origins from config. Also check whether any example.com subdomain
hosts user content; if so, don't allow it.
```

## Quick Reference

| Topic | Rule |
|---|---|
| Need | Same-origin or server-to-server → no CORS |
| Credentials | Only with exact allowlist |
| Matching | Exact string or anchored regex; https only |
| Never | Reflect, null, broad subdomain wildcard |
| Preflight | Minimal methods/headers; Max-Age; no auth |
| Cache/Test | Vary: Origin; negative origin tests |
