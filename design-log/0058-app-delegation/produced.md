---
schema: "design-log/v1"
id: DL-0058
part: produced
date: "2026-11-29"
---

# DL-0058 — produced

All under `prototype/wallet-app/`. Nothing under `prototype/wallet/` (engine,
CLI, `screens/`) changed.

- **`mofn_app/core.py`**
  - `Session.delegate(...)` builds the `mofn delegate` argv. It omits
    `--values` when none are ticked (any value of the claim) and omits
    `--depth` when it is 0, as `root_add` does. The passphrase goes to
    `cli.main` as bytes.
  - `Session.delegations(persona)` lists, read only, the `trust` statements
    held in the wallet whose speaker or subject key is the persona's. Each
    shows given/received, from, to, scope (the CLI's own
    `anchor_line_scope`), onward depth, end, and whether it has ended. It
    judges nothing: whether a delegation *counts* is the verdict's call.
  - `learn_pages()` appends the app's own pages (`mofn_app/learn/*.md`),
    expanded by `screens.learn.expand`. The directives, the goldens and the
    page format are the same as the TUI's.
- **`mofn_app/pages/delegate.py`** is the Delegate page, in the ACT section
  after Sign.
  - Form: To (known and owned keys, without the active persona), Vocabulary,
    About, Values (checkboxes; none means any), May delegate further (0–5),
    Valid for (days, default 30), Save to, Passphrase (masked, cleared at
    once). A caption says that you can pass on only what you hold and that
    the verdict checks it.
  - A *Delegated* card shows the CLI's sentence, plus **Verify with it**.
  - A table lists *Delegations held in this wallet*, given and received, each
    valid or expired.
- **`mofn_app/learn/7-delegation.md`** covers the fields, *you can pass on
  only what you hold*, and depth as a limit on what a verifier follows, not on
  what a key holder can do (R-M-10). It says short expiry is how a
  delegation ends and there is no revocation list (R-O-02). It quotes the
  slice goldens `chain-green`, `chain-expired` and `chain-widened`.
- **`mofn-wallet.spec`** bundles `mofn_app/learn`. A `delegate` icon is added
  to `theme.py`.
- **`tests/test_delegate.py`** has 13 tests, one group per acceptance box on
  #198. Slice ④–⑥ runs through the window, and each verdict equals
  `mofn check --format json` in its own process. The app's delegation and the
  CLI's get the same line results. The passphrase does not appear in argv,
  the environment or the status bar. `conftest.mofn` gains `input=` for
  `--passphrase-stdin`.
- **`tests/test_ui.py`**: Delegate is added to the page list, and Learn has
  7 pages.

Result: `pytest` in `prototype/wallet-app` gives 71 passed (58 before).
`--self-test` ok.
