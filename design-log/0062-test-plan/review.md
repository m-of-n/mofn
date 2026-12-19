---
schema: "design-log/v1"
id: DL-0062
part: review
date: "2026-12-17"
---

# DL-0062 — review

**Human decisions:** first, documentation only; wiki pages and library
coverage were left out (PLAN-0007 §7). Then, in the same PR, coverage in CI
with a badge, subprocess coverage, and the `unlock.py` tests.

**Not yet reviewed:** the document text and the numbers.

## Choices the agent made

1. **`PLAN-0007`, not a new `TEST-` kind.** *Rejected:* a `TEST-0001` id,
   which `bin/validate-archdoc` does not accept, and widening the validator
   for one file. *Rejected:* `PLAN-0006`, which `bin/new-doc` would pick, but
   which mofn#208 already holds.
2. **One plan for both repositories.** The library is a submodule and its
   suites run in its own CI. *Rejected:* a second document in `library/`,
   which would be written inside the submodule checkout (`CLAUDE.md`
   forbids it) and would drift from this one.
3. **Coverage is reported with its blind spots.** `cli.py` shows 61% because
   CLI tests run `mofn` in a subprocess. *Rejected:* quoting only the 85%
   total, and rejected: configuring subprocess coverage to raise the number
   in a documentation-only change.
4. **Each test is tied to its oracle** (vector, SPEC-0004 table, golden, or
   the CLI for the app), because the test's claim to correctness comes from
   the spec, not from the code's current output.
5. **`prototype/` stays where it is.** The human asked whether to move it to
   `src/`. The agent advised against it. `CLAUDE.md` keeps `src/` empty so no
   code decides DEC-004 or DEC-005 by accident, and `prototype/` is declared
   throwaway. Moving it would claim the wallet's tag language and envelope
   choices are the product's. That needs an ADR and an ARCH-0001 change, not
   a `git mv`.
6. **Subprocess coverage, not fewer subprocesses.** *Rejected:* rewriting
   the CLI tests to call `cli.main()` in-process. That would raise the number
   by testing something other than what a user runs: `mofn` as a program,
   with its own `sys.path`, stdin and exit code.
7. **Badges from the Pages site.** *Rejected:* a third-party coverage
   service (Codecov, Coveralls), which needs an account, a token and sends
   the code's line data off GitHub. *Rejected:* committing a badge file from
   CI, which needs a write token and adds a commit per push. The site already
   deploys on every push to `main`, so the report and `badge.json` ride
   along.
8. **No `fail_under`.** *Rejected:* a threshold now. The numbers have one
   day of history, and a threshold set on that is a guess that will either
   never fire or fire on noise.
9. **Coverage on one OS per suite.** Windows and macOS keep the plain
   wallet run. *Rejected:* three wallet numbers that differ only by
   platform-specific branches.
10. **`unlock.py` tested with `getpass` replaced.** The CLI tests always
    use `--passphrase-stdin`, so the prompt paths were never reached.
    *Rejected:* driving a real TTY (`pexpect`), a new dependency for six
    lines.
