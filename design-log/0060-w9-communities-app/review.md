---
schema: "design-log/v1"
id: DL-0060
part: review
date: "2026-11-29"
---

# DL-0060 — review

**Human decisions:** rename W-8's page *Contexts* (*rejected:* one page
with two sections, which would leave the word in both senses; and renaming
the spec term, which would reopen `ADR-0009`). Build all four flows.

**Not yet reviewed:** the code. The choices below are the agent's own.

## Choices the agent made

1. **`check` reads membership from the wallet's held statements**, not
   only from what is handed over. §5.4 defines membership over "the
   statement set", and a wallet's holdings are part of the set it
   evaluates. Only membership statements, steward appointments and
   revocations are read from the wallet. Trusts and attestations still come
   only from what is handed over, so no existing verdict changes.
   *Rejected:* making the user hand over every enrollment and acceptance
   (seven files for a three-member community). Also rejected: reading every
   held statement, which would change delegation verdicts that today depend
   on what was handed.
2. **Each community defines its own membership type.** `community create`
   publishes a `communities` v1 definition whose definer is the community
   key, in DV-6's shape, and signs its `define`. *Rejected:* one shared
   vocabulary shipped with the app. Its definer would be a key nobody holds,
   and `ARCH-0002` P1 (accepted by `ADR-0001`) is that types are
   key-relative.
3. **"Delegate as the community" is co-signing.** The page lists the trusts
   members have signed, grouped by target and terms, and *Co-sign* signs one
   with identical terms. No new command is needed: it is `mofn delegate`,
   and the engine decides whether *k* agree. *Rejected:* a "propose / approve"
   object. Nothing in the spec has one, and the app must not invent one.
4. **The page acts as the active identity**, as Sign does. A community, a
   steward and a member are different personas, so the user switches
   identity in the sidebar. A help line says what the active identity can do.
5. **Steward appointments default to 90 days, enrollments and acceptances to
   30** (`SPEC-0004` §11.9 says a wallet SHOULD default to 30 for membership).

## Owed

- ~~Code review.~~ Done: #201 approved by davidhsiaotw and merged
  2026-12-01 (`9ca5cdc`).
- ~~#181's acceptance boxes.~~ All five ticked on 2026-12-01, each with its
  evidence on the issue. Box 3 (below *k*, the missing members are named)
  held but no test asserted it. `test_one_member_is_not_enough_in_app_and_cli`
  now asserts it.
