---
name: mobile-release-check
description: Checks an iOS or Android release before store submission (build numbers, OS support, privacy declarations, crash gates, staged rollout, forced update). Use before shipping a mobile build.
---

# Detailed Instructions

A mobile release can't be rolled back. Once a user installs a build, it stays on their phone
until they update, and store review can take hours to days. So check before submitting, not
after: everything that would block review, crash on launch, or strand users on a broken version
must be verified on the actual release build. Then ship through a staged rollout with a crash
gate, and make sure a server-side kill switch or forced-update path exists before you need it.

## When to Use

- "We're submitting to the App Store / Play Store tomorrow, what should we check?"
- Preparing a release checklist for an iOS, Android, React Native, or Flutter app
- After a store rejection, to prevent the next one
- A release that adds permissions, SDKs, payments, login, or account creation
- Raising the minimum OS version or changing the API the app depends on

**Don't use when:** you need a general test strategy for the app (use `test-plan-writer`), the
question is a web deploy with instant rollback (use `feature-flag-rollout`), or you're reviewing
third-party SDK vulnerabilities in depth (use `dependency-audit`).

## Overview

Mobile releases fail in ways web deploys don't: a rejected submission delays a fix by days; a
crash in a code path only the release build takes (minification, missing ProGuard/R8 keep rules,
a stripped symbol) reaches every user who updates; old app versions keep calling an API that
the backend changed; and new SDKs add data collection that the privacy declarations don't list.
This skill checks the build, compatibility, store compliance, and rollout plan, in that order,
and produces a go/no-go list with an owner for each blocker.

## Workflow Rules

### 1. The build itself

1. **Test the exact release artifact** (signed IPA/AAB from CI, release configuration), not a
   debug build. Minification (R8/ProGuard), symbol stripping, and release-only flags break things
   debug builds hide. Install it on a clean device and on a device upgrading from the current
   store version (data migrations, keychain/keystore, cached schema).
2. **Version and build numbers**: marketing version bumped as planned; build number (iOS
   `CFBundleVersion`, Android `versionCode`) strictly higher than any build ever uploaded, or the
   store rejects it.
3. **Symbols uploaded** (dSYMs, R8 mapping file, native symbols) to the crash reporter, or
   production crashes arrive as unreadable addresses.
4. **Release-only switches**: production API endpoints, analytics on, debug menus and verbose
   logging off, no test accounts or keys in the bundle (scan with `secrets-precommit-check`
   rules on the source).

### 2. Compatibility

5. **Minimum OS** stated, and the release tested on the oldest supported OS and the newest
   (including the current beta if the store's next OS ships soon).
6. **Old app versions vs. the backend**: list every API change in this release and confirm the
   server still serves the versions in the field (check the version distribution in analytics).
   API changes are additive; removing a field waits until the old versions drop below the agreed
   threshold.
7. **Forced-update / kill-switch path exists and works**: the app checks a server-side minimum
   version at launch and can show a blocking "please update" screen, and risky features sit
   behind remote flags. Test it now, while it isn't needed.

### 3. Store compliance

8. **Permissions**: each new permission has a purpose string that explains the user benefit
   (iOS `NS…UsageDescription`, Android runtime permission rationale). Request at the moment of
   use, not at launch. Remove permissions an SDK added that you don't use.
9. **Privacy declarations match reality**: App Store privacy "nutrition label", Apple privacy
   manifest (`PrivacyInfo.xcprivacy`, including required-reason APIs used by your code and SDKs),
   and Google Play Data safety form. Diff the SDK list against the last release; every new SDK is
   a possible new data type.
10. **Policy hot spots**: apps that let users create accounts must let them delete their account
    in-app (Apple and Google both require this); digital goods use the platform's in-app purchase
    unless an exemption applies; login with a third-party provider may require offering Sign in
    with Apple on iOS. Confirm with the current guidelines; these rules change.
11. **Store listing**: screenshots and description match the release, the review notes include a
    working demo account and steps for any feature behind login or hardware, and the support URL
    and privacy policy URL resolve.
12. **Target SDK** (Android `targetSdkVersion`) meets Google Play's current minimum for updates;
    iOS builds use the Xcode/SDK version the App Store currently requires.

### 4. Rollout plan

13. **Staged rollout**: Play staged rollout (e.g. 1% → 5% → 20% → 50% → 100%) or App Store
    phased release (7 days, pausable). Halt criteria are written before launch: crash-free users
    below the current release's rate (e.g. under 99.5%), ANR rate (Android) above Play's
    bad-behavior threshold, or a top-5 new crash cluster.
14. **Watch the first 24–48 hours**: crash-free sessions and users, ANRs, startup time, and the
    key funnel (login, checkout). Name the on-call owner and the halt decision-maker.
15. **Hotfix path**: expedited review request (iOS) and a pre-tested hotfix branch process. If a
    bug is server-fixable, fix it on the server or flag it off rather than waiting for review.

### 5. Report

16. Output a go/no-go table: each item **pass / fail / not checked**, evidence, and owner for
    each fail. Any fail in sections 1–3 blocks submission.

## Checklist

```text
- [ ] Release artifact tested: clean install + upgrade from current store version
- [ ] Build number higher than any uploaded; version as planned
- [ ] dSYMs / mapping files uploaded
- [ ] Prod endpoints, debug off, no secrets in bundle
- [ ] Oldest and newest supported OS tested
- [ ] Backend still serves app versions in the field; API changes additive
- [ ] Forced-update and remote kill switch tested
- [ ] Permissions: purpose strings, requested at use, unused ones removed
- [ ] Privacy label / privacy manifest / Data safety match the SDK diff
- [ ] Account deletion, IAP, sign-in rules checked against current guidelines
- [ ] Review notes with demo account; listing and URLs current
- [ ] Target SDK / Xcode version meet store minimums
- [ ] Staged/phased rollout with written halt criteria and owner
- [ ] Go/no-go table with evidence and owners
```

## Red Flags

- "QA tested it" (on a debug build from a developer's laptop).
- A new analytics, ads, or attribution SDK and no change to the privacy declarations.
- "We'll add a forced-update screen if we ever need it."
- The release removes or renames an API field the previous app version reads.
- 100% rollout on day one because "it's a small change".

## Common Rationalizations

| Excuse | Reality |
|---|---|
| "If something breaks we'll ship a fix." | The fix waits for review, and users who don't update keep the broken build. |
| "It's the same code as debug." | Minification and release flags change behavior; R8 removes classes used only via reflection. |
| "Nobody uses the old version." | Check analytics; a few percent of users on a 6-month-old version is normal. |
| "The SDK vendor handles privacy." | You declare what your app collects, including through SDKs. |
| "Phased release slows us down." | It limits a bad build to a fraction of users while you halt it. |

## Anti-Patterns (What NOT to do)

* **Testing only debug builds** — release-only crashes reach every user at once.
* **Breaking API changes coordinated with an app release** — old versions in the field break the
  moment the server deploys.
* **Asking for all permissions at first launch** — users deny them and reviewers flag it.
* **Copying last release's privacy answers** — SDK changes make them false.
* **Full rollout without halt criteria** — nobody agrees when to stop until it's too late.

## Examples

### Example 1: release with a new SDK

**User:** "We're shipping 4.12 tomorrow: new onboarding, an attribution SDK, and we removed the
old `/v1/profile` endpoint since 4.12 uses `/v2`. Anything to check?"

**Expected output:**

```text
NO-GO until 2 blockers are fixed:
FAIL  Backend compat: analytics shows 18% of active users on 4.9-4.11, which call
      /v1/profile. Removing it breaks their profile screen. Keep /v1 until those versions
      drop below the agreed 2%, and add a forced-update minimum of 4.9 now.   Owner: API team
FAIL  Privacy: the attribution SDK collects device IDs and install source; App Store privacy
      label, PrivacyInfo.xcprivacy (SDK's manifest present? required-reason APIs?), and Play
      Data safety don't list them. Update all three; add the ATT prompt if it uses IDFA.
                                                                           Owner: Mobile lead
PASS  Build 4.12 (iOS build 412, Android versionCode 41200) > last uploaded (411 / 41100).
PASS  Release AAB/IPA tested: clean install + upgrade from 4.11 on iOS 16/18, Android 9/15.
PASS  dSYMs and R8 mapping uploaded by CI.
CHECK Onboarding asks for notifications on screen 1; move to after the first saved item.
Rollout: Play 1% -> 10% -> 50% -> 100% over 5 days; iOS phased release.
Halt if crash-free users < 99.6% (4.11 runs 99.8%) or any new top-5 crash. On call: Priya.
```

### Example 2: rejected for account deletion

**User:** "Apple rejected our build: guideline 5.1.1(v), account deletion. We only let users
deactivate."

**Expected output:**

```text
The rule requires users who can create an account in the app to start account *deletion* from
within the app; deactivation isn't enough. Fix:
- Settings > Account > Delete account, reachable in 2-3 taps, explaining what is deleted and
  any retention required by law.
- Delete server-side data (or schedule deletion with a stated timeframe); revoke Sign in with
  Apple tokens via Apple's REST API if you use it.
- In the reply to review, say where the option is. Add the same flow on Android: Google Play
  also requires in-app deletion plus a web link in the Data safety form.
```

## Quick Reference

| Area | Must be true before submitting |
|---|---|
| Build | Release artifact tested; build number increased; symbols uploaded |
| Config | Prod endpoints; debug off; no secrets |
| Compatibility | Oldest/newest OS tested; backend serves field versions |
| Safety net | Forced update + remote flags tested |
| Permissions | Purpose strings; requested at use |
| Privacy | Label, manifest, Data safety match the SDK diff |
| Policy | Account deletion, IAP, sign-in options checked |
| Rollout | Staged with written halt criteria and owner |
