---
schema: "design-log/v1"
id: DL-0059
part: produced
date: "2026-11-29"
---

# DL-0059 — produced

| File | Change |
|---|---|
| `spec/ADR-0009-communities.md` | `accepted` 1.0.0; acceptance test met |
| `spec/ARCH-0001-*.md`, changelog | 0.4.1: ADR-0009 accepted; DEC-002's N-14 published |
| `spec/SPEC-0002-ksa-core.md` | 0.12.1: field key 5 registered; Appendix A regenerated (DV-6, TV-48…TV-69, N-14…N-16) |
| `spec/SPEC-0003-ksa-definitions.md` | 0.4.1: base kind 13 registered |
| `spec/SPEC-0004-ksa-trust-evaluation.md` | 0.8.1: `not-a-member` registered; §5.4 says a steward's claim about itself is both halves; Appendix A asks G-1…G-9; the "open" reading of 0.6.2 marked answered |
| `spec/vectors/ksa-core/generate.py`, `vectors.json`, `vectors.md` | keys commons, steward, mallory, erin, faythe; DV-6 `communities`; TV-48…TV-69; `community_evaluations` G-1…G-9; N-14, N-15, N-16. Every earlier vector byte-identical (checked by diff of `vectors.json`) |
| `prototype/wallet/engine/communities.py` | **new**: `members(C, t)` with a standing for every key that has either half |
| `prototype/wallet/engine/reduce.py` | `Community`, `SetReach`, `threshold_of`; `_walk` follows threshold statements to set states and co-issued edges (`_coissued`); `_threshold` counts members of a set state, names non-members |
| `prototype/wallet/engine/verifier.py`, `schema.py`, `definition.py` | V8 rules; `community` field; base kind 13 |
| `prototype/wallet/engine/check.py`, `store.py`, `cli.py` | verdict and JSON for sets and communities; `check.run(wallet_definitions=…)`; community anchors stored; `root add --threshold` |
| `prototype/wallet/tests/test_communities.py` | **new**, 33 tests; `test_vectors.py` N-14…N-16 |
| `prototype/wallet/CHANGELOG.md`, `engine/__init__.py` | 0.12.0 |
| `project/BACKLOG-0001.md` | 0.18.1: T-095 done, W-9 app next |

`pytest prototype/wallet`: 613 passed (511 before).
