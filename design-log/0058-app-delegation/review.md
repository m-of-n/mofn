---
schema: "design-log/v1"
id: DL-0058
part: review
date: "2026-11-29"
---

# DL-0058 — review

**Human decisions** (ndewedo-newbury, 2026-11-29, in the session): owner of
#198. Delegation goes on **its own page**. **Verdict on the code:** accepted — #200
approved by davidhsiaotw and merged 2026-11-30 (`67bba8d`), unchanged from
what `produced.md` describes.

## What was rejected, and why

- **A form on the Trust page** (the issue's other option). Rejected by the
  human. Recorded reason: an anchor is a decision written in your own wallet
  and signed by nobody (SPEC-0004 §4.2). A delegation is a statement you sign
  with your passphrase and hand to others. On one page, the two forms would
  look like the same act. The Trust page keeps **May delegate**, because that
  is part of the anchor.
- **Adding the Learn page to `screens/learn/`**, the shared source (the
  agent's first plan, dropped before code). The TUI would show a page whose
  *Go to* names a tab it does not have, and `test_screens.py` follows every
  page's *Go to*. The page lives in `mofn_app/learn/` and reuses the same
  expander. If the TUI gets delegation later (#173 was closed, not planned),
  the page can move to the shared folder.
- **Checking in the app whether the delegator holds what it passes on**
  (considered by the agent). Rejected because it would reimplement part of
  reduction in the UI, against W-7's rule. The engine also does not check at
  signing time. The page says so, and Verify gives the answer.
- **A revoke button.** There is no revocation list (W-3, R-O-02). The table
  shows when each delegation ends and marks it expired after that.
- **An *at time* field for Verify** (in #198's scope "if it does not already
  have one"). Not needed: Verify already has **As of** under More options.
- **Delegating as a community or an m-of-n group.** That is W-9 #181, still
  waiting on the engine (T-095).

## Found on the way

- In a wallet with two owned personas, the app's first identity is the first
  by label. The first test run signed as `holder`, not `me`. This is by design
  (W-8: sort by label, not by random kid). The tests pick the persona
  explicitly.
