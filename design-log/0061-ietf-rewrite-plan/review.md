---
schema: "design-log/v1"
id: DL-0061
part: review
date: "2026-12-14"
---

# DL-0061 — review

**Not yet reviewed by a human.** Everything in PLAN-0006 is proposed.

## Choices the agent made

1. **Adopted the outline's mapping** and recorded seven differences
   (PLAN-0006 §2.2) instead of overriding it. The largest is that no page takes
   import profiles (R-I-01..R-I-06).
2. **Did not edit SPEC-0002 §6.5.** The RFC 9964 mismatch is documented only. A
   further mismatch (a COSE signature is over the `Sig_structure` of RFC 9052
   §4.4, not the KSA bytes) was found while checking and is recorded with it.
3. **Did not create `spec/ksa/`** or change the tooling that reads `spec/*.md`;
   the skeleton PR owns both, after #204.
4. **Left the ADR-acceptance question open.** The repo records no "lead", and
   ADR-0003..0009 rest on a delegation that is recorded as relayed.
5. **Added the README paragraph without a holder.** No copyright line.

## Rejected

- An earlier draft of the mapping used placeholder section names. The steering
  message replaced them with the outline's page ids.
- Marking old documents `superseded` now. Rejected: the sponsor retires them, and
  code cites them until a crosswalk exists.
