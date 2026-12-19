---
schema: "design-log/v1"
id: DL-0059
part: question
title: "T-095 (W-9 mofn#181): communities and threshold sets in the engine; ADR-0009 accepted; vectors G-1…G-9, N-14…N-16"
date: "2026-11-29"
model: "claude-opus-5-5"
human: ndewedo-newbury
outcome: "wallet 0.12.0; ADR-0009 accepted; ARCH-0001 0.4.1, SPEC-0002 0.12.1, SPEC-0003 0.4.1, SPEC-0004 0.8.1"
status: complete
---

# DL-0059 — question

After #196 merged (`ARCH-0001` 0.4.0, communities; `DL-0053`), the human
wrote: *"we do not need written acceptance of ADR-0009. David and I are code
owners. Proceed with engine and then W-9."*

The task was T-095 as `SPEC-0004` 0.8.0 now specifies it:
- membership (§5.4);
- the set state and the co-issued edge (§6.1, §6.4);
- the `community` field and the V8 rules (`SPEC-0002` 0.12.0);
- base kind `member` (`SPEC-0003` §6.5);
- the vectors that `ARCH-0001-PROPOSAL-v0.4.0` §8 listed as acceptance tests.

The W-9 app is a separate change.

Context the agent read:
- `prototype/wallet/engine/reduce.py`, `names.py`, `verifier.py`,
  `schema.py`, `definition.py`, `check.py` and `store.py`, and `cli.py`;
- `spec/vectors/ksa-core/generate.py`;
- `tests/test_thresholds.py`, `test_vectors.py` and `test_cli.py`;
- the app's `core.py`, for what it reads from anchors and verdicts.
