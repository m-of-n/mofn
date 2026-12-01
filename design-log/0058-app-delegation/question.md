---
schema: "design-log/v1"
id: DL-0058
part: question
title: "W-10: delegation in the desktop app — a Delegate page running `mofn delegate`, chains in Verify, a Learn page (mofn#198)"
date: "2026-11-29"
model: "claude-opus-5-5"
human: ndewedo-newbury
outcome: "prototype/wallet-app/: pages/delegate.py, core.delegate / core.delegations, mofn_app/learn/7-delegation.md, tests/test_delegate.py; BACKLOG-0001 0.19.0 W-10 row. No engine, spec or vector change."
status: complete
---

# DL-0058 — question

The human asked the agent to file an issue "for the mac os app to have UI for
delegation". The agent filed #198, modelled on #173 (the same work for the
TUI). #173 was closed as not planned, so the app is the first UI to make a
delegation. The human then made two decisions:

1. The human owns it.
2. "Delegation can go on its own page." The issue had left the choice between
   a form on Trust and a page of its own to the design log.

Then: "implement this now".

Context supplied, from `origin/main` at `e616d47`:

- The engine and CLI have had delegation since wallet 0.7.0 (#168, W-3):
  `mofn delegate KEY --as --def --type [--values] [--depth] [--valid-days] [-o]
  [--passphrase-stdin]`, and `root add --depth`.
- The app (W-7 #179, W-8 #180) already has a **May delegate** depth on Trust's
  root form, and Verify's Standing card already draws a chain with a broken
  link (`widgets.Chain`). It has no way to **make** a delegation.
- `demo/slice.sh` ④–⑥: root yourself with depth 1, delegate to the key holder
  for 30 days; green, expired 31 days on, widened (`attested` outside
  `reproducible`).
- W-9 #181 covers delegating **as a community**. That is out of scope here.
