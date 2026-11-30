---
schema: "archdoc/v1"
id: ADR-0009
title: "Communities in KSA: a steward enrolls, the member accepts, and a trust or anchor counts k of a community's members"
short_title: "ADR-0009 communities"
description: "Gives ARCH-0001's Group principal a form, the community: a key whose members are derived from a steward's enrollment and the member's own acceptance. Registers SPEC-0003 base kind 13 (member), the community field of SPEC-0002's threshold form, and SPEC-0004 reason code not-a-member, and answers SPEC-0004 §6.4's open questions."
type: decision
category: security
status: accepted
version: "1.0.0"
version_policy: "semver; an accepted ADR changes only by superseding it"
date: "2026-11-29"
updated: "2026-11-29"
decision_makers:
  - role: student
    id: ndewedo-newbury
    authority: >
      Decision maker on ARCH-0001 (delegated by the sponsor, October 2026;
      DL-0021) and a code owner of every path (.github/CODEOWNERS). Accepted
      2026-11-29, stating that written sponsor acceptance is not required:
      ndewedo-newbury and davidhsiaotw are code owners (DL-0053).
reviewers: []
needs_review: false
reviewed: false
canonical_path: spec/ADR-0009-communities.md
defers_to: ARCH-0001
decides: []
supersedes: []
---

# ADR-0009 — Communities in KSA

**Status: accepted 2026-11-29** by `ndewedo-newbury`. They stated that written
acceptance by the sponsor is not required, because they and `davidhsiaotw` are
the code owners. davidhsiaotw approved the fold (mofn#196). This overrides the
`proposed` status given below, which records the first route taken.

The decisions below were made by `ndewedo-newbury`, a decision maker on
`ARCH-0001`, in review of `ARCH-0001-PROPOSAL-v0.4.0` (proposed.2), which they
accepted as a whole on 2026-11-26 (`DL-0053` `review.md`, "Acceptance"). The
agent drafted the text.

It is It was first written `proposed` rather than `accepted` because of `DL-0057`. The sponsor
reopened `ADR-0002` on 2026-11-25 and objected that the project settles
questions one ADR at a time. `DL-0057` §9 step 0 proposes that no ADR be
accepted, except by the sponsor in writing, until one definitions document
exists. The decision maker chose on 2026-11-29 to respect that. This ADR is
therefore written as a proposal, and the text was folded into `ARCH-0001`
0.4.0 and the SPECs as drafts, with its registry entries provisional. `SPEC-0002`
§12 and `SPEC-0003` §12 add an entry only "by a revision of this specification
accepted through an ADR". With this acceptance, `ARCH-0001` 0.4.1, `SPEC-0002`
0.12.1, `SPEC-0003` 0.4.1 and `SPEC-0004` 0.8.1 register them.

No `DEC-*` is decided here. `ARCH-0001` §5.5 recorded `Group` as a gap with no
consumer, and W-9 (mofn#181) is the consumer.

## Context

`ARCH-0001` §4.1 has listed `Group` as a `Principal` since v0.1.0, with no form
(§5.5). W-9 asks for an enrollment protocol: a persona joins a group, and the
group delegates as a *k*-of-*n* threshold, with the missing members named when
it falls short. `SPEC-0004` §6.4 left five questions open (`DL-0042`), and
T-095, threshold hops in the engine, waits on them.

"Group" already means three other things in this repository: a label bound
twice (`SPEC-0004` §5.3.3, `ADR-0008`), a panel (`GLOSSARY-0001`), and the
unspecified principal (`DL-0057` §5). The decision maker chose a separate word,
**community**, for the form decided here. `Group` stays the name of the
`ARCH-0001` principal, and a community is its form.

## Decision

1. **A community is a key `C`.** Its members at an evaluation time are derived
   from signed statements valid at that time. No statement lists them.
   *Rejected:* a roster, a threshold trust statement by `C` that lists the
   members and is reissued on every change (the agent's first design). A
   change of membership would need `C`'s key each time, and a member would be
   counted without consent.
2. **A steward enrolls; the member accepts; membership needs both.** The
   steward is a key that `C` trusts about membership of `C`, with no
   `may-delegate`. The enrollment is the steward's `attestation` about
   `[1, P]` with a value of base kind `member` equal to `C`. The acceptance is
   `P`'s own attestation of the same value. Either may be signed first.
   Revoking or letting either expire ends membership.
   *Rejected:* membership without acceptance, under which leaving could take
   effect only by expiry. Also rejected: an acceptance that targets the
   enrollment's digest. Every renewal by the steward would need a new
   acceptance. Also rejected: requiring that enrollment precede acceptance,
   which adds nothing to consent.
3. **Membership is a value of a new base kind, `member` (code 13).** The
   value is a kid: *the target is a member of that key's community*. The
   engine recognises the base kind, so no community-specific type is needed.
   Membership is a value with a range, and that is what lets `C` scope a
   steward to one community. The argument does not rest on `ARCH-0002` P6,
   which is reopened.
   *Rejected:* new statement kinds `enroll` and `accept`. Statement kinds are
   KSA core, and the base kind does the same work.
4. **A trust or anchor names a community by a `community` field, in place of
   `trusts` in the threshold form.** `threshold` is required with it, so a
   1-of-*n* trust to a community is written `threshold: 1`, never by
   omission.
   *Rejected:* a new target type 8 `[8, C]`. It would be a target valid only
   in the threshold form, while the anchor already names the community in a
   field. Also rejected: a trust to a community with no threshold, meaning
   each member. That would be a second spelling of a trust to a name.
5. **Stewardship gives the right to enroll and nothing else.** A steward
   counts toward a threshold only as a member, by enrolling itself, and the
   verdict shows the self-enrollment. One steward per community is what W-9
   builds; several are not forbidden and not specified.
6. **`SPEC-0004` §6.4's five questions are answered.**
   - (1) A member counts only through its own statement, with zero hops.
   - (2) Rotation-linked members count once, and a successor does not stand
     in for its predecessor.
   - (3) `trusts` MUST NOT repeat a kid (V8, N-14).
   - (4) A threshold produces a **set state**. From it, an ask is covered when
     *k* members attest, and a **co-issued edge** is followed when *k* members
     each trust one key on identical terms, with no nesting.
   - (5) Only `attestation` counts.

   *Rejected:* the wider readings of (1) and (2). Each member could delegate
   its vote, or a successor could inherit membership. Both hide who actually
   counted, which `R-O-08` requires the verdict to name.
7. **Bounds:** at most 256 members are derived for one community, and above
   that the result is `work-bound`. The app defaults to 30-day membership
   validity.

**Not decided here.**
- A community content key (Part B) is deferred to mofn#197.
- These are out of scope:
  - shared signing keys (option B, rejected);
  - threshold signatures such as FROST (option C, deferred until a vetted
    library is in use);
  - steward thresholds;
  - nested communities;
  - a panel form for communities.

## Consequences

- `ARCH-0001` 0.4.0:
  - §4.1 gains `Group`'s form;
  - §5.1 gains R-M-13 to R-M-16, and §5.3 gains R-O-07 and R-O-08;
  - §5.5's `Group` row and `DEC-002`'s owed `trusts: [A, A]` item are closed
    in the specification.
- `SPEC-0002` 0.12.0: §8.6 gains the `community` field, and V8 gains its rules
  and distinct `trusts`.
- `SPEC-0003` 0.4.0: base kind 13 `member`, provisional, in §6.5.
- `SPEC-0004` 0.8.0:
  - §4.2 gains the anchor form;
  - §5.4 defines membership;
  - §6.1 and §6.4 define the set state;
  - §10.4 and §11.9 are updated;
  - reason code `not-a-member` is added, provisional.
- No existing statement's bytes change, and no published vector changes its
  result. A statement with `trusts: [A, A]`, which no vector uses, is now
  rejected at V8.
- The engine work is T-095 plus membership. The vectors are generated from the
  engine, never written by hand, and arrive with it.

## Acceptance test

These vectors are generated from the engine after T-095. They are defined in
`ARCH-0001-PROPOSAL-v0.4.0` §8, with `group` read as `community`:
- G-1 to G-9;
- N-14 (`trusts: [A, A]`, rejected at V8);
- N-15 (`trusts` together with `community`) and N-16 (`community` without
  `threshold`), each rejected at V8.

`mofn check --format json` and the W-7 app give the same verdict for each.

**Met 2026-11-29 by wallet 0.12.0** (`DL-0059`, T-095):
- `tests/test_communities.py` passes G-1…G-9 through the engine and again
  through `check.run`, which is the path `mofn check` and the app take.
- `tests/test_vectors.py` rejects N-14, N-15 and N-16 at V8.

The W-9 app's own rows for these cases come with the app work.
