---
schema: "design-log/v1"
id: DL-0061
part: question
title: "Repo side of the IETF-style specification rewrite — plan, mapping, licence gaps, carried issues"
date: "2026-12-14"
model: "Grok Bot (AI agent)"
human: sponsor
outcome: "PLAN-0006 0.1.0 (draft), ARCH-0001 0.4.2 (VC-JOSE-COSE citation §3.1.3 → §3.3.3), a README reuse-and-attribution paragraph. No page written, no ADR accepted, no issue opened, SPEC-0002 suite 8 unchanged."
status: open
---

# DL-0061 — question

## The brief

The sponsor decided on 2026-12-14 that the repository stays permissive
(Apache-2.0 for code, CC-BY-4.0 for specifications and documents, with
attribution on reuse) and that the specifications are rewritten as a concise set
of IETF-style pages reusing the existing SPEC, ARCH and ADR content. A separate
outline agent drafts the page set. This entry covers the repository side: where
the pages go, how the old documents map onto them, the student and governance
process, the licence gaps, and the known issues to carry.

Asked of the agent: plan only. Do not write the pages, do not accept an ADR, do
not open an issue, do not change suite 8's context, and do not create
`spec/ksa/`.

## Context supplied

The outline (page set KSA-ARCH, KSA-FORMAT, KSA-DEFS, KSA-EVAL, KSA-GROUPS,
KSA-COSE, KSA-VECTORS and its §2 mapping), the repo rules, and the findings from
an earlier RFC review: RFC 9964 §5, RFC 9943 §6, and the revocation gap.
