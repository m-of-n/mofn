---
schema: "design-log/v1"
id: DL-0062
part: question
title: "PLAN-0007: one test plan for every harness in mofn and library, with measured coverage"
date: "2026-12-17"
model: "claude-opus-5-5"
human: ndewedo-newbury
outcome: "PLAN-0007 0.1.0 (draft, mofn#210), 0.2.0; bin/coverage; coverage in ci.yml and on the site; test_unlock.py; no engine or spec change"
status: open
---

# DL-0062 — question

The human asked whether `mofn` and `library` meet two course criteria: a
GitHub repository (code, issues, PRs, README, wiki), and *"test documentation
and automated test harness — show all your automated test harnesses and the
percentage of test code coverage achieved."*

The agent's audit found: the harnesses exist and run in CI, but there is no
document that lists them, and coverage is measured nowhere. It proposed four
steps: coverage in CI, a test-plan document, wiki pages, and more library
coverage. **Human: "just complete test documentation."**

The human also asked whether `prototype/` should move into `src/`.

Context the agent read:
- `.github/workflows/ci.yml`, `release.yml`; `library/.github/workflows/ci.yml`;
- every test module's docstring in `prototype/wallet/tests`,
  `prototype/wallet-app/tests`, `prototype/statements/test_decode.py`,
  `library/bin/test_*.py`; `demo/slice.sh`;
- `bin/validate-archdoc` (the id kinds it accepts), `bin/new-doc`;
- branch protection on both repos (`gh api`).

The agent ran every suite under coverage.py at `origin/main` 82b920b and
`library` e93e4cd.

**Second request, same PR.** The agent explained why coverage is not 100%
and what an automated test harness is, and offered: coverage in CI with a
README badge, subprocess coverage for the CLI, and tests for
`engine/unlock.py` (39%). **Human: "yes and the optional step".**
