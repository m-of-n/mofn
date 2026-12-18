---
schema: "design-log/v1"
id: DL-0062
part: review
date: "2026-12-17"
---

# DL-0062 — review

**Human decision:** documentation only. *Rejected (for this change):* adding
coverage to CI, wiki pages, raising library coverage. They are listed as
gaps in PLAN-0007 §7, not done.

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
