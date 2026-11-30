---
schema: "archdoc/v1"
id: SPEC-0002
title: "KSA Core — statements, data model, canonical encoding and cipher suites"
short_title: "KSA Core"
description: "The KSA statement: its data model, deterministic encoding, signed envelope, cipher suites, statement kinds, and the procedure for verifying one statement."
type: specification
category: security
status: draft
version: "0.12.1"
version_policy: "semver; MAJOR = any change to signed or hashed bytes; MINOR = additive registry entries or requirements; PATCH = editorial"
date: "2026-10-14"
updated: "2026-11-29"
decision_makers:
  - role: sponsor
    id: paul-lambert
  - role: student
    id: ndewedo-newbury
    authority: >
      Delegated by the sponsor on a Zoom call in October 2026 (date not
      recorded): ndewedo-newbury may decide any question in this project, on the same
      footing as the sponsor, and is accountable for what they decide.
      Relayed by david-hsiao on 2026-11-03; no written confirmation from the
      sponsor is recorded (DL-0021). Supersedes the 2026-10-25 delegation and
      its exclusion of ADR-0002. Acceptance still follows ARCH-0001 §9: a
      DEC-* is accepted only by an ADR.
  - role: student
    id: david-hsiao
    authority: >
      Delegated by the sponsor on a Zoom call in October 2026 (date not
      recorded): david-hsiao may decide any question in this project, on the same
      footing as the sponsor, and is accountable for what they decide.
      Relayed by david-hsiao on 2026-11-03; no written confirmation from the
      sponsor is recorded (DL-0021). Supersedes the 2026-10-25 delegation and
      its exclusion of ADR-0002. Acceptance still follows ARCH-0001 §9: a
      DEC-* is accepted only by an ADR.
reviewers: []
needs_review: true
reviewed: false
canonical_path: spec/SPEC-0002-ksa-core.md
companion:
  - spec/SPEC-0001-ksa-architecture.md
  - spec/SPEC-0003-ksa-definitions.md
  - spec/SPEC-0004-ksa-trust-evaluation.md
  - spec/ADR-0003-ksa-core-decisions.md
defers_to: ARCH-0001
related_rfcs: [RFC2119, RFC8174, RFC8032, RFC8610, RFC8949]
---

# KSA Core — statements, data model, canonical encoding and cipher suites

**Specification SPEC-0002 · version 0.9.0 · draft**

## Abstract

This document specifies the **KSA statement**: a signed assertion by one key
about one target. It defines the data model every statement is built from, a
single deterministic binary encoding, the envelope that carries a statement with
its signature, the cipher suites that fix the exact bytes signed, the registered
statement kinds, and the procedure a verifier follows to establish that one
statement is well-formed and was signed by the key it names. Whether a verified
statement should be *believed* is out of scope here; that is trust evaluation
(SPEC-0004).

## Status of this document

Draft for review in the m-of-n project. Design decisions are recorded in
ADR-0003, ADR-0004 (the encoding, DEC-002) and ADR-0005 (`kid`, DEC-003).
**0.2.0 (2026-10-25):** §6.1's digest row no longer covers `kid`s, which are
SHA-256 under every suite; §12.3 gains the key-encoding collision rule. No
signed or hashed bytes change. **0.3.0 (2026-11-01):** Appendix A gains the
threshold form (TV-9…11, N-7…10), a name binding (TV-12, TV-13, DV-2) and key
`dave`; every existing vector is byte-identical.
**0.4.0 (2026-11-01):** proposed by DL-0020 from what building W-1 (mofn#65)
found. §6.3 rejects a key outside the prime-order subgroup. §11.3 says which
YAML the human form is, how a target is spelled, and that text reading as bytes
has no human form; §11.1 notes that exception. No signed or hashed bytes
change, and every published vector keeps its result.
**0.4.1 (2026-11-03):** process. `ndewedo-newbury` is added to
`decision_makers`, at their instruction, and accepts 0.4.0 the same day
(DL-0020); nothing normative changes.
**0.5.0 (2026-11-03):** §6.1 says when a suite becomes immutable: once this
specification leaves `0.x`. Until then a suite's entry may be revised, as suite
1's verification rules were in 0.4.0. `decision_makers` records the sponsor's
October delegation (DL-0021). No signed or hashed bytes change.
**0.6.0 (2026-11-07):** target type 5, the locator, is **withdrawn** (§7.2;
mofn#144, DL-0030). A locator alone binds no digest, and ARCH-0001 R-M-07 and
R-M-11 require one. A statement whose target is `[5, …]` is now invalid at V7
(N-11). A locator for a subject is carried as an attribute (§7.2). No signed or
hashed bytes change and every published vector keeps its result, but a
statement that verified under 0.5.0 can now fail: this is permitted only
because the document is `0.x`.
**0.7.0 (2026-11-08):** Appendix A gains delegation vectors TV-14…20 and the
expected SPEC-0004 answers E-1…E-4 over them (mofn#136, DL-0031); every
existing vector is byte-identical.
**0.8.0 (2026-11-09):** Appendix A gains DV-3 `library-review` and TV-21…26,
the archives target of ARCH-0001 §2.3.2 (mofn#135, DL-0032): a description
target (TV-26) with a locator carried as an attribute, and evaluations
E-5…E-7. Every existing vector is byte-identical.
**0.9.0 (2026-11-12):** SDSI names (mofn#143, DL-0039, ADR-0008). §7.2
registers target type 7, the **name** `[7, kid, [+ label]]`: the issuer's
first label's second label, and so on (ARCH-0001 §3.1). It may be the `this` of
an `attestation`, which then binds a name to a name, and of a `trust`, which
then trusts whatever keys the name resolves to (§8.6). SPEC-0004 §5.3 says how a
name resolves. Appendix A gains DV-4 `naming`, TV-27…34, N-12 and N-13. Every
existing vector is byte-identical and keeps its result. Additive, so MINOR.
**0.9.1 (2026-11-13):** Appendix A gains TV-35, bob2's `key-publish`, so that
TV-8 links Bob to bob2 under SPEC-0004 §7.2 and names can be tested across a
rotation (SPEC-0004 R-8…R-10; T-040, DL-0040). No rule changes, and every
existing vector is byte-identical, so PATCH.
**0.10.0 (2026-11-15):** Appendix A gains DV-5 `library-review` v2 and
TV-38…44 (W-2b, mofn#66, DL-0046). DV-5 is the one archives vocabulary: its
type `record-review` (`reviewed` · `summarized` · `unverified`) replaces
DV-3's `reviewed` (`yes` · `partial` · `no`), and it keeps DV-3's `work`,
`title`, `locator` and digest-or-description template. TV-38 is Dave's
`key-publish`, so a wallet can know the definer. Evaluations E-20…E-22 repeat
E-5…E-7 under v2. DV-3 and TV-21…26 stay published, byte-identical, and keep
their results: v2 supersedes v1 by version, not by edit. Additive, so MINOR.

**0.10.1 (2026-11-16):** Appendix A gains TV-36, a threshold trust to any 2 of
{Bob, bob2, Dave}, and TV-37, bob2's attestation, for the threshold asks of
SPEC-0004 Appendix A (T-043, DL-0042). No rule changes, and every existing
vector is byte-identical, so PATCH.

**0.11.0 (2026-11-25):** delegation is a requirement (`PLAN-0002` §4.1.1).
Appendix A gains TV-45, a trust that has expired at the ask; TV-46, an anchor
that may delegate depth 2; and TV-47, a hop that passes depth 1 on. Evaluations
E-23 (an expired hop, `not-valid-at-time`), E-24 (a chain of two hops, yes) and
E-25 (the same chain without onward delegation, `depth`) complete E-1…E-4.
§8.6 names the threshold `k`, not `n`, as `ARCH-0001` §7 does; the rule is
unchanged. The vectors block is regenerated whole, which also drops a
duplicated threshold-evaluations table. Every existing vector is
byte-identical and keeps its result. Additive, so MINOR.

**0.12.0 (2026-11-29):** communities (mofn#181, `ADR-0009` proposed,
`DL-0053`). §8.6's threshold form gains `community` (key 5), a kid that takes
the place of `trusts` and requires `threshold` (`ARCH-0001` 0.4.0 §4.1,
R-M-16). V8 rejects a `trust` carrying both `trusts` and `community`, and one
whose `trusts` repeats a kid, which closes the item `ARCH-0001` §7 `DEC-002`
recorded as owed. Negative vectors N-14 and N-15 are generated with the
engine change (T-095), not written by hand. No existing vector's bytes or
result change. A statement with a repeated kid, which no vector uses, is now
invalid; this is numbered MINOR on the precedent of `SPEC-0003` 0.3.0. The
field key is provisional until `ADR-0009` is accepted.
**0.12.1 (2026-11-29):** `ADR-0009` is accepted, so field key 5, `community`, is
registered and no longer provisional. Appendix A gains the community vectors
(T-095, `DL-0059`): DV-6 `communities`, TV-48…TV-69 and the evaluations
G-1…G-9 (SPEC-0004 Appendix A), N-14, N-15 and N-16. Keys commons, steward,
mallory, erin and faythe are added. Every existing vector is byte-identical and
keeps its result. Additive vectors and no rule change, so PATCH.

Nothing in this draft is final until its version leaves `0.x`.

---

## Table of contents

1. Introduction · 2. Conventions and terminology · 3. Overview · 4. Data model
and canonical encoding · 5. The signed statement envelope · 6. Cipher suites ·
7. Statement structure · 8. Statement kinds · 9. Verifying one statement ·
10. Key store · 11. Human-review form · 12. Registries · 13. Security
considerations · 14. Privacy considerations · 15. References ·
Appendix A. Test vectors · Appendix B. CDDL

---

## 1. Introduction

KSA (Key-centric Semantic Attestations) is a protocol of **statements**: signed
messages in which a key says something about a target. Every exchange that
asserts or transfers trust — publishing a key, making a claim about an artifact,
delegating authority, reviewing, revoking — is a statement with one shared
structure.

This document fixes three things exactly, because everything else depends on
them:

- **the bytes that are signed**, so that any two conforming implementations
  produce and verify identical signatures;
- **the bytes that are hashed**, so that statements and definitions can be
  referenced by digest without ambiguity;
- **the order of verification**: a signature is checked over the bytes as
  received, before those bytes are decoded.

The meaning of the values inside a statement — what a type is, which values it
permits, how it renders for a person — is defined by **definitions** (SPEC-0003).
How statements combine into a decision is **trust evaluation** (SPEC-0004).

## 2. Conventions and terminology

The key words "MUST", "MUST NOT", "REQUIRED", "SHALL", "SHALL NOT", "SHOULD",
"SHOULD NOT", "RECOMMENDED", "NOT RECOMMENDED", "MAY", and "OPTIONAL" in this
document are to be interpreted as described in BCP 14 [RFC2119] [RFC8174] when,
and only when, they appear in all capitals, as shown here.

| term | meaning |
|---|---|
| **key** | a public key under a cipher suite: an opaque octet string whose layout the suite fixes |
| **kid** | key identifier: the 32-octet SHA-256 digest of the key's encoding (§4.5) |
| **persona** | a principal identified by a key (SPEC-0001 §3). On the wire a persona appears only as kids |
| **statement** | the signed object of §7: a kind, a suite, a speaker (`says`), a target (`this`), a validity window and a kind-specific body |
| **TBS** | "to be signed": the canonical encoding (§4) of a statement |
| **envelope** | the array that carries a TBS with its signature (§5) |
| **statement digest** | SHA-256 of the TBS (§6.3); how one statement refers to another |
| **definition** | a hash-identified document that defines types, templates and processes (SPEC-0003) |
| **DefinitionId** | SHA-256 of a definition body's canonical encoding (SPEC-0003 §4) |
| **verifier** | an implementation that performs the procedure of §9 |

Byte strings are written as lowercase hexadecimal. `‖` denotes concatenation.

## 3. Overview

```
            ┌────────────────────── envelope (§5) ───────────────────────┐
            │ suite │ says (kid) │ TBS (bytes, exactly as signed) │ sig │ ? pub │
            └────────────────────────────┬───────────────────────────────┘
                                         │ decoded only after the signature verifies
                                         ▼
                 statement (§7):  kind · suite · says · this · valid · body
```

A producer builds a statement, encodes it canonically (§4) to obtain the TBS,
signs `DS ‖ TBS` under its suite (§6), and transmits the envelope. A verifier
reads the envelope, resolves the key named by `says`, **verifies the signature
over the received TBS**, and only then decodes the TBS with a validating decoder
and checks its structure (§9).

Three properties follow:

1. **No canonicalisation during verification.** The verifier never re-encodes.
   It checks that the received bytes are already canonical (§4.3); if they are
   not, the statement is rejected — never repaired.
2. **Domain separation.** Every signature covers a label naming what is being
   signed (§6.4), so a signature over a statement cannot be presented as a
   signature over anything else.
3. **Content addressing.** A statement is referred to by the SHA-256 of its TBS;
   a definition by the SHA-256 of its body. Both are stable across transports.

## 4. Data model and canonical encoding

### 4.1 Data model

Every TBS and every definition body MUST consist only of the following values.

| type | rule |
|---|---|
| **integer** | in the range −(2^53 − 1) … 2^53 − 1 inclusive |
| **byte string** | any length, subject to §13.6 |
| **text string** | valid UTF-8. Preserved byte-exact; MUST NOT be normalised (no Unicode normalisation, no case folding, no whitespace trimming) by any producer or verifier |
| **boolean** | true or false |
| **array** | ordered; order is significant and signed |
| **map** | keys are unsigned integers in protocol structures (§7, SPEC-0003 §5) and text strings inside values and language maps; no duplicate keys |

The following MUST NOT appear anywhere in a TBS or definition body: floating-point
numbers, `null`, `undefined`, any other simple value, CBOR tags (major type 6),
and indefinite-length items.

### 4.2 Deterministic encoding

A TBS or definition body MUST be encoded as CBOR [RFC8949] satisfying the core
deterministic encoding requirements of [RFC8949] §4.2.1, restricted to the data
model of §4.1:

1. every integer, length and count uses the shortest possible head (preferred
   serialization);
2. every array, map, byte string and text string has a definite length;
3. the keys of every map are sorted in bytewise lexicographic order of their
   deterministic encodings;
4. no tags, no floating-point values, and no simple values other than `true`
   (0xf5) and `false` (0xf4).

This is the encoding called **KSA-CBOR** in this specification and in
SPEC-0003. It is the single canonical encoding for every signed or hashed object
(ADR-0003 D2).

### 4.3 Validating decoder

A verifier MUST decode a TBS (and a definition body, SPEC-0003 §4) with a
decoder that **rejects** any input that is not exactly the KSA-CBOR encoding of
some value in the data model. In particular it MUST reject:

- a head longer than necessary (e.g. `0x1817` for the integer 23);
- an indefinite-length item;
- map keys not in sorted order, or a duplicated key;
- a tag, a floating-point value, `null`, `undefined`, or any simple value other
  than `true` and `false`;
- an integer outside the range of §4.1;
- a text string that is not valid UTF-8;
- bytes remaining after the top-level item.

Rejection MUST NOT be replaced by repair: a decoder MUST NOT re-sort, re-encode
or otherwise normalise and then accept. Every check above can be made in a
single forward pass without re-encoding (mofn#78).

### 4.4 Time

A time is an integer `T` derived from `s`, the number of seconds since
2026-01-01T00:00:00Z (negative before it):

- if `s mod 86400 = 0`: `T = 2·(s / 86400) + 1` (odd: the day form);
- otherwise: `T = 2·s` (even: the seconds form).

To decode: an odd `T` gives `s = ((T − 1) / 2) · 86400`; an even `T` gives
`s = T / 2`. An even `T` whose `s` is a multiple of 86400 MUST be rejected, so
every instant has exactly one encoding. Leap seconds are not represented.

In the human-review form (§11) a time is written exactly as
`YYYY-MM-DDTHH:MM:SSZ`: upper-case `T` and `Z`, no fraction, no offset, seconds
`00`–`59`. Any other spelling MUST be rejected, not normalised.

### 4.5 Identifiers

| identifier | definition | size |
|---|---|---|
| **kid** | SHA-256 of the key's public-key encoding under its suite (§6) | 32 octets |
| **statement digest** | SHA-256 of the statement's TBS, under the statement's own suite | 32 octets |
| **DefinitionId** | SHA-256 of the definition body's KSA-CBOR encoding (SPEC-0003 §4) | 32 octets |

Identifiers MUST appear in full in every TBS and every definition body.
A transport MAY abbreviate them on the wire, provided the receiver reconstructs
the full TBS before verification (§13.7).

## 5. The signed statement envelope

A statement is transmitted as a **signed statement**: a KSA-CBOR array of four or
five elements.

```
signed-statement = [ suite, says, tbs, sig, ? pub ]
```

| # | element | type | authenticated? |
|---|---|---|---|
| 0 | `suite` | unsigned integer | no — a hint; checked against the TBS in step V6 |
| 1 | `says` | kid (32-octet byte string) | no — a hint; checked against the TBS in step V6 |
| 2 | `tbs` | byte string: the TBS exactly as signed | yes |
| 3 | `sig` | byte string: the signature over `DS ‖ tbs` (§6) | — |
| 4 | `pub` | byte string: the speaker's public-key encoding | no — OPTIONAL; checked against `says` in V3 |

The envelope exists so that a verifier can **verify before it decodes**.
`suite` and `says` tell it which key and which algorithm to use; `tbs` is
verified as received; only then is it decoded. `pub` lets a verifier check a
statement from a key it does not yet hold — REQUIRED for the bootstrap kinds
(`key-publish`, and `self` when it carries a key), OPTIONAL otherwise.

A producer MUST place the canonical TBS in `tbs` and MUST set `suite` and `says`
to the values inside it. An envelope is not itself hashed or signed; the
statement digest is computed over `tbs` only.

> **Why carry the signed bytes, rather than signing a re-encoded statement?**
> Because otherwise a verifier would have to decode, remove the signature, and
> re-encode before it could check it — canonicalising during verification, exposing
> its decoder to unauthenticated input, and creating a second encoder whose
> output must match the producer's byte for byte. Carrying the signed bytes
> intact removes all three (ARCH-0001 R-O-05).

## 6. Cipher suites

### 6.1 What a suite defines

A cipher suite is a registry entry (§12.3), and it is immutable once this
specification leaves `0.x`. Until then an entry MAY be revised, and each
revision is recorded in this document's status section; 0.4.0 revised suite 1's
verification rules (§6.3). Each entry MUST define:

| item | meaning |
|---|---|
| suite code | an unsigned integer; never reused |
| name | a stable text name |
| key algorithm | the signature algorithm and its parameters |
| public-key encoding | the exact octets of a public key — the input to `kid` |
| signature input | the exact octets signed: `DS ‖ TBS`, with its DS label (§6.4) |
| signature encoding | the exact octets of `sig` |
| verification rules | including any strictness beyond the base algorithm |
| digest | the hash used for statement digests. `kid`s are SHA-256 under every suite (§4.5, ADR-0005) |

A statement's suite is inside its TBS and is therefore covered by its signature.
A verifier MUST report a statement under an unregistered or unsupported suite as
**unverifiable** (§9), which is distinct from invalid.

### 6.2 Suite codes

| code | name | status |
|---|---|---|
| 0 | — | reserved; never valid |
| 1 | `ksa-ed25519-sha256` | **default** (§6.3) |
| 2 | `ksa-p256-sha256` | reserved; not yet specified |
| 3–7 | — | reserved: classical suites |
| 8 | `ksa-mldsa65-sha256` | provisional (§6.5) |
| 9–15 | — | reserved: post-quantum and hybrid suites |
| 16–255 | — | Specification Required (§12) |
| 256–65535 | — | experimental and private use; MUST NOT be used outside a closed deployment |

### 6.3 Suite 1 — `ksa-ed25519-sha256`

- **Key algorithm:** Ed25519, PureEdDSA [RFC8032].
- **Public-key encoding:** the 32-octet encoding of [RFC8032] §5.1.2.
  `kid = SHA-256(public key)`.
- **Signature input:** `DS ‖ TBS`, where `DS` is the label `KSA-STMT-SIG-v1`
  followed by one zero octet (16 octets; hex `4b53412d53544d542d5349472d763100`).
  The TBS octets are signed directly, not a digest of them.
- **Signature encoding:** the 64-octet `R ‖ S` of [RFC8032] §5.1.6.
- **Statement digest:** SHA-256(TBS), without `DS`.
- **Strict key rules.** A verifier MUST reject a public key — when it is
  ingested (§10) and again before any verification under it — if its encoding is
  non-canonical (the encoded y ≥ p, with p = 2^255 − 19, or x = 0 with the sign
  bit set), if it does not decode to a curve point, or if it decodes to a point
  of small order (\[8\]A is the identity; this covers all eight points of the
  torsion subgroup, including the identity), or if it lies outside the
  prime-order subgroup (\[L\]A is not the identity, as for an honest key with a
  torsion point added). An honestly generated key always passes. The last rule
  keeps verifiers in agreement: under such a key the equation of [RFC8032]
  §5.1.7 holds for about one message in eight at order 8, and a library's verify
  function accepts those (DL-0020).
- **Strict signature rules.** A verifier MUST reject a signature if
  S ≥ L, where L = 2^252 + 27742317777372353535851937790883648493; if R is
  non-canonical or not on the curve; or if R is of small order. Only then does it
  evaluate the verification equation of [RFC8032] §5.1.7. A library verify
  function that accepts small-order keys or S ≥ L MUST NOT be relied on alone;
  implementations SHOULD use one documented to enforce these rules.

### 6.4 Domain-separation labels

A DS label is a fixed ASCII string followed by one zero octet. It is prepended
to the bytes being signed and is never transmitted.

| label | signs |
|---|---|
| `KSA-STMT-SIG-v1\0` | a KSA statement, in every suite that prepends a label |
| `KSA-POP-SIG-v1\0` | a proof of possession over a presentation (SPEC-0001 §8) |
| `KSA-<OBJECT>-SIG-v<n>\0` | any future signed object; each MUST register its own label, and reusing another's is forbidden |

For suites whose algorithm has a context parameter (ML-DSA), the label without
its zero octet is passed as that context, and is not prepended (§6.5).

### 6.5 Suite 8 — `ksa-mldsa65-sha256` (provisional)

- **Key algorithm:** ML-DSA-65 [FIPS204], pure (not HashML-DSA).
- **Public-key encoding:** the 1952-octet encoding of [FIPS204].
  `kid = SHA-256(public key)`.
- **Signature input:** the TBS, with context string `ctx = "KSA-STMT-SIG-v1"`
  (15 octets).
- **Signature encoding:** the 3309-octet signature of [FIPS204].
- **Statement digest:** SHA-256(TBS).

Provisional: no test vectors are published for it yet, and it MUST NOT be the
only suite a wallet offers until they are. It is specified now because a
statement verified decades after signing must survive the post-quantum
transition (ARCH survey R-001 §10).

## 7. Statement structure

### 7.1 Fields

A statement is a KSA-CBOR map with these keys. Absent optional fields MUST be
omitted; they MUST NOT be present with an empty or placeholder value.

| key | name | type | presence |
|---|---|---|---|
| 1 | `kind` | unsigned integer (§8) | REQUIRED |
| 2 | `suite` | unsigned integer (§6.2) | REQUIRED |
| 3 | `says` | kid — the speaker | REQUIRED |
| 4 | `this` | target (§7.2) | REQUIRED except as §8 allows |
| 5 | `valid` | validity (§7.3) | RECOMMENDED; REQUIRED for `rotate` and `revoke` |
| 6 | `body` | map — kind-specific (§8) | REQUIRED |

The statement map is **closed**: a key not listed above MUST cause rejection.
Every map inside a statement defined by this specification is closed in the same
way. KSA has no namespaced extension fields: **all extensibility is through
attributes whose types are defined in definitions** (§7.4; ADR-0003 D1), so an
unrecognised field is always an error.

### 7.2 Targets

`this` names what the statement is about. It is an array whose first element is
a target type.

| type | form | names |
|---|---|---|
| 1 key | `[1, kid]` | a key — a persona |
| 2 digest | `[2, digest-alg, bytes]` | an object identified by its digest; `digest-alg` 1 = SHA-256 (32 octets) |
| 3 statement | `[3, statement-digest]` | another statement |
| 4 definition | `[4, DefinitionId]` | a definition |
| 5 | — | **reserved, never assigned.** Was the locator, `[5, text]`; withdrawn in 0.6.0 |
| 6 description | `[6, type-ref, value]` | something identified by a typed description — the description's canonical encoding is its identity |
| 7 name | `[7, kid, [+ label]]` | a **name**: the issuer `kid`'s first label's second label, and so on — an SDSI compound name (ARCH-0001 §3.1, §4.1) |

Subjects are not limited to keys: a statement can concern a release, a record,
a definition, or another statement.

**A name** (type 7) names a principal **relative to a key**, never globally
(ARCH-0001 R-M-03). `[7, alice, ["fred", "sam"]]` is *Alice's fred's sam*: the
key that Alice calls `fred` calls `sam`. Each label matches
`[a-z][a-z0-9-]{0,62}`, the label grammar of SPEC-0003 §5.2, and a name has one
to 16 labels. Anything else MUST be rejected at V7 (N-12, N-13). A name is
interpreted only by resolution against name bindings at an evaluation time
(SPEC-0004 §5.3). It is not a key, and a verifier MUST NOT treat it as one:
single-statement verification (§9) never resolves a name.

**Every target binds a digest** (ARCH-0001 R-M-07, R-M-11). Types 1, 3 and 4
are digests; type 2 is a content digest; type 6 is identified by the canonical
encoding of its description; type 7 binds the issuer's `kid`, the namespace in
which its labels mean anything. A statement whose target is not one of the types
above MUST be rejected at V7 (§9.2).

**A locator is evidence, never a target.** A URI, URN, ISBN, serial number or
file path names a *place* or a *label*, not content: what it resolves to can
change while the name stays the same. Where a statement needs to say where its
subject can be found, it targets the subject by digest (type 2) or by
description (type 6) and carries the locator as an attribute whose type a
definition defines (§7.4). A relying party MUST NOT treat content fetched from
a locator as the subject unless that content matches the target (compare
SPEC-0003 §4.4).

### 7.3 Validity

```
valid = { ? 1 not-before: time, ? 2 not-on-or-after: time, ? 3 issued: time }
```

A statement is **valid at time t** if and only if `not-before ≤ t` when
`not-before` is present and `t < not-on-or-after` when `not-on-or-after` is
present. A missing bound is unbounded on that side.

`issued` is the speaker's statement of when it signed. It is REQUIRED for
`rotate` and `revoke`, and RECOMMENDED for every other kind, because rotation
semantics depend on it (SPEC-0004 §7). Whether a statement is valid at a given
time is evaluated by trust evaluation, not by single-statement verification (§9).

### 7.4 Attributes and type references

```
type-ref        = { 1 definition: DefinitionId, 2 label: text }
attribute       = { 1 type: type-ref, 2 value: value }
attribute-range = { 1 type: type-ref, ? 3 range: value }
```

A **type reference** names a type by the hash of the definition that defines it
and a label local to that definition. Inside a statement, `definition` is
REQUIRED. (Inside a definition it MAY be omitted to mean "this definition";
SPEC-0003 §5.2.)

An **attribute** assigns a value; an **attribute range** states a set of values —
the scope of a trust statement or of a delegation constraint. An attribute range
with no `range` means the unbounded range of its type. Whether a value is an
acceptable assignment, whether a range is well-formed, and whether one range is
within another are defined by the type's base kind (SPEC-0003 §6). Supplying a
range where an assignment is required, or the reverse, is a type error.

## 8. Statement kinds

### 8.1 Registry of kinds

| code | kind | `this` | purpose |
|---|---|---|---|
| 1 | `key-publish` | MUST be `[1, says]` | publish the speaker's public key |
| 2 | `self` | MUST be `[1, says]` | the speaker's public claims about itself |
| 3 | `speaks` | MUST be `[1, says]` | the definitions the speaker can produce and understand |
| 4 | `attestation` | any target | assign attributes to the target |
| 5 | `trust` | `[1, kid]` or `[7, …]`, or absent in the threshold form | extend trust to a key, or to the keys a name resolves to, about a range of attributes |
| 6 | `revoke` | MUST be `[1, says]` | withdraw one of the speaker's own statements |
| 7 | `rotate` | `[1, new-kid]`, not equal to `says` | name the speaker key's successor |
| 8 | `define` | MUST be `[4, DefinitionId]` | publish a definition, as its author |
| 9 | `review` | `[3, statement-digest]` or `[2, …]` | give an opinion on a statement or object |
| 10 | `approve` | `[3, statement-digest]` or `[2, …]` | authorise a statement or object |
| 11 | `aggregate` | any target except `[1, …]` and `[7, …]` | the result of a published process (SPEC-0005) |

A verifier MUST reject a statement whose kind is not registered.

### 8.2 `key-publish` (1)

```
body = { 1 key: public-key }
public-key = { 1 alg: key-alg, 2 pub: bytes }
```

`kid(body.key)` MUST equal `says`. The envelope MUST carry `pub`, and it MUST
equal `body.key.pub`. A verified `key-publish` is one of the two ways a key
enters a key store (§10).

### 8.3 `self` (2)

```
body = { ? 1 key: public-key, ? 2 label: text, ? 3 uses: [+ usage],
         ? 4 created: time, ? 5 controller: controller-kind }
```

The speaker's public self-description. `label` is a display string, not a
binding. `uses` lists usage codes (§12.7). `controller` states what kind of
entity controls the key (§12.8) — **a self-claim**, worth what a self-claim is
worth; SPEC-0004 §5 says how stronger evidence is weighed. If `key` is present
the rules of §8.2 apply to it. Private notes about a key (SPEC-0001 §5.4) are
never carried in a `self` statement.

### 8.4 `speaks` (3)

```
body = { 1 definitions: [+ DefinitionId] }
```

The speaker claims it can produce and understand statements using these
definitions. A relying party SHOULD check that an attester speaks a definition
before relying on its attestations under it; whether a missing `speaks` is a
warning or a failure is policy (SPEC-0004 §9).

### 8.5 `attestation` (4)

```
body = { 1 has: [+ attribute], ? 3 template: type-ref }
```

The speaker asserts that the target has each attribute. Each attribute's value
MUST be a valid assignment for its type (SPEC-0003 §6). `template`, when present,
names the template the statement was issued from (SPEC-0003 §7); a statement
that names a template MUST conform to it, and conformance is checked by trust
evaluation, where the definition is available.

### 8.6 `trust` (5)

```
body = { 1 about: [+ attribute-range],
         ? 2 may-delegate: delegation-constraints,
         ? 3 trusts: [2* kid], ? 4 threshold: uint,
         ? 5 community: kid }                 ; ADR-0009
delegation-constraints = { ? 1 depth: uint, ? 2 ranges: [+ attribute-range],
                           ? 3 allow-keys: [+ kid], ? 4 exclude-keys: [+ kid],
                           ? 5 not-on-or-after: time }
```

The speaker extends trust to a key about a range of attributes. Where `this` is
a name (§7.2), the trust is extended to each key the name resolves to at the
evaluation time (SPEC-0004 §5.3), as if a statement to that key had been made:
the speaker delegates the choice of key to the name's issuer. In the
**threshold form**, `this` is absent, `trusts` lists two or more keys, and
`threshold` is an integer `k` with 1 ≤ k ≤ n, where `n` is the number of keys
(`ARCH-0001` §7's letters): the trust is extended to any `k` of them acting
together (SPEC-0004 §6.4). `trusts` MUST NOT list a kid twice. In the
**community form** (0.12.0), `this` is absent, `community` is the kid of a
community (`ARCH-0001` §4.1), and `threshold` is an integer `k ≥ 1`: the trust
is extended to any `k` of that community's members at the evaluation time,
acting together (SPEC-0004 §5.4, §6.4). `n` is not on the wire, so `k` greater
than the number of members is a failure at evaluation (`threshold-not-met`),
not here. A `trust` MUST NOT carry both `trusts` and `community`, and
`community` without `threshold` is not a form. Otherwise `this` MUST be present
and `trusts`, `community` and `threshold` MUST be absent. A 1-of-*n* trust to a
community is written `threshold: 1`, never by omission.

`about` MUST NOT be empty: unlimited trust is written as an attribute range with
no `range` for each type concerned. Without `may-delegate`, trust is **one hop**:
the trusted key may attest, but trust statements it issues are not followed.
With it, `depth` counts further hops; `ranges` is an allow-list that every
further delegation must fall within; `allow-keys` and `exclude-keys` constrain
who may be delegated to; `not-on-or-after` caps validity, and the earlier bound
wins. SPEC-0004 §6 is normative for how these are applied.

### 8.7 `revoke` (6)

```
body = { 1 revokes: statement-digest }
```

Withdraws the statement with that digest. **Only that statement's speaker may
revoke it** (ADR-0003 D5); a `revoke` naming a statement by another speaker has
no effect. Revocation takes effect at `valid.not-before`.

### 8.8 `rotate` (7)

```
body = { ? 1 note: text }
```

Signed by the old key (`says`), naming the new key (`this`). `valid.issued` is
REQUIRED. A `rotate` does not bind the new key's public key; the new key MUST be
published by its own `key-publish`. SPEC-0004 §7 defines how statements before
and after a rotation are evaluated.

### 8.9 `define` (8)

```
body = { 1 name: text, 2 version: text, ? 3 supersedes: DefinitionId }
```

Publishes the definition named by `this` as the speaker's. The speaker MUST
equal the definition body's `definer` (SPEC-0003 §4); a verifier holding the
definition MUST check this, and `name` and `version` MUST equal the body's.
`supersedes` names an earlier definition this one replaces; it is honoured only
if the earlier definition has the same definer (SPEC-0003 §8.3).

### 8.10 `review` (9) and `approve` (10)

```
review-body  = { 1 has: [+ attribute], ? 2 comment: text, ? 3 template: type-ref }
approve-body = { ? 1 has: [+ attribute], ? 2 comment: text, ? 3 template: type-ref }
```

A **review** is an opinion; its attributes (e.g. an outcome) are typed by a
definition. An **approval** is an authorization: it counts towards a requirement
only if its speaker is entitled to approve, which SPEC-0004 and SPEC-0005
determine. A review never satisfies an approval requirement.

### 8.11 `aggregate` (11)

```
body = { 1 process: process-ref, 2 inputs: [+ statement-digest], 3 result: bool }
process-ref = { 1 definition: DefinitionId, 2 label: text }
```

The outcome of evaluating a published process over the cited input statements.
An aggregate is believed only if it **recomputes** (SPEC-0005 §6).

## 9. Verifying one statement

### 9.1 Results

| result | meaning |
|---|---|
| **verified** | the statement is well-formed and was signed by the key named by `says` |
| **invalid** | it is malformed, or its signature does not verify; it MUST NOT be used |
| **unverifiable** | it may be valid, but this verifier cannot tell: unsupported suite, or no key for `says` |

An invalid statement carries a reason code (§12.9).

### 9.2 Procedure

A verifier MUST perform these steps in this order, stopping at the first that
fails.

| step | check | on failure |
|---|---|---|
| **V1** envelope | the input decodes, under §4.3, as an array of 4 or 5 elements of types (uint, 32-octet bytes, bytes, bytes, ? bytes) with no trailing bytes | invalid `envelope` |
| **V2** suite | `suite` is registered and supported | unverifiable `suite` |
| **V3** key | obtain the public key: from the key store by (`suite`, `says`); or, if the envelope carries `pub`, from `pub` after checking `kid(pub) = says`. Apply the suite's strict key rules (§6.3) | unverifiable `unknown-key` if none; invalid `key` if the strict rules or the kid check fail |
| **V4** signature | verify `sig` over the suite's signature input built from the received `tbs`, under the suite's strict signature rules | invalid `signature` |
| **V5** canonical | decode `tbs` with the validating decoder of §4.3 | invalid `encoding` |
| **V6** agreement | the decoded `suite` and `says` equal the envelope's | invalid `envelope-mismatch` |
| **V7** structure | the statement and every map in it conform to §7 and §8 and Appendix B: closed maps, registered kind, required fields present, `this` as the kind requires, every `type-ref` carries a `definition` | invalid `structure` |
| **V8** kind rules | the kind-specific checks of §8 that need only this statement (e.g. `key-publish`: `kid(body.key) = says`; `rotate`: `this ≠ [1, says]`; `trust`: target, threshold and community forms, and no kid repeated in `trusts`) | invalid `kind-rule` |
| **V9** result | the statement is **verified**; its digest is SHA-256(`tbs`) | — |

Checks that need other statements, definitions or time — revocation, validity
at a time, whether a type exists, whether a value is in range, authorization —
are **not** part of single-statement verification. They are trust evaluation
(SPEC-0004).

## 10. Key store

A verifier keeps a key store mapping (suite, kid) to a public key. It MUST add a
binding only from:

1. a **verified** `key-publish`, or a verified `self` that carries a key, whose
   key hashes to its `says`; or
2. an **out-of-band import** — for example a scanned code or a file — followed by
   the same check that the kid is the SHA-256 of the key.

Before storing, the suite's strict key rules MUST be applied. A key MUST NOT be
added because a statement merely names it, because it appears as an envelope
`pub` on a statement of another kind, or because a `rotate` names it.

**A key in the key store is known, not trusted.** Trust is decided by trust
evaluation, per context (SPEC-0004).

## 11. Human-review form

### 11.1 One statement, two forms

A statement has exactly one **binary form** — its KSA-CBOR TBS, which is what is
signed, hashed and transmitted — and one **human-review form**, written in YAML,
which is what people read, write and review. The human form represents the
binary form exactly: every field, every value, and the signature. A conforming
tool converts between the two **one-to-one**, with the one exception of §11.3
(text that reads as bytes):

- **human → binary, for signing:** a producer writes or edits the human form; the
  tool encodes it into the TBS (§4.2); the TBS is signed; the signature is added
  to the human form as `signed`.
- **binary → human, for review:** a reader receives an envelope (§5); the tool
  verifies it (§9) and decodes the TBS into the human form, with the signature as
  `signed`.

Converting the human form of a signed statement back to binary MUST reproduce
**exactly** the TBS that was signed, and converting that TBS to human form MUST
reproduce the same human form, apart from annotations (§11.3). A human form that does not convert to bytes whose
signature verifies is rejected; a tool MUST NOT adjust either form to make them
agree. The human form is never itself signed or hashed — the bytes are the
statement, and the YAML is an exact view of them.

### 11.2 A signed statement in human form

The human form of a signed statement is the statement's fields (§7) followed by
`signed`, which carries the signature and, optionally, the public-key hint of
the envelope (§5):

```yaml
kind: attestation
suite: ksa-ed25519-sha256
says: '0x21fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b9'
this: {digest: {alg: sha-256, value: '0x48dfc39586b0c4f9e905b3b60f59a30b7c0c7408e44f7cb4df2a09fbf3e67ba7'}}
valid:
  not before: "2026-10-06T00:00:00Z"
  not on or after: "2026-11-01T00:00:00Z"
  issued: "2026-10-06T10:30:00Z"
body:
  has:
    - type: {definition: '0x517007656a617b3b5ab7cc376275a46ad88d14594f6846df88a34f2c8b3a7175', label: build-provenance}
      value: reproducible
signed:
  value: '0x8f30ee4ef039d81813703a2b629bb60e5abfc5b82a07432594a2add6fb77d24ccb9a41d744022af89e5ce0ead553131929e2f66fbd1c2ec1869b2c4c91319c0f'
```

This is test vector TV-4 (Appendix A). Encoding everything above `signed`
yields TV-4's TBS byte for byte; `signed.value` is its signature over `DS ‖ TBS`;
and the envelope is `[suite, says, TBS, signed.value]` — with `signed.pub`
appended as the fifth element when present.

Fields SHOULD appear in the order `kind`, `suite`, `says`, `this`, `valid`,
`body`, `signed`. Order in the human form does not affect the binary form, whose
map keys are always sorted (§4.2).

### 11.3 Lexical rules

- Field names are the names of §7–§8, with `-` written as a space.
- Codes are written by name: `suite: ksa-ed25519-sha256`, `kind: attestation`,
  `alg: sha-256`. A tool maps each name to its registered code (§12).
- The form is YAML 1.2, core schema, restricted to what a YAML 1.1 parser reads
  the same way. Text that either version resolves to something else MUST be
  quoted (`yes`, `no`, `on`, `off`, `y`, `n`, `1e3`, `0o17`), and a plain scalar
  inside a flow collection MUST NOT contain `?`. A reader MUST reject such a
  plain scalar rather than guess.
- Byte strings are quoted text: `'0x'` followed by lowercase hexadecimal.
- Where a field's type does not say bytes or text — a `value` of §4.1, as in
  `body.has` or a description target — a quoted `'0x…'` is bytes. Text of exactly
  that shape has no human form there: a tool MUST refuse to convert the statement
  and MUST NOT alter the text. The statement stays valid in its binary form.
- A target (§7.2) is a map with one key, the name of its type: `{key: '0x…'}`,
  `{digest: {alg: sha-256, value: '0x…'}}`, `{statement: '0x…'}`,
  `{definition: '0x…'}`,
  `{description: {type: {definition: '0x…', label: text}, value: …}}`, and
  `{name: {issuer: '0x…', labels: [text, …]}}`. A label that a YAML 1.1 parser
  reads as non-text — `yes`, `no`, `on`, `off`, `y`, `n` — is quoted, as above.
- Times are quoted text in the exact form of §4.4. A YAML loader MUST NOT resolve
  YAML timestamps.
- Integers are decimal only: `0`, or an optional `-` followed by a non-zero digit
  and further digits. Hexadecimal, octal, binary, a leading `+`, leading zeros,
  `-0`, `_` separators and sexagesimal forms MUST be rejected, whether implicit
  or tagged.
- Floats, `null` and YAML-only types MUST be rejected.
- Text is taken byte-exact (§4.1); a tool MUST NOT fold, trim or normalise it.
- The human form MAY carry annotations whose keys begin with `_`. They are not
  part of the statement: they are discarded before encoding, never signed, and
  absent when the binary form is converted back.

## 12. Registries

Every registry in this section is **append-only**. A code or name, once
assigned, MUST NOT be reassigned or reused; a withdrawn entry becomes
"reserved, never assigned". Code 0 is reserved in every numeric registry.
"Specification Required" means: added by a revision of this specification
accepted through an ADR. Registering an entry MUST NOT change the canonical
bytes of any existing statement.

### 12.1 Statement kinds — §8.1
### 12.2 Target types — §7.2

Code 5 is reserved, never assigned: the locator was withdrawn in 0.6.0 (§7.2).
A new target type MUST bind a digest (ARCH-0001 R-M-07). Code 7, the name, was
registered in 0.9.0 (ADR-0008).

### 12.3 Cipher suites — §6.2

A suite whose key algorithm differs from that of a registered suite MUST NOT be
registered if a valid public-key encoding under it can equal a valid
public-key encoding under the registered suite: `kid` does not hash the suite
(§4.5), so equal encodings would give two keys one identifier. Suites that
share a key algorithm share `kid`s, because the key is the principal
(ADR-0005).

### 12.4 Key algorithms (`public-key.alg`)

| code | algorithm | suites |
|---|---|---|
| 1 | Ed25519 | 1 |
| 2 | ECDSA P-256 (reserved) | 2 |
| 8 | ML-DSA-65 (provisional) | 8 |

### 12.5 Digest algorithms (target type 2)

| code | algorithm | length |
|---|---|---|
| 1 | SHA-256 | 32 |
| 2 | SHA-384 | 48 |
| 3 | SHA-512 | 64 |

### 12.6 DS labels — §6.4

### 12.7 Usage codes (`self.uses`)

| code | usage | | code | usage |
|---|---|---|---|---|
| 1 | statements | | 4 | email |
| 2 | tls | | 5 | payments |
| 3 | ipsec | | 6 | transport (SPEC-0001 §8) |

Usage codes are declarative. Wallets SHOULD vary their interface by usage —
payments SHOULD require stronger confirmation — and enforcement at evaluation
time is policy (SPEC-0004 §9).

### 12.8 Controller kinds (`self.controller`)

| code | controller |
|---|---|
| 1 | person |
| 2 | organisation |
| 3 | service or script |
| 4 | AI agent |
| 5 | software implementation |
| 6 | hardware device |

### 12.9 Verification reason codes — §9.2

`envelope`, `suite`, `unknown-key`, `key`, `signature`, `encoding`,
`envelope-mismatch`, `structure`, `kind-rule`.

## 13. Security considerations

### 13.1 Canonicalisation

Signing a re-encoded form invites two encoders to
disagree and lets a verifier's decoder run on unauthenticated input. KSA signs
and verifies the received bytes (§5) and rejects any non-canonical encoding
(§4.3), so there is exactly one encoding of each statement and no repair path.

### 13.2 Cross-protocol use

A signature binds its DS label (§6.4). A key that is
also used in another protocol cannot have a KSA signature replayed there, or a
signature from there replayed as KSA, provided that protocol also domain-separates.
Wallets SHOULD NOT use one key in more than one protocol even so
(SPEC-0001 §5.3).

### 13.3 Malleability

Without the strict rules of §6.3, Ed25519 admits more than
one valid signature on a message (S + L) and keys of small order that verify
forged signatures. Statements are content-addressed by the digest of their TBS,
not of their signature, so signature malleability cannot change a statement's
identity — but the strict rules are still REQUIRED, because some downstream
systems key on signatures.

### 13.4 Key substitution

`kid` is the hash of the full public key, so two keys
cannot share a kid without a SHA-256 collision. Identifiers MUST NOT be truncated
in signed or hashed bytes.

### 13.5 Unknown suites and kinds

An unknown suite is unverifiable, never
silently accepted; an unknown kind or field is invalid. A verifier MUST NOT skip
what it does not understand (ARCH-0002 P5).

### 13.6 Resource limits

A verifier MUST accept a TBS of at least 65 536 octets
and nesting depth of at least 16, and MAY reject larger or deeper inputs as
`encoding`. It MUST bound the work it performs on any input before V4 succeeds.

### 13.7 Abbreviated transport forms

A transport that abbreviates identifiers
(§4.5) MUST NOT be trusted to reconstruct them; the reconstructed TBS is verified
in full, and an abbreviation that reconstructs to the wrong bytes simply fails V4.

### 13.8 Replay

A statement is a durable assertion; replaying it is not an
attack on it. Freshness, where needed, comes from validity windows and from a
proof of possession bound to a presentation and a nonce (SPEC-0001 §8).

### 13.9 Time

Validity depends on the evaluator's clock. SPEC-0004 §8 says how a
time is chosen.

### 13.10 Locators as subjects

A statement about a locator would be about whatever the locator resolves to
when someone looks, so one signature could vouch for different content on
different days. That is why type 5 was withdrawn (§7.2). A description target
(type 6) whose value is only a URI does not reintroduce the problem: its
identity is the description, so it is a statement about the name, not about
content found under it. A definer SHOULD NOT define a description type that a
reader would take for a statement about the content at a locator.

### 13.11 Names as subjects

A trust statement to a name (§8.6) trusts whichever keys the name's issuer —
and every issuer along its chain — binds the labels to at the evaluation time.
That is the point of a name: Carol can trust *Alice's release signer* and let
Alice change who that is. It is also a delegation of the choice of key that no
`may-delegate` constrains. A speaker that wants to fix the key trusts the key
(`[1, kid]`), not a name. SPEC-0004 §11.7 discusses the evaluation side.

## 14. Privacy considerations

Statements are designed to be shown to others. A kid is a stable identifier and
links every statement made with that key; personas that need to be unlinkable
MUST use separate keys. `self.label` and `self.controller` are published. Trust
statements reveal relationships; SPEC-0004 §4 keeps trust anchors local unless
their owner chooses to publish them.

## 15. References

### 15.1 Normative

- [RFC2119] Bradner, S., "Key words for use in RFCs to Indicate Requirement Levels", BCP 14, RFC 2119, March 1997.
- [RFC8174] Leiba, B., "Ambiguity of Uppercase vs Lowercase in RFC 2119 Key Words", BCP 14, RFC 8174, May 2017.
- [RFC8032] Josefsson, S. and I. Liusvaara, "Edwards-Curve Digital Signature Algorithm (EdDSA)", RFC 8032, January 2017.
- [RFC8949] Bormann, C. and P. Hoffman, "Concise Binary Object Representation (CBOR)", STD 94, RFC 8949, December 2020.
- [FIPS180-4] NIST, "Secure Hash Standard (SHS)", FIPS 180-4, August 2015.
- [FIPS204] NIST, "Module-Lattice-Based Digital Signature Standard", FIPS 204, August 2024.

### 15.2 Informative

- [RFC8610] Birkholz, H., Vigano, C. and C. Bormann, "Concise Data Definition Language (CDDL)", RFC 8610, June 2019.
- [RFC8785] Rundgren, A., Jordan, B. and S. Erdtman, "JSON Canonicalization Scheme (JCS)", RFC 8785, June 2020.
- [ADR-0003] "KSA core design decisions", m-of-n, October 2026.
- [ARCH-0001], [ARCH-0002], [ARCH-0003] — the design record for this specification.

---

## Appendix A. Test vectors

Generated by `spec/vectors/ksa-core/generate.py` with the `cryptography` and
`cbor2` libraries; every positive vector is encoded by two independent encoders
that agree byte for byte, and every signature verifies with a third, separate
check. Machine-readable form: `spec/vectors/ksa-core/vectors.json`. A conforming
verifier MUST return **verified** for every positive vector and **invalid** at
the stated step for every negative vector.

The threshold vectors use `ARCH-0001`'s letters: `k` is `threshold` (§8.6) and `n`
is the length of `trusts`. **V8 owns `1 ≤ k ≤ n`** (N-7, N-8).
`n = len(members)` holds by construction, because §8.6 has no `n` field: `n` is
the array head of `trusts`. Writing a disagreement takes a field the closed map
refuses (N-9, V7) or a head the decoder refuses (N-10, V5).

<!-- VECTORS:BEGIN -->
<!-- generated by spec/vectors/ksa-core/generate.py — do not edit by hand -->

### Keys

| name | seed | public key | kid = SHA-256(pub) |
|---|---|---|---|
| alice | `9d61b19deffd5a60ba844af492ec2cc44449c5697b326919703bac031cae7f60` | `d75a980182b10ab7d54bfed3c964073a0ee172f3daa62325af021a68f707511a` | `21fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b9` |
| bob | `4ccd089b28ff96da9db6c346ec114e0f5b8a319f35aba624da8cf6ed4fb8a6fb` | `3d4017c3e843895a92b70aa74d1b7ebc9c982ccf2ec4968cc0cd55f12af4660c` | `39f713d0a644253f04529421b9f51b9b08979d08295959c4f3990ee617f5139f` |
| carol | `94f0d20c5f4157e44463f03fae4d9c93c59da7c42af17014481faf7ab80c5009` | `be2809c0673894dc058c0f06f32d870c2a95b671d9df62074fcb19c0c203bf6b` | `c7b66369c87c115e8f8ab2fd27540d1a8a28cc475aab29b58ba0caf47910e207` |
| bob2 | `cfe6d5ee21b7bf722007ceb061436f23285c43dd9366d51d5d9cd978be007061` | `05da6bf466928fa468b1ecb00413a356c33502b70dc0620020fe98315cd1dfd8` | `9dcd2b600a6996b68623f46e19c60b6eb076c4a707df022e8479ef1d191b91f6` |
| dave | `dbc609cad15d4aabefe042cb34464bf44c5de7b1d334110b56e63d85bdc36d30` | `12c774f6da3f108cfff39ce54595fdd2159b0e2d2d6487c01d8154e14bb355ea` | `d5f0b21718b21f79648f7f4a0325288209e6fd37fa2f90f9d29c4229e371f8c7` |
| commons | `8a47df2968ab5c20cce7f1eb6fab743eaa971bfe39f35bbcc1f294dc027d478d` | `cf44f2f8c708406d919390ab0d833c25f47edb0ee52ceabb86c95eea19fb981e` | `8d8f3ec2379951ebbb10ab2a17b0b85416f76e570895452ad0fe500e2989d12c` |
| steward | `83be2b4a815c44836be9ead370e1ad99e80026acaef8791a89f0031103f0be95` | `c3959a9067e6a6b63f5a6057aeec592812bcea33f4388d29c36fbedaf0e245ea` | `f47effecec414e03e67e35ea8b37871aecd9385859322f50ea1b246816338426` |
| mallory | `c11ab9a1d9f73c96f958e9812de06e9c4123b22b47f644175c71e7a5541bb03a` | `ee2a68b952af94a6c08a7f8df66c3d56ba3a567f6b60436e199648972777a28c` | `2f6041ed061f69c1cefb91f4ca616b4065aa04c5e263343c2a148aa066acbe38` |
| erin | `fb39b4282b44ac037f274ffbf9e0b7c13fe400f521e60535044212dbacb18ea1` | `80d616b3521f0682142fa453ac1a7ac9f2e0dca7a238ffe0cae784a4cd0c9b8f` | `be5df34af4125160c75cd67a5181cc1b6d9205710214591349104dda7b3b5b5e` |
| faythe | `e5c9abe2d5136e54398f5057649bb9551dff16200c235f84047bbad8ee393c35` | `5423696be31cb8afe74a229a6dfc0a63971d48ddca47a36160370037a501957f` | `5103abcc7567d80be4d16f817810f36558ae60ad4dc0aef4dddefd9b5fb1c0d5` |

Domain-separation label (hex): `4b53412d53544d542d5349472d763100`

### DV-1 — definition `supply-chain` v1, definer Alice

DefinitionId = SHA-256(body) = `517007656a617b3b5ab7cc376275a46ad88d14594f6846df88a34f2c8b3a7175`

```
a401582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b9026c737570706c792d636861696e03613105838201a701706275696c642d70726f76656e616e6365020103a262656e704275696c642070726f76656e616e6365626573781e50726f636564656e636961206465206c6120636f6d70696c616369c3b36e04a262656e781b486f772074686520617274696661637420776173206275696c742e626573781f43c3b36d6f20736520636f6d70696cc3b320656c2061727465666163746f2e0683a3016c726570726f64756369626c6502a262656e6c526570726f64756369626c656265736c526570726f64756369626c6503a262656e78296275696c7420726570726f64756369626c792066726f6d207075626c697368656420736f75726365736265737838636f6d70696c61646f20646520666f726d6120726570726f64756369626c65206465736465206675656e746573207075626c696361646173a30168617474657374656402a162656e68417474657374656403a162656e781d6275696c7420627920616e20617474657374656420706970656c696e65a3016a756e766572696669656402a162656e6a556e766572696669656403a162656e736f726967696e206e6f7420766572696669656408020981a2016a70726f76656e616e636502a162656e782e446f6573207468652070726f76656e616e6365206e616d6520746865206578706563746564206275696c6465723f8201a601676f7574636f6d65020103a162656e6e526576696577206f7574636f6d6504a162656e781a57686174206120726576696577657220636f6e636c756465642e0683a30167617070726f766502a162656e67417070726f766503a162656e7819726561647920746f207075626c697368206173206275696c74a301676368616e67657302a162656e6f52657175657374206368616e67657303a162656e78196e6f742072656164793b206368616e676573206e6565646564a3016672656a65637402a162656e6652656a65637403a162656e756d757374206e6f74206265207075626c697368656408008202a7017372656c656173652d6174746573746174696f6e020403a10181020481a201a102706275696c642d70726f76656e616e636502f5051a00278d0008a262656e78327b736179737d20617474657374732074686174207b746869737d20776173207b6275696c642d70726f76656e616e63657d2e62657378337b736179737d2061746573746967756120717565207b746869737d20667565207b6275696c642d70726f76656e616e63657d2e09a162656e7352656c65617365206174746573746174696f6e
```

### DV-2 — definition `names` v1, definer Alice

DefinitionId = SHA-256(body) = `de31bf2eb08018aa6a24175a240a6d1fc5d56561bef8b45201b6b075064cf741`

```
a401582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b902656e616d657303613105818201a501646e616d65020303a162656e644e616d6504a162656e7822576861742074686520737065616b65722063616c6c7320746865207461726765742e0800
```

### DV-3 — definition `library-review` v1, definer Dave

DefinitionId = SHA-256(body) = `bf49683b008a99fcdd3e2d2068b14b56b5cdca3c08d8724613ff5969d4f6f73f`

```
a4015820d5f0b21718b21f79648f7f4a0325288209e6fd37fa2f90f9d29c4229e371f8c7026e6c6962726172792d72657669657703613105858201a601687265766965776564020103a262656e68526576696577656462657368526576697361646f04a262656e783b57686574686572206120706572736f6e2068617320636865636b656420746865207265636f726420616761696e73742069747320736f757263652e6265737835536920756e6120706572736f6e6120686120636f74656a61646f20656c20726567697374726f20636f6e207375206675656e74652e0683a3016379657302a262656e635965736265736353c3ad03a262656e7822636865636b656420696e2066756c6c20616761696e73742069747320736f757263656265737823636f74656a61646f20706f7220636f6d706c65746f20636f6e207375206675656e7465a301677061727469616c02a262656e66506172746c7962657368456e20706172746503a262656e7822636865636b656420696e207061727420616761696e73742069747320736f75726365626573781f636f74656a61646f20656e20706172746520636f6e207375206675656e7465a301626e6f02a262656e624e6f626573624e6f03a262656e781e6e6f7420636865636b656420616761696e73742069747320736f7572636562657378196e6f20636f74656a61646f20636f6e207375206675656e746508028201a501657469746c65020303a162656e655469746c6504a162656e781e54686520776f726b2773207469746c65206173207075626c69736865642e08008201a60164776f726b020903a262656e64576f726b626573644f62726104a262656e783041207075626c697368656420776f726b2c206964656e74696669656420627920697473206465736372697074696f6e2e6265737835556e61206f627261207075626c69636164612c206964656e746966696361646120706f7220737520646573637269706369c3b36e2e08000b81a501657469746c6502a102657469746c6503f504a162656e655469746c6505a162656e77546865207469746c65206173207075626c69736865642e8201a501676c6f6361746f72020303a262656e674c6f6361746f726265736b4c6f63616c697a61646f7204a262656e78325768657265206120636f7079206d617920626520666f756e642e2045766964656e63652c206e6f74206964656e746974792e626573783744c3b36e64652070756564652068616c6c6172736520756e6120636f7069612e20496e646963696f2c206e6f206964656e74696461642e08008202a6016f7265636f72642d7265766965776564020403a1018202060482a201a10268726576696577656402f5a201a102676c6f6361746f7202f408a262656e782b7b736179737d2073617973207b746869737d2069732072657669657765643a207b72657669657765647d2e62657378327b736179737d206469636520717565207b746869737d20657374c3a120726576697361646f3a207b72657669657765647d2e09a262656e6f5265636f726420726576696577656462657371526567697374726f20726576697361646f
```

### DV-4 — definition `naming` v1, definer Alice; `name` has base kind 12

DefinitionId = SHA-256(body) = `eaf0ec4440c9c9bfbead12db82f44d1bd4ad74472f6c6014673c25f62a296729`

```
a401582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b902666e616d696e6703613105818201a501646e616d65020c03a262656e644e616d65626573664e6f6d62726504a262656e7842576861742074686520737065616b65722063616c6c7320746865207461726765742c20696e2074686520737065616b65722773206f776e206e616d6573706163652e626573784443c3b36d6f206c6c616d6120656c206861626c616e746520616c2064657374696e6f2c20656e2073752070726f70696f206573706163696f206465206e6f6d627265732e0800
```

### DV-5 — definition `library-review` v2, definer Dave; supersedes DV-3

DefinitionId = SHA-256(body) = `b57a38821635d7637373727904c01d8d0dc82496293bf6217a070825d71f8be2`

```
a4015820d5f0b21718b21f79648f7f4a0325288209e6fd37fa2f90f9d29c4229e371f8c7026e6c6962726172792d72657669657703613205858201a7016d7265636f72642d726576696577020103a262656e6d5265636f72642072657669657762657376526576697369c3b36e2064656c20726567697374726f04a262656e7838486f77206661722061206c696272617279207265636f72642077617320636865636b656420616761696e73742069747320736f757263652e62657378474861737461207175c3a92070756e746f20736520636f74656ac3b320756e20726567697374726f206465206c61206269626c696f7465636120636f6e207375206675656e74652e0683a30168726576696577656402a262656e68526576696577656462657368526576697361646f03a262656e78257265616420616761696e73742069747320736f7572636520616e6420636f6e6669726d65646265737823636f74656a61646f20636f6e207375206675656e7465207920636f6e6669726d61646fa3016a73756d6d6172697a656402a262656e6a53756d6d6172697a656462657368526573756d69646f03a262656e782b73756d6d6172697a65642c20627574206e6f74207265616420616761696e73742069747320736f757263656265737828726573756d69646f2c207065726f206e6f20636f74656a61646f20636f6e207375206675656e7465a3016a756e766572696669656402a262656e6a556e76657269666965646265736d53696e2076657269666963617203a262656e781e6e6f7420636865636b656420616761696e73742069747320736f7572636562657378196e6f20636f74656a61646f20636f6e207375206675656e746508020981a20166736f7572636502a262656e783d446f207468652062797465732074686174207765726520726561642068617665207468652064696765737420746865207265636f7264206e616d65733f626573783dc2bf5469656e656e206c6f73206279746573206c65c3ad646f7320656c20726573756d656e20717565206e6f6d62726120656c20726567697374726f3f8201a501657469746c65020303a162656e655469746c6504a162656e781e54686520776f726b2773207469746c65206173207075626c69736865642e08008201a60164776f726b020903a262656e64576f726b626573644f62726104a262656e783041207075626c697368656420776f726b2c206964656e74696669656420627920697473206465736372697074696f6e2e6265737835556e61206f627261207075626c69636164612c206964656e746966696361646120706f7220737520646573637269706369c3b36e2e08000b81a501657469746c6502a102657469746c6503f504a162656e655469746c6505a162656e77546865207469746c65206173207075626c69736865642e8201a501676c6f6361746f72020303a262656e674c6f6361746f726265736b4c6f63616c697a61646f7204a262656e78325768657265206120636f7079206d617920626520666f756e642e2045766964656e63652c206e6f74206964656e746974792e626573783744c3b36e64652070756564652068616c6c6172736520756e6120636f7069612e20496e646963696f2c206e6f206964656e74696461642e08008202a7016f7265636f72642d7265766965776564020403a1018202060482a201a1026d7265636f72642d72657669657702f5a201a102676c6f6361746f7202f4051a01e1338008a262656e782f7b736179737d20617474657374732074686174207b746869737d20776173207b7265636f72642d7265766965777d2e62657378307b736179737d2061746573746967756120717565207b746869737d20667565207b7265636f72642d7265766965777d2e09a262656e6f5265636f726420726576696577656462657371526567697374726f20726576697361646f
```

### DV-6 — definition `communities` v1, definer commons; `member` has base kind 13

DefinitionId = SHA-256(body) = `5bb9286c754a8ab7751832bbb1db1c576dd08bdc40a71ee057147f298fb680ef`

```
a40158208d8f3ec2379951ebbb10ab2a17b0b85416f76e570895452ad0fe500e2989d12c026b636f6d6d756e697469657303613105818201a501666d656d626572020d03a262656e694d656d626572206f666265736a4d69656d62726f20646504a262656e784354686520636f6d6d756e6974792077686f7365206b6579206973207468652076616c756520636f756e747320746865207461726765742061732061206d656d6265722e62657378434c6120636f6d756e69646164206375796120636c61766520657320656c2076616c6f72206375656e746120616c2064657374696e6f20636f6d6f206d69656d62726f2e0802
```

### TV-1 — key-publish: Alice publishes her Ed25519 key; this = says = SHA-256(pub); the envelope carries pub

- signer: alice
- statement digest = SHA-256(TBS): `66127ad345e8575fcb7d626b4171e6f26e94cc4bb24dfa6478fbebd24f6f89ed`
- TBS:
```
a60101020103582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b9048201582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b905a20119022b031a02dc210006a101a20101025820d75a980182b10ab7d54bfed3c964073a0ee172f3daa62325af021a68f707511a
```
- signature over DS ‖ TBS:
```
87401657335ec9c1754ea381abc7c0b084c80583afce4e4ef9e21c01b8bc77e029480bfafc51a456109f3ed9541a0c9fa54c1c39f3bb56bfa9c4ea6c570ef101
```
- envelope `[suite, says, tbs, sig, ? pub]`:
```
8501582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b95882a60101020103582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b9048201582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b905a20119022b031a02dc210006a101a20101025820d75a980182b10ab7d54bfed3c964073a0ee172f3daa62325af021a68f707511a584087401657335ec9c1754ea381abc7c0b084c80583afce4e4ef9e21c01b8bc77e029480bfafc51a456109f3ed9541a0c9fa54c1c39f3bb56bfa9c4ea6c570ef1015820d75a980182b10ab7d54bfed3c964073a0ee172f3daa62325af021a68f707511a
```
- expected: **accept**

### TV-2 — self: label Alice, uses [statements], controller person (a self-claim)

- signer: alice
- statement digest = SHA-256(TBS): `91877221d7ea2743d9d802bce179aaaac9ff1e818d07a4a2d42ef7cee35efb8b`
- TBS:
```
a60102020103582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b9048201582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b905a20119022b031a02dc210006a30265416c6963650381010501
```
- signature over DS ‖ TBS:
```
3ff5e983aeefc3d5d451aa05493d843e6a22eaeefeefea2066fd4e5bf40b86f974cfc626c97a03bb8b2e4cb7b70aefb3199595d0b2c597881ff5f56ae4a0630c
```
- envelope `[suite, says, tbs, sig, ? pub]`:
```
8401582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b95867a60102020103582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b9048201582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b905a20119022b031a02dc210006a30265416c696365038101050158403ff5e983aeefc3d5d451aa05493d843e6a22eaeefeefea2066fd4e5bf40b86f974cfc626c97a03bb8b2e4cb7b70aefb3199595d0b2c597881ff5f56ae4a0630c
```
- expected: **accept**

### TV-3 — define: Alice publishes definition DV-1 by its DefinitionId

- signer: alice
- statement digest = SHA-256(TBS): `2d200d1936d1d69945774e0c02662f25263fe4a07b11636643cfd0336fbaa97c`
- TBS:
```
a60108020103582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b90482045820517007656a617b3b5ab7cc376275a46ad88d14594f6846df88a34f2c8b3a717505a20119022d031a02ddff2006a2016c737570706c792d636861696e026131
```
- signature over DS ‖ TBS:
```
8e08134764f37f17a2042ef965a74e5d46464db9d154772a78cb8a1c8e4bd3c4809709efef19b94bf621ca9cf6510b73f90585d3cb5a704b6303801b27513f06
```
- envelope `[suite, says, tbs, sig, ? pub]`:
```
8401582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b9586ca60108020103582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b90482045820517007656a617b3b5ab7cc376275a46ad88d14594f6846df88a34f2c8b3a717505a20119022d031a02ddff2006a2016c737570706c792d636861696e02613158408e08134764f37f17a2042ef965a74e5d46464db9d154772a78cb8a1c8e4bd3c4809709efef19b94bf621ca9cf6510b73f90585d3cb5a704b6303801b27513f06
```
- expected: **accept**

### TV-4 — attestation about an ARTIFACT digest (not a key): build-provenance = reproducible

- signer: alice
- statement digest = SHA-256(TBS): `c539ace6b96e917b73074266f4ec46c69d07348c8d75d1660cbbaa6a1aaf6922`
- TBS:
```
a60104020103582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b904830201582048dfc39586b0c4f9e905b3b60f59a30b7c0c7408e44f7cb4df2a09fbf3e67ba705a30119022d02190261031a02de295006a10181a201a2015820517007656a617b3b5ab7cc376275a46ad88d14594f6846df88a34f2c8b3a717502706275696c642d70726f76656e616e6365026c726570726f64756369626c65
```
- signature over DS ‖ TBS:
```
8f30ee4ef039d81813703a2b629bb60e5abfc5b82a07432594a2add6fb77d24ccb9a41d744022af89e5ce0ead553131929e2f66fbd1c2ec1869b2c4c91319c0f
```
- envelope `[suite, says, tbs, sig, ? pub]`:
```
8401582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b958a8a60104020103582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b904830201582048dfc39586b0c4f9e905b3b60f59a30b7c0c7408e44f7cb4df2a09fbf3e67ba705a30119022d02190261031a02de295006a10181a201a2015820517007656a617b3b5ab7cc376275a46ad88d14594f6846df88a34f2c8b3a717502706275696c642d70726f76656e616e6365026c726570726f64756369626c6558408f30ee4ef039d81813703a2b629bb60e5abfc5b82a07432594a2add6fb77d24ccb9a41d744022af89e5ce0ead553131929e2f66fbd1c2ec1869b2c4c91319c0f
```
- expected: **accept**

### TV-5 — trust: Carol trusts Alice about build-provenance in {reproducible, attested}; may delegate depth 1 within {reproducible}

- signer: carol
- statement digest = SHA-256(TBS): `723436bf3ca419bc57fdea0f2b6518f65d280d04c1928b618e9f70a58ce785e6`
- TBS:
```
a601050201035820c7b66369c87c115e8f8ab2fd27540d1a8a28cc475aab29b58ba0caf47910e207048201582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b905a20119022d031a02de376006a20181a201a2015820517007656a617b3b5ab7cc376275a46ad88d14594f6846df88a34f2c8b3a717502706275696c642d70726f76656e616e636503826c726570726f64756369626c6568617474657374656402a301010281a201a2015820517007656a617b3b5ab7cc376275a46ad88d14594f6846df88a34f2c8b3a717502706275696c642d70726f76656e616e636503816c726570726f64756369626c650519029d
```
- signature over DS ‖ TBS:
```
be4ed1ab94e2cc7ee4cef5af3936334a5bc5307b8c47e07b0e847b4e7b83e973cee0ec8b787626aae9c55d24c1d2812fd42473297a9763d384a980d62f773b0c
```
- envelope `[suite, says, tbs, sig, ? pub]`:
```
84015820c7b66369c87c115e8f8ab2fd27540d1a8a28cc475aab29b58ba0caf47910e20758fea601050201035820c7b66369c87c115e8f8ab2fd27540d1a8a28cc475aab29b58ba0caf47910e207048201582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b905a20119022d031a02de376006a20181a201a2015820517007656a617b3b5ab7cc376275a46ad88d14594f6846df88a34f2c8b3a717502706275696c642d70726f76656e616e636503826c726570726f64756369626c6568617474657374656402a301010281a201a2015820517007656a617b3b5ab7cc376275a46ad88d14594f6846df88a34f2c8b3a717502706275696c642d70726f76656e616e636503816c726570726f64756369626c650519029d5840be4ed1ab94e2cc7ee4cef5af3936334a5bc5307b8c47e07b0e847b4e7b83e973cee0ec8b787626aae9c55d24c1d2812fd42473297a9763d384a980d62f773b0c
```
- expected: **accept**

### TV-6 — review: Bob reviews statement TV-4 (target is a statement digest): outcome approve

- signer: bob
- statement digest = SHA-256(TBS): `2f983d3949a31904a1ca69c22f77d42de3dafe5fb415cd577770a9dc49cd153e`
- TBS:
```
a60109020103582039f713d0a644253f04529421b9f51b9b08979d08295959c4f3990ee617f5139f0482035820c539ace6b96e917b73074266f4ec46c69d07348c8d75d1660cbbaa6a1aaf692205a3011a02de538002190249031a02de538006a20181a201a2015820517007656a617b3b5ab7cc376275a46ad88d14594f6846df88a34f2c8b3a717502676f7574636f6d650267617070726f766502782570726f76656e616e6365206e616d657320746865206578706563746564206275696c646572
```
- signature over DS ‖ TBS:
```
c44ebdbb53321947f14d0fa3ecdcfbe543a2cdbeb52a42ce5402a32b4a4a20cf09ff11c4e966e508d53e353ec27f21a3d088e54c01f36be6d679cb2eb4f3cc0b
```
- envelope `[suite, says, tbs, sig, ? pub]`:
```
8401582039f713d0a644253f04529421b9f51b9b08979d08295959c4f3990ee617f5139f58c3a60109020103582039f713d0a644253f04529421b9f51b9b08979d08295959c4f3990ee617f5139f0482035820c539ace6b96e917b73074266f4ec46c69d07348c8d75d1660cbbaa6a1aaf692205a3011a02de538002190249031a02de538006a20181a201a2015820517007656a617b3b5ab7cc376275a46ad88d14594f6846df88a34f2c8b3a717502676f7574636f6d650267617070726f766502782570726f76656e616e6365206e616d657320746865206578706563746564206275696c6465725840c44ebdbb53321947f14d0fa3ecdcfbe543a2cdbeb52a42ce5402a32b4a4a20cf09ff11c4e966e508d53e353ec27f21a3d088e54c01f36be6d679cb2eb4f3cc0b
```
- expected: **accept**

### TV-7 — revoke: Alice revokes TV-4 by digest, effective 2026-10-21

- signer: alice
- statement digest = SHA-256(TBS): `ff6ea7c3945253db6eceb654775c432214d44b7e7414f33ae366e108eda5a766`
- TBS:
```
a60106020103582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b9048201582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b905a20119024b031a0302cd0006a1015820c539ace6b96e917b73074266f4ec46c69d07348c8d75d1660cbbaa6a1aaf6922
```
- signature over DS ‖ TBS:
```
01c19179c78a6b07811281b2661f40c2c6aff34899f91a990b6d0be0a19f5cca38bf31a9e31a62591384cf4493792b7438b935fd5d17515dc8017cd6b0e7b001
```
- envelope `[suite, says, tbs, sig, ? pub]`:
```
8401582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b9587ea60106020103582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b9048201582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b905a20119024b031a0302cd0006a1015820c539ace6b96e917b73074266f4ec46c69d07348c8d75d1660cbbaa6a1aaf6922584001c19179c78a6b07811281b2661f40c2c6aff34899f91a990b6d0be0a19f5cca38bf31a9e31a62591384cf4493792b7438b935fd5d17515dc8017cd6b0e7b001
```
- expected: **accept**

### TV-8 — rotate: Bob's old key names its successor; valid.issued orders statements around the rotation

- signer: bob
- statement digest = SHA-256(TBS): `2e5a65d97ae602151edf080639d4683fd3e3169a00ea44a1cdaf8048a7eac479`
- TBS:
```
a60107020103582039f713d0a644253f04529421b9f51b9b08979d08295959c4f3990ee617f5139f04820158209dcd2b600a6996b68623f46e19c60b6eb076c4a707df022e8479ef1d191b91f605a201190249031a0301434006a101706c6170746f70207265696e7374616c6c
```
- signature over DS ‖ TBS:
```
d03a7aee59a7e03d6d3d17df3b424d67bddef5b372aab58604cb2adb778a26bbdc0c9b87ae2f70bd26d05f23018375a4f0167ea2b2157b6f6c3e7304dd2e3f04
```
- envelope `[suite, says, tbs, sig, ? pub]`:
```
8401582039f713d0a644253f04529421b9f51b9b08979d08295959c4f3990ee617f5139f586da60107020103582039f713d0a644253f04529421b9f51b9b08979d08295959c4f3990ee617f5139f04820158209dcd2b600a6996b68623f46e19c60b6eb076c4a707df022e8479ef1d191b91f605a201190249031a0301434006a101706c6170746f70207265696e7374616c6c5840d03a7aee59a7e03d6d3d17df3b424d67bddef5b372aab58604cb2adb778a26bbdc0c9b87ae2f70bd26d05f23018375a4f0167ea2b2157b6f6c3e7304dd2e3f04
```
- expected: **accept**

### TV-9 — trust, threshold form: Carol trusts any 2 of {Alice, Bob, Dave}; this is absent; k = 2, n = 3

- signer: carol
- statement digest = SHA-256(TBS): `df30374857ae84d9085c2d19c36132d37206c804c10224c039e1d85fcd288137`
- TBS:
```
a501050201035820c7b66369c87c115e8f8ab2fd27540d1a8a28cc475aab29b58ba0caf47910e20705a20119022d031a02de457006a30181a201a2015820517007656a617b3b5ab7cc376275a46ad88d14594f6846df88a34f2c8b3a717502706275696c642d70726f76656e616e636503826c726570726f64756369626c656861747465737465640383582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b9582039f713d0a644253f04529421b9f51b9b08979d08295959c4f3990ee617f5139f5820d5f0b21718b21f79648f7f4a0325288209e6fd37fa2f90f9d29c4229e371f8c70402
```
- signature over DS ‖ TBS:
```
5ec34bb160dff6c0a5be6ca8e2855a660afbb6584692c80c6184bb2ddc7f1913a1c6f954f84751d0b61ff4269eb4b5f2e27b3d2eb138bfb976f7520ecc596a05
```
- envelope `[suite, says, tbs, sig, ? pub]`:
```
84015820c7b66369c87c115e8f8ab2fd27540d1a8a28cc475aab29b58ba0caf47910e20758f2a501050201035820c7b66369c87c115e8f8ab2fd27540d1a8a28cc475aab29b58ba0caf47910e20705a20119022d031a02de457006a30181a201a2015820517007656a617b3b5ab7cc376275a46ad88d14594f6846df88a34f2c8b3a717502706275696c642d70726f76656e616e636503826c726570726f64756369626c656861747465737465640383582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b9582039f713d0a644253f04529421b9f51b9b08979d08295959c4f3990ee617f5139f5820d5f0b21718b21f79648f7f4a0325288209e6fd37fa2f90f9d29c4229e371f8c7040258405ec34bb160dff6c0a5be6ca8e2855a660afbb6584692c80c6184bb2ddc7f1913a1c6f954f84751d0b61ff4269eb4b5f2e27b3d2eb138bfb976f7520ecc596a05
```
- expected: **accept**

### TV-10 — trust, threshold form at the upper bound: k = n = 3

- signer: carol
- statement digest = SHA-256(TBS): `0c53192a46fb496deb0b98b975ee494b1d47897780051c403af83fe1bc83c40f`
- TBS:
```
a501050201035820c7b66369c87c115e8f8ab2fd27540d1a8a28cc475aab29b58ba0caf47910e20705a20119022d031a02de457006a30181a201a2015820517007656a617b3b5ab7cc376275a46ad88d14594f6846df88a34f2c8b3a717502706275696c642d70726f76656e616e636503826c726570726f64756369626c656861747465737465640383582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b9582039f713d0a644253f04529421b9f51b9b08979d08295959c4f3990ee617f5139f5820d5f0b21718b21f79648f7f4a0325288209e6fd37fa2f90f9d29c4229e371f8c70403
```
- signature over DS ‖ TBS:
```
83a35968d1addde122a186f791c9cf0a9f2ba6aa592d6237515305ef80a337552e4cae9224614c3f809c6ea2d63ec2afe7def423003730913cef6e72f3687e00
```
- envelope `[suite, says, tbs, sig, ? pub]`:
```
84015820c7b66369c87c115e8f8ab2fd27540d1a8a28cc475aab29b58ba0caf47910e20758f2a501050201035820c7b66369c87c115e8f8ab2fd27540d1a8a28cc475aab29b58ba0caf47910e20705a20119022d031a02de457006a30181a201a2015820517007656a617b3b5ab7cc376275a46ad88d14594f6846df88a34f2c8b3a717502706275696c642d70726f76656e616e636503826c726570726f64756369626c656861747465737465640383582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b9582039f713d0a644253f04529421b9f51b9b08979d08295959c4f3990ee617f5139f5820d5f0b21718b21f79648f7f4a0325288209e6fd37fa2f90f9d29c4229e371f8c70403584083a35968d1addde122a186f791c9cf0a9f2ba6aa592d6237515305ef80a337552e4cae9224614c3f809c6ea2d63ec2afe7def423003730913cef6e72f3687e00
```
- expected: **accept**

### TV-11 — trust, threshold form at the lower bound: k = 1, and the fewest members allowed, n = 2

- signer: carol
- statement digest = SHA-256(TBS): `fe1578fca57f124acc4f89bb4b9dc5ac879bd63773800385c965b5ee4ff6b4e1`
- TBS:
```
a501050201035820c7b66369c87c115e8f8ab2fd27540d1a8a28cc475aab29b58ba0caf47910e20705a20119022d031a02de457006a30181a201a2015820517007656a617b3b5ab7cc376275a46ad88d14594f6846df88a34f2c8b3a717502706275696c642d70726f76656e616e636503826c726570726f64756369626c656861747465737465640382582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b9582039f713d0a644253f04529421b9f51b9b08979d08295959c4f3990ee617f5139f0401
```
- signature over DS ‖ TBS:
```
64484941d89c9e23863cd67a86c20a3d99aa495a5c7c4c2d0a4bf664146594ec7e4e37b0a0036386f9a9229ab1005ace789d06716febd7e16d89b9b26983b10d
```
- envelope `[suite, says, tbs, sig, ? pub]`:
```
84015820c7b66369c87c115e8f8ab2fd27540d1a8a28cc475aab29b58ba0caf47910e20758d0a501050201035820c7b66369c87c115e8f8ab2fd27540d1a8a28cc475aab29b58ba0caf47910e20705a20119022d031a02de457006a30181a201a2015820517007656a617b3b5ab7cc376275a46ad88d14594f6846df88a34f2c8b3a717502706275696c642d70726f76656e616e636503826c726570726f64756369626c656861747465737465640382582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b9582039f713d0a644253f04529421b9f51b9b08979d08295959c4f3990ee617f5139f0401584064484941d89c9e23863cd67a86c20a3d99aa495a5c7c4c2d0a4bf664146594ec7e4e37b0a0036386f9a9229ab1005ace789d06716febd7e16d89b9b26983b10d
```
- expected: **accept**

### TV-12 — define: Alice publishes definition DV-2 by its DefinitionId

- signer: alice
- statement digest = SHA-256(TBS): `7eff2232fc8f286f62da04e35d05a4998bf2b281270256f85e119abb97cfd93d`
- TBS:
```
a60108020103582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b90482045820de31bf2eb08018aa6a24175a240a6d1fc5d56561bef8b45201b6b075064cf74105a20119022d031a02de619006a201656e616d6573026131
```
- signature over DS ‖ TBS:
```
cf7a47cc54397d7c735a580b5da442eac9fa9c2b94f366669258e18b0a3120b5b99437d89cee6a6118fefe7687b609656823e36ea11e401829b4a2757904c107
```
- envelope `[suite, says, tbs, sig, ? pub]`:
```
8401582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b95865a60108020103582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b90482045820de31bf2eb08018aa6a24175a240a6d1fc5d56561bef8b45201b6b075064cf74105a20119022d031a02de619006a201656e616d65730261315840cf7a47cc54397d7c735a580b5da442eac9fa9c2b94f366669258e18b0a3120b5b99437d89cee6a6118fefe7687b609656823e36ea11e401829b4a2757904c107
```
- expected: **accept**

### TV-13 — attestation about a KEY: Alice says Bob's key has name "fred" (the NameCert role, ARCH-0002 P6)

- signer: alice
- statement digest = SHA-256(TBS): `95eda0cbbc8359b12f136b81f002806b04b8bdfbcd4a4484c635a9bb68e48ceb`
- TBS:
```
a60104020103582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b9048201582039f713d0a644253f04529421b9f51b9b08979d08295959c4f3990ee617f5139f05a20119022d031a02de6fa006a10181a201a2015820de31bf2eb08018aa6a24175a240a6d1fc5d56561bef8b45201b6b075064cf74102646e616d65026466726564
```
- signature over DS ‖ TBS:
```
1f880dd24d488638117b37af44659458dcce10d412811398f2fd8e6c7990d35c60708ad0470dbaf2e7eb18ebc83392bd55463983cacdc000c516012d5e64d30b
```
- envelope `[suite, says, tbs, sig, ? pub]`:
```
8401582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b9588fa60104020103582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b9048201582039f713d0a644253f04529421b9f51b9b08979d08295959c4f3990ee617f5139f05a20119022d031a02de6fa006a10181a201a2015820de31bf2eb08018aa6a24175a240a6d1fc5d56561bef8b45201b6b075064cf74102646e616d6502646672656458401f880dd24d488638117b37af44659458dcce10d412811398f2fd8e6c7990d35c60708ad0470dbaf2e7eb18ebc83392bd55463983cacdc000c516012d5e64d30b
```
- expected: **accept**

### TV-14 — trust: Alice trusts Bob about build-provenance in {attested}; outside TV-5's may-delegate ranges, so widening (SPEC-0004 §6.3 item 4)

- signer: alice
- statement digest = SHA-256(TBS): `f9760edd43873a1aa89090c49f73653c7e3e1ecc49f4819d416aa04d794741d6`
- TBS:
```
a60105020103582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b9048201582039f713d0a644253f04529421b9f51b9b08979d08295959c4f3990ee617f5139f05a30119022d02190261031a02e0a22006a10181a201a2015820517007656a617b3b5ab7cc376275a46ad88d14594f6846df88a34f2c8b3a717502706275696c642d70726f76656e616e63650381686174746573746564
```
- signature over DS ‖ TBS:
```
f33097633532b17ff5c7ef61377093c334dec35b65550b932553c4b9cfa03c7f9b6ad7756f6cc2f10f0e7b5fb615648d40d51d6fb683bb1aedb1c8cf48314602
```
- envelope `[suite, says, tbs, sig, ? pub]`:
```
8401582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b958a4a60105020103582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b9048201582039f713d0a644253f04529421b9f51b9b08979d08295959c4f3990ee617f5139f05a30119022d02190261031a02e0a22006a10181a201a2015820517007656a617b3b5ab7cc376275a46ad88d14594f6846df88a34f2c8b3a717502706275696c642d70726f76656e616e636503816861747465737465645840f33097633532b17ff5c7ef61377093c334dec35b65550b932553c4b9cfa03c7f9b6ad7756f6cc2f10f0e7b5fb615648d40d51d6fb683bb1aedb1c8cf48314602
```
- expected: **accept**

### TV-15 — attestation: Bob says the artifact's build-provenance is attested

- signer: bob
- statement digest = SHA-256(TBS): `301b2f78438e1d64903d5e25e541df06aca28148c95b75550dc7e84c3265afde`
- TBS:
```
a60104020103582039f713d0a644253f04529421b9f51b9b08979d08295959c4f3990ee617f5139f04830201582048dfc39586b0c4f9e905b3b60f59a30b7c0c7408e44f7cb4df2a09fbf3e67ba705a30119022d02190261031a02e0be4006a10181a201a2015820517007656a617b3b5ab7cc376275a46ad88d14594f6846df88a34f2c8b3a717502706275696c642d70726f76656e616e636502686174746573746564
```
- signature over DS ‖ TBS:
```
5af2cb3507de8db280c61401d93210a2e1b144721cb31812f9bd7cb3d59609fbed2f4c19a68b302b74c8064dd1e5a66046a53ab1ebd029ab62cb1641ec15c101
```
- envelope `[suite, says, tbs, sig, ? pub]`:
```
8401582039f713d0a644253f04529421b9f51b9b08979d08295959c4f3990ee617f5139f58a4a60104020103582039f713d0a644253f04529421b9f51b9b08979d08295959c4f3990ee617f5139f04830201582048dfc39586b0c4f9e905b3b60f59a30b7c0c7408e44f7cb4df2a09fbf3e67ba705a30119022d02190261031a02e0be4006a10181a201a2015820517007656a617b3b5ab7cc376275a46ad88d14594f6846df88a34f2c8b3a717502706275696c642d70726f76656e616e63650268617474657374656458405af2cb3507de8db280c61401d93210a2e1b144721cb31812f9bd7cb3d59609fbed2f4c19a68b302b74c8064dd1e5a66046a53ab1ebd029ab62cb1641ec15c101
```
- expected: **accept**

### TV-16 — trust: Alice trusts Bob about build-provenance in {reproducible}, no may-delegate: within TV-5, one hop only

- signer: alice
- statement digest = SHA-256(TBS): `91a3a2ae9b1d5dd1abfaf20add65860b6a780244d58d325a2b5001f936b6c5d1`
- TBS:
```
a60105020103582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b9048201582039f713d0a644253f04529421b9f51b9b08979d08295959c4f3990ee617f5139f05a30119022d02190261031a02e0b03006a10181a201a2015820517007656a617b3b5ab7cc376275a46ad88d14594f6846df88a34f2c8b3a717502706275696c642d70726f76656e616e636503816c726570726f64756369626c65
```
- signature over DS ‖ TBS:
```
1e13a18450e9c23749fb42e5c4e57077dcda687982f45f2840ad9467bdfe28ab0d54de53a5b643f7aa91d21ba13a26cdcfc1877fa9feb0093a9574d86f789e06
```
- envelope `[suite, says, tbs, sig, ? pub]`:
```
8401582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b958a8a60105020103582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b9048201582039f713d0a644253f04529421b9f51b9b08979d08295959c4f3990ee617f5139f05a30119022d02190261031a02e0b03006a10181a201a2015820517007656a617b3b5ab7cc376275a46ad88d14594f6846df88a34f2c8b3a717502706275696c642d70726f76656e616e636503816c726570726f64756369626c6558401e13a18450e9c23749fb42e5c4e57077dcda687982f45f2840ad9467bdfe28ab0d54de53a5b643f7aa91d21ba13a26cdcfc1877fa9feb0093a9574d86f789e06
```
- expected: **accept**

### TV-17 — attestation: Bob says the artifact's build-provenance is reproducible

- signer: bob
- statement digest = SHA-256(TBS): `f989c563610a233bb88537324c9b3cfd9f95e0582c09778e4f5a4f8b80927eb2`
- TBS:
```
a60104020103582039f713d0a644253f04529421b9f51b9b08979d08295959c4f3990ee617f5139f04830201582048dfc39586b0c4f9e905b3b60f59a30b7c0c7408e44f7cb4df2a09fbf3e67ba705a30119022d02190261031a02e0cc5006a10181a201a2015820517007656a617b3b5ab7cc376275a46ad88d14594f6846df88a34f2c8b3a717502706275696c642d70726f76656e616e6365026c726570726f64756369626c65
```
- signature over DS ‖ TBS:
```
aa2c6d5bece36a873b84419b6f927dd3ccb873dbe19aee14a20ae7156699f4af43383defbbaef0b54a49ac6c8862819194352f27763bc144f31687bf62b9de0c
```
- envelope `[suite, says, tbs, sig, ? pub]`:
```
8401582039f713d0a644253f04529421b9f51b9b08979d08295959c4f3990ee617f5139f58a8a60104020103582039f713d0a644253f04529421b9f51b9b08979d08295959c4f3990ee617f5139f04830201582048dfc39586b0c4f9e905b3b60f59a30b7c0c7408e44f7cb4df2a09fbf3e67ba705a30119022d02190261031a02e0cc5006a10181a201a2015820517007656a617b3b5ab7cc376275a46ad88d14594f6846df88a34f2c8b3a717502706275696c642d70726f76656e616e6365026c726570726f64756369626c655840aa2c6d5bece36a873b84419b6f927dd3ccb873dbe19aee14a20ae7156699f4af43383defbbaef0b54a49ac6c8862819194352f27763bc144f31687bf62b9de0c
```
- expected: **accept**

### TV-18 — trust: Bob trusts Dave about build-provenance in {reproducible}; Bob holds no delegation, so depth (§6.3 item 3)

- signer: bob
- statement digest = SHA-256(TBS): `945f160a7b396c7946e1eee931c0ba353d3d3549f397a1a5a0d958eca0165785`
- TBS:
```
a60105020103582039f713d0a644253f04529421b9f51b9b08979d08295959c4f3990ee617f5139f0482015820d5f0b21718b21f79648f7f4a0325288209e6fd37fa2f90f9d29c4229e371f8c705a30119022d02190261031a02e0da6006a10181a201a2015820517007656a617b3b5ab7cc376275a46ad88d14594f6846df88a34f2c8b3a717502706275696c642d70726f76656e616e636503816c726570726f64756369626c65
```
- signature over DS ‖ TBS:
```
1c8bd2d23d0bfbfd45e78dfe1e52abb86f54ea7aaa0aa749c6b8a54a18af30296d1a731a6bc604eab221d7768112da77a06a7bda725407d51207f2b011282f01
```
- envelope `[suite, says, tbs, sig, ? pub]`:
```
8401582039f713d0a644253f04529421b9f51b9b08979d08295959c4f3990ee617f5139f58a8a60105020103582039f713d0a644253f04529421b9f51b9b08979d08295959c4f3990ee617f5139f0482015820d5f0b21718b21f79648f7f4a0325288209e6fd37fa2f90f9d29c4229e371f8c705a30119022d02190261031a02e0da6006a10181a201a2015820517007656a617b3b5ab7cc376275a46ad88d14594f6846df88a34f2c8b3a717502706275696c642d70726f76656e616e636503816c726570726f64756369626c6558401c8bd2d23d0bfbfd45e78dfe1e52abb86f54ea7aaa0aa749c6b8a54a18af30296d1a731a6bc604eab221d7768112da77a06a7bda725407d51207f2b011282f01
```
- expected: **accept**

### TV-19 — attestation: Dave says the artifact's build-provenance is reproducible

- signer: dave
- statement digest = SHA-256(TBS): `887fc4b19da9fe1ffca8eb37bbd988c35b9ab4f3d10276fff6660afc1b5dd860`
- TBS:
```
a601040201035820d5f0b21718b21f79648f7f4a0325288209e6fd37fa2f90f9d29c4229e371f8c704830201582048dfc39586b0c4f9e905b3b60f59a30b7c0c7408e44f7cb4df2a09fbf3e67ba705a30119022d02190261031a02e0e87006a10181a201a2015820517007656a617b3b5ab7cc376275a46ad88d14594f6846df88a34f2c8b3a717502706275696c642d70726f76656e616e6365026c726570726f64756369626c65
```
- signature over DS ‖ TBS:
```
a2b92707c466829186749934b63edb87ef50e713952a6ace1d260a8a3bb6ad3279136dbec59ddd3afb419e73073cfb5a8077b0affef0b18d2707fd276a7aae04
```
- envelope `[suite, says, tbs, sig, ? pub]`:
```
84015820d5f0b21718b21f79648f7f4a0325288209e6fd37fa2f90f9d29c4229e371f8c758a8a601040201035820d5f0b21718b21f79648f7f4a0325288209e6fd37fa2f90f9d29c4229e371f8c704830201582048dfc39586b0c4f9e905b3b60f59a30b7c0c7408e44f7cb4df2a09fbf3e67ba705a30119022d02190261031a02e0e87006a10181a201a2015820517007656a617b3b5ab7cc376275a46ad88d14594f6846df88a34f2c8b3a717502706275696c642d70726f76656e616e6365026c726570726f64756369626c655840a2b92707c466829186749934b63edb87ef50e713952a6ace1d260a8a3bb6ad3279136dbec59ddd3afb419e73073cfb5a8077b0affef0b18d2707fd276a7aae04
```
- expected: **accept**

### TV-20 — trust: Alice trusts Bob about {reproducible} with may-delegate depth 1; TV-5 left Alice depth 1, so at most 0 may pass on: widening (§6.3 item 6)

- signer: alice
- statement digest = SHA-256(TBS): `c481e1c3ea5bec415ee0483f5c706d0d72015634e207c9aa9497a8cea60b1279`
- TBS:
```
a60105020103582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b9048201582039f713d0a644253f04529421b9f51b9b08979d08295959c4f3990ee617f5139f05a30119022d02190261031a02e0f68006a20181a201a2015820517007656a617b3b5ab7cc376275a46ad88d14594f6846df88a34f2c8b3a717502706275696c642d70726f76656e616e636503816c726570726f64756369626c6502a10101
```
- signature over DS ‖ TBS:
```
a40aa8f3d2fc416b2108c6b93eaf732719db7a6bf94fc979f054a3028f5ff2cfd5a87844f8c1d1f2a2c3b3f6503be5eb83db2f90f1a2b094f639c874543c8702
```
- envelope `[suite, says, tbs, sig, ? pub]`:
```
8401582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b958aca60105020103582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b9048201582039f713d0a644253f04529421b9f51b9b08979d08295959c4f3990ee617f5139f05a30119022d02190261031a02e0f68006a20181a201a2015820517007656a617b3b5ab7cc376275a46ad88d14594f6846df88a34f2c8b3a717502706275696c642d70726f76656e616e636503816c726570726f64756369626c6502a101015840a40aa8f3d2fc416b2108c6b93eaf732719db7a6bf94fc979f054a3028f5ff2cfd5a87844f8c1d1f2a2c3b3f6503be5eb83db2f90f1a2b094f639c874543c8702
```
- expected: **accept**

### TV-21 — define: Dave, the library lead, publishes definition DV-3 `library-review`

- signer: dave
- statement digest = SHA-256(TBS): `556f357b90a68515972ec97a6d8fb4193ef576cb0e4b8f9dcd5ac4791542db81`
- TBS:
```
a601080201035820d5f0b21718b21f79648f7f4a0325288209e6fd37fa2f90f9d29c4229e371f8c70482045820bf49683b008a99fcdd3e2d2068b14b56b5cdca3c08d8724613ff5969d4f6f73f05a201190231031a02e3452006a2016e6c6962726172792d726576696577026131
```
- signature over DS ‖ TBS:
```
09f743fca2b1f21b5154945188a96cc736bc0396b21c38b38756c2be80afea8cb8bd68887705f74ccd4c8647f91c36724e0d835e381ebacb81d920ce95695c01
```
- envelope `[suite, says, tbs, sig, ? pub]`:
```
84015820d5f0b21718b21f79648f7f4a0325288209e6fd37fa2f90f9d29c4229e371f8c7586ea601080201035820d5f0b21718b21f79648f7f4a0325288209e6fd37fa2f90f9d29c4229e371f8c70482045820bf49683b008a99fcdd3e2d2068b14b56b5cdca3c08d8724613ff5969d4f6f73f05a201190231031a02e3452006a2016e6c6962726172792d726576696577026131584009f743fca2b1f21b5154945188a96cc736bc0396b21c38b38756c2be80afea8cb8bd68887705f74ccd4c8647f91c36724e0d835e381ebacb81d920ce95695c01
```
- expected: **accept**

### TV-22 — trust: Carol, a reader, trusts Dave about reviewed (unbounded), may delegate depth 1; her anchor in context `library`

- signer: carol
- statement digest = SHA-256(TBS): `11c3cc6e9e39114481115e2b66ff8a8f7428a50f47758c8c89b6c2ab44cdf07d`
- TBS:
```
a601050201035820c7b66369c87c115e8f8ab2fd27540d1a8a28cc475aab29b58ba0caf47910e2070482015820d5f0b21718b21f79648f7f4a0325288209e6fd37fa2f90f9d29c4229e371f8c705a3011902310219029d031a02e3533006a20181a101a2015820bf49683b008a99fcdd3e2d2068b14b56b5cdca3c08d8724613ff5969d4f6f73f0268726576696577656402a10101
```
- signature over DS ‖ TBS:
```
b1067edfa45f0d8c3ddf82e316f95fe247217631ff858b31032a30a8d89736eb9ed21173ae75cdae4be17e1507bcc130943d10488f51a9de0e4d30ab589d3305
```
- envelope `[suite, says, tbs, sig, ? pub]`:
```
84015820c7b66369c87c115e8f8ab2fd27540d1a8a28cc475aab29b58ba0caf47910e2075895a601050201035820c7b66369c87c115e8f8ab2fd27540d1a8a28cc475aab29b58ba0caf47910e2070482015820d5f0b21718b21f79648f7f4a0325288209e6fd37fa2f90f9d29c4229e371f8c705a3011902310219029d031a02e3533006a20181a101a2015820bf49683b008a99fcdd3e2d2068b14b56b5cdca3c08d8724613ff5969d4f6f73f0268726576696577656402a101015840b1067edfa45f0d8c3ddf82e316f95fe247217631ff858b31032a30a8d89736eb9ed21173ae75cdae4be17e1507bcc130943d10488f51a9de0e4d30ab589d3305
```
- expected: **accept**

### TV-23 — trust: Dave delegates reviewed in {partial} to Bob, a student reviewer

- signer: dave
- statement digest = SHA-256(TBS): `2c9429693877eedd69bf198d8c5d47ec23f905cc949e0e722fc2cbc312e52746`
- TBS:
```
a601050201035820d5f0b21718b21f79648f7f4a0325288209e6fd37fa2f90f9d29c4229e371f8c7048201582039f713d0a644253f04529421b9f51b9b08979d08295959c4f3990ee617f5139f05a3011902310219029d031a02e3614006a10181a201a2015820bf49683b008a99fcdd3e2d2068b14b56b5cdca3c08d8724613ff5969d4f6f73f026872657669657765640381677061727469616c
```
- signature over DS ‖ TBS:
```
6c0cdbc09eeae6b8d5299b7a0e9d7a6e9b177c1af2b3c39615342e991013d74aae8c5ebd76ea9e5307b40e2a6a4eeb717ca6fc2225a83f025e28596dd8ffdd0d
```
- envelope `[suite, says, tbs, sig, ? pub]`:
```
84015820d5f0b21718b21f79648f7f4a0325288209e6fd37fa2f90f9d29c4229e371f8c7589ba601050201035820d5f0b21718b21f79648f7f4a0325288209e6fd37fa2f90f9d29c4229e371f8c7048201582039f713d0a644253f04529421b9f51b9b08979d08295959c4f3990ee617f5139f05a3011902310219029d031a02e3614006a10181a201a2015820bf49683b008a99fcdd3e2d2068b14b56b5cdca3c08d8724613ff5969d4f6f73f026872657669657765640381677061727469616c58406c0cdbc09eeae6b8d5299b7a0e9d7a6e9b177c1af2b3c39615342e991013d74aae8c5ebd76ea9e5307b40e2a6a4eeb717ca6fc2225a83f025e28596dd8ffdd0d
```
- expected: **accept**

### TV-24 — attestation: Bob says the record has reviewed = yes, from template record-reviewed; outside his scope

- signer: bob
- statement digest = SHA-256(TBS): `17ce8512505a92385201daf0205366ba6e27fa62a64016e609b0f4f93f7deaf0`
- TBS:
```
a60104020103582039f713d0a644253f04529421b9f51b9b08979d08295959c4f3990ee617f5139f04830201582060cec9d66dd8f1f2fbc27dcbe11e21b8c8c916f978ad4fdf1ec8195a58baf5ee05a3011902310219029d031a02e37d6006a20181a201a2015820bf49683b008a99fcdd3e2d2068b14b56b5cdca3c08d8724613ff5969d4f6f73f02687265766965776564026379657303a2015820bf49683b008a99fcdd3e2d2068b14b56b5cdca3c08d8724613ff5969d4f6f73f026f7265636f72642d7265766965776564
```
- signature over DS ‖ TBS:
```
6ca2bc971441b37be5faf362ad3b4f685c9113ba59deb85a88f9eb6089ff347dafdba3f8301a8153b6d22adf85aee4a936dd4e82abaf856514730f2874d2980d
```
- envelope `[suite, says, tbs, sig, ? pub]`:
```
8401582039f713d0a644253f04529421b9f51b9b08979d08295959c4f3990ee617f5139f58cda60104020103582039f713d0a644253f04529421b9f51b9b08979d08295959c4f3990ee617f5139f04830201582060cec9d66dd8f1f2fbc27dcbe11e21b8c8c916f978ad4fdf1ec8195a58baf5ee05a3011902310219029d031a02e37d6006a20181a201a2015820bf49683b008a99fcdd3e2d2068b14b56b5cdca3c08d8724613ff5969d4f6f73f02687265766965776564026379657303a2015820bf49683b008a99fcdd3e2d2068b14b56b5cdca3c08d8724613ff5969d4f6f73f026f7265636f72642d726576696577656458406ca2bc971441b37be5faf362ad3b4f685c9113ba59deb85a88f9eb6089ff347dafdba3f8301a8153b6d22adf85aee4a936dd4e82abaf856514730f2874d2980d
```
- expected: **accept**

### TV-25 — attestation: Bob says the record has reviewed = partial, from template record-reviewed

- signer: bob
- statement digest = SHA-256(TBS): `0490ffd0d97f24d095d05eb5504eeeee4626ab43050726cb13f718a94a3d8865`
- TBS:
```
a60104020103582039f713d0a644253f04529421b9f51b9b08979d08295959c4f3990ee617f5139f04830201582060cec9d66dd8f1f2fbc27dcbe11e21b8c8c916f978ad4fdf1ec8195a58baf5ee05a3011902310219029d031a02e38b7006a20181a201a2015820bf49683b008a99fcdd3e2d2068b14b56b5cdca3c08d8724613ff5969d4f6f73f0268726576696577656402677061727469616c03a2015820bf49683b008a99fcdd3e2d2068b14b56b5cdca3c08d8724613ff5969d4f6f73f026f7265636f72642d7265766965776564
```
- signature over DS ‖ TBS:
```
e492362deb150be79b2c216d1c8aa53a9e867c13b7248ed5d49011aee52043d8295d95bc08ab76ee8725b3875f2433a2989360f71073c49da9da4cf7b6e72a07
```
- envelope `[suite, says, tbs, sig, ? pub]`:
```
8401582039f713d0a644253f04529421b9f51b9b08979d08295959c4f3990ee617f5139f58d1a60104020103582039f713d0a644253f04529421b9f51b9b08979d08295959c4f3990ee617f5139f04830201582060cec9d66dd8f1f2fbc27dcbe11e21b8c8c916f978ad4fdf1ec8195a58baf5ee05a3011902310219029d031a02e38b7006a20181a201a2015820bf49683b008a99fcdd3e2d2068b14b56b5cdca3c08d8724613ff5969d4f6f73f0268726576696577656402677061727469616c03a2015820bf49683b008a99fcdd3e2d2068b14b56b5cdca3c08d8724613ff5969d4f6f73f026f7265636f72642d72657669657765645840e492362deb150be79b2c216d1c8aa53a9e867c13b7248ed5d49011aee52043d8295d95bc08ab76ee8725b3875f2433a2989360f71073c49da9da4cf7b6e72a07
```
- expected: **accept**

### TV-26 — attestation about a DESCRIPTION target (R-M-11): Dave says the work titled "Simple Public Key Certificate" is reviewed = yes; its locator rides as an attribute

- signer: dave
- statement digest = SHA-256(TBS): `578c1c1ffbcf3a41e21e475af7a2b06d0dc17a02b42e287deb72fbfb0b623bd3`
- TBS:
```
a601040201035820d5f0b21718b21f79648f7f4a0325288209e6fd37fa2f90f9d29c4229e371f8c7048306a2015820bf49683b008a99fcdd3e2d2068b14b56b5cdca3c08d8724613ff5969d4f6f73f0264776f726ba1657469746c65781d53696d706c65205075626c6963204b657920436572746966696361746505a3011902310219029d031a02e3998006a20182a201a2015820bf49683b008a99fcdd3e2d2068b14b56b5cdca3c08d8724613ff5969d4f6f73f026872657669657765640263796573a201a2015820bf49683b008a99fcdd3e2d2068b14b56b5cdca3c08d8724613ff5969d4f6f73f02676c6f6361746f7202782668747470733a2f2f7777772e7266632d656469746f722e6f72672f7266632f7266633236393303a2015820bf49683b008a99fcdd3e2d2068b14b56b5cdca3c08d8724613ff5969d4f6f73f026f7265636f72642d7265766965776564
```
- signature over DS ‖ TBS:
```
ca62e37cd3c07c045b3bf4095fd79d678f9565ce305e4fb2bf54c72d396930516ef7ae7b467b5d9f054acdfda1093078b7e1b3a545890034aded9354294b1c07
```
- envelope `[suite, says, tbs, sig, ? pub]`:
```
84015820d5f0b21718b21f79648f7f4a0325288209e6fd37fa2f90f9d29c4229e371f8c7590152a601040201035820d5f0b21718b21f79648f7f4a0325288209e6fd37fa2f90f9d29c4229e371f8c7048306a2015820bf49683b008a99fcdd3e2d2068b14b56b5cdca3c08d8724613ff5969d4f6f73f0264776f726ba1657469746c65781d53696d706c65205075626c6963204b657920436572746966696361746505a3011902310219029d031a02e3998006a20182a201a2015820bf49683b008a99fcdd3e2d2068b14b56b5cdca3c08d8724613ff5969d4f6f73f026872657669657765640263796573a201a2015820bf49683b008a99fcdd3e2d2068b14b56b5cdca3c08d8724613ff5969d4f6f73f02676c6f6361746f7202782668747470733a2f2f7777772e7266632d656469746f722e6f72672f7266632f7266633236393303a2015820bf49683b008a99fcdd3e2d2068b14b56b5cdca3c08d8724613ff5969d4f6f73f026f7265636f72642d72657669657765645840ca62e37cd3c07c045b3bf4095fd79d678f9565ce305e4fb2bf54c72d396930516ef7ae7b467b5d9f054acdfda1093078b7e1b3a545890034aded9354294b1c07
```
- expected: **accept**

### TV-27 — define: Alice publishes definition DV-4 `naming`, whose `name` type has base kind name

- signer: alice
- statement digest = SHA-256(TBS): `a884f193e183a125baa876452ab2ed9627ac1500c3f4df2e5e4e2174ffe005bb`
- TBS:
```
a60108020103582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b90482045820eaf0ec4440c9c9bfbead12db82f44d1bd4ad74472f6c6014673c25f62a29672905a201190231031a02e3b5a006a201666e616d696e67026131
```
- signature over DS ‖ TBS:
```
e932527c724154f50891010484a2377c43e71f1fc374cd2d1ac613f44a55db37471323e73365df049af69c5421ce47c78a9d31b6bbb9a1805938bf4c90de4309
```
- envelope `[suite, says, tbs, sig, ? pub]`:
```
8401582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b95866a60108020103582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b90482045820eaf0ec4440c9c9bfbead12db82f44d1bd4ad74472f6c6014673c25f62a29672905a201190231031a02e3b5a006a201666e616d696e670261315840e932527c724154f50891010484a2377c43e71f1fc374cd2d1ac613f44a55db37471323e73365df049af69c5421ce47c78a9d31b6bbb9a1805938bf4c90de4309
```
- expected: **accept**

### TV-28 — name binding: Alice's fred is Bob's key (one hop; SPEC-0004 §5.3)

- signer: alice
- statement digest = SHA-256(TBS): `d5adcbf09c384196ce99a361382bd0ecb17b979415f449145303418fa9f2cb9c`
- TBS:
```
a60104020103582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b9048201582039f713d0a644253f04529421b9f51b9b08979d08295959c4f3990ee617f5139f05a3011902310219029d031a02e3c3b006a10181a201a2015820eaf0ec4440c9c9bfbead12db82f44d1bd4ad74472f6c6014673c25f62a29672902646e616d65026466726564
```
- signature over DS ‖ TBS:
```
1264c85a04ce62806b7900b9cafd6f29434870bf61fa45cf0949cc4df7172439f2fc57ff32468fcaa2ef22f1cd89b25a331e0eea3e41c0cb57e35cf44a0dbe0c
```
- envelope `[suite, says, tbs, sig, ? pub]`:
```
8401582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b95893a60104020103582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b9048201582039f713d0a644253f04529421b9f51b9b08979d08295959c4f3990ee617f5139f05a3011902310219029d031a02e3c3b006a10181a201a2015820eaf0ec4440c9c9bfbead12db82f44d1bd4ad74472f6c6014673c25f62a29672902646e616d6502646672656458401264c85a04ce62806b7900b9cafd6f29434870bf61fa45cf0949cc4df7172439f2fc57ff32468fcaa2ef22f1cd89b25a331e0eea3e41c0cb57e35cf44a0dbe0c
```
- expected: **accept**

### TV-29 — name binding: Bob's sam is Dave's key; with TV-28, Alice's fred's sam is Dave (a compound name)

- signer: bob
- statement digest = SHA-256(TBS): `6d978fc48a64c39064c00b16b573839c102af3f0f9fb9a88d7cabfcf8d4c624f`
- TBS:
```
a60104020103582039f713d0a644253f04529421b9f51b9b08979d08295959c4f3990ee617f5139f0482015820d5f0b21718b21f79648f7f4a0325288209e6fd37fa2f90f9d29c4229e371f8c705a3011902310219029d031a02e3d1c006a10181a201a2015820eaf0ec4440c9c9bfbead12db82f44d1bd4ad74472f6c6014673c25f62a29672902646e616d65026373616d
```
- signature over DS ‖ TBS:
```
b10599f3e341febaa8bbd8b5ce321b12515250d08a9c72b1d6e2ea067457b94a7cd68d78e43a04cfeff8b5c4f049a60b9bdebb0af470f7812df0a85b4d16d40a
```
- envelope `[suite, says, tbs, sig, ? pub]`:
```
8401582039f713d0a644253f04529421b9f51b9b08979d08295959c4f3990ee617f5139f5892a60104020103582039f713d0a644253f04529421b9f51b9b08979d08295959c4f3990ee617f5139f0482015820d5f0b21718b21f79648f7f4a0325288209e6fd37fa2f90f9d29c4229e371f8c705a3011902310219029d031a02e3d1c006a10181a201a2015820eaf0ec4440c9c9bfbead12db82f44d1bd4ad74472f6c6014673c25f62a29672902646e616d65026373616d5840b10599f3e341febaa8bbd8b5ce321b12515250d08a9c72b1d6e2ea067457b94a7cd68d78e43a04cfeff8b5c4f049a60b9bdebb0af470f7812df0a85b4d16d40a
```
- expected: **accept**

### TV-30 — name binding to a NAME target (SPEC-0002 §7.2 type 7): Carol's builder is Alice's fred's sam

- signer: carol
- statement digest = SHA-256(TBS): `e80919072666942c5328ab14f13d2029eb867dbf1b1e5b8db973121633c8b8e6`
- TBS:
```
a601040201035820c7b66369c87c115e8f8ab2fd27540d1a8a28cc475aab29b58ba0caf47910e207048307582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b98264667265646373616d05a3011902310219029d031a02e3dfd006a10181a201a2015820eaf0ec4440c9c9bfbead12db82f44d1bd4ad74472f6c6014673c25f62a29672902646e616d6502676275696c646572
```
- signature over DS ‖ TBS:
```
9921306044cff886eaf576229502fda724c4cd86a70f8419f4738ad361f4dcc27eb3757ca552113bba9c55a7b370db3a36c1034d7d03bb86ab8230c0f8e29f0a
```
- envelope `[suite, says, tbs, sig, ? pub]`:
```
84015820c7b66369c87c115e8f8ab2fd27540d1a8a28cc475aab29b58ba0caf47910e20758a0a601040201035820c7b66369c87c115e8f8ab2fd27540d1a8a28cc475aab29b58ba0caf47910e207048307582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b98264667265646373616d05a3011902310219029d031a02e3dfd006a10181a201a2015820eaf0ec4440c9c9bfbead12db82f44d1bd4ad74472f6c6014673c25f62a29672902646e616d6502676275696c64657258409921306044cff886eaf576229502fda724c4cd86a70f8419f4738ad361f4dcc27eb3757ca552113bba9c55a7b370db3a36c1034d7d03bb86ab8230c0f8e29f0a
```
- expected: **accept**

### TV-31 — trust to a NAME: Carol trusts Carol's builder about build-provenance in {reproducible}, one hop

- signer: carol
- statement digest = SHA-256(TBS): `0402e38ceccd94dc111ff890dbe991262158058e3ac16910af6ce616a3914984`
- TBS:
```
a601050201035820c7b66369c87c115e8f8ab2fd27540d1a8a28cc475aab29b58ba0caf47910e2070483075820c7b66369c87c115e8f8ab2fd27540d1a8a28cc475aab29b58ba0caf47910e20781676275696c64657205a3011902310219029d031a02e3ede006a10181a201a2015820517007656a617b3b5ab7cc376275a46ad88d14594f6846df88a34f2c8b3a717502706275696c642d70726f76656e616e636503816c726570726f64756369626c65
```
- signature over DS ‖ TBS:
```
15a85e030cd43758e18e930752af312c4e4cfa82334acef6a23d8404f7027b86196dcb1f2699030ce6aea88000c43e67dfc3d83f488053f2e7d26ddc31d1a70f
```
- envelope `[suite, says, tbs, sig, ? pub]`:
```
84015820c7b66369c87c115e8f8ab2fd27540d1a8a28cc475aab29b58ba0caf47910e20758b1a601050201035820c7b66369c87c115e8f8ab2fd27540d1a8a28cc475aab29b58ba0caf47910e2070483075820c7b66369c87c115e8f8ab2fd27540d1a8a28cc475aab29b58ba0caf47910e20781676275696c64657205a3011902310219029d031a02e3ede006a10181a201a2015820517007656a617b3b5ab7cc376275a46ad88d14594f6846df88a34f2c8b3a717502706275696c642d70726f76656e616e636503816c726570726f64756369626c65584015a85e030cd43758e18e930752af312c4e4cfa82334acef6a23d8404f7027b86196dcb1f2699030ce6aea88000c43e67dfc3d83f488053f2e7d26ddc31d1a70f
```
- expected: **accept**

### TV-32 — name binding: Bob's fred is Dave's key. It is in Bob's namespace, never Alice's

- signer: bob
- statement digest = SHA-256(TBS): `7967211024814b996de2c1756d40bb7e09533299edf5781ebc487bf08f062554`
- TBS:
```
a60104020103582039f713d0a644253f04529421b9f51b9b08979d08295959c4f3990ee617f5139f0482015820d5f0b21718b21f79648f7f4a0325288209e6fd37fa2f90f9d29c4229e371f8c705a3011902310219029d031a02e3fbf006a10181a201a2015820eaf0ec4440c9c9bfbead12db82f44d1bd4ad74472f6c6014673c25f62a29672902646e616d65026466726564
```
- signature over DS ‖ TBS:
```
f05bb70c2d0bd0372c0853fd6483b4e4ec81863e861e3cea88be8b0a076e84621cc0a279eb64ee6fc98488e0d199653da7a2afe61205f7c33918d2291136e403
```
- envelope `[suite, says, tbs, sig, ? pub]`:
```
8401582039f713d0a644253f04529421b9f51b9b08979d08295959c4f3990ee617f5139f5893a60104020103582039f713d0a644253f04529421b9f51b9b08979d08295959c4f3990ee617f5139f0482015820d5f0b21718b21f79648f7f4a0325288209e6fd37fa2f90f9d29c4229e371f8c705a3011902310219029d031a02e3fbf006a10181a201a2015820eaf0ec4440c9c9bfbead12db82f44d1bd4ad74472f6c6014673c25f62a29672902646e616d650264667265645840f05bb70c2d0bd0372c0853fd6483b4e4ec81863e861e3cea88be8b0a076e84621cc0a279eb64ee6fc98488e0d199653da7a2afe61205f7c33918d2291136e403
```
- expected: **accept**

### TV-33 — name binding: Alice's loop is Alice's loop, a cycle

- signer: alice
- statement digest = SHA-256(TBS): `c0410cb0d0279cc9af2c2150f8d76c6e03fcd2fcc279f6c5743577f14c1a8311`
- TBS:
```
a60104020103582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b9048307582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b981646c6f6f7005a3011902310219029d031a02e40a0006a10181a201a2015820eaf0ec4440c9c9bfbead12db82f44d1bd4ad74472f6c6014673c25f62a29672902646e616d6502646c6f6f70
```
- signature over DS ‖ TBS:
```
d4d2cf2126e72b3c041cd14a71ad66e1666255900aeb9aac61872d0faf2ec6a285e2e0ae442157a1dad9eba54e6f63ac0eca993e306f023fef91e34d2a042403
```
- envelope `[suite, says, tbs, sig, ? pub]`:
```
8401582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b95899a60104020103582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b9048307582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b981646c6f6f7005a3011902310219029d031a02e40a0006a10181a201a2015820eaf0ec4440c9c9bfbead12db82f44d1bd4ad74472f6c6014673c25f62a29672902646e616d6502646c6f6f705840d4d2cf2126e72b3c041cd14a71ad66e1666255900aeb9aac61872d0faf2ec6a285e2e0ae442157a1dad9eba54e6f63ac0eca993e306f023fef91e34d2a042403
```
- expected: **accept**

### TV-34 — name binding: Alice's fred is also Dave's key; with TV-28, Alice's fred is the set {Bob, Dave}

- signer: alice
- statement digest = SHA-256(TBS): `9217aa27e60a61d1d07b54c3fbef2f09060f060e25626200c7dd5b3deebaa0e2`
- TBS:
```
a60104020103582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b90482015820d5f0b21718b21f79648f7f4a0325288209e6fd37fa2f90f9d29c4229e371f8c705a3011902310219029d031a02e4181006a10181a201a2015820eaf0ec4440c9c9bfbead12db82f44d1bd4ad74472f6c6014673c25f62a29672902646e616d65026466726564
```
- signature over DS ‖ TBS:
```
2f339a835a529747b7fdb0582b467833215578bf0da2f82828f286c4b303c09b12b8095806c9c8a335393c54906d2b75acd5fa6f4f69b37dd46ac4aa89c0820a
```
- envelope `[suite, says, tbs, sig, ? pub]`:
```
8401582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b95893a60104020103582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b90482015820d5f0b21718b21f79648f7f4a0325288209e6fd37fa2f90f9d29c4229e371f8c705a3011902310219029d031a02e4181006a10181a201a2015820eaf0ec4440c9c9bfbead12db82f44d1bd4ad74472f6c6014673c25f62a29672902646e616d6502646672656458402f339a835a529747b7fdb0582b467833215578bf0da2f82828f286c4b303c09b12b8095806c9c8a335393c54906d2b75acd5fa6f4f69b37dd46ac4aa89c0820a
```
- expected: **accept**

### TV-35 — key-publish: bob2 publishes its key, so TV-8 links Bob to bob2 (SPEC-0004 §7.2)

- signer: bob2
- statement digest = SHA-256(TBS): `ac51b06c0bfc23eecae7f158537934bfcf31aefa86bdfebd4581bcd381d7ff71`
- TBS:
```
a6010102010358209dcd2b600a6996b68623f46e19c60b6eb076c4a707df022e8479ef1d191b91f604820158209dcd2b600a6996b68623f46e19c60b6eb076c4a707df022e8479ef1d191b91f605a201190247031a0301515006a101a2010102582005da6bf466928fa468b1ecb00413a356c33502b70dc0620020fe98315cd1dfd8
```
- signature over DS ‖ TBS:
```
a33e6a2f15e08e423f622daccc9fefaf89476baf270dce6ef6b5a554321658e7805f3e0b688d1313a5a231bfc3e64756efdadfbc98e09d635190c1c21c99590e
```
- envelope `[suite, says, tbs, sig, ? pub]`:
```
850158209dcd2b600a6996b68623f46e19c60b6eb076c4a707df022e8479ef1d191b91f65882a6010102010358209dcd2b600a6996b68623f46e19c60b6eb076c4a707df022e8479ef1d191b91f604820158209dcd2b600a6996b68623f46e19c60b6eb076c4a707df022e8479ef1d191b91f605a201190247031a0301515006a101a2010102582005da6bf466928fa468b1ecb00413a356c33502b70dc0620020fe98315cd1dfd85840a33e6a2f15e08e423f622daccc9fefaf89476baf270dce6ef6b5a554321658e7805f3e0b688d1313a5a231bfc3e64756efdadfbc98e09d635190c1c21c99590e582005da6bf466928fa468b1ecb00413a356c33502b70dc0620020fe98315cd1dfd8
```
- expected: **accept**

### TV-36 — trust, threshold form: Carol trusts any 2 of {Bob, bob2, Dave}; TV-8 links Bob to bob2, so they count once (SPEC-0004 §6.4)

- signer: carol
- statement digest = SHA-256(TBS): `ab09a2171bdd7884cf638f4fae631873ad0f96dd238fb17c5d3b9d20b16136ec`
- TBS:
```
a501050201035820c7b66369c87c115e8f8ab2fd27540d1a8a28cc475aab29b58ba0caf47910e20705a20119022d031a02de457006a30181a201a2015820517007656a617b3b5ab7cc376275a46ad88d14594f6846df88a34f2c8b3a717502706275696c642d70726f76656e616e636503826c726570726f64756369626c656861747465737465640383582039f713d0a644253f04529421b9f51b9b08979d08295959c4f3990ee617f5139f58209dcd2b600a6996b68623f46e19c60b6eb076c4a707df022e8479ef1d191b91f65820d5f0b21718b21f79648f7f4a0325288209e6fd37fa2f90f9d29c4229e371f8c70402
```
- signature over DS ‖ TBS:
```
32c29de382eaaa2d9aa9f0c4f37df6310dbc95c71dc29d3a264735c4dc927d178b019335892e8df3330c0cae14568e920944507f8f2dce16630167096de8830b
```
- envelope `[suite, says, tbs, sig, ? pub]`:
```
84015820c7b66369c87c115e8f8ab2fd27540d1a8a28cc475aab29b58ba0caf47910e20758f2a501050201035820c7b66369c87c115e8f8ab2fd27540d1a8a28cc475aab29b58ba0caf47910e20705a20119022d031a02de457006a30181a201a2015820517007656a617b3b5ab7cc376275a46ad88d14594f6846df88a34f2c8b3a717502706275696c642d70726f76656e616e636503826c726570726f64756369626c656861747465737465640383582039f713d0a644253f04529421b9f51b9b08979d08295959c4f3990ee617f5139f58209dcd2b600a6996b68623f46e19c60b6eb076c4a707df022e8479ef1d191b91f65820d5f0b21718b21f79648f7f4a0325288209e6fd37fa2f90f9d29c4229e371f8c70402584032c29de382eaaa2d9aa9f0c4f37df6310dbc95c71dc29d3a264735c4dc927d178b019335892e8df3330c0cae14568e920944507f8f2dce16630167096de8830b
```
- expected: **accept**

### TV-37 — attestation: bob2 says the artifact's build-provenance is reproducible

- signer: bob2
- statement digest = SHA-256(TBS): `23a58042890a0dac08473a099fc47312a62b084e3d3166d6052c2c6e40e274f2`
- TBS:
```
a6010402010358209dcd2b600a6996b68623f46e19c60b6eb076c4a707df022e8479ef1d191b91f604830201582048dfc39586b0c4f9e905b3b60f59a30b7c0c7408e44f7cb4df2a09fbf3e67ba705a30119022d02190261031a03058c2006a10181a201a2015820517007656a617b3b5ab7cc376275a46ad88d14594f6846df88a34f2c8b3a717502706275696c642d70726f76656e616e6365026c726570726f64756369626c65
```
- signature over DS ‖ TBS:
```
85d800b2b0a740df4459e6eda754a25875e2ae5403deb81cd1f7d6e4ebca4238dd5c07a713390e8307304d61c9301801a9eed0874bdb85e74a3ec028e07f9a03
```
- envelope `[suite, says, tbs, sig, ? pub]`:
```
840158209dcd2b600a6996b68623f46e19c60b6eb076c4a707df022e8479ef1d191b91f658a8a6010402010358209dcd2b600a6996b68623f46e19c60b6eb076c4a707df022e8479ef1d191b91f604830201582048dfc39586b0c4f9e905b3b60f59a30b7c0c7408e44f7cb4df2a09fbf3e67ba705a30119022d02190261031a03058c2006a10181a201a2015820517007656a617b3b5ab7cc376275a46ad88d14594f6846df88a34f2c8b3a717502706275696c642d70726f76656e616e6365026c726570726f64756369626c65584085d800b2b0a740df4459e6eda754a25875e2ae5403deb81cd1f7d6e4ebca4238dd5c07a713390e8307304d61c9301801a9eed0874bdb85e74a3ec028e07f9a03
```
- expected: **accept**

### TV-38 — key-publish: Dave, definer of DV-3 and DV-5, publishes his key, so a wallet can know it before it trusts anything he says

- signer: dave
- statement digest = SHA-256(TBS): `7cdd7f88ed2517fb016422cf80a350e2133506fbf1fecee7ac52aa025a7c9420`
- TBS:
```
a601010201035820d5f0b21718b21f79648f7f4a0325288209e6fd37fa2f90f9d29c4229e371f8c70482015820d5f0b21718b21f79648f7f4a0325288209e6fd37fa2f90f9d29c4229e371f8c705a201190233031a02e5da1006a101a2010102582012c774f6da3f108cfff39ce54595fdd2159b0e2d2d6487c01d8154e14bb355ea
```
- signature over DS ‖ TBS:
```
a2b4c5f48ca00b822aafb9eb5ed5a882a3460ec32a488b5cf17263fe7a92ca8e1da52942d85e3f55f874b02039082c32e256c138af06dec9afa1b578711c8203
```
- envelope `[suite, says, tbs, sig, ? pub]`:
```
85015820d5f0b21718b21f79648f7f4a0325288209e6fd37fa2f90f9d29c4229e371f8c75882a601010201035820d5f0b21718b21f79648f7f4a0325288209e6fd37fa2f90f9d29c4229e371f8c70482015820d5f0b21718b21f79648f7f4a0325288209e6fd37fa2f90f9d29c4229e371f8c705a201190233031a02e5da1006a101a2010102582012c774f6da3f108cfff39ce54595fdd2159b0e2d2d6487c01d8154e14bb355ea5840a2b4c5f48ca00b822aafb9eb5ed5a882a3460ec32a488b5cf17263fe7a92ca8e1da52942d85e3f55f874b02039082c32e256c138af06dec9afa1b578711c8203582012c774f6da3f108cfff39ce54595fdd2159b0e2d2d6487c01d8154e14bb355ea
```
- expected: **accept**

### TV-39 — define: Dave publishes definition DV-5 `library-review` v2

- signer: dave
- statement digest = SHA-256(TBS): `4560968d927829b50050392e41c7e7e9e7f7ee5f957738c8d610dcaffc43880c`
- TBS:
```
a601080201035820d5f0b21718b21f79648f7f4a0325288209e6fd37fa2f90f9d29c4229e371f8c70482045820b57a38821635d7637373727904c01d8d0dc82496293bf6217a070825d71f8be205a201190233031a02e5e82006a2016e6c6962726172792d726576696577026132
```
- signature over DS ‖ TBS:
```
5ecfc5f57fb34ef5346d47d544610f9790db6c8c56cc8b04418fc7bfc724541f8692597dc156b5af81d332d09161008111fc4a7e12751b7c00029aa55c6f090e
```
- envelope `[suite, says, tbs, sig, ? pub]`:
```
84015820d5f0b21718b21f79648f7f4a0325288209e6fd37fa2f90f9d29c4229e371f8c7586ea601080201035820d5f0b21718b21f79648f7f4a0325288209e6fd37fa2f90f9d29c4229e371f8c70482045820b57a38821635d7637373727904c01d8d0dc82496293bf6217a070825d71f8be205a201190233031a02e5e82006a2016e6c6962726172792d72657669657702613258405ecfc5f57fb34ef5346d47d544610f9790db6c8c56cc8b04418fc7bfc724541f8692597dc156b5af81d332d09161008111fc4a7e12751b7c00029aa55c6f090e
```
- expected: **accept**

### TV-40 — trust: Carol trusts Dave about record-review (unbounded), may delegate depth 1; her v2 anchor in context `library`

- signer: carol
- statement digest = SHA-256(TBS): `07db510bb08b43564d2748ad38ad533b4a7f20619c68216d83e26f63017fd5de`
- TBS:
```
a601050201035820c7b66369c87c115e8f8ab2fd27540d1a8a28cc475aab29b58ba0caf47910e2070482015820d5f0b21718b21f79648f7f4a0325288209e6fd37fa2f90f9d29c4229e371f8c705a3011902310219029d031a02e5f63006a20181a101a2015820b57a38821635d7637373727904c01d8d0dc82496293bf6217a070825d71f8be2026d7265636f72642d72657669657702a10101
```
- signature over DS ‖ TBS:
```
3bfc2efdf39a2e6511b9e7f32239ba303a50181aa0e0403b5b866c095967d4e1a6d0d1d700b0f1f69d87f731d6c2236a2f04b20d433e7bb4bb933014dce06302
```
- envelope `[suite, says, tbs, sig, ? pub]`:
```
84015820c7b66369c87c115e8f8ab2fd27540d1a8a28cc475aab29b58ba0caf47910e207589aa601050201035820c7b66369c87c115e8f8ab2fd27540d1a8a28cc475aab29b58ba0caf47910e2070482015820d5f0b21718b21f79648f7f4a0325288209e6fd37fa2f90f9d29c4229e371f8c705a3011902310219029d031a02e5f63006a20181a101a2015820b57a38821635d7637373727904c01d8d0dc82496293bf6217a070825d71f8be2026d7265636f72642d72657669657702a1010158403bfc2efdf39a2e6511b9e7f32239ba303a50181aa0e0403b5b866c095967d4e1a6d0d1d700b0f1f69d87f731d6c2236a2f04b20d433e7bb4bb933014dce06302
```
- expected: **accept**

### TV-41 — trust: Dave delegates record-review in {summarized, unverified} to Bob: he may summarise, not review

- signer: dave
- statement digest = SHA-256(TBS): `f684bc07df010b21e099efddb5b12fa39c083b46185f600c11db1cd7caabbc71`
- TBS:
```
a601050201035820d5f0b21718b21f79648f7f4a0325288209e6fd37fa2f90f9d29c4229e371f8c7048201582039f713d0a644253f04529421b9f51b9b08979d08295959c4f3990ee617f5139f05a3011902310219029d031a02e6044006a10181a201a2015820b57a38821635d7637373727904c01d8d0dc82496293bf6217a070825d71f8be2026d7265636f72642d72657669657703826a73756d6d6172697a65646a756e7665726966696564
```
- signature over DS ‖ TBS:
```
1ceb975129cf5210b7e31685f1da093a2fb26be9da18cef396d148fc99a567cdb1c929761c79112e99d58598c9ad83392cabc993883c003f37fd710bf027250e
```
- envelope `[suite, says, tbs, sig, ? pub]`:
```
84015820d5f0b21718b21f79648f7f4a0325288209e6fd37fa2f90f9d29c4229e371f8c758aea601050201035820d5f0b21718b21f79648f7f4a0325288209e6fd37fa2f90f9d29c4229e371f8c7048201582039f713d0a644253f04529421b9f51b9b08979d08295959c4f3990ee617f5139f05a3011902310219029d031a02e6044006a10181a201a2015820b57a38821635d7637373727904c01d8d0dc82496293bf6217a070825d71f8be2026d7265636f72642d72657669657703826a73756d6d6172697a65646a756e766572696669656458401ceb975129cf5210b7e31685f1da093a2fb26be9da18cef396d148fc99a567cdb1c929761c79112e99d58598c9ad83392cabc993883c003f37fd710bf027250e
```
- expected: **accept**

### TV-42 — attestation: Bob says the record has record-review = reviewed, from template record-reviewed; outside his scope

- signer: bob
- statement digest = SHA-256(TBS): `bf0abc0b15fff27d5ad21038f5f173b43fcc8739374d6264050bfc9c8a68a4b2`
- TBS:
```
a60104020103582039f713d0a644253f04529421b9f51b9b08979d08295959c4f3990ee617f5139f04830201582060cec9d66dd8f1f2fbc27dcbe11e21b8c8c916f978ad4fdf1ec8195a58baf5ee05a3011902310219029d031a02e6206006a20181a201a2015820b57a38821635d7637373727904c01d8d0dc82496293bf6217a070825d71f8be2026d7265636f72642d7265766965770268726576696577656403a2015820b57a38821635d7637373727904c01d8d0dc82496293bf6217a070825d71f8be2026f7265636f72642d7265766965776564
```
- signature over DS ‖ TBS:
```
3f4b212b9373a494f0961d0927b7dcc713200dc8cfcbd0e9ddf11aea008383306a86c1f77a7edc26c5af0b3ac44f03c4addccdd2ac17352a8964633bcefb0005
```
- envelope `[suite, says, tbs, sig, ? pub]`:
```
8401582039f713d0a644253f04529421b9f51b9b08979d08295959c4f3990ee617f5139f58d7a60104020103582039f713d0a644253f04529421b9f51b9b08979d08295959c4f3990ee617f5139f04830201582060cec9d66dd8f1f2fbc27dcbe11e21b8c8c916f978ad4fdf1ec8195a58baf5ee05a3011902310219029d031a02e6206006a20181a201a2015820b57a38821635d7637373727904c01d8d0dc82496293bf6217a070825d71f8be2026d7265636f72642d7265766965770268726576696577656403a2015820b57a38821635d7637373727904c01d8d0dc82496293bf6217a070825d71f8be2026f7265636f72642d726576696577656458403f4b212b9373a494f0961d0927b7dcc713200dc8cfcbd0e9ddf11aea008383306a86c1f77a7edc26c5af0b3ac44f03c4addccdd2ac17352a8964633bcefb0005
```
- expected: **accept**

### TV-43 — attestation: Bob says the record has record-review = summarized, from template record-reviewed

- signer: bob
- statement digest = SHA-256(TBS): `28a5c62fa42f7857f2549d28f0fbdd001b6dc4a744a3e6e7d7a7f58b53410676`
- TBS:
```
a60104020103582039f713d0a644253f04529421b9f51b9b08979d08295959c4f3990ee617f5139f04830201582060cec9d66dd8f1f2fbc27dcbe11e21b8c8c916f978ad4fdf1ec8195a58baf5ee05a3011902310219029d031a02e62e7006a20181a201a2015820b57a38821635d7637373727904c01d8d0dc82496293bf6217a070825d71f8be2026d7265636f72642d726576696577026a73756d6d6172697a656403a2015820b57a38821635d7637373727904c01d8d0dc82496293bf6217a070825d71f8be2026f7265636f72642d7265766965776564
```
- signature over DS ‖ TBS:
```
ca218031f7cf7eeeba73cb86dd4071dbb6bdb5e4b02dfad062a7d58cbf7106ae578bfd5e812da6948afbbf799153d8cf1ce41ab63e83b44f898fc83bd243ab03
```
- envelope `[suite, says, tbs, sig, ? pub]`:
```
8401582039f713d0a644253f04529421b9f51b9b08979d08295959c4f3990ee617f5139f58d9a60104020103582039f713d0a644253f04529421b9f51b9b08979d08295959c4f3990ee617f5139f04830201582060cec9d66dd8f1f2fbc27dcbe11e21b8c8c916f978ad4fdf1ec8195a58baf5ee05a3011902310219029d031a02e62e7006a20181a201a2015820b57a38821635d7637373727904c01d8d0dc82496293bf6217a070825d71f8be2026d7265636f72642d726576696577026a73756d6d6172697a656403a2015820b57a38821635d7637373727904c01d8d0dc82496293bf6217a070825d71f8be2026f7265636f72642d72657669657765645840ca218031f7cf7eeeba73cb86dd4071dbb6bdb5e4b02dfad062a7d58cbf7106ae578bfd5e812da6948afbbf799153d8cf1ce41ab63e83b44f898fc83bd243ab03
```
- expected: **accept**

### TV-44 — attestation about a DESCRIPTION target under DV-5: Dave says the work titled "Simple Public Key Certificate" has record-review = reviewed

- signer: dave
- statement digest = SHA-256(TBS): `6c0589a40dd850446e282d0dc5e8d5916365b1ba237617a6665527d3395d8cfa`
- TBS:
```
a601040201035820d5f0b21718b21f79648f7f4a0325288209e6fd37fa2f90f9d29c4229e371f8c7048306a2015820b57a38821635d7637373727904c01d8d0dc82496293bf6217a070825d71f8be20264776f726ba1657469746c65781d53696d706c65205075626c6963204b657920436572746966696361746505a3011902310219029d031a02e63c8006a20182a201a2015820b57a38821635d7637373727904c01d8d0dc82496293bf6217a070825d71f8be2026d7265636f72642d72657669657702687265766965776564a201a2015820b57a38821635d7637373727904c01d8d0dc82496293bf6217a070825d71f8be202676c6f6361746f7202782668747470733a2f2f7777772e7266632d656469746f722e6f72672f7266632f7266633236393303a2015820b57a38821635d7637373727904c01d8d0dc82496293bf6217a070825d71f8be2026f7265636f72642d7265766965776564
```
- signature over DS ‖ TBS:
```
4fd3eb634e0508b7ba8c76bb5fd4e035db545add24d3d233a254633c73e9ba1db2fd801ba19fa0ec5cf4b0471e50453d6dd3762a7ceae34c3331d67a39583b07
```
- envelope `[suite, says, tbs, sig, ? pub]`:
```
84015820d5f0b21718b21f79648f7f4a0325288209e6fd37fa2f90f9d29c4229e371f8c759015ca601040201035820d5f0b21718b21f79648f7f4a0325288209e6fd37fa2f90f9d29c4229e371f8c7048306a2015820b57a38821635d7637373727904c01d8d0dc82496293bf6217a070825d71f8be20264776f726ba1657469746c65781d53696d706c65205075626c6963204b657920436572746966696361746505a3011902310219029d031a02e63c8006a20182a201a2015820b57a38821635d7637373727904c01d8d0dc82496293bf6217a070825d71f8be2026d7265636f72642d72657669657702687265766965776564a201a2015820b57a38821635d7637373727904c01d8d0dc82496293bf6217a070825d71f8be202676c6f6361746f7202782668747470733a2f2f7777772e7266632d656469746f722e6f72672f7266632f7266633236393303a2015820b57a38821635d7637373727904c01d8d0dc82496293bf6217a070825d71f8be2026f7265636f72642d726576696577656458404fd3eb634e0508b7ba8c76bb5fd4e035db545add24d3d233a254633c73e9ba1db2fd801ba19fa0ec5cf4b0471e50453d6dd3762a7ceae34c3331d67a39583b07
```
- expected: **accept**

### TV-45 — trust: Alice trusts Bob about build-provenance in {reproducible}, as TV-16, but valid only until 2026-10-09: expired at the ask (SPEC-0004 §6.3 item 2)

- signer: alice
- statement digest = SHA-256(TBS): `9a12c301fd6a87a795f948681f0f3ef7ca11b60aa0f0ea76d393a99641145a38`
- TBS:
```
a60105020103582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b9048201582039f713d0a644253f04529421b9f51b9b08979d08295959c4f3990ee617f5139f05a30119022d02190233031a02e0b73806a10181a201a2015820517007656a617b3b5ab7cc376275a46ad88d14594f6846df88a34f2c8b3a717502706275696c642d70726f76656e616e636503816c726570726f64756369626c65
```
- signature over DS ‖ TBS:
```
0670e6f470e57670c8349b8967043520dba8fc618fa3c2ee968f7c0dd69eaab5677fe1124b7cbe0fe92c3b8cf88231589de1aaab7e74a4dff2cced194e19cd01
```
- envelope `[suite, says, tbs, sig, ? pub]`:
```
8401582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b958a8a60105020103582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b9048201582039f713d0a644253f04529421b9f51b9b08979d08295959c4f3990ee617f5139f05a30119022d02190233031a02e0b73806a10181a201a2015820517007656a617b3b5ab7cc376275a46ad88d14594f6846df88a34f2c8b3a717502706275696c642d70726f76656e616e636503816c726570726f64756369626c6558400670e6f470e57670c8349b8967043520dba8fc618fa3c2ee968f7c0dd69eaab5677fe1124b7cbe0fe92c3b8cf88231589de1aaab7e74a4dff2cced194e19cd01
```
- expected: **accept**

### TV-46 — trust: Carol trusts Alice about build-provenance in {reproducible, attested}; may delegate depth 2 within {reproducible}

- signer: carol
- statement digest = SHA-256(TBS): `e737c71a067b265f8f9113844d73025703df3dab4cf33c8b8d79fe9e9295037b`
- TBS:
```
a601050201035820c7b66369c87c115e8f8ab2fd27540d1a8a28cc475aab29b58ba0caf47910e207048201582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b905a20119022d031a02de457006a20181a201a2015820517007656a617b3b5ab7cc376275a46ad88d14594f6846df88a34f2c8b3a717502706275696c642d70726f76656e616e636503826c726570726f64756369626c6568617474657374656402a301020281a201a2015820517007656a617b3b5ab7cc376275a46ad88d14594f6846df88a34f2c8b3a717502706275696c642d70726f76656e616e636503816c726570726f64756369626c650519029d
```
- signature over DS ‖ TBS:
```
bcd175f249a934c5efd8812a7cee76a5c7232b3eb2ab8bfefdd13628d17efdb33a0e9577ef0f8b72522beb5f5a1026f853ae3e132be577589b9a681a7bd34a04
```
- envelope `[suite, says, tbs, sig, ? pub]`:
```
84015820c7b66369c87c115e8f8ab2fd27540d1a8a28cc475aab29b58ba0caf47910e20758fea601050201035820c7b66369c87c115e8f8ab2fd27540d1a8a28cc475aab29b58ba0caf47910e207048201582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b905a20119022d031a02de457006a20181a201a2015820517007656a617b3b5ab7cc376275a46ad88d14594f6846df88a34f2c8b3a717502706275696c642d70726f76656e616e636503826c726570726f64756369626c6568617474657374656402a301020281a201a2015820517007656a617b3b5ab7cc376275a46ad88d14594f6846df88a34f2c8b3a717502706275696c642d70726f76656e616e636503816c726570726f64756369626c650519029d5840bcd175f249a934c5efd8812a7cee76a5c7232b3eb2ab8bfefdd13628d17efdb33a0e9577ef0f8b72522beb5f5a1026f853ae3e132be577589b9a681a7bd34a04
```
- expected: **accept**

### TV-47 — trust: Alice trusts Bob about {reproducible} with may-delegate depth 1; under TV-46 (depth 2) at most 1 may pass on, so it is not widening

- signer: alice
- statement digest = SHA-256(TBS): `f3ea589d0fed914f9fc93448fe3415322615a79e7bf1724256b5b0d03960f92f`
- TBS:
```
a60105020103582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b9048201582039f713d0a644253f04529421b9f51b9b08979d08295959c4f3990ee617f5139f05a30119022d02190261031a02e1049006a20181a201a2015820517007656a617b3b5ab7cc376275a46ad88d14594f6846df88a34f2c8b3a717502706275696c642d70726f76656e616e636503816c726570726f64756369626c6502a10101
```
- signature over DS ‖ TBS:
```
32f0b8f38a280a3a447d50322644f612d7a9fe229c9392847e849e671ccdf768129348ff835e7860b824854f5e5e41bb8d93269621d6a5678aeba64fe663110d
```
- envelope `[suite, says, tbs, sig, ? pub]`:
```
8401582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b958aca60105020103582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b9048201582039f713d0a644253f04529421b9f51b9b08979d08295959c4f3990ee617f5139f05a30119022d02190261031a02e1049006a20181a201a2015820517007656a617b3b5ab7cc376275a46ad88d14594f6846df88a34f2c8b3a717502706275696c642d70726f76656e616e636503816c726570726f64756369626c6502a10101584032f0b8f38a280a3a447d50322644f612d7a9fe229c9392847e849e671ccdf768129348ff835e7860b824854f5e5e41bb8d93269621d6a5678aeba64fe663110d
```
- expected: **accept**

### TV-48 — define: commons publishes definition DV-6 `communities`, whose `member` type has base kind member

- signer: commons
- statement digest = SHA-256(TBS): `de1b919e99e26c0e6b161d520cfa88ad40d47b678dc6c14ed41bbc881bc502bf`
- TBS:
```
a6010802010358208d8f3ec2379951ebbb10ab2a17b0b85416f76e570895452ad0fe500e2989d12c04820458205bb9286c754a8ab7751832bbb1db1c576dd08bdc40a71ee057147f298fb680ef05a201190231031a02e3452006a2016b636f6d6d756e6974696573026131
```
- signature over DS ‖ TBS:
```
49f24d3ef36e435afb8ef49ba85e09ec782322f43c8d3be9843b43ac4d057df5dea5cae67f3ea468e2a4a757ed397c763cbdb6b892f2df585f58288c201cda0c
```
- envelope `[suite, says, tbs, sig, ? pub]`:
```
840158208d8f3ec2379951ebbb10ab2a17b0b85416f76e570895452ad0fe500e2989d12c586ba6010802010358208d8f3ec2379951ebbb10ab2a17b0b85416f76e570895452ad0fe500e2989d12c04820458205bb9286c754a8ab7751832bbb1db1c576dd08bdc40a71ee057147f298fb680ef05a201190231031a02e3452006a2016b636f6d6d756e6974696573026131584049f24d3ef36e435afb8ef49ba85e09ec782322f43c8d3be9843b43ac4d057df5dea5cae67f3ea468e2a4a757ed397c763cbdb6b892f2df585f58288c201cda0c
```
- expected: **accept**

### TV-49 — trust: commons appoints steward, about member in {commons} and nothing else, with no may-delegate (a steward)

- signer: commons
- statement digest = SHA-256(TBS): `135938b6c34480270b260cfca71b5897057a585df29d554894b1b319952a7853`
- TBS:
```
a6010502010358208d8f3ec2379951ebbb10ab2a17b0b85416f76e570895452ad0fe500e2989d12c0482015820f47effecec414e03e67e35ea8b37871aecd9385859322f50ea1b24681633842605a3011902310219026d031a02e3533006a10181a201a20158205bb9286c754a8ab7751832bbb1db1c576dd08bdc40a71ee057147f298fb680ef02666d656d626572038158208d8f3ec2379951ebbb10ab2a17b0b85416f76e570895452ad0fe500e2989d12c
```
- signature over DS ‖ TBS:
```
f583285167f10c8f1d4f25dcd8f1c0964cc77bf4d43b4582bc8bfdb8a5b7622b8702a48baf1950fc8768cca197abdd9f52da74eb5bd28f25e2ff72bb439ae103
```
- envelope `[suite, says, tbs, sig, ? pub]`:
```
840158208d8f3ec2379951ebbb10ab2a17b0b85416f76e570895452ad0fe500e2989d12c58b3a6010502010358208d8f3ec2379951ebbb10ab2a17b0b85416f76e570895452ad0fe500e2989d12c0482015820f47effecec414e03e67e35ea8b37871aecd9385859322f50ea1b24681633842605a3011902310219026d031a02e3533006a10181a201a20158205bb9286c754a8ab7751832bbb1db1c576dd08bdc40a71ee057147f298fb680ef02666d656d626572038158208d8f3ec2379951ebbb10ab2a17b0b85416f76e570895452ad0fe500e2989d12c5840f583285167f10c8f1d4f25dcd8f1c0964cc77bf4d43b4582bc8bfdb8a5b7622b8702a48baf1950fc8768cca197abdd9f52da74eb5bd28f25e2ff72bb439ae103
```
- expected: **accept**

### TV-50 — attestation: steward enrolls Alice in commons (member = commons)

- signer: steward
- statement digest = SHA-256(TBS): `60bb2d567e51c828c0a72a98e81cfaad595c4802f089630ac41631b07738ee15`
- TBS:
```
a601040201035820f47effecec414e03e67e35ea8b37871aecd9385859322f50ea1b246816338426048201582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b905a3011902310219026d031a02e3614006a10181a201a20158205bb9286c754a8ab7751832bbb1db1c576dd08bdc40a71ee057147f298fb680ef02666d656d6265720258208d8f3ec2379951ebbb10ab2a17b0b85416f76e570895452ad0fe500e2989d12c
```
- signature over DS ‖ TBS:
```
f00f4b0bb401793056e6820f7c7dcd6d0cb3b914ded96dee5ca7be24ade65b0b1af260ddbf412dddf01df5501aef2a0e3c50e2a948b6a222614f6596e574650c
```
- envelope `[suite, says, tbs, sig, ? pub]`:
```
84015820f47effecec414e03e67e35ea8b37871aecd9385859322f50ea1b24681633842658b2a601040201035820f47effecec414e03e67e35ea8b37871aecd9385859322f50ea1b246816338426048201582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b905a3011902310219026d031a02e3614006a10181a201a20158205bb9286c754a8ab7751832bbb1db1c576dd08bdc40a71ee057147f298fb680ef02666d656d6265720258208d8f3ec2379951ebbb10ab2a17b0b85416f76e570895452ad0fe500e2989d12c5840f00f4b0bb401793056e6820f7c7dcd6d0cb3b914ded96dee5ca7be24ade65b0b1af260ddbf412dddf01df5501aef2a0e3c50e2a948b6a222614f6596e574650c
```
- expected: **accept**

### TV-51 — attestation: steward enrolls Bob in commons (member = commons)

- signer: steward
- statement digest = SHA-256(TBS): `41e4e4cbe5d4817403f2c413ad9fcca981319dcd4f1024ae9453519fd0338fd5`
- TBS:
```
a601040201035820f47effecec414e03e67e35ea8b37871aecd9385859322f50ea1b246816338426048201582039f713d0a644253f04529421b9f51b9b08979d08295959c4f3990ee617f5139f05a3011902310219026d031a02e37d6006a10181a201a20158205bb9286c754a8ab7751832bbb1db1c576dd08bdc40a71ee057147f298fb680ef02666d656d6265720258208d8f3ec2379951ebbb10ab2a17b0b85416f76e570895452ad0fe500e2989d12c
```
- signature over DS ‖ TBS:
```
188af7bf2f2a641bc145d660ba51006eccd79cd58e4477995874cf9363f100dcdc3381ff6b143b39f339e7b0541992e30cbfe9463e26df99d788e9bf8e26bd00
```
- envelope `[suite, says, tbs, sig, ? pub]`:
```
84015820f47effecec414e03e67e35ea8b37871aecd9385859322f50ea1b24681633842658b2a601040201035820f47effecec414e03e67e35ea8b37871aecd9385859322f50ea1b246816338426048201582039f713d0a644253f04529421b9f51b9b08979d08295959c4f3990ee617f5139f05a3011902310219026d031a02e37d6006a10181a201a20158205bb9286c754a8ab7751832bbb1db1c576dd08bdc40a71ee057147f298fb680ef02666d656d6265720258208d8f3ec2379951ebbb10ab2a17b0b85416f76e570895452ad0fe500e2989d12c5840188af7bf2f2a641bc145d660ba51006eccd79cd58e4477995874cf9363f100dcdc3381ff6b143b39f339e7b0541992e30cbfe9463e26df99d788e9bf8e26bd00
```
- expected: **accept**

### TV-52 — attestation: steward enrolls Dave in commons (member = commons)

- signer: steward
- statement digest = SHA-256(TBS): `8e327e1c14621235c29d9ad44bb55905de2057e92e94d1fba2bcadf1714da034`
- TBS:
```
a601040201035820f47effecec414e03e67e35ea8b37871aecd9385859322f50ea1b2468163384260482015820d5f0b21718b21f79648f7f4a0325288209e6fd37fa2f90f9d29c4229e371f8c705a3011902310219026d031a02e3998006a10181a201a20158205bb9286c754a8ab7751832bbb1db1c576dd08bdc40a71ee057147f298fb680ef02666d656d6265720258208d8f3ec2379951ebbb10ab2a17b0b85416f76e570895452ad0fe500e2989d12c
```
- signature over DS ‖ TBS:
```
d9df0ea3304b379b58e33037ee2b2c59f873d55e086d6b85e096e59bcddb6f4f5a07319b0c48e5cdd0d11aae8bf5d7fff05fb387e963a898dd9f3459bf5f5000
```
- envelope `[suite, says, tbs, sig, ? pub]`:
```
84015820f47effecec414e03e67e35ea8b37871aecd9385859322f50ea1b24681633842658b2a601040201035820f47effecec414e03e67e35ea8b37871aecd9385859322f50ea1b2468163384260482015820d5f0b21718b21f79648f7f4a0325288209e6fd37fa2f90f9d29c4229e371f8c705a3011902310219026d031a02e3998006a10181a201a20158205bb9286c754a8ab7751832bbb1db1c576dd08bdc40a71ee057147f298fb680ef02666d656d6265720258208d8f3ec2379951ebbb10ab2a17b0b85416f76e570895452ad0fe500e2989d12c5840d9df0ea3304b379b58e33037ee2b2c59f873d55e086d6b85e096e59bcddb6f4f5a07319b0c48e5cdd0d11aae8bf5d7fff05fb387e963a898dd9f3459bf5f5000
```
- expected: **accept**

### TV-53 — attestation: Alice accepts membership of commons, saying of itself what the steward said

- signer: alice
- statement digest = SHA-256(TBS): `d1cac6514f65d0a65501382a347d87d30227ae74ad6b8f8ccb758e9f61add5e0`
- TBS:
```
a60104020103582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b9048201582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b905a3011902310219026d031a02e3b5a006a10181a201a20158205bb9286c754a8ab7751832bbb1db1c576dd08bdc40a71ee057147f298fb680ef02666d656d6265720258208d8f3ec2379951ebbb10ab2a17b0b85416f76e570895452ad0fe500e2989d12c
```
- signature over DS ‖ TBS:
```
6c03a19546d7fe2db0c7e01e59a8f12c2bfc9956f8a128e5c3e215f52c1786b24d999c081729c2fe6251f7592f1cd23e7f575b1d44d64af6d0ea5fd20437520a
```
- envelope `[suite, says, tbs, sig, ? pub]`:
```
8401582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b958b2a60104020103582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b9048201582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b905a3011902310219026d031a02e3b5a006a10181a201a20158205bb9286c754a8ab7751832bbb1db1c576dd08bdc40a71ee057147f298fb680ef02666d656d6265720258208d8f3ec2379951ebbb10ab2a17b0b85416f76e570895452ad0fe500e2989d12c58406c03a19546d7fe2db0c7e01e59a8f12c2bfc9956f8a128e5c3e215f52c1786b24d999c081729c2fe6251f7592f1cd23e7f575b1d44d64af6d0ea5fd20437520a
```
- expected: **accept**

### TV-54 — attestation: Bob accepts membership of commons, saying of itself what the steward said

- signer: bob
- statement digest = SHA-256(TBS): `78a5dd7bcad8f23f73b45a4b953ba3566bfe9238a9e1464ef616b8356f1814e1`
- TBS:
```
a60104020103582039f713d0a644253f04529421b9f51b9b08979d08295959c4f3990ee617f5139f048201582039f713d0a644253f04529421b9f51b9b08979d08295959c4f3990ee617f5139f05a3011902310219026d031a02e3d1c006a10181a201a20158205bb9286c754a8ab7751832bbb1db1c576dd08bdc40a71ee057147f298fb680ef02666d656d6265720258208d8f3ec2379951ebbb10ab2a17b0b85416f76e570895452ad0fe500e2989d12c
```
- signature over DS ‖ TBS:
```
02eed16e02754e59cb09a4c79e1ddf69c54e7e7cb876d2ada1d4d5f154638d132cb4ba15021f9d6a4fab9948d8dd99309cd826f2e5f44b72604634acbcd46e0f
```
- envelope `[suite, says, tbs, sig, ? pub]`:
```
8401582039f713d0a644253f04529421b9f51b9b08979d08295959c4f3990ee617f5139f58b2a60104020103582039f713d0a644253f04529421b9f51b9b08979d08295959c4f3990ee617f5139f048201582039f713d0a644253f04529421b9f51b9b08979d08295959c4f3990ee617f5139f05a3011902310219026d031a02e3d1c006a10181a201a20158205bb9286c754a8ab7751832bbb1db1c576dd08bdc40a71ee057147f298fb680ef02666d656d6265720258208d8f3ec2379951ebbb10ab2a17b0b85416f76e570895452ad0fe500e2989d12c584002eed16e02754e59cb09a4c79e1ddf69c54e7e7cb876d2ada1d4d5f154638d132cb4ba15021f9d6a4fab9948d8dd99309cd826f2e5f44b72604634acbcd46e0f
```
- expected: **accept**

### TV-55 — attestation: Dave accepts membership of commons, saying of itself what the steward said

- signer: dave
- statement digest = SHA-256(TBS): `2e3578233cb31ff195a495a5bc0f442135d8401a6652cadfc0bf3a3949ee0987`
- TBS:
```
a601040201035820d5f0b21718b21f79648f7f4a0325288209e6fd37fa2f90f9d29c4229e371f8c70482015820d5f0b21718b21f79648f7f4a0325288209e6fd37fa2f90f9d29c4229e371f8c705a3011902310219026d031a02e3ede006a10181a201a20158205bb9286c754a8ab7751832bbb1db1c576dd08bdc40a71ee057147f298fb680ef02666d656d6265720258208d8f3ec2379951ebbb10ab2a17b0b85416f76e570895452ad0fe500e2989d12c
```
- signature over DS ‖ TBS:
```
78a3b7ccdadd35838a0409d1d325f2ed229ba926aaf95fc3fb78030520941791b29ac9f4c60efcef4710f20b71cb36aa5631121ae3ca1a50dd5c9206f3eddb03
```
- envelope `[suite, says, tbs, sig, ? pub]`:
```
84015820d5f0b21718b21f79648f7f4a0325288209e6fd37fa2f90f9d29c4229e371f8c758b2a601040201035820d5f0b21718b21f79648f7f4a0325288209e6fd37fa2f90f9d29c4229e371f8c70482015820d5f0b21718b21f79648f7f4a0325288209e6fd37fa2f90f9d29c4229e371f8c705a3011902310219026d031a02e3ede006a10181a201a20158205bb9286c754a8ab7751832bbb1db1c576dd08bdc40a71ee057147f298fb680ef02666d656d6265720258208d8f3ec2379951ebbb10ab2a17b0b85416f76e570895452ad0fe500e2989d12c584078a3b7ccdadd35838a0409d1d325f2ed229ba926aaf95fc3fb78030520941791b29ac9f4c60efcef4710f20b71cb36aa5631121ae3ca1a50dd5c9206f3eddb03
```
- expected: **accept**

### TV-56 — revoke: Bob revokes his acceptance TV-54, effective 2026-10-09; he leaves commons

- signer: bob
- statement digest = SHA-256(TBS): `f72ca843d602e98df86c96ddee9974f83345ab35c74e7c5e4b3a5613009440e1`
- TBS:
```
a60106020103582039f713d0a644253f04529421b9f51b9b08979d08295959c4f3990ee617f5139f048201582039f713d0a644253f04529421b9f51b9b08979d08295959c4f3990ee617f5139f05a201190233031a02e47a8006a101582078a5dd7bcad8f23f73b45a4b953ba3566bfe9238a9e1464ef616b8356f1814e1
```
- signature over DS ‖ TBS:
```
017156d35714ba16a5d539050153297f81f87c6805dd07594591ee3f770ecb6cc4b0cde663d95d6e024a2348db2a0bdf68be8d25b06f752ef510239021fad902
```
- envelope `[suite, says, tbs, sig, ? pub]`:
```
8401582039f713d0a644253f04529421b9f51b9b08979d08295959c4f3990ee617f5139f587ea60106020103582039f713d0a644253f04529421b9f51b9b08979d08295959c4f3990ee617f5139f048201582039f713d0a644253f04529421b9f51b9b08979d08295959c4f3990ee617f5139f05a201190233031a02e47a8006a101582078a5dd7bcad8f23f73b45a4b953ba3566bfe9238a9e1464ef616b8356f1814e15840017156d35714ba16a5d539050153297f81f87c6805dd07594591ee3f770ecb6cc4b0cde663d95d6e024a2348db2a0bdf68be8d25b06f752ef510239021fad902
```
- expected: **accept**

### TV-57 — attestation: steward enrolls itself in commons

- signer: steward
- statement digest = SHA-256(TBS): `5a846415b66209089193d9fc63c7fa4f66521948b5b5d514aa0360a0d77643a2`
- TBS:
```
a601040201035820f47effecec414e03e67e35ea8b37871aecd9385859322f50ea1b2468163384260482015820f47effecec414e03e67e35ea8b37871aecd9385859322f50ea1b24681633842605a3011902310219026d031a02e40a0006a10181a201a20158205bb9286c754a8ab7751832bbb1db1c576dd08bdc40a71ee057147f298fb680ef02666d656d6265720258208d8f3ec2379951ebbb10ab2a17b0b85416f76e570895452ad0fe500e2989d12c
```
- signature over DS ‖ TBS:
```
99964138744c75302ce0d37d173fb8a5a420795f4fceafbc99a1f33fdf6b175600ab350c80a289e3ea3532c3f36597132c79b389d76c406ec83ec20155ba1205
```
- envelope `[suite, says, tbs, sig, ? pub]`:
```
84015820f47effecec414e03e67e35ea8b37871aecd9385859322f50ea1b24681633842658b2a601040201035820f47effecec414e03e67e35ea8b37871aecd9385859322f50ea1b2468163384260482015820f47effecec414e03e67e35ea8b37871aecd9385859322f50ea1b24681633842605a3011902310219026d031a02e40a0006a10181a201a20158205bb9286c754a8ab7751832bbb1db1c576dd08bdc40a71ee057147f298fb680ef02666d656d6265720258208d8f3ec2379951ebbb10ab2a17b0b85416f76e570895452ad0fe500e2989d12c584099964138744c75302ce0d37d173fb8a5a420795f4fceafbc99a1f33fdf6b175600ab350c80a289e3ea3532c3f36597132c79b389d76c406ec83ec20155ba1205
```
- expected: **accept**

### TV-58 — attestation: steward accepts its own enrollment; it is a member only by these two, never by stewardship

- signer: steward
- statement digest = SHA-256(TBS): `7c861544f2672188a5671bd4a99679c4c793f22dc05e6863e5fe374dcf20e6bf`
- TBS:
```
a601040201035820f47effecec414e03e67e35ea8b37871aecd9385859322f50ea1b2468163384260482015820f47effecec414e03e67e35ea8b37871aecd9385859322f50ea1b24681633842605a3011902310219026d031a02e4181006a10181a201a20158205bb9286c754a8ab7751832bbb1db1c576dd08bdc40a71ee057147f298fb680ef02666d656d6265720258208d8f3ec2379951ebbb10ab2a17b0b85416f76e570895452ad0fe500e2989d12c
```
- signature over DS ‖ TBS:
```
9b94d6ee70f8f2d4e0d1a77d0e153ab27443a12c0d534251a6fa704b3bcc514ac3b8c33f906c4a822d39f06dae6e8605daf289a7ef1c7b6afbbc1a606090be00
```
- envelope `[suite, says, tbs, sig, ? pub]`:
```
84015820f47effecec414e03e67e35ea8b37871aecd9385859322f50ea1b24681633842658b2a601040201035820f47effecec414e03e67e35ea8b37871aecd9385859322f50ea1b2468163384260482015820f47effecec414e03e67e35ea8b37871aecd9385859322f50ea1b24681633842605a3011902310219026d031a02e4181006a10181a201a20158205bb9286c754a8ab7751832bbb1db1c576dd08bdc40a71ee057147f298fb680ef02666d656d6265720258208d8f3ec2379951ebbb10ab2a17b0b85416f76e570895452ad0fe500e2989d12c58409b94d6ee70f8f2d4e0d1a77d0e153ab27443a12c0d534251a6fa704b3bcc514ac3b8c33f906c4a822d39f06dae6e8605daf289a7ef1c7b6afbbc1a606090be00
```
- expected: **accept**

### TV-59 — attestation: steward says the artifact's build-provenance is reproducible

- signer: steward
- statement digest = SHA-256(TBS): `229febe3cd5b92fe6d331c95cfa5360594e08e30a8a1d4c8a56d14c363c5fc9a`
- TBS:
```
a601040201035820f47effecec414e03e67e35ea8b37871aecd9385859322f50ea1b24681633842604830201582048dfc39586b0c4f9e905b3b60f59a30b7c0c7408e44f7cb4df2a09fbf3e67ba705a30119022d02190261031a02e5e82006a10181a201a2015820517007656a617b3b5ab7cc376275a46ad88d14594f6846df88a34f2c8b3a717502706275696c642d70726f76656e616e6365026c726570726f64756369626c65
```
- signature over DS ‖ TBS:
```
085e7334ac38617cf37c91be3c280991c7057778f27cd927b77bc6abff73a2a5d8fb5c356b520468b4f99c4d0eed31d5b7399bce09136d3fe7810ceb4509720b
```
- envelope `[suite, says, tbs, sig, ? pub]`:
```
84015820f47effecec414e03e67e35ea8b37871aecd9385859322f50ea1b24681633842658a8a601040201035820f47effecec414e03e67e35ea8b37871aecd9385859322f50ea1b24681633842604830201582048dfc39586b0c4f9e905b3b60f59a30b7c0c7408e44f7cb4df2a09fbf3e67ba705a30119022d02190261031a02e5e82006a10181a201a2015820517007656a617b3b5ab7cc376275a46ad88d14594f6846df88a34f2c8b3a717502706275696c642d70726f76656e616e6365026c726570726f64756369626c655840085e7334ac38617cf37c91be3c280991c7057778f27cd927b77bc6abff73a2a5d8fb5c356b520468b4f99c4d0eed31d5b7399bce09136d3fe7810ceb4509720b
```
- expected: **accept**

### TV-60 — attestation: mallory, whom commons never appointed, enrolls Erin

- signer: mallory
- statement digest = SHA-256(TBS): `f588a2747099bda6e736acbf3899ed07f3ba4eeaa6310ca521806fb8c064a0b1`
- TBS:
```
a6010402010358202f6041ed061f69c1cefb91f4ca616b4065aa04c5e263343c2a148aa066acbe380482015820be5df34af4125160c75cd67a5181cc1b6d9205710214591349104dda7b3b5b5e05a3011902310219026d031a02e4262006a10181a201a20158205bb9286c754a8ab7751832bbb1db1c576dd08bdc40a71ee057147f298fb680ef02666d656d6265720258208d8f3ec2379951ebbb10ab2a17b0b85416f76e570895452ad0fe500e2989d12c
```
- signature over DS ‖ TBS:
```
0727deec1d56ade6370607732ee6ce30bea3274fcc48405068e46a7f4592264640e5fc3c6052fcc4478c17e88930a3a5e367ebe4da8376058cc25c5129327300
```
- envelope `[suite, says, tbs, sig, ? pub]`:
```
840158202f6041ed061f69c1cefb91f4ca616b4065aa04c5e263343c2a148aa066acbe3858b2a6010402010358202f6041ed061f69c1cefb91f4ca616b4065aa04c5e263343c2a148aa066acbe380482015820be5df34af4125160c75cd67a5181cc1b6d9205710214591349104dda7b3b5b5e05a3011902310219026d031a02e4262006a10181a201a20158205bb9286c754a8ab7751832bbb1db1c576dd08bdc40a71ee057147f298fb680ef02666d656d6265720258208d8f3ec2379951ebbb10ab2a17b0b85416f76e570895452ad0fe500e2989d12c58400727deec1d56ade6370607732ee6ce30bea3274fcc48405068e46a7f4592264640e5fc3c6052fcc4478c17e88930a3a5e367ebe4da8376058cc25c5129327300
```
- expected: **accept**

### TV-61 — attestation: Erin accepts membership of commons

- signer: erin
- statement digest = SHA-256(TBS): `bae4969a37f3db0ac6fd58e63c42e07dc25d0705a27f9d23986c7442f49d7aca`
- TBS:
```
a601040201035820be5df34af4125160c75cd67a5181cc1b6d9205710214591349104dda7b3b5b5e0482015820be5df34af4125160c75cd67a5181cc1b6d9205710214591349104dda7b3b5b5e05a3011902310219026d031a02e4343006a10181a201a20158205bb9286c754a8ab7751832bbb1db1c576dd08bdc40a71ee057147f298fb680ef02666d656d6265720258208d8f3ec2379951ebbb10ab2a17b0b85416f76e570895452ad0fe500e2989d12c
```
- signature over DS ‖ TBS:
```
b89fbb0cbb3046c51a88b1777180670edd279fcec3f3753a1ec88d22b3fd02724098307812ecdd9441b9956419a3b78d4e361a343a2deb7c2e19b09783343a07
```
- envelope `[suite, says, tbs, sig, ? pub]`:
```
84015820be5df34af4125160c75cd67a5181cc1b6d9205710214591349104dda7b3b5b5e58b2a601040201035820be5df34af4125160c75cd67a5181cc1b6d9205710214591349104dda7b3b5b5e0482015820be5df34af4125160c75cd67a5181cc1b6d9205710214591349104dda7b3b5b5e05a3011902310219026d031a02e4343006a10181a201a20158205bb9286c754a8ab7751832bbb1db1c576dd08bdc40a71ee057147f298fb680ef02666d656d6265720258208d8f3ec2379951ebbb10ab2a17b0b85416f76e570895452ad0fe500e2989d12c5840b89fbb0cbb3046c51a88b1777180670edd279fcec3f3753a1ec88d22b3fd02724098307812ecdd9441b9956419a3b78d4e361a343a2deb7c2e19b09783343a07
```
- expected: **accept**

### TV-62 — attestation: Erin says the artifact's build-provenance is reproducible

- signer: erin
- statement digest = SHA-256(TBS): `e843a84bc0be9f45c807ca5f7d746e74b394455296c9510532d7a80bbff66822`
- TBS:
```
a601040201035820be5df34af4125160c75cd67a5181cc1b6d9205710214591349104dda7b3b5b5e04830201582048dfc39586b0c4f9e905b3b60f59a30b7c0c7408e44f7cb4df2a09fbf3e67ba705a30119022d02190261031a02e5f63006a10181a201a2015820517007656a617b3b5ab7cc376275a46ad88d14594f6846df88a34f2c8b3a717502706275696c642d70726f76656e616e6365026c726570726f64756369626c65
```
- signature over DS ‖ TBS:
```
051cce3403f6d67621b3f5dca7ed5f3f37add615b586d4c3efecc3481f643a58ecafee5952fe2a6ddf912291be03bb2a0eac0a618cb39182cd63f652e8f44800
```
- envelope `[suite, says, tbs, sig, ? pub]`:
```
84015820be5df34af4125160c75cd67a5181cc1b6d9205710214591349104dda7b3b5b5e58a8a601040201035820be5df34af4125160c75cd67a5181cc1b6d9205710214591349104dda7b3b5b5e04830201582048dfc39586b0c4f9e905b3b60f59a30b7c0c7408e44f7cb4df2a09fbf3e67ba705a30119022d02190261031a02e5f63006a10181a201a2015820517007656a617b3b5ab7cc376275a46ad88d14594f6846df88a34f2c8b3a717502706275696c642d70726f76656e616e6365026c726570726f64756369626c655840051cce3403f6d67621b3f5dca7ed5f3f37add615b586d4c3efecc3481f643a58ecafee5952fe2a6ddf912291be03bb2a0eac0a618cb39182cd63f652e8f44800
```
- expected: **accept**

### TV-63 — trust, community form: Carol trusts any 2 members of commons about build-provenance in {reproducible, attested}; this and trusts are absent

- signer: carol
- statement digest = SHA-256(TBS): `042077d1ff90d677fb45b93b2f7dac1c97e084122a2663c32ca92e0e8606d838`
- TBS:
```
a501050201035820c7b66369c87c115e8f8ab2fd27540d1a8a28cc475aab29b58ba0caf47910e20705a201190231031a02e4424006a30181a201a2015820517007656a617b3b5ab7cc376275a46ad88d14594f6846df88a34f2c8b3a717502706275696c642d70726f76656e616e636503826c726570726f64756369626c6568617474657374656404020558208d8f3ec2379951ebbb10ab2a17b0b85416f76e570895452ad0fe500e2989d12c
```
- signature over DS ‖ TBS:
```
4f14a3347c1728115a4f129b614576a2259f3273bde6580dd2b8e7559f15092fb0ddd3d586034ac0e7234a18d8c035e2ab9d053b772c90c11bf8e332fee6c20c
```
- envelope `[suite, says, tbs, sig, ? pub]`:
```
84015820c7b66369c87c115e8f8ab2fd27540d1a8a28cc475aab29b58ba0caf47910e20758ada501050201035820c7b66369c87c115e8f8ab2fd27540d1a8a28cc475aab29b58ba0caf47910e20705a201190231031a02e4424006a30181a201a2015820517007656a617b3b5ab7cc376275a46ad88d14594f6846df88a34f2c8b3a717502706275696c642d70726f76656e616e636503826c726570726f64756369626c6568617474657374656404020558208d8f3ec2379951ebbb10ab2a17b0b85416f76e570895452ad0fe500e2989d12c58404f14a3347c1728115a4f129b614576a2259f3273bde6580dd2b8e7559f15092fb0ddd3d586034ac0e7234a18d8c035e2ab9d053b772c90c11bf8e332fee6c20c
```
- expected: **accept**

### TV-64 — trust, community form: as TV-63, and the members may delegate together, depth 2 within {reproducible}

- signer: carol
- statement digest = SHA-256(TBS): `162a6dc47ef8ce1df1beadf3be37b27a352cfac54554334efa21596844a10856`
- TBS:
```
a501050201035820c7b66369c87c115e8f8ab2fd27540d1a8a28cc475aab29b58ba0caf47910e20705a201190231031a02e4505006a40181a201a2015820517007656a617b3b5ab7cc376275a46ad88d14594f6846df88a34f2c8b3a717502706275696c642d70726f76656e616e636503826c726570726f64756369626c6568617474657374656402a201020281a201a2015820517007656a617b3b5ab7cc376275a46ad88d14594f6846df88a34f2c8b3a717502706275696c642d70726f76656e616e636503816c726570726f64756369626c6504020558208d8f3ec2379951ebbb10ab2a17b0b85416f76e570895452ad0fe500e2989d12c
```
- signature over DS ‖ TBS:
```
b04e154ff1007b961afab356786de7b74013cfa1cd7efd48eac66a5133221a8456f84dd243508ce000589cc7938ad755b435d908091b1fa88db89af03d91ce07
```
- envelope `[suite, says, tbs, sig, ? pub]`:
```
84015820c7b66369c87c115e8f8ab2fd27540d1a8a28cc475aab29b58ba0caf47910e20758faa501050201035820c7b66369c87c115e8f8ab2fd27540d1a8a28cc475aab29b58ba0caf47910e20705a201190231031a02e4505006a40181a201a2015820517007656a617b3b5ab7cc376275a46ad88d14594f6846df88a34f2c8b3a717502706275696c642d70726f76656e616e636503826c726570726f64756369626c6568617474657374656402a201020281a201a2015820517007656a617b3b5ab7cc376275a46ad88d14594f6846df88a34f2c8b3a717502706275696c642d70726f76656e616e636503816c726570726f64756369626c6504020558208d8f3ec2379951ebbb10ab2a17b0b85416f76e570895452ad0fe500e2989d12c5840b04e154ff1007b961afab356786de7b74013cfa1cd7efd48eac66a5133221a8456f84dd243508ce000589cc7938ad755b435d908091b1fa88db89af03d91ce07
```
- expected: **accept**

### TV-65 — trust: Alice trusts Faythe about build-provenance in {reproducible}

- signer: alice
- statement digest = SHA-256(TBS): `447a75f5a0e515d60f9db7a5dde611133c4c566b3bbcb00aca14deebfafb9ab1`
- TBS:
```
a60105020103582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b904820158205103abcc7567d80be4d16f817810f36558ae60ad4dc0aef4dddefd9b5fb1c0d505a30119022d02190261031a02e6044006a10181a201a2015820517007656a617b3b5ab7cc376275a46ad88d14594f6846df88a34f2c8b3a717502706275696c642d70726f76656e616e636503816c726570726f64756369626c65
```
- signature over DS ‖ TBS:
```
cf9adc6415da01c89498c5a4eae3bdb14d97bdfff52df132e135d294fc3204d1836473275db6394506103823c41429845910ece83b5ad265c9be6e36e11af204
```
- envelope `[suite, says, tbs, sig, ? pub]`:
```
8401582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b958a8a60105020103582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b904820158205103abcc7567d80be4d16f817810f36558ae60ad4dc0aef4dddefd9b5fb1c0d505a30119022d02190261031a02e6044006a10181a201a2015820517007656a617b3b5ab7cc376275a46ad88d14594f6846df88a34f2c8b3a717502706275696c642d70726f76656e616e636503816c726570726f64756369626c655840cf9adc6415da01c89498c5a4eae3bdb14d97bdfff52df132e135d294fc3204d1836473275db6394506103823c41429845910ece83b5ad265c9be6e36e11af204
```
- expected: **accept**

### TV-66 — trust: Bob trusts Faythe on exactly TV-65's terms; with it, a co-issued edge (SPEC-0004 §6.4)

- signer: bob
- statement digest = SHA-256(TBS): `0e5aa2a94964d6c2a9283a42b6f70a301c1359a6fe2034f95f3e405029da78eb`
- TBS:
```
a60105020103582039f713d0a644253f04529421b9f51b9b08979d08295959c4f3990ee617f5139f04820158205103abcc7567d80be4d16f817810f36558ae60ad4dc0aef4dddefd9b5fb1c0d505a30119022d02190261031a02e6125006a10181a201a2015820517007656a617b3b5ab7cc376275a46ad88d14594f6846df88a34f2c8b3a717502706275696c642d70726f76656e616e636503816c726570726f64756369626c65
```
- signature over DS ‖ TBS:
```
36f88e9aaffaf7428a754ce0fddb3fab71e5c48fd554b27de88de40dc677b043b9c66c306a67ca790956473ea58c2531c165b908ce5dbaf00648eaa7c4ac3d01
```
- envelope `[suite, says, tbs, sig, ? pub]`:
```
8401582039f713d0a644253f04529421b9f51b9b08979d08295959c4f3990ee617f5139f58a8a60105020103582039f713d0a644253f04529421b9f51b9b08979d08295959c4f3990ee617f5139f04820158205103abcc7567d80be4d16f817810f36558ae60ad4dc0aef4dddefd9b5fb1c0d505a30119022d02190261031a02e6125006a10181a201a2015820517007656a617b3b5ab7cc376275a46ad88d14594f6846df88a34f2c8b3a717502706275696c642d70726f76656e616e636503816c726570726f64756369626c65584036f88e9aaffaf7428a754ce0fddb3fab71e5c48fd554b27de88de40dc677b043b9c66c306a67ca790956473ea58c2531c165b908ce5dbaf00648eaa7c4ac3d01
```
- expected: **accept**

### TV-67 — trust: Bob trusts Faythe about {reproducible} and lets her delegate one hop; not TV-65's terms

- signer: bob
- statement digest = SHA-256(TBS): `2dadf5e6746dcc6239f8905a8c57f7a6ede5880cb4d428478a26ba2012bea6a7`
- TBS:
```
a60105020103582039f713d0a644253f04529421b9f51b9b08979d08295959c4f3990ee617f5139f04820158205103abcc7567d80be4d16f817810f36558ae60ad4dc0aef4dddefd9b5fb1c0d505a30119022d02190261031a02e6206006a20181a201a2015820517007656a617b3b5ab7cc376275a46ad88d14594f6846df88a34f2c8b3a717502706275696c642d70726f76656e616e636503816c726570726f64756369626c6502a10101
```
- signature over DS ‖ TBS:
```
a4d62deb6e395b1acb1fc2eb967950fa61bfcc8d5d8268709fe57d73fefd44ed6fcb988dfdfbd560508c90aab298af9999353fc6b4bb7c96b08d26c67e4c5b03
```
- envelope `[suite, says, tbs, sig, ? pub]`:
```
8401582039f713d0a644253f04529421b9f51b9b08979d08295959c4f3990ee617f5139f58aca60105020103582039f713d0a644253f04529421b9f51b9b08979d08295959c4f3990ee617f5139f04820158205103abcc7567d80be4d16f817810f36558ae60ad4dc0aef4dddefd9b5fb1c0d505a30119022d02190261031a02e6206006a20181a201a2015820517007656a617b3b5ab7cc376275a46ad88d14594f6846df88a34f2c8b3a717502706275696c642d70726f76656e616e636503816c726570726f64756369626c6502a101015840a4d62deb6e395b1acb1fc2eb967950fa61bfcc8d5d8268709fe57d73fefd44ed6fcb988dfdfbd560508c90aab298af9999353fc6b4bb7c96b08d26c67e4c5b03
```
- expected: **accept**

### TV-68 — attestation: Faythe says the artifact's build-provenance is reproducible

- signer: faythe
- statement digest = SHA-256(TBS): `bfa77e6035dcfbbc3d08a65c28644c8792db983035c715f1abbbffafb89de8dc`
- TBS:
```
a6010402010358205103abcc7567d80be4d16f817810f36558ae60ad4dc0aef4dddefd9b5fb1c0d504830201582048dfc39586b0c4f9e905b3b60f59a30b7c0c7408e44f7cb4df2a09fbf3e67ba705a30119022d02190261031a02e63c8006a10181a201a2015820517007656a617b3b5ab7cc376275a46ad88d14594f6846df88a34f2c8b3a717502706275696c642d70726f76656e616e6365026c726570726f64756369626c65
```
- signature over DS ‖ TBS:
```
1f5ce8560258225f4176be606ddede3e2509d96666f95bffea68f996014c1b58b3e4142d4fcd76785bc247a712a284e2b8f499136c4119ae37c78e9bee61ab02
```
- envelope `[suite, says, tbs, sig, ? pub]`:
```
840158205103abcc7567d80be4d16f817810f36558ae60ad4dc0aef4dddefd9b5fb1c0d558a8a6010402010358205103abcc7567d80be4d16f817810f36558ae60ad4dc0aef4dddefd9b5fb1c0d504830201582048dfc39586b0c4f9e905b3b60f59a30b7c0c7408e44f7cb4df2a09fbf3e67ba705a30119022d02190261031a02e63c8006a10181a201a2015820517007656a617b3b5ab7cc376275a46ad88d14594f6846df88a34f2c8b3a717502706275696c642d70726f76656e616e6365026c726570726f64756369626c6558401f5ce8560258225f4176be606ddede3e2509d96666f95bffea68f996014c1b58b3e4142d4fcd76785bc247a712a284e2b8f499136c4119ae37c78e9bee61ab02
```
- expected: **accept**

### TV-69 — trust, community form: Alice trusts any 2 members of commons about {reproducible}; under TV-5 it is a hop to a set (SPEC-0004 §6.4)

- signer: alice
- statement digest = SHA-256(TBS): `b76a3cb7b310f34af0f8d7ed782d1fa463275150091fc65089549cb36da1da8a`
- TBS:
```
a50105020103582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b905a201190231031a02e5cc0006a30181a201a2015820517007656a617b3b5ab7cc376275a46ad88d14594f6846df88a34f2c8b3a717502706275696c642d70726f76656e616e636503816c726570726f64756369626c6504020558208d8f3ec2379951ebbb10ab2a17b0b85416f76e570895452ad0fe500e2989d12c
```
- signature over DS ‖ TBS:
```
71c95fb5d962ba43bb1199a86c4ee2e1eb26d24f5afa813751f92046df99ce8624e6cfb1c994519b1980cfce092e43423c4578da5a17882334a34b6c9f0bca0c
```
- envelope `[suite, says, tbs, sig, ? pub]`:
```
8401582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b958a4a50105020103582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b905a201190231031a02e5cc0006a30181a201a2015820517007656a617b3b5ab7cc376275a46ad88d14594f6846df88a34f2c8b3a717502706275696c642d70726f76656e616e636503816c726570726f64756369626c6504020558208d8f3ec2379951ebbb10ab2a17b0b85416f76e570895452ad0fe500e2989d12c584071c95fb5d962ba43bb1199a86c4ee2e1eb26d24f5afa813751f92046df99ce8624e6cfb1c994519b1980cfce092e43423c4578da5a17882334a34b6c9f0bca0c
```
- expected: **accept**

### Negative vectors

#### N-1 — reject at V5 canonical decode

TBS map keys are not in deterministic order; the signature over those bytes is valid.
```
8401582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b958a8a60104020103582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b906a10181a201a2015820517007656a617b3b5ab7cc376275a46ad88d14594f6846df88a34f2c8b3a717502706275696c642d70726f76656e616e6365026c726570726f64756369626c6504830201582048dfc39586b0c4f9e905b3b60f59a30b7c0c7408e44f7cb4df2a09fbf3e67ba705a30119022d02190261031a02de295058408712c0fb82a423a79da9d0e02676cf6426b343a6482af0c2ad9cb5cd28d5f89a15dbcfa18e7d7eeddf123225fcfaef8bfd143792495d75540393365e60558e0b
```

#### N-2 — reject at V4 signature

TBS altered after signing.
```
8401582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b958a8a60104020103582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b904830201582048dfc39586b0c4f9e905b3b60f59a30b7c0c7408e44f7cb4df2a09fbf3e67ba705a30119022d02190261031a02de295006a10181a201a2015820517007656a617b3b5ab7cc376275a46ad88d14594f6846df88a34f2c8b3a717502706275696c642d70726f76656e616e6365026c726570726f64756369626c6458408f30ee4ef039d81813703a2b629bb60e5abfc5b82a07432594a2add6fb77d24ccb9a41d744022af89e5ce0ead553131929e2f66fbd1c2ec1869b2c4c91319c0f
```

#### N-3 — reject at V6 outer/inner agreement

outer says (Bob) does not equal inner says (Alice).
```
8401582039f713d0a644253f04529421b9f51b9b08979d08295959c4f3990ee617f5139f58a8a60104020103582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b904830201582048dfc39586b0c4f9e905b3b60f59a30b7c0c7408e44f7cb4df2a09fbf3e67ba705a30119022d02190261031a02de295006a10181a201a2015820517007656a617b3b5ab7cc376275a46ad88d14594f6846df88a34f2c8b3a717502706275696c642d70726f76656e616e6365026c726570726f64756369626c6558407a0fc00a0ced5c69f263838ccbed020ce1d22abe6a7059525e4afd3b2d3a04db2def0bfafa7a177e8f0fa4115168a6e59afbdd612dca81753d5709785222380f
```

#### N-4 — reject at V3 strict key check

public key is a small-order point (the identity); MUST be rejected before any verification.
```
8501582001d0fabd251fcbbe2b93b4b927b26ad2a1a99077152e45ded1e678afa45dbec55876a50101020103582001d0fabd251fcbbe2b93b4b927b26ad2a1a99077152e45ded1e678afa45dbec5048201582001d0fabd251fcbbe2b93b4b927b26ad2a1a99077152e45ded1e678afa45dbec506a101a20101025820010000000000000000000000000000000000000000000000000000000000000058400000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000058200100000000000000000000000000000000000000000000000000000000000000
```

#### N-5 — reject at V4 strict signature

signature S >= L (malleated); MUST be rejected even though R and the equation may verify.
```
8401582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b958a8a60104020103582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b904830201582048dfc39586b0c4f9e905b3b60f59a30b7c0c7408e44f7cb4df2a09fbf3e67ba705a30119022d02190261031a02de295006a10181a201a2015820517007656a617b3b5ab7cc376275a46ad88d14594f6846df88a34f2c8b3a717502706275696c642d70726f76656e616e6365026c726570726f64756369626c6558408f30ee4ef039d81813703a2b629bb60e5abfc5b82a07432594a2add6fb77d24cb86e37345f653c5075f9d78db44df22d29e2f66fbd1c2ec1869b2c4c91319c1f
```

#### N-6 — reject at V5 canonical decode

TBS contains a floating-point value; outside the KSA data model.
```
8401582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b9589ea60104020103582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b904830201582048dfc39586b0c4f9e905b3b60f59a30b7c0c7408e44f7cb4df2a09fbf3e67ba705a30119022d02190261031a02de295006a10181a201a2015820517007656a617b3b5ab7cc376275a46ad88d14594f6846df88a34f2c8b3a717502706275696c642d70726f76656e616e636502f93e005840b2b03f999c33b988e29f03162d44813dc36235f8de8cc002dd76f8fc7fbeccf9e864c20f591da1ea73df2c725f40df103ac50f3221d88a6e20127e409692230a
```

#### N-7 — reject at V8 threshold form

threshold form with k = 0, below the range 1 <= k <= n.
```
84015820c7b66369c87c115e8f8ab2fd27540d1a8a28cc475aab29b58ba0caf47910e20758f2a501050201035820c7b66369c87c115e8f8ab2fd27540d1a8a28cc475aab29b58ba0caf47910e20705a20119022d031a02de457006a30181a201a2015820517007656a617b3b5ab7cc376275a46ad88d14594f6846df88a34f2c8b3a717502706275696c642d70726f76656e616e636503826c726570726f64756369626c656861747465737465640383582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b9582039f713d0a644253f04529421b9f51b9b08979d08295959c4f3990ee617f5139f5820d5f0b21718b21f79648f7f4a0325288209e6fd37fa2f90f9d29c4229e371f8c704005840e5afe03d2043a28fda51207061180205753a72557f359347eb24d20e72ca2f377220b7aa4b8708920d4db739f8b5d24e0150f1867bc2577382fbddb3d80beb07
```

#### N-8 — reject at V8 threshold form

threshold form with k = 4 and n = 3, above the range 1 <= k <= n.
```
84015820c7b66369c87c115e8f8ab2fd27540d1a8a28cc475aab29b58ba0caf47910e20758f2a501050201035820c7b66369c87c115e8f8ab2fd27540d1a8a28cc475aab29b58ba0caf47910e20705a20119022d031a02de457006a30181a201a2015820517007656a617b3b5ab7cc376275a46ad88d14594f6846df88a34f2c8b3a717502706275696c642d70726f76656e616e636503826c726570726f64756369626c656861747465737465640383582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b9582039f713d0a644253f04529421b9f51b9b08979d08295959c4f3990ee617f5139f5820d5f0b21718b21f79648f7f4a0325288209e6fd37fa2f90f9d29c4229e371f8c704045840b5caaf21be163ea24292b129e95c3b83e01c362e7c8e85e1492e366f298f9763cc813c818e95486630f7c98817e7c7261b0b70123cda1ead58ba37d72130b50d
```

#### N-9 — reject at V7 closed map

n = 4 beside three members needs a body field that does not exist; closed map.
```
84015820c7b66369c87c115e8f8ab2fd27540d1a8a28cc475aab29b58ba0caf47910e20758f4a501050201035820c7b66369c87c115e8f8ab2fd27540d1a8a28cc475aab29b58ba0caf47910e20705a20119022d031a02de457006a40181a201a2015820517007656a617b3b5ab7cc376275a46ad88d14594f6846df88a34f2c8b3a717502706275696c642d70726f76656e616e636503826c726570726f64756369626c656861747465737465640383582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b9582039f713d0a644253f04529421b9f51b9b08979d08295959c4f3990ee617f5139f5820d5f0b21718b21f79648f7f4a0325288209e6fd37fa2f90f9d29c4229e371f8c704020504584022e6d05d2836fd93c315e8ad87c664bee502a819497cf3da00e4658d968face5ec04d890a7afb81952dad9b24af8eb9e7329a2f14929e5db68874b17cdc2fd06
```

#### N-10 — reject at V5 canonical decode

the array head of trusts says n = 4 and three members follow; not well-formed CBOR, correctly signed.
```
84015820c7b66369c87c115e8f8ab2fd27540d1a8a28cc475aab29b58ba0caf47910e20758f2a501050201035820c7b66369c87c115e8f8ab2fd27540d1a8a28cc475aab29b58ba0caf47910e20705a20119022d031a02de457006a30181a201a2015820517007656a617b3b5ab7cc376275a46ad88d14594f6846df88a34f2c8b3a717502706275696c642d70726f76656e616e636503826c726570726f64756369626c656861747465737465640384582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b9582039f713d0a644253f04529421b9f51b9b08979d08295959c4f3990ee617f5139f5820d5f0b21718b21f79648f7f4a0325288209e6fd37fa2f90f9d29c4229e371f8c704025840d246f570ca29eae769b4ac250659a76cd5505bc5024542cbd2e3f93d8e499d84cbdaecf5af95e7253761325cb9ecb4e633353d20e8104c2f8a20c9d2a15b8d00
```

#### N-11 — reject at V7 structure

attestation whose target is a bare locator [5, uri]; target type 5 is reserved, so no digest is bound.
```
8401582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b958b3a60104020103582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b9048205782c68747470733a2f2f6578616d706c652e6f72672f72656c65617365732f64656d6f2d312e302e7461722e677a05a30119022d02190261031a02de295006a10181a201a2015820517007656a617b3b5ab7cc376275a46ad88d14594f6846df88a34f2c8b3a717502706275696c642d70726f76656e616e6365026c726570726f64756369626c655840952ede3f1f82c70ee53a5e557691e652496e225771b5d5187a8e9035d395f94eb80087ca38ed9cfd7b7f2126f7f7ca9b9291fa245407135cd415aa2a89302606
```

#### N-12 — reject at V7 structure

name target with an empty label list; a name has at least one label.
```
8401582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b95894a60104020103582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b9048307582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b98005a3011902310219029d031a02e3c3b006a10181a201a2015820eaf0ec4440c9c9bfbead12db82f44d1bd4ad74472f6c6014673c25f62a29672902646e616d650264667265645840f850366037232cb46abaf3347a091366a2a99319ace847f6d5d2f8943dd948e27787ede500aaef4d0b908998964850ae219feb6dde070456414aa2c17d99de0b
```

#### N-13 — reject at V7 structure

name target whose label "Fred" is outside [a-z][a-z0-9-]{0,62}.
```
8401582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b95899a60104020103582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b9048307582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b981644672656405a3011902310219029d031a02e3c3b006a10181a201a2015820eaf0ec4440c9c9bfbead12db82f44d1bd4ad74472f6c6014673c25f62a29672902646e616d6502646672656458406b2798887a415afd4bfd34b4e70e7b2e4855c8e587b9c3fafbdb949106636742e9b8006871a6e2724b81087ac8cb620d64294afa54b8c140844c3054a78dc906
```

#### N-14 — reject at V8 threshold form

threshold form whose trusts lists Alice twice; trusts must not repeat a kid.
```
84015820c7b66369c87c115e8f8ab2fd27540d1a8a28cc475aab29b58ba0caf47910e20758d0a501050201035820c7b66369c87c115e8f8ab2fd27540d1a8a28cc475aab29b58ba0caf47910e20705a20119022d031a02de457006a30181a201a2015820517007656a617b3b5ab7cc376275a46ad88d14594f6846df88a34f2c8b3a717502706275696c642d70726f76656e616e636503826c726570726f64756369626c656861747465737465640382582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b9582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b9040258404c4b33e590e22c11144012a39fb5089cc67c0d93507e7b820d7e4ea763bd655697d5db82cb0f6018729c4aebe1c415be0bfeca35d989528892b189da9b463e09
```

#### N-15 — reject at V8 threshold form

trust carrying both trusts and community; a trust carries one or the other.
```
84015820c7b66369c87c115e8f8ab2fd27540d1a8a28cc475aab29b58ba0caf47910e207590115a501050201035820c7b66369c87c115e8f8ab2fd27540d1a8a28cc475aab29b58ba0caf47910e20705a20119022d031a02de457006a40181a201a2015820517007656a617b3b5ab7cc376275a46ad88d14594f6846df88a34f2c8b3a717502706275696c642d70726f76656e616e636503826c726570726f64756369626c656861747465737465640383582021fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b9582039f713d0a644253f04529421b9f51b9b08979d08295959c4f3990ee617f5139f5820d5f0b21718b21f79648f7f4a0325288209e6fd37fa2f90f9d29c4229e371f8c704020558208d8f3ec2379951ebbb10ab2a17b0b85416f76e570895452ad0fe500e2989d12c58407b54c689c335528be333d36950aaade682c966f1fbd69418b68883fdb23ec663d887ce97967c30279b8f76423ea43e3f08c80155906f5de446af8ac1f366200d
```

#### N-16 — reject at V8 threshold form

community form without threshold; a 1-of-n trust to a community is written threshold: 1.
```
84015820c7b66369c87c115e8f8ab2fd27540d1a8a28cc475aab29b58ba0caf47910e20758a2a501050201035820c7b66369c87c115e8f8ab2fd27540d1a8a28cc475aab29b58ba0caf47910e20705a201190231031a02e4424006a20181a201a2015820517007656a617b3b5ab7cc376275a46ad88d14594f6846df88a34f2c8b3a717502706275696c642d70726f76656e616e636503816c726570726f64756369626c650558208d8f3ec2379951ebbb10ab2a17b0b85416f76e570895452ad0fe500e2989d12c584025d9ba87cdc9eee9d0f35e35f6b092a10cc20da8ec56acd90f75b27c2b1a103a3126c0e8c94a3e5cd8c8ee914c8148ff5beb5a9a5adc3af55860c631525ded05
```

### Delegation evaluations (SPEC-0004 Appendix A)

Anchor TV-5 in context `releases`; ask: is the artifact's build-provenance the value shown, at 2026-10-10T12:00:00Z.

| eval | statements | value | answer | reason | at |
|---|---|---|---|---|---|
| E-1 | TV-14, TV-15 | attested | **no** | widening | TV-14 |
| E-2 | TV-16, TV-17 | reproducible | **yes** | — | — |
| E-3 | TV-16, TV-18, TV-19 | reproducible | **no** | depth | TV-18 |
| E-4 | TV-20, TV-17 | reproducible | **no** | widening | TV-20 |

### Delegation evaluations — expiry and chains (SPEC-0004 §6.3)

Anchor as shown, in context `releases`; ask: is the artifact's build-provenance the value shown, at 2026-10-10T12:00:00Z.

| eval | anchor | statements | value | answer | reason | at |
|---|---|---|---|---|---|---|
| E-23 | TV-5 | TV-45, TV-17 | reproducible | **no** | not-valid-at-time | TV-45 |
| E-24 | TV-46 | TV-47, TV-18, TV-19 | reproducible | **yes** | — | — |
| E-25 | TV-46 | TV-16, TV-18, TV-19 | reproducible | **no** | depth | TV-18 |

### Archives evaluations (ARCH-0001 §2.3.2; UC-3)

Anchor TV-22 in context `library`; ask: does the subject have `reviewed` = the value shown, at 2026-10-15T12:00:00Z. `record` is the digest target `sha-256:` of the record; `work` is TV-26's description target.

| eval | statements | subject | value | answer | reason | at |
|---|---|---|---|---|---|---|
| E-5 | TV-23, TV-25 | record | partial | **yes** | — | — |
| E-6 | TV-23, TV-24 | record | yes | **no** | no-path | TV-24 |
| E-7 | TV-26 | work | yes | **yes** | — | — |

### Archives v2 evaluations (DV-5; W-2b)

Anchor TV-40 in context `library`; ask: does the subject have `record-review` = the value shown, at 2026-10-15T12:00:00Z. `record` is as above; `work-v2` is TV-44's description target.

| eval | statements | subject | value | answer | reason | at |
|---|---|---|---|---|---|---|
| E-20 | TV-41, TV-43 | record | summarized | **yes** | — | — |
| E-21 | TV-41, TV-42 | record | reviewed | **no** | no-path | TV-42 |
| E-22 | TV-44 | work-v2 | reviewed | **yes** | — | — |

### Name resolutions (SPEC-0004 §5.3; mofn#143)

DV-4 held; every statement listed is in the statement set.

| res | name | statements | at | keys | reason | case |
|---|---|---|---|---|---|---|
| R-1 | alice's fred | TV-28 | 2026-10-10T12:00:00Z | bob | — | one hop |
| R-2 | alice's fred sam | TV-28, TV-29 | 2026-10-10T12:00:00Z | dave | — | a compound name: Alice's fred is Bob, Bob's sam is Dave |
| R-3 | carol's builder | TV-30, TV-28, TV-29 | 2026-10-10T12:00:00Z | dave | — | a binding to a name: Carol's builder is Alice's fred's sam |
| R-4 | alice's fred | TV-28, TV-34 | 2026-10-10T12:00:00Z | bob, dave | — | two bindings of one label: the name is a set (SDSI group), not an error |
| R-5 | alice's fred sam | TV-28 | 2026-10-10T12:00:00Z | ∅ | name-unresolved | missing link: Bob binds no sam |
| R-6 | alice's loop | TV-33 | 2026-10-10T12:00:00Z | ∅ | name-cycle | Alice's loop is defined as itself |
| R-7 | alice's fred | TV-32 | 2026-10-10T12:00:00Z | ∅ | name-foreign | the only fred binding is Bob's; Bob cannot bind a label in Alice's namespace |
| R-8 | alice's fred | TV-28, TV-8, TV-35 | 2026-10-25T12:00:00Z | bob2 | — | names follow rotation: TV-8 with TV-35 links Bob to bob2 from 2026-10-20 |
| R-9 | alice's fred sam | TV-28, TV-29, TV-8, TV-35 | 2026-10-25T12:00:00Z | dave | — | Bob's namespace continues as bob2's: TV-29 was issued before TV-8, so it is still used |
| R-10 | alice's fred | TV-28, TV-8 | 2026-10-25T12:00:00Z | bob | — | no key-publish for bob2, so TV-8 links nothing and fred is still Bob |

### Name evaluations (SPEC-0004 Appendix A)

Anchor TV-31 (Carol's own trust to Carol's builder) in context `releases-by-name`; ask: is the artifact's build-provenance the value shown, at 2026-10-10T12:00:00Z.

| eval | statements | value | answer | reason | at |
|---|---|---|---|---|---|
| E-8 | TV-30, TV-28, TV-29, TV-19 | reproducible | **yes** | — | — |
| E-9 | TV-30, TV-28, TV-19 | reproducible | **no** | name-unresolved | TV-31 |
| E-10 | TV-30, TV-28, TV-29, TV-17 | reproducible | **no** | no-path | TV-17 |

### Threshold evaluations (SPEC-0004 §6.4; T-043)

The anchor is the threshold trust statement shown, in context `releases-panel`; ask: is the artifact's build-provenance the value shown. `counted` lists the members that counted.

| eval | anchor | statements | value | at | answer | reason | counted |
|---|---|---|---|---|---|---|---|
| E-11 | TV-9 | TV-4, TV-17 | reproducible | 2026-10-10T12:00:00Z | **yes** | — | alice, bob |
| E-12 | TV-9 | TV-4 | reproducible | 2026-10-10T12:00:00Z | **no** | threshold-not-met | alice |
| E-13 | TV-9 | TV-4, TV-15 | reproducible | 2026-10-10T12:00:00Z | **no** | threshold-not-met | alice |
| E-14 | TV-10 | TV-4, TV-17, TV-19 | reproducible | 2026-10-10T12:00:00Z | **yes** | — | alice, bob, dave |
| E-15 | TV-10 | TV-4, TV-17 | reproducible | 2026-10-10T12:00:00Z | **no** | threshold-not-met | alice, bob |
| E-16 | TV-11 | TV-17 | reproducible | 2026-10-10T12:00:00Z | **yes** | — | bob |
| E-17 | TV-11 | TV-19 | reproducible | 2026-10-10T12:00:00Z | **no** | threshold-not-met | ∅ |
| E-18 | TV-36 | TV-8, TV-35, TV-17, TV-37 | reproducible | 2026-10-25T12:00:00Z | **no** | threshold-not-met | bob |
| E-19 | TV-36 | TV-8, TV-35, TV-17, TV-37, TV-19 | reproducible | 2026-10-25T12:00:00Z | **yes** | — | bob, dave |

### Community evaluations (SPEC-0004 §5.4, §6.4; T-095)

The anchor is the trust statement shown, in context `community`; ask: is the artifact's build-provenance reproducible, at 2026-10-10T12:00:00Z. `counted` lists the members that counted; `not a member` names a key that attested but is not one.

| eval | anchor | statements | answer | reason | counted | not a member | case |
|---|---|---|---|---|---|---|---|
| G-1 | TV-63 | TV-49, TV-50, TV-51, TV-52, TV-53, TV-54, TV-55, TV-4, TV-17 | **yes** | — | alice, bob | — | Alice, Bob and Dave are members; Alice and Bob attest: 2 of 3 |
| G-2 | TV-63 | TV-49, TV-50, TV-51, TV-52, TV-53, TV-54, TV-55, TV-4 | **no** | threshold-not-met | alice | — | only Alice attests; Bob and Dave are named as not counted, each with the steward that enrolled them |
| G-3 | TV-63 | TV-49, TV-50, TV-51, TV-52, TV-53, TV-54, TV-4, TV-19 | **no** | threshold-not-met | alice | dave (enrolled by…) | Dave was enrolled but never accepted (no TV-55), so his attestation is not-a-member |
| G-4 | TV-63 | TV-49, TV-50, TV-51, TV-52, TV-53, TV-54, TV-55, TV-56, TV-4, TV-17 | **no** | threshold-not-met | alice | bob (left: acceptance revoked…) | Bob revoked his acceptance (TV-56), so he has left and his attestation is not-a-member |
| G-5 | TV-63 | TV-49, TV-50, TV-51, TV-52, TV-53, TV-54, TV-55, TV-57, TV-58, TV-59, TV-4 | **yes** | — | alice, steward | — | the steward enrolled and accepted itself, so it counts as a member; the verdict says it enrolled itself |
| G-6 | TV-63 | TV-49, TV-50, TV-51, TV-52, TV-53, TV-54, TV-55, TV-60, TV-61, TV-62, TV-4 | **no** | threshold-not-met | alice | erin (enrolled by…) | mallory was never appointed, so Erin's enrollment does not count, though she accepted |
| G-7 | TV-64 | TV-49, TV-50, TV-51, TV-52, TV-53, TV-54, TV-55, TV-65, TV-66, TV-68 | **yes** | — | ∅ | — | the community delegates: Alice and Bob each trust Faythe on identical terms, one co-issued edge, and Faythe attests |
| G-8 | TV-64 | TV-49, TV-50, TV-51, TV-52, TV-53, TV-54, TV-55, TV-65, TV-67, TV-68 | **no** | threshold-not-met | ∅ | — | Bob's trust to Faythe has a may-delegate that Alice's lacks: no two members agree, so the edge is not followed |
| G-9 | TV-5 | TV-49, TV-50, TV-51, TV-52, TV-53, TV-54, TV-55, TV-69, TV-17, TV-19 | **yes** | — | bob, dave | — | a hop to a set: Carol's TV-5 lets Alice delegate one hop, Alice trusts 2 members of commons (TV-69), and Bob and Dave attest; Carol trusts neither directly |
<!-- VECTORS:END -->

## Appendix B. CDDL

```cddl
signed-statement = [
  suite: suite-code,
  says: kid,
  tbs: bstr .cbor statement,          ; the octets exactly as signed
  sig: bstr,
  ? pub: bstr                         ; unauthenticated; REQUIRED for key-publish
]

statement = {
  1 => kind-code,
  2 => suite-code,
  3 => kid,                           ; says
  ? 4 => target,                      ; this
  ? 5 => validity,
  6 => body
}

kind-code  = 1..11
suite-code = uint
kid        = bstr .size 32
digest     = bstr .size 32
definition-id = bstr .size 32
time       = int

target = [1, kid]                        ; key
       / [2, digest-alg, bstr]           ; object digest
       / [3, digest]                     ; statement
       / [4, definition-id]              ; definition
                                         ; 5: reserved (locator, withdrawn 0.6.0)
       / [6, type-ref, value]            ; description
       / [7, kid, [1*16 name-label]]     ; name (0.9.0)
digest-alg = 1..3
name-label = tstr .regexp "[a-z][a-z0-9-]{0,62}"

validity = { ? 1 => time, ? 2 => time, ? 3 => time }   ; not-before, not-on-or-after, issued

type-ref        = { 1 => definition-id, 2 => label }
process-ref     = { 1 => definition-id, 2 => label }
label           = tstr
attribute       = { 1 => type-ref, 2 => value }
attribute-range = { 1 => type-ref, ? 3 => value }

value = int / bool / bstr / tstr / [* value] / { * tstr => value }

public-key = { 1 => key-alg, 2 => bstr }
key-alg    = 1 / 2 / 8

body = key-publish-body / self-body / speaks-body / attestation-body / trust-body
     / revoke-body / rotate-body / define-body / review-body / approve-body / aggregate-body

key-publish-body = { 1 => public-key }
self-body        = { ? 1 => public-key, ? 2 => tstr, ? 3 => [+ uint], ? 4 => time, ? 5 => uint }
speaks-body      = { 1 => [+ definition-id] }
attestation-body = { 1 => [+ attribute], ? 3 => type-ref }        ; 3: template
trust-body       = { 1 => [+ attribute-range], ? 2 => delegation-constraints,
                     ? 3 => [2* kid], ? 4 => uint, ? 5 => kid }   ; 5: community
delegation-constraints = { ? 1 => uint, ? 2 => [+ attribute-range],
                           ? 3 => [+ kid], ? 4 => [+ kid], ? 5 => time }
revoke-body      = { 1 => digest }
rotate-body      = { ? 1 => tstr }
define-body      = { 1 => tstr, 2 => tstr, ? 3 => definition-id }  ; 3: supersedes
review-body      = { 1 => [+ attribute], ? 2 => tstr, ? 3 => type-ref }
approve-body     = { ? 1 => [+ attribute], ? 2 => tstr, ? 3 => type-ref }
aggregate-body   = { 1 => process-ref, 2 => [+ digest], 3 => bool }
```

The CDDL describes structure. The kind-specific constraints of §8 and the
encoding rules of §4 are additional and normative.

