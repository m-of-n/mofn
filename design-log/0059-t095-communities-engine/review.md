---
schema: "design-log/v1"
id: DL-0059
part: review
date: "2026-11-29"
---

# DL-0059 — review

**Human decision:** `ADR-0009` is accepted without the sponsor's written
acceptance, because `ndewedo-newbury` and `davidhsiaotw` are code owners
(recorded in `DL-0053` review.md). The agent's route in `DL-0053`, `proposed`
until the sponsor accepts, was overruled.

**Not yet reviewed:** the code and the vectors. The choices below are the
agent's own, for the reviewer.

## Choices the agent made

1. **A steward's attestation about itself is both its enrollment and its
   acceptance.** §5.4's two conditions, read literally, are met by one
   statement when the speaker is a steward and the target is itself. The
   agent added this as a sentence in `SPEC-0004` §5.4 (0.8.1, PATCH) rather
   than leave it implicit, because G-5 depends on it. *Rejected:* requiring
   two distinct statements. Nothing in the spec asks for that, and it would
   make the steward sign the same claim twice. TV-57 and TV-58 are kept,
   which is harmless.
2. **A key with neither half is not named.** Only keys with one half get
   `not-a-member`. A key that attested and has no membership statement at
   all is ignored, as Dave is for TV-11 in E-17. *Rejected:* naming every
   attester. §5.4 says "such a key", meaning one with one half.
3. **The co-issued edge needs the set's own `may-delegate`** (§6.3 item 3
   against the set state). So TV-63, with no `may-delegate`, follows no edge,
   and TV-64 carries depth 2. Under depth 1, TV-67's onward depth 1 would be
   widening (item 6), and that is a different failure from the one G-8 is
   meant to show.
4. **G-9 attestations are Bob and Dave, not Alice and Bob.** Alice is TV-5's
   one-key anchor, so her own attestation covers alone and the set is never
   needed. The proposal's §8 G-9 used P1 and P2. *Rejected:* that fixture,
   which tests nothing about the hop.
5. **N-15 and N-16 are separate vectors.** The proposal listed one N-15 for
   two cases. A vector is one envelope, so `ADR-0009`'s acceptance test now
   names both.
6. **Revocation is read for membership only.** Paths and thresholds still
   do not read revocation (short validity, `SPEC-0004` §11.3), as before.
   §5.4's "leaving" needs it, so `communities.py` applies it to enrollments
   and acceptances. *Rejected:* adding path revocation in the same change.
   It is `DL-0057` step 7(a), a separate issue.
7. **`check.run` reads membership from the wallet's definitions**
   (`wallet_definitions`), not from `--def`. `--def` is the vocabulary of the
   claim being checked. *Rejected:* a second `--def`. The app and the CLI
   both open the wallet, so the wallet is where DV-6 lives.
8. **The verdict says "N of M members of community X".** The count excludes
   non-members, so G-3 reads "2 of 2". Labels replace `key:…` in the
   engine's details where the wallet has them.

## Owed

- Review of the code and of choices 1–8.
- The W-9 app: community operations (create, appoint a steward, enroll,
  accept, leave), the community anchor, delegation as a community, and
  Verify rows for G-1…G-9.
