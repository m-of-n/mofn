---
schema: "design-log/v1"
id: DL-0060
part: question
title: "W-9 (mofn#181): communities in the CLI and the desktop app; W-8's Communities page renamed Contexts"
date: "2026-11-29"
model: "claude-opus-5-5"
human: ndewedo-newbury
outcome: "wallet 0.13.0: mofn community commands, check reads held membership, app Communities page; no spec change"
status: complete
---

# DL-0060 — question

After the engine (T-095, `DL-0059`), the human asked the agent to build the
W-9 app. Before it began, the agent asked two questions.

1. **The W-8 app already had a "Communities" page** that meant SPEC-0004
   *contexts*. `ADR-0009` had just made "community" mean an enrolled group.
   **Human: rename the W-8 page "Contexts"** (the agent's recommendation).
2. **Which flows.** **Human: all four:**
   - create a community and appoint a steward;
   - enroll, accept, leave;
   - trust *k* of a community, with Verify rows;
   - delegate as the community.

Context the agent read:
- `prototype/wallet-app/mofn_app/core.py`, `widgets.py`, `window.py`, and
  `pages/communities.py`, `trust.py`, `sign.py`;
- the app's tests;
- `prototype/wallet/cli.py`, for `make`, `delegate` and `check`.
