---
schema: "archdoc/v1"
id: PLAN-0004
title: "Application plan — local wallet, two domains, verdict first"
short_title: "Application plan"
description: "Whether APP-0001 is complete, and the plan that fills the gaps. Draft. Does not accept a DEC-*."
type: plan
category: product
status: draft
version: "0.7.1"
date: "2026-10-02"
updated: "2026-12-02"
needs_review: true
reviewed: false
canonical_path: project/PLAN-0004-application-plan.md
companion:
  - project/APP-0001-application-design.md
  - project/PLAN-0003-semester-plan.md
defers_to: ARCH-0001
---

# Application plan

**Status: draft. Nothing here is accepted.** APP-0001 remains the behaviour
sketch. This file says what is missing and how to build the wallet without
inventing architecture.

## 1. Is the application design complete?

**No.** APP-0001 v0.2 names the right product and the right verdict, and it is
not a plan you can hand to someone and have them build the October UI.

What is solid:

- The product is a **local wallet**: hold, collect, make, present, evaluate.
- Trust roots are local and unsigned.
- The product moment is the **authorization** line of a six-dimension verdict.
- The demo floor (`reduce` + `check`) and the application are the same work.
- Delegation is graph-shaped and is **not** a knowledge-graph product.

What is not solid:

- **It contradicts itself.** §0 requires a graphic UI. §5 still says "No GUI,
  no web UI, no server." The second sentence is right; the first is stale.
- **The two use cases are unnamed.** "October" and "two applications" do not
  say which domains, which claims, or which screens. PLAN-0002 already says
  personas, scenarios, and sketches cannot be written until that is settled.
  PLAN-0003 MD-1 records the targets (software supply chain + archives/library).
  APP-0001 never uses them. Its only worked example is still email.
- **No screens, no on-disk layout, no owners, no dates** beyond "October" and
  "packaging last." PLAN-0003 already schedules D8 for Nov 26–Dec 4 under
  Ndewedo. APP-0001's build order does not match that calendar.
- **Open questions are still open** (§9, duplicated heading): command name,
  domain lookup, `--json`, whether the prototype encoding may ship, whether
  thresholds are in the floor. This plan does not close them.
- **Stack is unspecified**, which is correct until someone proposes one. A
  proposal is in §4. It is not a decision.

## 2. What we are building

A **local desktop wallet** over a **reduction engine**.

| layer | job | not |
|---|---|---|
| engine | keys-as-files, statements-as-files, domains-as-files, `make` / `render` / `check` / `reduce` | a server, a registry, a graph database |
| CLI | the same operations, scriptable, the demo floor | a substitute for the CS Night UI |
| graphic UI | two domains through one set of views, so a sentence is visibly rendered from the vocabulary | a dashboard of the data model |

No network. No keychain product. No revocation product. No knowledge-graph
engine. A chain of "Alice says Bob may speak about Foo" is reduced by matching
issuer to subject and intersecting tag and validity. Files plus that algorithm
are the store.

## 3. The two applications

Follow PLAN-0003 MD-1. Do not add a third.

**Supply chain (primary).** A key asserts a vocabulary value about a hashed
artifact (`build-provenance` / `reproducible`). A second key signs a true
statement it is not entitled to make. `check` shows integrity and authenticity
ok, **authorization fail**, and the rendered sentence with "no standing."
That is the CS Night moment.

**Archives / library (contrast).** A statement about a record that is described
rather than treated as a software build, using the archives vocabulary. Same
screens, same engine, different domain file. If the second domain needs
type-specific UI code, the vocabulary claim has failed.

Email (Alice/Bob/Carol/Dave) stays a **schema scenario**, not a third
application. PLAN-0003 already says that.

Personas, all three required by the product spec, mapped onto those two:

| persona | does |
|---|---|
| domain author | publishes a domain file: types, values, renderings |
| issuer | holds a key, makes an attestation or a delegation |
| relying party | holds trust roots, evaluates a presented set, reads the verdict |

## 4. Proposed stack — not accepted

**Python engine + CLI first. Thin local UI later.**

**The UI is Python too** (`DECISIONS-0001` item 28, 2026-11-09; a
Tauri/TypeScript shell was considered and withdrawn). There are two, over one
engine:

- **The desktop window** — `prototype/wallet-app/`, PySide6 (Qt), a macOS
  `.app` built with PyInstaller (item 28 as amended 2026-11-16, W-7 #179,
  `DL-0050`). This is what the December audience uses, and where W-8 (#180,
  personas) and W-9 (#181, groups) land.
- **The terminal app** — `mofn run`, Textual, inside the CLI build (W-6).

Both run the `mofn` command each action names through `cli.main` in the same
process, so a verdict in either is the CLI's verdict. Every cryptographic and
reduction step stays in the engine; the UI only displays wallet state and
verdicts. Do not put a knowledge graph behind that shell.
Do not start the shell before the two scenarios in §3 can be run from the CLI.

DEC-002 is accepted (`ADR-0004`, KSA-CBOR, 2026-10-25); DEC-004 (tag
language) and DEC-005 (envelope) stay open. The prototype's choices for those
must not become the shipping ones by being the only thing the UI can load
(APP-0001 open question 4).

## 5. Minimal UI

Five views. Nothing else for Fall 2026.

1. **Wallet** — roots, key files, collected statements. Roots are visually distinct because they are unsigned.
2. **Domain** — types and values of one domain, including the human rendering, so the vocabulary is inspectable.
3. **Make** — pick key, subject, type, value; write a statement file.
4. **Present** — choose the statement set to hand a relying party.
5. **Verdict** — six dimensions, the rendered sentence, and the limit line: this proves origin and integrity, not truth.

### 5.1 The desktop window (W-7, decided 2026-11-17)

The five views above, as the desktop app draws them. Chosen by
`ndewedo-newbury` from three rounds of mockups (`DL-0050`, where the rejected
options are recorded).

- **Look.** Graphite dark (near-black, neutral grey cards, violet accent),
  with a light theme and *System*; green for pass, red for fail. The prototype
  warning is always on screen, at the foot of the sidebar.
- **Sidebar, top to bottom.** The active **identity** and its switcher, with
  *+ New identity* (`key gen`) — the scaffold W-8's personas build on; then
  *Wallet*: Overview, Keys, Trust; then *Act*: Sign, Verify, Show, Learn; then
  the **wallet** switcher (any folder is a wallet; the first is
  `~/Projects/wallet/mofn`). The sidebar folds to icons.
- **Status bar.** The `mofn` command the last action ran, so the same step can
  be typed in a terminal against the same wallet.
- **Verify (view 5) is rows, not columns:** (1) **Authorization** with YES/NO,
  prominent; (2) the five other lines in one row; (3) **Subject** — the
  sentence, the file and whether it matches, its digest, the claim, the
  vocabulary; (4) **Signed by**; (5) **Standing**, as timeline rows (root →
  each delegation → the signer, a broken link dashed red with the engine's
  reason), with an *In words* toggle that says the same chain as sentences;
  (6) the limit line. 3–5 are W-5's `associations`, as given.
- **Context** is not on Overview: a verdict is computed in one context,
  chosen under *More options* on Verify and Trust. W-8 gives contexts their own
  page, as communities.
- **Other pages.** Keys (table; import; send yours), Trust (roots table; trust
  a key with values, delegation depth, note), Sign (as the active identity;
  digest shown live; masked passphrase), Show (decode a statement or `.def`, or
  hash any file), Learn (the six `mofn run` pages).

### 5.2 Several personas (W-8, built 2026-11-23)

The sidebar switcher of §5.1 is the chooser; W-8 adds the two pages behind it
(`DL-0054`, mofn#180). Nothing in `spec/` changed, and DEC-004 and DEC-005 are
untouched.

- **Personas** (in *Wallet*, after Overview). Owned and known personas in one
  place, each with its identity key's fingerprint and the **controller kind it
  claims** — shown as `person · self-claimed`, because SPEC-0001 §3.2 makes it
  a claim and not evidence. The page carries SPEC-0001 §3.1's sentence, that
  two personas are unlinkable only if they share no key and no statement links
  them, which is why *+ New identity* makes a whole new identity key.
- **Tags received**, per persona: the statements held here whose subject is
  that persona's identity key. Each row expands into the same six-line verdict
  Verify draws, from the same renderer. This needed a statement whose subject
  is a **key** — `this = [1, kid]`, which SPEC-0002 §7.2 and `KIND_TARGETS[4]`
  already allow and TV-13 already vectors; the engine gained `make/check
  --subject-key` to reach it (wallet 0.11.0).
- **Communities** (in *Wallet*, after Trust). §5.1 deferred contexts to their
  own page "as communities", and this is it. **"Community" is this app's word
  for a SPEC-0004 context and the page says so**, because the app must not
  invent vocabulary the specification does not have. One card per context the
  active persona relies in, with its anchors and its members — and the members
  are **derived** from the anchors that persona accepted, since a context has
  no roster. The page says that too.
- **Verify is computed as the active persona.** `check --as` uses only that
  persona's anchors, the context list is that persona's, and switching persona
  clears a verdict computed as the other. A context is a scope in which **an
  owned persona** acts and relies (SPEC-0001 §6.3), and every evaluation is
  relative to exactly one (SPEC-0004 §4.1).
- **Where a persona *acts*** cannot be shown. A persona publishes that it acts
  in a context as a `self` or `speaks` statement (SPEC-0001 §6.3) and no `mofn`
  command writes one, so the page shows *relies* and marks *acts* as not
  recorded. Raised on #180 rather than dropped.

## 6. On disk

No database. A directory the user already has:

```
wallet/
  roots/        unsigned local decisions
  keys/         files, not a keychain
  domains/      one file per domain of discourse
  statements/   collected and made
```

An optional index may map a domain hash to a file. It is not a graph store.

### 6.1 Private keys

**Proposed, except where it restates a constraint this plan already has.**
Keys are files. There is no keychain product and no cloud custody. Those
two lines are not a new decision. The rest is a proposal for the CLI
engine. It closes no DEC-*.

- Private keys are files under `wallet/keys`. The directory is mode `0700`.
  Each private key file is mode `0600`.
- Each private key file is encrypted at rest. The mechanism is
  passphrase-based secret-key encryption. The candidates — OpenPGP S2K
  with AEAD, or one modern KDF plus AEAD — are surveyed in R-0002
  (PR 59), the private-key section. This plan does not pick one. The
  on-disk statement encoding is KSA-CBOR (`ADR-0004`).
- The engine prompts for the passphrase. The passphrase is not a
  command-line argument and it is not logged. Later, not this
  milestone: an OS keychain may store the passphrase. It does not store
  the key.
- The plaintext key exists only inside the engine, for one signature,
  and is then wiped. The CLI asks the engine. Callers do not hold the
  unlocked key.
- Hardware-backed non-exportable keys are out of scope for the CLI
  engine milestone. The private key would no longer be a file.

### 6.2 What OpenPGP already does here (#128)

**Proposed, 2026-11-05.** It reads §6.1 against OpenPGP (RFC 9580 and
GnuPG, as R-0002 §10 records them) and against wallet engine v0
(`prototype/wallet`, DL-0016). It borrows ideas only. It does not adopt the
OpenPGP packet format or generate a primitive, and it closes no DEC-*.
Whether ADR-0004 governs the key file as well as statements is not decided
here.

| OpenPGP | §6.1 / ARCH-0003 | engine v0 | this change |
|---|---|---|---|
| Secret key encrypted with a passphrase KDF (Argon2, S2K id 4) and AEAD (usage octet 253), RFC 9580 §3.7, §5.5.3 | "encrypted at rest", candidates in R-0002 §10.1 | **done.** Argon2id + libsodium SecretBox, files 0600 and directory 0700 (`engine/store.py`) | none |
| The AEAD's additional data is the public-key packet fields (§5.5.3), so secret material moved under another key fails to decrypt | not stated | **gap.** The box authenticates the seed but not whose seed it is. A `.key` file copied under another persona with the same passphrase opened, and the mismatch was caught only later, at the post-sign verify | **fixed.** `unlock` derives the kid from the opened seed and refuses a mismatch before any signing. Test: `test_key_file_swapped_between_personas` |
| `gpg-agent` `PKSIGN`: the caller passes a key and a hash and gets a signature back, never the secret key. The cache defaults to 600 s and is capped at 7200 s (R-0002 §10.2) | "callers do not hold the unlocked key" | **met in-process.** Unlocks for one operation, no cache, seed wiped in `signer.sign` (best effort in Python) | none yet: see rule 1 |
| Primary key certifies, subkeys sign; key flags limit each key; the primary can be kept offline (GnuPG exports subkeys with a stub in place of the secret primary) | ARCH-0003 §3.2: the identity key delegates operational keys by scoped delegation; `capabilities` play the role of key flags | **absent.** v0 has no delegation (`engine/reduce.py`); W-3 (#67) adds it | rules 2–3, after W-3 |

Rules proposed for the engine:

1. **No unlocked key in the UI process.** When the GUI (W-5, #69) lands,
   it asks the engine to sign, as `PKSIGN` does, and never receives the
   seed. Default: no passphrase cache. If one is added later, it has a hard
   maximum lifetime and the wallet shows it. A cache that only resets
   when used is the gpg-agent behaviour R-0002 §10.2 calls too long.
2. **Operational keys under an identity key.** Once W-3 can reduce a
   delegation, the engine can make a key whose authority comes from an
   ordinary ARCH-0003 §3.2 delegation by the persona's identity key, with
   a narrow scope and a short expiry. This adds no new object kind, and
   ARCH-0001 R-M-10 and ARCH-0003 W-03 already cover it. CI signs with
   the operational key.
3. **The identity key may be offline.** A persona stays `owned` when its
   identity `.key` file has been moved to offline media, as long as an
   operational key is still present. The wallet signs with the operational
   keys and says that the identity key is not present. Making or renewing
   a delegation needs the identity key back.

**Compromise is handled by expiry, not revocation.** A leaked operational key
is bounded by the scope and expiry its identity key gave it (ARCH-0003 §3.2,
ARCH-0001 R-O-02). **Declined by the owner, 2026-11-05: a revocation
certificate generated with every key** (OpenPGP's practice). R-0007 P5,
escrowed revocation, is a separate proposal and stays open; this decline does
not decide it.

## 7. Schedule

Fits PLAN-0003. Does not move D8 earlier than the floor.

| when | ships | owner | done when |
|---|---|---|---|
| by Oct 14 | one-page scenario for each §3 application, including the fail-authorization case | both | APP-0001 can name the two apps without saying "October" |
| by Oct 28 | engine contract: the §3 CLI commands, human verdict text; encoding still swappable | David | `check` on a fixture prints the six lines |
| Nov 11 (I3) | signature check inside reduction; tamper and unauthorized-key demos | David, Ndewedo | break a link; the verdict names which dimension failed |
| Nov 25 (I4) | archives domain through the same path; supply-chain mapping may land beside it | David | second domain, no new UI code |
| Dec 1–4 (I5) | the five views over that engine; package last | Ndewedo | CS Night can show both domains and the authorization fail |

Threshold subjects stay a cut, as APP-0001 already allows, unless the floor
is otherwise green. Packaging is last.

### 7.1 Schedule status, Nov 9, 2026

Verified at main `c84a0e7` (2026-11-09). This is a status reading of the dates
already in §7 and in PLAN-0001, PLAN-0002 and PLAN-0003. It does not move
those dates, and it accepts no DEC-*.

I3, the demo floor, is due 2026-11-11 — two days from this reading. The
one-hop CLI path works. Delegation, which the sponsor has required for the
floor, is not in the engine.

| item | due | owner | status | evidence |
|---|---|---|---|---|
| I1 / D1–D3: library and research reports | Oct 14 | both | done | library repo; `R-0004`, `R-0005`, `R-0006` |
| §7 one-page scenarios for each §3 application (W-2, #66, T-029a) | Oct 14 | the sponsor, both | behind | #66 is open; T-029a is still todo; APP-0001 still says "October" |
| GUI framework (DECISIONS-0001 item 28, T-029c) | Oct 14 | the sponsor confirms; Ndewedo proposes | done (late) | decided 2026-11-09: Python throughout, the Textual app (`mofn run`) is the UI; Tauri withdrawn; #69 rescoped into `mofn run` (`DL-0038`) |
| I2 / D4 encoding-neutral schema; D5 DEC-002 ADR | Oct 21 / Oct 28 | David, the sponsor | done | SPEC-0002; `ADR-0004` accepted 2026-10-25 |
| §7 engine contract: `check` prints the six-line verdict (W-1, #65) | Oct 28 | David | done | #122, #125; `prototype/wallet` |
| §7 signature check; tamper and unauthorized-key demos | Nov 11 | David, Ndewedo | done | `check.py` runs V1–V9, including the signature check, before `reduce`; `demo/slice.sh` cases ②, ③, ②′; #68 run of 2026-11-09 at `c84a0e7` was green |
| I3 / D6 / #31 / #67: delegation in the engine | Nov 11 | David (engine); the sponsor (rewrite #67 and #31) | behind | `reduce.py` last changed in `b7600fe` (2026-11-01) and is one hop only; #148's `test_delegation.py` uses a test-only walker; #67 still uses retired `may-speak` terms; BACKLOG T-041 and T-065 are todo |
| Issuer revocation (`ADR-0003` D5) | with the floor | David | not started | `check.py` hard-codes `revocations considered` to 0; #67 still says short expiry is the only revocation mechanism |
| W-6 / #127: menu, `--version`, `mofn run`, CI matrix | Nov 11 | David | done | #131 (`724bb4b`, 2026-11-06) |
| W-6 / #127: `release.yml`, downloads, README install | Nov 11 | Ndewedo | not started → **done, 2026-11-16** | at Nov 9: no tags; no `.github/workflows/release.yml`. Since: `release.yml`, APP-0005 *Install the wallet* and the README Install section (#169, DL-0043); pre-release [`wallet-v0.8.1`](https://github.com/m-of-n/mofn/releases/tag/wallet-v0.8.1) published 2026-11-16 |
| I4 / D7 mappings; §7 archives domain through the same path | Nov 25 | David; #66 the sponsor and Ndewedo | not started | I4 has not begun; #66 is still open. The Oct 14 scenario half of #66 is already behind |
| I5 / D8 five views and packaging; #69 GUI | Dec 1–4 | Ndewedo | not started | #69 unchanged since 2026-10-05 |
| #68 weekly demo slice | every Monday | Ndewedo | on track for the current cases | `weekly-slice.yml`; automated post on #68, 2026-11-09. Delegation and revocation cases wait on the engine |

David's last commit on this repo is `724bb4b` (2026-11-06, 10:25 AM PT). He
has no open pull requests.

**To recover before Nov 11:**

- **David:** put delegation in `reduce` (move E-1…E-4 off the test-only
  walker, T-065); keep sets of statements in the wallet for those paths;
  enforce issuer revocation (`ADR-0003` D5) instead of hard-coding 0.
- **Ndewedo (Chip):** add slice cases for delegation and revocation once the
  engine can run them; write `release.yml`, the downloads, and the README
  install section (#127).
- **the sponsor:** rewrite #67 and #31 for integer depth, `trust` / `about` /
  `may-delegate`, and issuer revocation. ~~Confirm or replace decision #28~~ —
  closed 2026-11-09 (`DL-0038`).

### 7.2 I3 closed, Nov 12, 2026 — proposed status, for the sponsor

Verified at main `d7f7f89` (2026-11-12). This is a **proposal**. It records
what I3 delivered and asks the sponsor to decide what happens to the rest. It
moves no date by itself, and it accepts no DEC-*.

**What the floor is.** "The demo floor" is the **I3 milestone** (Oct 29 –
Nov 11): D6, the minimum that must stand if everything later slips (PLAN-0001
§9, PLAN-0003). It is not an event. Its demo is to be *scripted, rehearsed and
recorded* (PROC-0004 §5). No live showing was planned for Nov 11 and none was
held. The one scheduled event is CS Night, Dec 4 (PLAN-0002).

**I3 ended with D6 partly met.** The one-hop path is done. Multi-hop
delegation, the part PLAN-0001 §9 names ("delegation chain reduces to a tag;
break a link; verifier explains it in English"), did not land.

| D6 item (PROC-0004 §5, PLAN-0001 §9) | status at Nov 12 | evidence |
|---|---|---|
| signature check inside reduction; tamper and unauthorized-key demos | **met** | `check.py` V1–V9 before `reduce`; `demo/slice.sh` ②, ③, ②′, green on #68 |
| verdict reports the dimensions separately (R-O-06) | **met** | six-line verdict, SPEC-0004 §10.4 |
| statement acceptance kept separate from reduction | **met** | `check.py` `_acceptance` separate from `reduce.evaluate` |
| runs from a clean clone with documented prerequisites | **met** | `weekly-slice.yml`: fresh checkout, new venv, no network, empty `HOME` |
| delegation chain reduces; break a link and name it | **not met** | `reduce.py` is one hop (last changed `b7600fe`, 2026-11-01); E-1…E-4 run on a test-only walker; #67 open |
| issuer revocation (`ADR-0003` D5) | **not met** | `revocations considered` hard-coded to 0 |
| name resolution, `Name` → `KeyId` via `NameCert` chains | **not met** | no `NameCert` in `prototype/wallet/engine/`; #143 open |
| *k*-of-*n* threshold subjects | **not met; already a permitted cut** | parsed, not reduced; APP-0001 §6, PLAN-0001 §12 risk 7 |
| demo scripted, rehearsed **and recorded** | **scripted only** | `demo/slice.sh` exists; no recording is in the repo or linked from #31 |

**Decisions owed by the sponsor.** Decisions 1 and 3 are the same questions
as risks 11 and 7 in PLAN-0001 §12. #156 merged §12 with them still marked
"At sign-off", so they are unanswered. Write the answers into §12 rather than
here, so there is one place. The date they were asked against has now
passed.

1. **Delegation and revocation.** Either:
   - **(a)** re-date them to I4 (Nov 25), with a named owner for W-3 (#67);
   - **(b)** cut multi-hop delegation from D6 and show it first at CS Night;
   - **(c)** cut it from the semester.

   *Recommended: (a).* PLAN-0002 §8.1's CS Night success case is "a
   delegation chain reduced, a broken link named". (b) leaves no slack before
   Dec 4, and (c) removes the demo's central claim. PLAN-0005's table still
   says delegation lands Nov 11, and needs the same update.
2. **Name resolution** (`NameCert` chains, #143). Re-date it with delegation,
   or record it as cut from D6.
3. **Thresholds.** Confirm the cut that APP-0001 already allows.
   *Since 2026-11-14* the engine reduces threshold anchors (T-043, DL-0042),
   so the cut is no longer forced; whether thresholds count toward D6 is
   still the sponsor's call. The table above is the Nov 12 reading and is
   not rewritten.
4. **The recording.** PROC-0004 §5 asks for a recorded demo. *Recommended:*
   Ndewedo records the one-hop slice now, and again once delegation lands.
5. **#31 and #67.** Rewrite them to match (1)–(4), or close #31 as partly met
   and open a successor for the remainder.

## 8. Fixes this plan expects in APP-0001

1. Delete "No GUI" or replace it with "no web UI, no server; graphic UI is in scope."
2. Name the two MD-1 applications; keep email as a scenario.
3. Point the build order at PLAN-0003's dates and owners.
4. Collapse the two sections both numbered 9.

Those edits are documentation. They do not accept DEC-002 or any other open decision.

## 9. Build and release

**Proposed, 2026-11-09**, except where it restates what is already in the repo
or in PLAN-0001 and PLAN-0002. It accepts no DEC-*. Decision #28 has closed
since (2026-11-09, `DL-0038`) and was amended (2026-11-16, `DL-0050`): a
PySide6 desktop window, with the Textual app as the CLI's UI.

**Current state**, verified 2026-11-09 at main `c84a0e7`. The only application
is the `mofn` Python CLI, run from a checkout (the command menu, `--version`,
and the `mofn run` guided screen). There are no releases, no tags, and no
`release.yml`. There is nothing to download.

**Since, 2026-11-15 (DL-0043).** `.github/workflows/release.yml` exists. On a
`wallet-vX.Y.Z` tag it checks the tag against `__version__` and
`CHANGELOG.md`, builds `prototype/wallet/mofn.spec` (one PyInstaller file) on
Ubuntu 22.04, macOS 15 (arm64) and Windows, runs `demo/slice.sh` against the
Linux and macOS builds, smoke-tests each build on a fresh runner with no
checkout and no Python packages (`--version`, the menu, a green `check` of
TV-4 against its golden, and `mofn run` opening Learn in a pty), and
publishes the **macOS and Linux** files as a pre-release with `SHA256SUMS`, a
build-provenance attestation (`actions/attest-build-provenance`, Sigstore,
keyless) and the changelog section as notes. A pull request that touches the
wallet runs everything but the publish. The download page is APP-0005
*Install the wallet*, on Pages.

**Release decisions, 2026-11-14** (#127 comment, Chip; the sponsor confirmed). None
accepts a DEC-*.

- **D1 packaging:** one PyInstaller `--onefile` build per OS. No zipapp, not
  even as a fallback: it cannot bundle PyNaCl's native extension. Running from
  a checkout stays the fallback.
- **D2 signing:** `SHA256SUMS` plus build provenance. No GPG or minisign key.
  An m-of-n statement over the release's own digest stays in #32, because it
  would depend on DEC-004 and DEC-005.
- **D3 Windows:** CI only. Built and smoke-tested, not published, for
  `wallet-v0.x`.
- **D4 first tag:** `wallet-v0.8.1`, the version this change sets. A tag runs
  the `release.yml` of the commit it names, and no earlier commit has one, so
  0.2.0–0.7.0 are not backfilled. The release changes the README that ships
  inside the build, so it takes a PATCH bump rather than reusing 0.7.0.
- **D5 download page:** APP-0005, not a section of this plan: a stranger
  looking for install steps should not land in a plan.

What is automated:

- `ci.yml` runs the wallet tests on Ubuntu, macOS and Windows for every pull
  request and every push to `main`, and checks the menu and version.
- `ci.yml` also runs the desktop app's tests on macOS (`pytest-qt`, headless):
  every page, and the app's verdict equal to the CLI's for the slice cases.
- `weekly-slice.yml` runs `demo/slice.sh` offline each Monday and posts the
  result on #68.
- `pages.yml` publishes the documentation site.
- `library-update.yml` bumps the library pin hourly.

**Targets.** macOS and Linux (PLAN-0002 M6, "wallet installs from Pages").
Windows is already in the CI matrix but is not a release target unless that
is decided.

**CLI packaging (proposed).** PLAN-0001 row 10 was a single-file Python zipapp,
not an installer; PLAN-0001 0.7.0 now says one PyInstaller build per OS. The proposal is that a `release.yml` workflow builds it on
a version tag (`wallet-vX.Y.Z`, as the wallet changelog already describes),
attaches it to a GitHub Release, and links it from Pages, with checksums.
Ndewedo owns this half of #127 (`release.yml`, the downloads, the README
install section). Signing of the release files is an open item.

The wallet's runtime dependencies are `pynacl==1.5.0`, `PyYAML==6.0.2` and
`textual==8.2.8` (`prototype/wallet/requirements.txt`; `pytest` is for tests
only). PyNaCl is a native extension. A zipapp cannot bundle it portably, so
an install still needs a Python (CI uses 3.12) and at least `pip install
pynacl`, or a per-OS build that includes the wheel. How to handle that is an
open question; BACKLOG W-6 already asks for one self-contained build per OS.

**GUI.** Decided 2026-11-09 (decision #28, `DL-0038`), amended 2026-11-16
(`DL-0050`, W-7 #179): **a PySide6 desktop window** at `prototype/wallet-app/`,
and `mofn run` (Textual) as the CLI's UI. Python throughout; Tauri and SwiftUI
are not built. The window is a macOS arm64 `.app` from
`prototype/wallet-app/mofn-wallet.spec`, built by `release.yml` on the same
`wallet-v*` tag as the CLI, at the engine's version: one tag, one
`SHA256SUMS`, one changelog (decided 2026-11-17 instead of a separate
`wallet-app-v*` tag). It is **not signed with an Apple Developer ID nor
notarized**; APP-0005 gives the one-time Gatekeeper step. A fresh macOS runner
unzips it and runs `--self-test` (the engine end to end, then every page built
offscreen) before anything is published.

| output | platform | built by | status |
|---|---|---|---|
| CLI, including `mofn run` — one PyInstaller build per OS (#127 §6; zipapp cannot load PyNaCl) | macOS arm64, Linux x86-64 (Windows x86-64 built and tested, not published) | `release.yml` on a `wallet-v*` tag; Ndewedo, #127 | published: [`wallet-v0.8.1`](https://github.com/m-of-n/mofn/releases/tag/wallet-v0.8.1), 2026-11-16 |
| desktop wallet — `m-of-n Wallet.app`, zipped (`mofn-wallet-X.Y.Z-macos-arm64.zip`) | macOS arm64 | `release.yml` on a `wallet-v*` tag; Ndewedo, W-7 #179 | built from 0.10.0; first published with `wallet-v0.10.0` |
| documentation site | Pages | `pages.yml` | in place |
| weekly slice report | posted on #68 | `weekly-slice.yml` each Monday | in place |

**Released, 2026-11-16.** `wallet-v0.8.1` on `98a89b0` (#169): the tag run of
`release.yml` passed, and the pre-release holds `mofn-0.8.1-linux-x86_64`,
`mofn-0.8.1-macos-arm64` and `SHA256SUMS`, each file with a build-provenance
attestation. The Linux file was smoke-tested on a fresh runner in that run;
the macOS file was also downloaded and checked by hand on a Mac with no
checkout (DL-0043).

**Open items.** The self-attested release (an m-of-n statement over its own
digest) is #32 and waits on DEC-004 and DEC-005.

## What changed in v0.6.0 — 2026-11-17

- §4: two UIs over one engine — the PySide6 desktop window (W-7 #179) and
  `mofn run` — after `DECISIONS-0001` item 28's amendment (`DL-0050`).
- §5.1 added: the desktop window's layout, as decided from the W-7 mockups.
- §9: the GUI paragraph, the outputs table (the `.app` on the `wallet-v*`
  tag) and `ci.yml`'s app job.

## What changed in v0.5.1 — 2026-11-16

- §7.1 and §9: the first pre-release, `wallet-v0.8.1`, is published; the W-6
  release row is done. The only open release item left is #32.

## What changed in v0.5.0 — 2026-11-16

- §9: `release.yml` exists (DL-0043): what it builds, how each build is
  tested, and where to download it (APP-0005). The release decisions D1–D5
  from #127 are recorded: PyInstaller per OS, `SHA256SUMS` plus build
  provenance, Windows CI only, first tag `wallet-v0.8.1`, APP-0005 as the
  download page. Signing and Windows leave the open items. The §7.1 W-6
  release row is marked in review, keeping its Nov 9 evidence. §7.2 is a
  dated status and is unchanged.

## What changed in v0.4.2 — 2026-11-14

- §7.2 decision 3: a dated note that threshold anchors now reduce in the
  engine (T-043, DL-0042). The Nov 12 table is a snapshot and is unchanged.

## What changed in v0.4.0 — 2026-11-12

- §7.2: I3 close-out status at main `d7f7f89`, proposed for the sponsor. It
  states that the floor is a milestone, not an event, and lists D6 item by
  item (met / not met). It names the decisions owed, and points them at
  PLAN-0001 §12. No date in §7 is changed (DL-0037).

## What changed in v0.3.0 — 2026-11-09

- §7.1: schedule status as of main `c84a0e7`, with evidence and a recover
  list. No dates in §7 are changed.
- §9: build and release — what CI does today, the proposed zipapp release,
  and the open items. Decision #28 is listed as open, not accepted.
