---
schema: "archdoc/v1"
id: PLAN-0007
title: "Test plan — harnesses, how to run them, and measured coverage"
short_title: "Test plan"
description: "Every automated test harness in mofn and library, what each one checks, how to run it, what CI enforces, and the line coverage measured on 2026-12-17. Draft. Does not accept a DEC-*."
type: plan
category: process
status: draft
version: "0.2.0"
version_policy: "semver; PATCH = editorial or re-measured numbers; MINOR = a harness added or removed"
date: "2026-12-17"
updated: "2026-12-17"
decision_makers: []
reviewers: []
needs_review: true
reviewed: false
canonical_path: project/PLAN-0007-test-plan.md
companion:
  - spec/vectors/README.md
  - prototype/wallet/README.md
  - prototype/wallet-app/README.md
  - project/PLAN-0004-application-plan.md
defers_to: ARCH-0001
---

# PLAN-0007 — Test plan

**Status: draft. Nothing here is accepted.** This file describes the tests
that exist. It decides nothing about DEC-004 or DEC-005, and no test may
decide them either (`CLAUDE.md`, `src/` is empty for that reason).

## 1. What is tested, and against what

The project has three kinds of thing to test, and each has its own oracle:

| What | Oracle (what "correct" means) | Harness |
|---|---|---|
| **The specification's wire format and verdicts** | the published vectors, `spec/vectors/ksa-core/` (SPEC-0002 Appendix A), and the evaluation tables in SPEC-0004 (E-1…E-25, R-1…R-10, G-1…G-9) | `prototype/wallet/tests` |
| **The wallet as a user runs it** (CLI, terminal app, desktop app) | golden verdicts in `prototype/wallet/fixtures/golden/`; for the desktop app, *the CLI's own answer, run in its own process* | `prototype/wallet/tests`, `prototype/wallet-app/tests`, `demo/slice.sh` |
| **The documents and the library** | the `archdoc/v1` contract; library record schema, locators, FX-1 extraction rules | `bin/validate-archdoc`, `library/bin/validate`, `library/bin/test_*.py` |

The vectors are the interop contract. A test that disagrees with a vector is
wrong unless an ADR or SPEC change says the vector is. The wallet keeps copies
of the vectors as fixtures, and `test_fixtures.py` fails if they drift from
`spec/vectors/` (they are never edited by hand).

## 2. Harness inventory

### 2.1 `prototype/wallet/tests` — engine, codecs, CLI, terminal app

pytest; `pytest.ini` sets `testpaths = tests`. **635 tests.** Shared data in `conftest.py`: the vectors, the fixture
directory, and `run_mofn()`, which runs the CLI in a subprocess.

| File | Tests | Checks | Spec |
|---|---:|---|---|
| `test_vectors.py` | 156 | every positive vector verifies; every negative vector is invalid **at the stated step** | SPEC-0002 App. A |
| `test_review_yaml.py` | 120 | the human-review codec: round trip, and every malformed input rejected | SPEC-0002 §11 |
| `test_cli.py` | 54 | one wallet per role, only handed-over files move; `check` equals the goldens under both codecs | mofn#65 |
| `test_ksa_cbor.py` | 52 | the validating decoder accepts exactly KSA-CBOR, rejects without repair | SPEC-0002 §4.3, ADR-0004 |
| `test_communities.py` | 33 | community evaluations G-1…G-9, membership, who enrolled whom | SPEC-0004 §5.4, §6.4; ADR-0009 |
| `test_delegation.py` | 25 | delegation evaluations E-1…E-7, E-20…E-25; the rendered sentence (DV-2/TV-13) | SPEC-0004 §6.3, App. A; ADR-0007 |
| `test_engine.py` | 24 | `check` at engine level over TV-1, TV-3, TV-4 | SPEC-0002 |
| `test_screens.py` | 21 | `mofn run`: every screen driven headless (Textual pilot) | mofn#127 |
| `test_key_subject.py` | 20 | `make` and `check` with a key as subject | SPEC-0002 §7.2; mofn#180 |
| `test_paths.py` | 20 | delegation paths: topic and range intersection, validity, depth, the failing hop named | SPEC-0004 §6 |
| `test_thresholds.py` | 19 | k-of-n anchors E-11…E-19 | SPEC-0004 §6.4 |
| `test_names.py` | 17 | SDSI name resolution R-1…R-10, E-8…E-10 | SPEC-0004 §5.3 |
| `test_associations.py` | 13 | `check --format json` attribute associations (who, topic, digest, standing) | mofn#69 |
| `test_archives.py` | 11 | the second domain (DV-5 `library-review` v2) through the same commands | APP-0003 |
| `test_lang.py` | 9 | `--lang` changes only vocabulary text, never a result or exit code | mofn#66 |
| `test_menu.py` | 9 | bare `mofn` menu, `--version`, the missing-dependency message | mofn#127 |
| `test_time.py` | 9 | KSA time forms | SPEC-0002 §4.4 |
| `test_unlock.py` | 16 | passphrase sources: in-process, first stdin line (CRLF, no newline, extra lines), terminal prompt and its confirmation; empty refused | #65-c2 A3 |
| `test_community_cli.py` | 6 | communities end to end through the CLI | mofn#181 |
| `test_fixtures.py` | 1 | fixtures are byte-identical copies of the published vectors | — |

### 2.2 `prototype/wallet-app/tests` — desktop wallet

pytest + pytest-qt, `qt_api = pyside6`, run headless with
`QT_QPA_PLATFORM=offscreen`. **81 tests.** Every test uses a throwaway
`QSettings`. The acceptance rule (mofn#179) is that **the app's verdict
equals the CLI's**, and the CLI is run in its own process to compare.

| File | Tests | Checks |
|---|---:|---|
| `test_ui.py` | 26 | every page opens; forms do what their command does; Verify shows the CLI's verdict and four attributes |
| `test_personas.py` | 18 | several personas in one wallet: separate keys, switching, received tags (mofn#180) |
| `test_core.py` | 14 | `mofn_app/core.py` without a window: app JSON == CLI JSON for the W-4 slice cases |
| `test_delegate.py` | 13 | Delegate form; passphrase never in argv, environment or status bar; chain display (#198) |
| `test_communities.py` | 10 | community flows; app == CLI (mofn#181) |

There is also `python mofn-wallet --self-test`, which release builds run on
a fresh runner (engine and window, offscreen).

### 2.3 `demo/slice.sh` — end to end

Three roles, one wallet each, under both codecs. The issuer's and key
holder's wallets are locked (`chmod 000`) before the relying party starts,
so a check cannot pass by reaching into them. Eight cases (②b, ②, ①, ③, ②′,
④, ⑤, ⑥: unknown key, no root, authorized, tampered, other key, chain,
expired chain, widened chain). Every `check` output is compared byte for
byte with the goldens, and every exit code with the expected one. With
`$MOFN_BIN` set it tests a built binary instead of the source
(`release.yml`).

### 2.4 `prototype/statements/test_decode.py` — rejecting-decoder spike

A script, not pytest: `python3 prototype/statements/test_decode.py`. It is
the evidence for mofn#73 (DL-0007): every non-canonical input is rejected,
the decoders read each byte once, and neither imports an encoder (checked in
a fresh interpreter). It is a spike. It is **not run in CI**, and its
fixtures were carried into `prototype/wallet/tests/test_ksa_cbor.py`, which
is.

### 2.5 `library/bin/test_*.py` — library tooling

Eleven dependency-free scripts, run as `python3 -I bin/test_X.py` from the
library root. **278 cases.** Each case is a regression: a bug that shipped
at least once (the docstrings name the issue).

| File | Cases | Guards |
|---|---:|---|
| `test_pdf_profile.py` | 52 | PDF profile of the FX-1 toolchain (library#69) |
| `test_yaml.py` | 45 | `bin/_yaml.py` reader |
| `test_record_yaml.py` | 36 | `bin/_record_yaml.py`, and agreement with `_yaml.py` |
| `test_fx1_skeleton.py` | 31 | quote-by-reference toolchain (library#86) |
| `test_assessment.py` | 26 | `check_assessment`, `reassess` flag (library#92) |
| `test_check_id_joins.py` | 25 | `check-id-joins --quote-join` scoping |
| `test_check_locators.py` | 17 | `check-locators` can fail |
| `test_render_w3c.py` | 17 | W3C rendering adapter |
| `test_check_pr_extraction.py` | 10 | the FX-1 gate (library#44, #73) |
| `test_id_collisions.py` | 10 | foreign/local requirement-id collisions (library#39) |
| `test_versions.py` | 9 | version/updated rules |

### 2.6 Document and repository checks

These are not unit tests, but they fail the build:

| Check | Enforces |
|---|---|
| `bin/validate-archdoc` | `archdoc/v1` front matter; known id kinds; `version` never bumped without `updated` (ARCH-0001 §9.5) |
| `bin/lib-sync --check` | the library submodule pin is intentional |
| `library/bin/validate` | records and topics against the record schema; dangling relations |
| `bin/build-site` (mkdocs `--strict`) | no broken links in the published docs |
| nav/manifest diff | tracked `mkdocs.nav.yml` and `PUBLISHING.md` match the generators |
| `dco` | every commit in a PR has `Signed-off-by` |
| library "no third-party documents" | no PDF, XLSX, EPUB or DOCX committed under `records/` |

## 3. Running the tests

From a clean clone (`git clone --recurse-submodules`), Python 3.12+:

```sh
python3 -m venv .venv && . .venv/bin/activate

# 2.1 wallet
pip install pytest -r prototype/wallet/requirements.txt
(cd prototype/wallet && pytest -q)

# 2.2 desktop wallet
pip install -r prototype/wallet-app/requirements-test.txt
(cd prototype/wallet-app && QT_QPA_PLATFORM=offscreen pytest -q)

# 2.3 end to end
bash demo/slice.sh

# 2.4 spike
python3 prototype/statements/test_decode.py

# 2.5 library
(cd library && for t in bin/test_*.py; do python3 -I "$t" || exit 1; done)

# coverage, with reports in coverage-report/ (§5)
pip install -r prototype/wallet/requirements-test.txt
bin/coverage wallet && bin/coverage app

# 2.6 documents
bin/validate-archdoc && bin/lib-sync --check && (cd library && bin/validate)
```

## 4. What CI runs

| Workflow | Job | Runs | Required |
|---|---|---|---|
| `mofn/.github/workflows/ci.yml` | `docs` | §2.6 | yes |
| | `wallet` (ubuntu, macos, windows) | §2.1 (under coverage on Ubuntu); `mofn --version`; §2.3 (not on Windows: NTFS ignores `chmod 000`) | no |
| | `wallet-app` (macos) | §2.2 and `--self-test`, under coverage | no |
| `mofn/.github/workflows/pages.yml` | `coverage` (wallet on Ubuntu, app on macOS) | `bin/coverage`; reports and badges published on the site | — |
| | `dco` | sign-off on every commit | yes |
| `mofn/.github/workflows/release.yml` | per OS | builds `mofn` and the app, runs §2.3 and `--self-test` against the **built** binaries | — |
| `library/.github/workflows/ci.yml` | `validate` | §2.5 (globbed, so a new suite runs with no edit); `bin/validate`; export and reindex; bibliography completeness; FX-1 gate | no — `library` main has no required checks |
| | `dco` | sign-off | no — `library` main has no required checks |

Only `docs` and `dco` are required checks on `mofn` (`library` has none), so a red `wallet` job
does not block a merge on its own. Reviewers are expected to look at it.

## 5. Coverage

### 5.1 How it is measured

`bin/coverage wallet` and `bin/coverage app` run a suite under coverage.py
and write an HTML report, `coverage.xml`, a badge and a summary table to
`coverage-report/<suite>/`. Each suite's `.coveragerc` says what is measured:

- **wallet:** `engine/`, `screens/`, `domains/` and `cli.py`. Most CLI tests
  run `mofn` in a subprocess (`conftest.run_mofn`), so `.coveragerc` sets
  `patch = subprocess` and the script sets `COVERAGE_FILE` to an absolute
  path. Without both, `cli.py` read 61% although every command is
  exercised.
- **app:** `mofn_app/`. The script runs pytest, then `mofn-wallet
  --self-test`, which is the only thing that reaches the launcher
  `mofn_app/main.py`.

Where the numbers are published:

- **Every PR and push:** the `wallet` (Ubuntu leg) and `wallet-app` jobs in
  `ci.yml` write the table to the job summary and keep the HTML report as a
  downloadable file of the run.
- **Every push to `main`:** `pages.yml` publishes the reports at
  <https://m-of-n.github.io/mofn/coverage/wallet/> and
  [`…/coverage/app/`](https://m-of-n.github.io/mofn/coverage/app/), and the
  README badges read `badge.json` from there.

Test files are not counted. No coverage threshold fails a build. §7 says
why.

### 5.2 Measured

Measured on **2026-12-17** with coverage.py 7.18 on macOS.

| Harness | Code measured | Statements | Missed | **Coverage** |
|---|---|---:|---:|---:|
| §2.1 wallet | `engine/` | 2,258 | 164 | **93%** |
| | `cli.py` | 524 | 32 | **94%** |
| | `screens/` | 937 | 109 | **88%** |
| | `domains/` | 29 | 3 | **90%** |
| | **wallet total** | 3,748 | 308 | **92%** |
| §2.2 desktop wallet | `mofn_app/`, with `--self-test` | 2,196 | 213 | **90%** |
| **Prototype code measured in CI** | | 5,944 | 521 | **91%** |
| §2.4 spike | `prototype/statements/` | 503 | 273 | 46% (undercounted, see below) |
| §2.5 library | `library/bin/*.py` | 2,270 | 1,042 | **54%** |
| **All measured** | | 8,717 | 1,836 | **79%** |

### 5.3 What is not covered, and why

- **Wallet, 308 lines:** mostly error paths that need a broken environment
  (an unreadable wallet, a corrupt key file) and terminal-UI branches in
  `screens/picker.py` (62%: moving through folders, cancelling). The
  lowest engine module is `engine/definition.py` at 84%.
- **App, 213 lines:** dialogs and error messages for failures the CLI
  already reports, and parts of the launcher that only a packaged build
  runs.
- **The spike is undercounted.** Its "no encoder imported" check runs in a
  fresh interpreter, which is not measured. It is a throwaway, and is not in
  CI (§2.4).
- **Library 54% counts only `.py` modules.** Tools with no extension
  (`bin/validate`, `bin/export`, `bin/reindex`) are not counted. They run on
  every record in CI, but no unit test checks them. The library suites test
  where a bug shipped, not every tool (§2.5).
- **Not measured at all:** `mofn/bin/*` (`validate-archdoc`, `lib-sync`,
  `manifest`, `build-site`, `wt`, `coverage`). They run in CI on every PR,
  but have no tests of their own.

Line coverage says a line ran, not that its result was checked. The oracle
for the wallet is the vectors and the SPEC-0004 tables (§1). Coverage only
shows which code those checks reach.

To reproduce the library figure:

```sh
pip install coverage==7.18.0
(cd library && for t in bin/test_*.py; do coverage run -a --source=bin "$t"; done \
   && coverage report --omit='bin/test_*')
```

## 6. Rules for adding a test

1. **A spec behaviour is tested against a vector or an evaluation table, not
   against the code's current output.** If a case is missing from
   `spec/vectors/`, add the vector first. A new vector or a vector change goes
   with a `design-log/` entry.
2. **The desktop app is tested against the CLI**, never against its own
   expected strings. The app must not reach a verdict the CLI does not.
3. **Negative cases are the point.** A decoder or check that accepts
   quietly is the failure we are guarding against. Every rejection test names
   the rule or step it exercises.
4. **A library tool test is a regression.** It names the issue that found
   the bug, as the existing ones do.
5. **No test may decide DEC-004 or DEC-005.** No tag language and no
   envelope appear in a test, a fixture or a golden.
6. **No generated cryptographic primitives.** Tests call PyNaCl and other
   vetted libraries. They never implement a primitive.

## 7. Known gaps

| Gap | Effect | Proposed |
|---|---|---|
| No coverage threshold | a drop is visible on the job summary and the badge, but nothing fails | add `fail_under` once the numbers have been stable for a few weeks. A threshold set today would be a guess |
| `wallet` and `wallet-app` are not required checks | a red engine can merge | make them required once Windows is stable |
| `mofn/bin/*` untested | a validator bug passes every PR silently | small fixture tests for `validate-archdoc` first, since it is the version gate |
| Library not in the coverage reports | its 54% is measured by hand (§5.3) | `bin/coverage library`, in the library repo's CI |
| Library extensionless tools unmeasured | `validate` is the main gate and has no unit tests | add unit tests for `validate` |
| Spike not in CI | none: its fixtures moved to `test_ksa_cbor.py` | keep it out; it is a throwaway |
