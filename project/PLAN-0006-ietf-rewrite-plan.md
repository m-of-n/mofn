---
schema: "archdoc/v1"
id: PLAN-0006
title: "IETF-style rewrite of the KSA specifications — repo plan, mapping, process, licensing and carried issues"
short_title: "IETF-style rewrite plan"
description: "Repo-side plan for rewriting SPEC-0001..0005, ARCH and ADR content as a concise set of IETF-style pages under spec/ksa/. Placement, versioning, mapping, student process, licensing gaps, and the known spec issues to carry. Draft. Does not accept a DEC-* or an ADR, and does not write any page."
type: plan
category: product
status: draft
version: "0.1.0"
date: "2026-12-14"
updated: "2026-12-14"
needs_review: true
reviewed: false
canonical_path: project/PLAN-0006-ietf-rewrite-plan.md
companion:
  - spec/ARCH-0001-authorization-attestation.md
  - spec/SPEC-0002-ksa-core.md
  - spec/SPEC-0004-ksa-trust-evaluation.md
  - spec/vectors/ksa-core/README.md
  - CONTRIBUTING.md
defers_to: ARCH-0001
---

# IETF-style rewrite — repo plan

**Status: draft. Nothing here is accepted.** The sponsor decided on 2026-12-14
that the repository stays permissive (Apache-2.0 for code, CC-BY-4.0 for
specifications and documents, with attribution on reuse) and that the
specifications are rewritten as a concise set of IETF-style pages: numbered
sections, BCP 14 keywords, CDDL for data structures, Security Considerations,
registries, terse prose. The substance is reused and the original key-centric
attestation vision is kept: SPKI/SDSI-style statements, *k*-of-*n* thresholds,
KSA-CBOR, key id = SHA-256 of the public key, per-context trust anchors, and
delegation and revocation as firm requirements (PLAN-0002 §4.1.1, §4.1.2).

This document covers the repository side only. It writes no spec page, accepts
no ADR and opens no issue. The page set, its sections and its owners come from a
separate outline (the KSA spec-set outline, 2026-12-14, base `2756ca8`). Where
this plan names a page, a section or an owner, it follows that outline, and the
word **proposed** means the sponsor has not yet decided.

**Contents:** 1 Placement and versioning · 2 Mapping of existing documents ·
3 Proposed split of work · 4 Student and governance process · 5 Licensing ·
6 Known issues carried into the rewrite · 7 Decisions for the sponsor · 8 References

---

## 1. Placement and versioning (proposed)

### 1.1 Directory and page set

New pages live in `spec/ksa/`, beside the documents they replace in part.
`SPEC-0001` to `SPEC-0005` are not edited, renamed or moved by the rewrite; they
stay in `spec/` until the sponsor retires them (§1.5). The `spec/ksa/` directory
is **not created by this plan's PR**; the skeleton is a separate PR (§1.4).

| page id | working title |
|---|---|
| `KSA-ARCH` | Architecture and terminology |
| `KSA-FORMAT` | Statements, canonical encoding and signature suites |
| `KSA-DEFS` | Definitions, templates and rendering |
| `KSA-EVAL` | Verification and trust evaluation (includes revocation) |
| `KSA-GROUPS` | Names, communities, panels and processes |
| `KSA-COSE` | COSE_Sign1 and SCITT export profile |
| `KSA-VECTORS` | Test vectors and conformance |

All seven are **proposed**. The set is the outline's; this plan only places it.

### 1.2 File naming and numbering

- One file per page: `spec/ksa/ksa-<page>.md`, for example `spec/ksa/ksa-eval.md`.
  The page id in front matter is the upper-case form (`id: KSA-EVAL`).
- Sections are numbered `1`, `1.1`, … within a page; appendices are `Appendix A`.
  A cross-page reference names the page and the section: `KSA-EVAL §7.2`.
  Within a revision series a section number is not reused for a different
  subject; a removed section leaves its number out until the next `-NN`
  revision (§1.3).
- A page's registries (kinds, suites, reason codes, verdict lines) stay in the
  page that owns the thing registered, in a final *Registries* section.
- `spec/ksa/README.md` lists the pages in reading order and holds the crosswalk
  (§1.5).

### 1.3 Draft revisions: -00, -01, …

Each page carries a `docname` in front matter in the Internet-Draft form
`draft-mofn-ksa-<page>-NN`, with a revision number `NN` starting at `00`.

- The file is one living file per page. A revision is a **milestone**, not a
  commit: `NN` increments when the sponsor or the lead has reviewed the page and
  asks for a new numbered revision. Review fixes inside a revision do not change
  `NN`.
- Each revision is tagged `ksa-<page>-NN` on the commit that merged it. The tag is
  the citable snapshot; nothing is copied into a second file.
- The archdoc/v1 `version` and `updated` keys stay, with their coupling
  (ARCH-0001 §9.5, enforced by `bin/validate-archdoc`). `version` is the semver
  the existing documents use; `docname` carries the draft revision. Both change
  in the same PR when a revision is cut.
- `status` stays `draft` until the sponsor accepts a page. No PR, description or
  commit message marks a page accepted.

### 1.4 Tooling that the skeleton PR owns

This PR does not create `spec/ksa/`. The skeleton PR (PR-0 in the outline) lands
**after PR #204 merges** (the name redaction), so the same front matter is not
touched twice. Today's tooling reads only the flat `spec/*.md` and
`project/*.md`. The skeleton PR must teach it about the new directory, or the new
pages are silently unvalidated and unpublished:

| file | what reads `spec/*.md` only |
|---|---|
| `bin/validate-archdoc` | `DOCS` globs `spec/*.md` and `project/*.md`; `KINDS` has no `KSA` |
| `bin/manifest` | `TREES` lists `("spec", …, ["*.md"])`; `GROUPS` has no entry for a new type |
| `bin/build-site` | stages `cp spec/*.md docs/architecture/`; `mkdocs build --strict` fails on a nav entry with no staged page |
| `mkdocs.nav.yml`, `project/PUBLISHING.md` | generated; CI fails if the tracked copy is stale |

The skeleton PR also carries the build (xml2rfc or kramdown-rfc), the CDDL check
and the page-length lint named in the outline; those choices are its own.

### 1.5 Marking old documents superseded, not deleting them

1. **Nothing is deleted or renamed.** Code and tests cite old sections (about 130
   lines under `prototype/` cite a `SPEC-000N §` section), vectors cite SPEC-0002
   Appendix A, and ADRs are records.
2. **A crosswalk comes first.** `spec/ksa/README.md` carries a table from every old
   section to its new page and section, built from §2. Citations in code comments
   are updated in a later PR, only after the crosswalk exists.
3. **Retirement is the sponsor's call, per document.** When the sponsor retires a
   document, a PR adds a banner naming the replacement pages, sets
   `status: superseded` and `superseded_by: <page ids>` (keys already used by
   `ARCH-0001-PROPOSAL-*` and named in ARCH-0001 §9.3), bumps `version` and
   `updated` together, and appends to the changelog.
4. **Partial supersession** (sections going to different pages) keeps `status` and
   gains a banner and a `superseded_in_part_by` list, until every normative
   section has a destination in an accepted page.
5. **ADRs are never superseded by the rewrite itself.** An ADR is superseded only
   by a newer ADR. Where the rewrite changes a decided point, the change is a
   *proposed* ADR and waits for acceptance (§4.3). Pages cite ADRs; they do not
   restate them as new decisions.
6. **Reopened and open items are not carried as normative.** ARCH-0002 P2, P3 and
   P6 are reopened (ADR-0002, `proposed`; DL-0057); P4, P7, DEC-008 and DEC-009
   are open. They appear as rationale only until decided.

---

## 2. Mapping of existing documents (proposed, pending the sponsor)

Destinations are the outline's (its §2), adopted as **proposed**. Where this plan
adds to or differs from the outline, §2.2 says so.

### 2.1 Table

`spec/` holds 22 Markdown documents; every one is listed. *carry*: content moves
into the named pages. *rationale*: the document stays as the record of why, and
pages cite it. *history*: not carried; left in place unchanged.

| document | status, version | destination page and section (proposed) | disposition |
|---|---|---|---|
| `SPEC-0001` KSA Architecture | draft, 0.1.0 | §1–5, 9–13 → KSA-ARCH §1–9 (key lifecycle §9 → ARCH §8); §6 wallets and §7 human interface stay with ARCH-0003, rendering → KSA-DEFS §6; §8 presentations → KSA-FORMAT §9 | carry (trim) |
| `SPEC-0002` KSA Core | draft, 0.12.1 | §1–3, 13–14 → KSA-ARCH §1–2, §10, security text moved to the page it concerns; §4–8 → KSA-FORMAT §2–8; §9–10 → KSA-EVAL §2; §11 → KSA-DEFS §6; §12 and Appendix B → registries in each page and KSA-FORMAT Appendix A; Appendix A → KSA-VECTORS §2–4 (bytes stay in `vectors.json`) | carry (split) |
| `SPEC-0003` KSA Definitions | draft, 0.4.1 | all but §6.4–6.5 → KSA-DEFS; §6.4–6.5 → KSA-GROUPS §1–2 | carry (split) |
| `SPEC-0004` KSA Trust Evaluation | draft, 0.8.1 | §1–4, 5.1–5.2, 6–11, 14 → KSA-EVAL; §5.3–5.4 → KSA-GROUPS §1–2; Appendix A → KSA-VECTORS §4 | carry (split) |
| `SPEC-0005` KSA Processes | draft, 0.1.0 | → KSA-GROUPS §3–4, marked proposed (the source is 0.1.0) | carry |
| `UC-0001` Use cases | draft, 0.2.1 | → KSA-ARCH Appendix A; traceability → KSA-VECTORS §7 | carry |
| `ARCH-0001` Authorization and attestation | draft, 0.4.2 (0.4.1 on main) | §1, §4–5 → KSA-ARCH §1, §4; requirements (R-*) → KSA-VECTORS §7; §2.3, §3 rationale only; §6 interchange matrix → KSA-COSE §1; §7 DEC-001..007 → ADRs (DEC-005 → KSA-COSE, DEC-007 → KSA-DEFS); §8–10 not carried | carry (split) |
| `ARCH-0001-CHANGELOG` | active, 0.4.1 | not carried | history |
| `ARCH-0001-PROPOSAL-v0.2.0`, `-v0.4.0` | superseded | not carried | history (2 files) |
| `ARCH-0002` Key-relative naming | draft, 0.11.0 | P1, P5.1–P5.2 → KSA-ARCH §3 and KSA-FORMAT §2; P2, P3, P6, P4, P7, DEC-008, DEC-009 rationale only (reopened or open) | carry (part) |
| `ARCH-0002-CHANGELOG` | active, 0.11.0 | not carried | history |
| `ARCH-0003` Wallet object model | draft, 0.3.1 | §3.3, 3.5–3.8, 3.9–3.10 → KSA-FORMAT §7, KSA-DEFS, KSA-GROUPS §3; §3.1–3.2, 3.4, 4–12 stay as wallet and persona design; contexts → KSA-EVAL §3 | carry (part) |
| `ADR-0001` Key-relative naming | accepted, 1.0.0 | → KSA-ARCH §3–6; stays an ADR | carry, keep |
| `ADR-0002` Provisional principles | proposed (reopened), 1.1.0 | not carried; stays as rationale | rationale |
| `ADR-0003` KSA core decisions | accepted, 1.0.1 | D1–D5 → KSA-ARCH §3–6 and KSA-EVAL (D4 contexts, D5 revocation); stays an ADR | carry, keep |
| `ADR-0004` Encoding (DEC-002) | accepted, 1.0.0 | → KSA-FORMAT §2–3; items 3–4 need superseding only if COSE becomes native | carry, keep |
| `ADR-0005` Key identifier (DEC-003) | accepted, 1.0.0 | → KSA-FORMAT §2–3 | carry, keep |
| `ADR-0006` Slug (DEC-001) | accepted, 1.0.0 | repository naming; not carried | rationale |
| `ADR-0007` Predicate rendering (DEC-007) | accepted, 1.0.0 | → KSA-DEFS §6 | carry, keep |
| `ADR-0008` SDSI names | accepted, 1.0.0 | → KSA-GROUPS §1 | carry, keep |
| `ADR-0009` Communities | accepted, 1.0.0 | → KSA-GROUPS §2 | carry, keep |

**Counts (22 documents in `spec/`):** 16 carry content into the new pages
(SPEC ×5, UC ×1, ARCH-0001, ARCH-0002 and ARCH-0003 in part, and 7 ADRs: 0001,
0003, 0004, 0005, 0007, 0008, 0009); 2 stay as rationale only (ADR-0002,
ADR-0006); 4 are history and not carried (the two changelogs and the two
superseded proposals). 16 + 2 + 4 = 22.

Other normative or normative-adjacent material:

| item | destination (proposed) | disposition |
|---|---|---|
| `spec/vectors/ksa-core/` (`vectors.json`, `vectors.md`, `generate.py`, README) | KSA-VECTORS §2–7; bytes stay in `vectors.json`; signed fixtures stay frozen | keep, index |
| `spec/vectors/README.md` | KSA-VECTORS §1 (file format) | carry |
| `spec/schema/README.md` (logical types) | KSA-ARCH §4 and KSA-FORMAT §4; then retire | carry (not in the outline; §2.2) |
| `project/GLOSSARY-0001.md` | the one glossary in KSA-ARCH §2 that every page cites | carry |
| `project/PLAN-0002` §1, §4.1 | KSA-ARCH §1 (vision); §4.1.1 delegation and §4.1.2 revocation requirements → KSA-VECTORS §7 | carry (part) |
| `project/PLAN-0005` (pitch) | stays as rationale | rationale |
| `project/PLAN-0001`, `PLAN-0003`, `PLAN-0004` | not carried (project management) | history |
| `project/APP-*`, `PROC-*`, `BACKLOG-0001`, `DECISIONS-0001`, `RETRO-0001`, `research/*` | not spec content; unchanged | out of scope |

### 2.2 Where this plan differs from, or adds to, the outline

1. **Import profiles have no page.** ARCH-0001 R-I-01..R-I-06 (import and export of
   foreign formats) and the C2PA and VC-JOSE-COSE import positions have no
   destination: KSA-COSE is an export profile and ARCH-0001 §6 maps only to its
   §1. Whether an import profile page is wanted is the sponsor's call (§7,
   item 5). R-I-02 (import shall not require making a foreign object an anchor)
   must not be lost.
2. **`spec/schema/README.md`, `spec/vectors/README.md` and GLOSSARY-0001** are not
   in the outline's table. Placed above.
3. **ARCH-0001 §9 (agent and iteration protocol)** is "not carried" in the
   outline. Its rules (propose diffs, ADR-only acceptance, `version`/`updated`
   coupling) are governance and are kept in §4 and in `CONTRIBUTING.md`.
4. **Security text.** The outline distributes security text to the page it
   concerns, with an overview in KSA-ARCH §10. This plan adopts that and does not
   propose a single central Security Considerations page.
5. **PLAN-0002 §4.1.1 and §4.1.2.** The outline keeps only the vision from
   PLAN-0002. Delegation and revocation are firm requirements, so their rows
   (D-1..D-6 and the revocation requirement) should be carried to KSA-VECTORS §7,
   each with a vector, not dropped.
6. **ADR-0004 items 3–4.** Under "native envelope plus COSE export" no
   supersession is needed: item 4 already makes COSE_Sign1 an export envelope and
   leaves the choice to DEC-005. Only "COSE_Sign1 native" requires superseding
   them.
7. **Revocation** has no page of its own: it is KSA-EVAL §7, with new vectors in
   KSA-VECTORS §5 (outline). Placeholder section names used in earlier drafts of
   this plan (Core Data Model, Trust Anchors and Import and the rest) are
   replaced by the outline's pages.

---

## 3. Proposed split of work

From the outline's §3 and §4. Proposed; the sponsor decides.

| track | owns |
|---|---|
| outline and editing agent | drafts KSA-ARCH, KSA-FORMAT, KSA-EVAL and KSA-COSE; the final consistency pass |
| this repo track | the PR-0 skeleton and CI (after #204 merges); KSA-DEFS and KSA-GROUPS (it owns the engine's names, communities and definitions code); KSA-VECTORS, including the new revocation vectors; the Python engine revocation fix (§6.3); the student process (§4) |
| second implementation | a MUST-by-MUST audit after each page; refreshed vectors; review of the COSE page; conformance notes that become KSA-VECTORS §8 |

Every PR is a draft PR; nothing is merged or published without the sponsor.

---

## 4. Student and governance process

### 4.1 Proposing a change

1. **Issue first.** Every task is an issue before it is code (CONTRIBUTING §1):
   one issue per page section or per fix. Open design questions go to Discussions
   and end in an ADR.
2. **Branch or worktree from `origin/main`.** One topic per branch (CONTRIBUTING
   §2), one branch per worktree (§3). Spec work uses `doc/<id>`; engine and vector
   work uses `feat/` or `fix/`. Never work inside `library/`.
3. **Draft PR on day one** (CONTRIBUTING §4), stating what changed, why, how
   tested and which deliverable. Pull requests are the only way to change `main`.
4. **DCO on every commit**: `git commit -s`, a `Signed-off-by: Name <address>`
   line, including `--amend` and `rebase --continue`. CI's `dco` check covers every
   commit in the range and is required (CONTRIBUTING §9).
5. **Rebase, never merge `main` into the branch** (CONTRIBUTING §9).
6. **Before opening:** `bin/validate-archdoc`, `bin/lib-sync --check` and the
   library validation (CONTRIBUTING §7).

### 4.2 Review and merge

- Review by the sponsor or the lead on every change under `spec/`, including
  `spec/ksa/`. CONTRIBUTING asks for it by hand; `CODEOWNERS` does not enforce it.
  Narrowing `CODEOWNERS` for `spec/**` is a proposal for the sponsor, not a change
  this plan makes.
- One approving review is required to merge.
- **Squash merge, linear history, signed commits.** Delete the branch afterward.
- A PR that touches a document under `spec/` or `project/` bumps `version` and
  `updated` together and appends to that document's changelog.

### 4.3 Who accepts ADRs

An ADR is accepted only by the sponsor or the lead. A PR, a description, a call
note, a commit message or an agent never accepts one, and never marks a DEC-*
accepted (CLAUDE.md; CONTRIBUTING §5). An ADR that a PR adds is
`status: proposed`.

The repository does not record who holds the "lead" role: `CODEOWNERS` lists all
owners equally, and ADR-0003 to ADR-0009 were accepted under a delegation that
the ARCH-0001 front matter records as relayed, with no written confirmation from
the sponsor. Whether to re-confirm those acceptances under this rule is the
sponsor's decision (§7, item 6). This plan changes no ADR.

### 4.4 Vectors first

A change is **normative** if it alters a signed or hashed byte, a verdict, a
reason code or a registry entry. A normative change lands in this order, in
separate commits so the history shows it:

1. the vector or vectors, positive and negative, in `spec/vectors/ksa-core`
   (generated by `generate.py`; `vectors.json` and `vectors.md` are never edited
   by hand);
2. the engine and tests that make them pass, or an explicit failing-vector record
   when the engine is known to lag (as it does for revocation, §6.3);
3. the spec text, citing the vector ids.

Spec text with no vector is marked **proposed** and does not become normative.
Suite 8 is the standing example: SPEC-0002 §6.5 says it MUST NOT be the only suite
a wallet offers until vectors exist. Counts at `2756ca8`: 69 positive, 16
negative, 13 delegation evaluations, 10 name resolutions, 3 name evaluations,
9 threshold evaluations and 9 community evaluations.

### 4.5 Design log

Any agent producing specification text, schema, mappings or vectors writes a
`design-log/NNNN-slug/` entry in the same change, including what a human
rejected. This PR adds `DL-0061`.

---

## 5. Licensing

Sponsor decision of 2026-12-14: Apache-2.0 for code, CC-BY-4.0 for specifications
and documents, with attribution when reused.

### 5.1 What exists at `2756ca8`

| item | state |
|---|---|
| `LICENSE` | Apache-2.0 text, added in #193 (2026-11-25). The appendix line `Copyright [yyyy] [name of copyright owner]` is the stock template, unfilled. |
| `LICENSE-docs` | CC BY 4.0 legal code, added in #193. No holder or attribution instructions of its own. |
| `README.md` | a *License* section naming both licences and `library/` |
| `site-src/index.md` line 9 | repeats the split |
| `CONTRIBUTING.md` | last line only: code Apache-2.0, specs and documents CC-BY-4.0 |
| PR template | a DCO checkbox; no licence text |

### 5.2 Gaps found

1. **No `SPDX-License-Identifier` anywhere.** A search of tracked files outside
   `library/` finds none, across about 106 `.py`, `.sh` and `bin/` files.
2. **No licence in document front matter.** archdoc/v1 has no `license` key, so
   no `spec/` or `project/` document says which licence covers it.
3. **No `NOTICE` file and no copyright line anywhere.** Apache-2.0 §4(d) needs a
   NOTICE only if one exists; the project may choose to have none.
4. **No per-directory statement** of which licence covers what. Unstated:
   `spec/vectors/ksa-core/vectors.json` and `vectors.md` (data and document),
   `generate.py` (code), `prototype/wallet/fixtures/` (test data), `research/`,
   `design-log/`, `demo/`, `site-src/`, and the signed statement files at the root.
5. **DCO has no file-level licence to point at.** DCO 1.1 clauses (a) and (b)
   certify the right to submit under "the open source license indicated in the
   file". Files indicate none (gap 1). CONTRIBUTING states no inbound licence.
6. **`library/` is a separate repository** with "its own terms" (README). Its root
   listing on GitHub shows no `LICENSE` file, and the submodule is not checked out
   in a fresh worktree, so its terms are not confirmed here.
7. **Attribution on reuse is not written down.** `LICENSE-docs` is the stock text.
8. **CC BY 4.0 grants no patent rights** (its section 2(b)(2)); Apache-2.0 does.
   Specification text under CC-BY therefore carries no patent licence. Whether
   that matters is a question for USF and the sponsor, not a conclusion here.
9. **Third-party text.** The pages will quote and adapt RFC, FIPS and W3C texts.
   Reuse of RFC text is governed by the IETF Trust's legal provisions, which were
   **not checked** for this plan. Check before copying RFC text into a page.
10. **A derived export-profile text is under another licence** (§6.5).

### 5.3 Added in this PR

A *Reuse and attribution* paragraph in the README *License* section (CC-BY-4.0
section 3(a): keep attribution notices, link the licence, indicate changes). It
names no holder. `LICENSE` and `LICENSE-docs` already exist, so none is added.

### 5.4 Proposed, not done

- `SPDX-License-Identifier: Apache-2.0` at the head of each code file, and
  `CC-BY-4.0` in document front matter (a `license` key, allowed by a small
  validator change). A `REUSE.toml` could annotate directories instead of touching
  every file. `SPDX-FileCopyrightText` waits on §5.5.
- A directory table in the README or CONTRIBUTING once the sponsor settles the
  vector data case. One option: `vectors.json` and `generate.py` under Apache-2.0
  (consumed as code), `vectors.md` under CC-BY-4.0.
- An inbound-licence sentence in CONTRIBUTING: a contribution is licensed under
  the licence of the tree it lands in.

### 5.5 Open questions (pending USF and the sponsor)

1. **Ownership of pre-licence commits is unresolved.** The licences were added on
   2026-11-25. The 137 commits before that (from 2026-09-16, from 7 distinct
   author addresses) were made with no licence in the tree.
2. **The copyright holder is unresolved.** This plan and the README paragraph name
   none. Whether it is the university, the contributors, the sponsor or another
   party is for USF to say. No copyright line is added until then.
3. Whether the licences apply to the pre-licence commits, and whether contributors
   need to confirm.
4. The questions drafted for USF about intellectual-property terms are unchanged
   and unsent; nothing here replaces them.

---

## 6. Known issues carried into the rewrite

Each carries a citation. RFC and W3C sections were read from the published texts
on 2026-12-14; file and line citations are at `2756ca8`.

### 6.1 RFC 9964 and suite 8: the ML-DSA context string

- **RFC 9964** (ML-DSA for JOSE and COSE, May 2026) §5: "The ctx parameter MUST be
  the empty string for ML-DSA-44, ML-DSA-65, and ML-DSA-87." ML-DSA-65 is COSE
  algorithm **-49** (§8.1.1.2).
- **SPEC-0002 §6.5** (suite 8, `ksa-mldsa65-sha256`, provisional) signs with
  `ctx = "KSA-STMT-SIG-v1"` (15 octets) and passes the DS label as the context
  instead of prepending it (§6.4, last paragraph). A COSE or JOSE library that
  follows RFC 9964 §5 verifies with an empty context and rejects a suite 8
  signature.
- A second, independent mismatch: a COSE_Sign1 signature is over the
  `Sig_structure` of **RFC 9052 §4.4** (`["Signature1", protected, external_aad,
  payload]`), not over the KSA bytes (`DS ‖ TBS` in suite 1, `TBS` with a context
  in suite 8). Even with an empty context, a native KSA signature does not verify
  as a COSE_Sign1 signature.
- **Options** (none is chosen here):
  - a distinct **export profile** that re-signs the `Sig_structure` with an empty
    context, so the export carries its own signature. SPEC-0002 §13.2 says
    wallets SHOULD NOT use one key in more than one protocol; the sponsor decides
    whether an export signature by the same key is acceptable;
  - move domain separation **into the signed bytes** (prepend the label, as suite
    1 does) and use an empty context. That changes the signed bytes of suite 8,
    a MAJOR change under the SPEC-0002 version policy, and does not by itself
    make the native signature a COSE signature.
- **Not changed here.** SPEC-0002 §6.5 is untouched. The decision is the
  sponsor's, and depends on the envelope decision (§7, item 1).

### 6.2 RFC 9943 (SCITT): `kid`, `iss` and `sub` in the protected header

- **RFC 9943 §6** (Signed Statements): "The protected header of a Signed Statement
  and a Receipt MUST include the CWT Claims header parameter … The CWT Claims value
  MUST include the Issuer Claim (Claim label 1) and the Subject Claim (Claim label
  2)." And: "The kid header parameter MUST be present when neither x5t nor x5chain
  is present in the protected header." The normative CDDL of §6.1 (Figure 3)
  places `kid` (label 4) in `Protected_Header`.
- KSA keys are raw public keys with no certificate, so neither `x5t` nor
  `x5chain` is present. A COSE export profile therefore puts `kid` and the CWT
  Claims (`iss`, `sub`) in the **protected** header, not the unprotected one.
- Precision: §6 requires `kid` to be present, and Figure 3 shows it protected;
  §6 also says support for `kid` in the protected header is OPTIONAL to implement
  where X.509 is used. For a raw-key profile, protected is the only placement
  consistent with the figure.

### 6.3 Revocation is not applied to delegation or attestation paths

The requirement is firm (PLAN-0002 §4.1.2; SPEC-0004 §7.1; ADR-0003 D5). The
engine does not meet it.

- `prototype/wallet/engine/reduce.py:14-17` (module docstring): "Revocation and
  rotation are applied to name bindings only; for paths and for thresholds they
  are not in this version, and the answer says 0 revocation statements were
  considered. Short validity is the revocation mechanism here."
- `reduce.py:229`: `revocations_considered: int = 0`, never incremented.
- `reduce.py:630` (`_follow`): a trust statement is followed if `valid_at(...)`;
  no revocation check. `reduce.py:418` (`_cover`): an attestation is covered if
  `valid_at(...)`; no revocation check. `names.py:28` `valid_at` tests the
  validity window only.
- Revocation **is** applied in `names.py:70-80` (name bindings) and
  `communities.py:62-66` (community membership).
- `prototype/wallet/engine/check.py:145`: `because.append({"revocations
  considered": 0})`. The verdict line is a constant.
- `prototype/wallet/engine/statement.py:50-52`: "there is no revocation list."
  `prototype/wallet/README.md:407` lists it as not implemented.
- **Probe on `2756ca8`:** take evaluation E-2 (answer *yes*: delegation TV-16,
  attestation TV-17). Add a verified `revoke` by the issuer of TV-17, and
  separately of TV-16, effective before the evaluation time. Both still answer
  **yes**, with `revocations_considered = 0`.
- **The specification already requires otherwise.** SPEC-0004 §6.2 (an anchor
  statement must be "not revoked"), §6.3 item 2 (a followed trust statement),
  §10.2 item 2 (an attestation) and §7.1 (the answer's reasons "MUST state how many
  revocation statements were considered"). SPEC-0004 Appendix A, Ask 2 gives the
  expected answer: `no`, `reason: revoked`, `revocations considered: 1`.
- **No vector covers it.** TV-7 (a `revoke` of TV-4) is a positive statement
  vector; no evaluation in `vectors.json` uses it.
- **Tracking.** PLAN-0002 §4.1.2 says the defect is "tracked as a GitHub issue".
  A search of the repository's issues for *revocation* and *revoke* finds none;
  the README cites #67, the closed W-3 delegation task. Opening one is the
  sponsor's decision (§7, item 4). None is opened here.
- **Closing it in the rewrite:** KSA-EVAL §7 states revocation for every path
  (anchor statements, trust statements, attestations, thresholds, communities)
  and the verdict line counts the revocations actually considered. KSA-VECTORS §5
  adds revocation vectors **first** (§4.4), including Ask 2 and a revoked
  delegation hop. The engine fix follows in its own PR.

### 6.4 ARCH-0001 citation (fixed in this PR)

ARCH-0001 cited VC-JOSE-COSE §3.1.3 (*JOSE Header Parameters and JWT Claims*) for
the COSE enveloping route. The COSE counterpart is §3.3.3 (*COSE Header Parameters
and CWT Claims*). ARCH-0001 0.4.2 corrects it. The cites to §5.1, §5.3 and §5.4 were
checked against the same text and stand. Suite 8's context in SPEC-0002 is **not**
changed.

### 6.5 Licence of the COSE export profile text

The trillium-base file `docs/architecture/ksa-cose-export.md` (spike branch,
PR #32) carries the header `SPDX-License-Identifier: GPL-3.0-or-later OR
LicenseRef-Commercial` with a personal copyright line. Its crate
(`rust/crates/ksa-cose/Cargo.toml`) is `Apache-2.0 OR MIT` and carries a TODO that
the licence awaits a decision. Text from that document cannot be reused in mofn
under CC-BY-4.0 until it is relicensed by its copyright holder. KSA-COSE is
written fresh, or the file is relicensed first.

### 6.6 "Attestations" or "Assertions"

mofn says **Key-centric Semantic Attestations** (README line 3; SPEC-0001; SPEC-0002
§1; ADR-0003). The trillium-base PR #29 strawman text says **Key-centric Semantic
Assertions**. The page set needs one name. It is the sponsor's decision; this plan
picks neither, and the text above uses only the abbreviation KSA.

### 6.7 Also noticed

The last line of ARCH-0001 reads "End of ARCH-0001 v0.3.4"; the document is at
0.4.2. Editorial; left alone here.

---

## 7. Decisions for the sponsor

1. **Envelope:** native with a COSE export profile, or COSE_Sign1 native. It
   decides KSA-FORMAT §6, the size of KSA-COSE, and whether ADR-0004 items 3–4
   are superseded.
2. **Suite 8 context** (§6.1): re-sign in an export profile, or move domain
   separation into the signed bytes; and whether one key may sign both.
3. **Name:** Attestations or Assertions (§6.6).
4. **Revocation:** schedule the fix, and decide whether to open a tracking issue
   (§6.3).
5. **Import profile:** whether a page covers import of foreign formats and trust
   lists (§2.2, item 1).
6. **ADR acceptance:** who the lead is, and whether ADR-0003 to ADR-0009 are
   re-confirmed under §4.3.
7. **Licensing:** the copyright holder and the pre-licence commits (USF, §5.5);
   the treatment of vector data (§5.4); whether SPDX headers and a front-matter
   `license` key are wanted.
8. **COSE text licence:** relicense the trillium-base document, or write fresh
   (§6.5).
9. **This plan's proposals:** page placement and the revision scheme (§1), the
   work split (§3), and the process (§4).

## 8. References

- RFC 9964, *ML-DSA for JOSE and COSE*, May 2026: §5, §8.1.1.2.
- RFC 9943, *An Architecture for Trustworthy and Transparent Digital Supply
  Chains*, June 2026: §6, §6.1.
- RFC 9052, *COSE: Structures and Process*: §4.4.
- W3C Recommendation, *Securing Verifiable Credentials using JOSE and COSE*
  (13 October 2026): §3.1.3, §3.3.3, §5.4.
- Developer Certificate of Origin 1.1.
- `SPEC-0002` §6.4, §6.5, §13.2; `SPEC-0004` §6.2, §6.3, §7.1, §10.2,
  Appendix A; `ADR-0003` D5; `ADR-0004`; `PLAN-0002` §4.1.1, §4.1.2.
