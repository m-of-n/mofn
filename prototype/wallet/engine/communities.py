"""Community membership (SPEC-0004 §5.4; ARCH-0001 R-M-13…R-M-15; ADR-0009; T-095).

A community is a key `C`. A key `P` is a member of `C` at time `t` when both
of these hold:

1. **Enrollment.** An attestation about `[1, P]` assigns a value of base kind
   `member` equal to `C`. Its speaker is `C` itself, or a steward: a key `S`
   that `C` trusts directly about that value.
2. **Acceptance.** `P`'s own attestation about `[1, P]` with the same value.

Both must be valid at `t`, unrevoked, and by a key in the key store. Neither
has to come first. A stewardship's `may-delegate` is ignored, so only `C`'s
direct appointments count. Membership consults no anchor: whether `C` counts
for anything is trust evaluation (`reduce.py`).

`members()` also reports every key that has only one of the two halves, so
the verdict can name why a key that attested was not counted. The code for
those is `not-a-member` (§14.2).
"""

from dataclasses import dataclass, field

from .definition import Definition
from .errors import DefinitionError
from .names import T_KEY, valid_at
from .verifier import Verified

ATTESTATION, TRUST, REVOKE = 4, 5, 6
MAX_MEMBERS = 256  # SPEC-0004 §6.5


class Bound(Exception):
    """More than MAX_MEMBERS members derived for one community (§6.5)."""


@dataclass
class Standing:
    """One key's membership of one community at one time."""

    key: bytes
    enrollment: Verified | None = None  # the enrollment used
    acceptance: Verified | None = None
    enrolled_by: bytes | None = None  # C itself, or the steward
    why_not: str | None = None  # None when a member

    @property
    def member(self) -> bool:
        return self.why_not is None


@dataclass
class Membership:
    community: bytes
    standings: dict[bytes, Standing] = field(default_factory=dict)

    @property
    def members(self) -> list[bytes]:
        return sorted(k for k, s in self.standings.items() if s.member)


def _live(statements: list[Verified], at: int) -> list[Verified]:
    """In the key store, valid at `at`, and not revoked (§7.1). A revoke takes
    effect at its own not-before, which `valid_at` already applies to it."""
    live = [s for s in statements if s.key_in_store and valid_at(s, at)]
    revoked = {(r.says, r.body.get(1)) for r in live if r.kind == REVOKE}
    return [s for s in live if (s.says, s.digest) not in revoked]


def _memberships(s: Verified, definitions: dict[bytes, Definition], community: bytes):
    """The `member` attributes of `s` whose value is `community`, as type-refs."""
    out = []
    for a in s.body.get(1, []):
        d = definitions.get(a[1][1])
        if d is None or not d.is_membership(a[1][2]):
            continue
        try:
            if d.valid_assignment(a[1][2], a[2]) and a[2] == community:
                out.append(a)
        except DefinitionError:
            continue
    return out


def _appoints(a: Verified, attr: dict, definitions) -> bool:
    """§5.4 item 1: the enrollment's attribute lies within one of the
    appointment's `about` ranges (§6.3 item 4: same type, value in range)."""
    d = definitions.get(attr[1][1])
    if d is None:
        return False
    for r in a.body[1]:
        if r[1] == attr[1]:
            try:
                if d.in_range(attr[1][2], attr[2], r.get(3)):
                    return True
            except DefinitionError:
                continue
    return False


def members(
    community: bytes,
    statements: list[Verified],
    definitions: dict[bytes, Definition],
    at: int,
) -> Membership:
    """`members(C, t)` with a `Standing` for every key that has either half.
    Raises `Bound` above MAX_MEMBERS members."""
    live = _live(statements, at)
    appointments = [
        a
        for a in live
        if a.kind == TRUST and a.says == community and a.this is not None and a.this[0] == T_KEY
    ]
    out = Membership(community)

    def standing(k: bytes) -> Standing:
        return out.standings.setdefault(k, Standing(k))

    for s in sorted(live, key=lambda s: s.digest):
        if s.kind != ATTESTATION or not s.this or s.this[0] != T_KEY:
            continue
        p = s.this[1]
        attrs = _memberships(s, definitions, community)
        if not attrs:
            continue
        st = standing(p)
        enroller = s.says == community or any(
            a.this[1] == s.says and _appoints(a, attr, definitions)
            for a in appointments
            for attr in attrs
        )
        if s.says == p:  # an acceptance (§5.4 item 2)
            st.acceptance = st.acceptance or s
            if not enroller:
                continue
            # A steward's (or C's) claim about itself is also its own
            # enrollment: it enrolls itself like anyone else (R-M-15).
        if enroller:  # an enrollment, by C or one of C's stewards
            if st.enrollment is None or st.enrolled_by != community:
                st.enrollment, st.enrolled_by = s, s.says
        elif st.enrollment is None:
            st.why_not = f"enrolled by {_short(s.says)}, a key the community did not appoint"
            st.enrolled_by = s.says
    for st in out.standings.values():
        if st.enrollment and st.acceptance:
            st.why_not = None
        elif st.enrollment:
            st.why_not = f"enrolled by {_short(st.enrolled_by)}, not accepted"
        elif st.acceptance and st.why_not is None:
            st.why_not = "accepted, but not enrolled by the community or a steward"
        elif st.why_not is None:
            st.why_not = "not enrolled"
    for st in out.standings.values():
        if not st.member:  # one half: say so if a revocation took the other (§5.4 Leaving)
            st.why_not = left(community, st.key, statements, definitions, at) or st.why_not
    if len(out.members) > MAX_MEMBERS:
        raise Bound(f"more than {MAX_MEMBERS} members derived for one community")
    return out


def left(community: bytes, key: bytes, statements: list[Verified], definitions, at: int) -> str | None:
    """Why `key` is no longer a member, if a revocation ended it (§5.4 Leaving)."""
    held = [s for s in statements if s.key_in_store and valid_at(s, at)]
    revoked = {r.body.get(1) for r in held if r.kind == REVOKE}
    for s in statements:
        if s.digest in revoked and s.kind == ATTESTATION and _memberships(s, definitions, community):
            if s.says == key and s.this == [T_KEY, key]:
                return "left: acceptance revoked"
            if s.this == [T_KEY, key]:
                return f"removed: enrollment by {_short(s.says)} revoked"
    return None


def _short(kid: bytes | None) -> str:
    return f"key:{kid.hex()[:16]}…" if kid else "no key"


# ---------------------------------------------------------------- the wallet's side
# A community defines its own membership type (SPEC-0003 §6.5: what makes a
# membership claim is the base kind, not the definer). These build what
# `mofn community` signs; the engine above reads any such type.

MEMBER_LABEL = "member"


def definition_body(community: bytes) -> bytes:
    """The definition `communities` v1 by the community key: one type of base
    kind `member`, scoped delegation, so a steward's appointment can be
    limited to this community (§5.4). The same shape as SPEC-0002 DV-6."""
    from .encoding.ksa_cbor import encode

    return encode({
        1: community, 2: "communities", 3: "1",
        5: [[1, {1: MEMBER_LABEL, 2: 13,
                 3: {"en": "Member of", "es": "Miembro de"},
                 4: {"en": "The community whose key is the value counts the target as a member.",
                     "es": "La comunidad cuya clave es el valor cuenta al destino como miembro."},
                 8: 2}]],
    })


def membership_definition(community: bytes, definitions) -> Definition | None:
    """The membership definition a community published for itself, if held."""
    for d in definitions:
        if d.definer == community and d.is_membership(MEMBER_LABEL):
            return d
    return None


def communities_of(definitions) -> list[bytes]:
    """The communities this wallet holds a membership definition for."""
    return sorted({d.definer for d in definitions if d.is_membership(MEMBER_LABEL)})


def stewards(community: bytes, statements: list[Verified], definitions, at: int) -> list[Verified]:
    """C's live appointments: trusts by C about a membership value C (§5.4)."""
    out = []
    for a in _live(statements, at):
        if a.kind != TRUST or a.says != community or not a.this or a.this[0] != T_KEY:
            continue
        for r in a.body[1]:
            d = definitions.get(r[1][1]) if isinstance(definitions, dict) else None
            if d and d.is_membership(r[1][2]) and (r.get(3) is None or community in r[3]):
                out.append(a)
                break
    return out
