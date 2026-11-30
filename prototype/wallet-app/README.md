# m-of-n Wallet — the desktop app

> **Prototype. DEC-004 and DEC-005 are open; do not use real keys.** The tag
> language and the export envelope are undecided, so every statement this app
> writes may stop verifying when they are decided.

A macOS window over the same engine as the `mofn` command line
(`prototype/wallet/`). It signs a statement about a file, and checks the
statements you were handed: who said it, whether you trust them to say it, and
why. It runs locally, with no server and no network (W-7, mofn#179).

The app and the CLI are one wallet and one engine. Every action runs the `mofn`
command it shows in the status bar, in the same process (as `mofn run` does),
so a verdict in the window is the verdict `mofn check` prints, and a wallet made
in one opens in the other: `mofn --wallet ~/Projects/wallet/mofn …`.

## Install

Download `mofn-wallet-X.Y.Z-macos-arm64.zip` from a
[`wallet-v*` pre-release](https://github.com/m-of-n/mofn/releases?q=wallet-v&expanded=true),
check it against `SHA256SUMS` and its build provenance, unzip it, and move
**m-of-n Wallet.app** to Applications. Steps:
[APP-0005 *Install the wallet*](https://m-of-n.github.io/mofn/project/APP-0005-install-wallet/).

The app is **not signed with an Apple Developer ID and not notarized**, so
macOS blocks it on first launch ("Apple could not verify…"). Either:

- open it once, then **System Settings → Privacy & Security → Open Anyway**; or
- remove the download's quarantine mark in Terminal:

  ```sh
  xattr -dr com.apple.quarantine "/Applications/m-of-n Wallet.app"
  ```

Apple Silicon (arm64) only. macOS 13 or later.

## Use

| Page | What it does | Command |
|---|---|---|
| Identity (sidebar) | your identity; switch, or **+ New identity** (name, kind, passphrase twice) | `mofn key gen` |
| Overview | what the wallet holds | — |
| Personas | every persona this wallet is and knows: its identity key, the controller kind it claims, and the tags it received — each with its six-line verdict | `mofn key gen / key list`, `mofn check --subject-key … --as …` |
| Keys | the keys you hold and know; import a key someone sent you; send yours | `mofn key list / import / export` |
| Trust | the roots you trust; trust a key about one kind of claim, or **any k members of a community** together | `mofn root add [--threshold K] / list` |
| Contexts | the contexts (SPEC-0004 §4.1) the active persona relies in, their anchors, and the keys derived from them (W-8 called this page Communities) | `mofn root list --as` |
| Communities | communities (`ADR-0009`): make your identity one, appoint a steward, enroll, accept, leave, remove; **delegate as the community** by co-signing a trust on identical terms | `mofn community create / appoint / enroll / accept / leave / remove / show`, `mofn delegate` |
| Sign | sign one statement about one file, as your identity | `mofn make` |
| Delegate | pass on part of what the active persona may say to another key, for a number of days, and list the delegations it gave and received. A delegation counts only if a root you trust lets you delegate; Verify decides. Its expiry is how it ends | `mofn delegate` |
| Verify | the verdict: authorization, the five other checks, the subject, the signer, standing — computed **as the active persona** | `mofn check --as … --format json` |
| Show | decode a statement or vocabulary; hash any file | `mofn show`, `mofn hash` |
| Learn | the six pages `mofn run` ships, then *Delegation* (`mofn_app/learn/`), which only this app has | — |

The first wallet is `~/Projects/wallet/mofn` (or `$MOFN_WALLET`). The wallet
menu at the foot of the sidebar opens or creates others. The sidebar folds to
icons with the button at the top left; the theme is Light, System or Dark.

**Personas and contexts.** One wallet holds several personas, each with its
own identity key: two personas are unlinkable only if they share no key and no
statement links them (SPEC-0001 §3.1), so *+ New identity* makes a whole new
key. Switching the active persona in the sidebar changes the key that signs
**and** the anchors that decide a verdict — `check --as` uses only that
persona's. A **context** (SPEC-0004 §4.1) is a wallet-local scope with its
own trust anchors. A context has no roster, so the keys shown in it are
*derived* from the anchors you accepted in it, never declared. W-8 called
contexts "communities"; since `ADR-0009` that word means something else.

**Communities** (W-9, mofn#181). A community is a key. It appoints a
*steward*, who may enroll members and do nothing else. A persona is a member
once a steward has enrolled it **and** it has accepted (SPEC-0004 §5.4).
Trust any *k* members together on the Trust page. The verdict names who
counted, who did not, and who enrolled each. Members delegate together by
each signing a trust to one key on identical terms: *k* of them are one
co-issued edge (§6.4). `mofn check`, and so Verify, reads membership from the
statements this wallet holds, so membership statements need not be handed
over one by one.

A **tag** a persona received is a statement whose subject is its identity key
(`this = [1, kid]`). The engine gained `make/check --subject-key` for W-8;
`prototype/wallet/CHANGELOG.md` 0.11.0 has the detail.

**The passphrase** is typed into a masked field, handed to the engine as bytes
in this process, and the field is cleared at once. It is never a command-line
argument, an environment variable, a setting, or in the status bar.

## Run from a checkout

```sh
cd prototype/wallet-app
python -m pip install -r requirements.txt
./mofn-wallet                 # the window
./mofn-wallet --self-test     # engine and window, no screen needed
```

Tests (`pytest-qt`, headless):

```sh
python -m pip install -r requirements-test.txt
QT_QPA_PLATFORM=offscreen pytest -q
```

Build the `.app` (what `release.yml` runs on macOS):

```sh
python -m pip install -r requirements-release.txt
pyinstaller --clean --noconfirm mofn-wallet.spec    # dist/m-of-n Wallet.app
```

## Layout

| | |
|---|---|
| `mofn_app/core.py` | the only door to the engine; no Qt |
| `mofn_app/window.py` | sidebar, identity and wallet switchers, status bar |
| `mofn_app/pages/` | one file per page |
| `mofn_app/verdict.py` | one renderer for the CLI's verdict JSON, shared by Verify and Personas |
| `mofn_app/widgets.py` | cards, rows, file field, toggle, the Standing timeline |
| `mofn_app/theme.py` | graphite dark and light tokens, the stylesheet, icons |
| `tests/` | `test_core.py` (app = CLI), `test_personas.py` (W-8, by acceptance box), `test_communities.py` (W-9: app = CLI for community cases, and the page), `test_ui.py` (the window) |

It reimplements no cryptography, encoding or reduction. Decisions:
`DECISIONS-0001` item 28 (amended 2026-11-17), `PLAN-0004` §4–§5, `DL-0050`;
several personas, received tags and contexts are W-8 (#180, `DL-0054`);
communities are W-9 (#181, `DL-0059`, `DL-0060`).
