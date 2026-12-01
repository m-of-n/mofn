---
schema: "design-log/v1"
id: DL-0060
part: produced
date: "2026-11-29"
---

# DL-0060 — produced

| File | Change |
|---|---|
| `prototype/wallet/cli.py` | `mofn community create / appoint / enroll / accept / leave / remove / show`; `check` passes the wallet's held statements; `held_statements`, `wallet_definitions`, `community_rows` |
| `prototype/wallet/engine/communities.py` | `definition_body` (a community's own `communities` v1 definition, DV-6's shape), `membership_definition`, `communities_of`, `stewards`; a revocation explains either missing half |
| `prototype/wallet/engine/statement.py` | `revoke`, `define` |
| `prototype/wallet/engine/check.py` | `run(wallet_statements=…)`: membership statements, appointments and revocations from the wallet; co-signers sorted |
| `prototype/wallet/tests/test_community_cli.py` | **new**: the whole flow through the CLI |
| `prototype/wallet-app/mofn_app/pages/contexts.py` | W-8's page, renamed (git mv) |
| `prototype/wallet-app/mofn_app/pages/communities.py` | **new**: the Communities page |
| `prototype/wallet-app/mofn_app/core.py`, `widgets.py`, `window.py`, `theme.py`, `pages/trust.py`, `personas.py`, `overview.py`, `verify.py` | session commands, proposals, `ContextView`, chain rows for communities, Trust *any k members*, nav |
| `prototype/wallet-app/tests/test_communities.py` | **new**: app = CLI for community cases; the page |
| `prototype/wallet-app/README.md`, `prototype/wallet/CHANGELOG.md` | 0.13.0 |
| `project/GLOSSARY-0001.md` | 0.4.1: W-8's "community" recorded as renamed |
| `project/BACKLOG-0001.md` | 0.18.2: W-9 in review |

Tests: `pytest prototype/wallet` 619 passed; `prototype/wallet-app` 68 passed.
