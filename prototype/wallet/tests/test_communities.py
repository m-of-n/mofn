"""Communities through the engine (SPEC-0004 §5.4, §6.4; ADR-0009; T-095;
DL-0059): G-1…G-9 (`community_evaluations`), membership, and what the
answer says about each member and who enrolled it (ARCH-0001 R-O-08)."""

import json

import pytest

from conftest import VECTORS, keystore
from engine import communities, definition, ksatime
from engine.check import Answer, _authorization
from engine.reduce import (
    Ask,
    Community,
    Covered,
    ThresholdCovered,
    anchor_from,
    evaluate,
)
from engine.verifier import verify

POS = VECTORS["positive"]
KID = {n: bytes.fromhex(k["kid"]) for n, k in VECTORS["keys"].items()}
NAME_OF = {v: n for n, v in KID.items()}
DEFS = {
    d.id: d
    for d in (
        definition.load(bytes.fromhex(v["body"]), bytes.fromhex(v["id"]))
        for v in VECTORS["definitions"].values()
    )
}
DV1 = bytes.fromhex(VECTORS["definitions"]["DV-1"]["id"])
ARTIFACT = [2, 1, bytes.fromhex(VECTORS["artifact_sha256"])]
EVALS = VECTORS["community_evaluations"]
MEMBERS = ["TV-49", "TV-50", "TV-51", "TV-52", "TV-53", "TV-54", "TV-55"]


def verified(name):
    return verify(bytes.fromhex(POS[name]["envelope"]), keystore())


def ask(at, context="community"):
    return Ask(context, ARTIFACT, [{1: {1: DV1, 2: "build-provenance"}, 2: "reproducible"}], ksatime.from_text(at))


def run(e, context="community"):
    tv = verified(e["anchor"])
    return evaluate(
        ask(e["at"], context),
        [verified(n) for n in e["statements"]],
        [anchor_from(tv, context, tv.says, 0)],
        DEFS,
        {DV1},
    )


@pytest.mark.parametrize("eid", sorted(EVALS, key=lambda e: int(e[2:])))
def test_community_evaluation(eid):
    e = EVALS[eid]
    got = run(e)
    assert ("yes" if got.yes else "no") == e["answer"], got.stopped[:1]
    if got.yes:
        c = got.covered[0]
        members = c.members if isinstance(c, ThresholdCovered) else []
    else:
        first = got.stopped[0]
        assert first.code == e["reason"]
        members = getattr(first, "members", [])
    assert sorted(NAME_OF[m.key] for m in members if m.counted) == sorted(e["counted"])
    outside = {NAME_OF[m.key]: m for m in members if not m.member}
    assert set(outside) == set(e["not_members"])
    for who, start in e["not_members"].items():
        assert outside[who].code == "not-a-member"
        assert outside[who].detail.startswith(start), outside[who].detail


def test_membership_needs_both_halves():
    """SPEC-0004 §5.4 / R-M-14: enrolled-only and accepted-only keys are not members."""
    st = [verified(n) for n in ["TV-49", "TV-50", "TV-51", "TV-53", "TV-55"]]
    m = communities.members(KID["commons"], st, DEFS, ksatime.from_text("2026-10-10T12:00:00Z"))
    assert m.members == [KID["alice"]]
    assert m.standings[KID["bob"]].why_not.startswith("enrolled by")
    assert m.standings[KID["dave"]].why_not.startswith("accepted, but not enrolled")


def test_acceptance_may_come_first():
    """No order between enrollment and acceptance (§5.4; DL-0053 Round 2)."""
    st = [verified(n) for n in ["TV-53", "TV-49", "TV-50"]]
    m = communities.members(KID["commons"], st, DEFS, ksatime.from_text("2026-10-10T12:00:00Z"))
    assert m.members == [KID["alice"]]


def test_the_community_key_may_enroll_without_a_steward():
    """`C` itself may enroll (§5.4 item 1); TV-50's statement with commons as speaker is
    not a vector, so this checks that a steward's appointment is what admits TV-50."""
    st = [verified(n) for n in ["TV-50", "TV-53"]]  # no TV-49: the steward is not appointed
    m = communities.members(KID["commons"], st, DEFS, ksatime.from_text("2026-10-10T12:00:00Z"))
    assert m.members == []
    assert "did not appoint" in m.standings[KID["alice"]].why_not


def test_membership_expires():
    """MEM_VALID ends 2026-11-07: after it, nobody is a member (short validity, §11.9)."""
    st = [verified(n) for n in MEMBERS]
    m = communities.members(KID["commons"], st, DEFS, ksatime.from_text("2026-11-08T00:00:00Z"))
    assert m.members == []


def test_stewardship_is_not_membership():
    """R-M-15: the steward's own attestation does not count without TV-57 and TV-58."""
    e = dict(EVALS["G-5"], statements=MEMBERS + ["TV-59", "TV-4"])
    got = run(e)
    assert not got.yes
    assert KID["steward"] not in {m.key for m in got.stopped[0].members if m.counted}


def test_the_member_bound(monkeypatch):
    """§6.5: above the bound, the answer is work-bound, never a partial yes."""
    monkeypatch.setattr(communities, "MAX_MEMBERS", 2)
    got = run(EVALS["G-1"])
    assert not got.yes and got.stopped[0].code == "work-bound"


def test_the_verdict_names_who_enrolled_each_member():
    """R-O-08: the authorization line says who enrolled each member, and that
    the steward enrolled itself (G-5)."""
    labels = {KID[n]: n.capitalize() for n in ("alice", "bob", "dave", "steward", "commons", "erin", "mallory")}
    d = DEFS[DV1]
    about = [verified("TV-4")]
    yes = _authorization(about, run(EVALS["G-5"]), d, "community", labels)
    assert yes.result == "pass"
    assert "2 of 4 members of community Commons" in yes.sentence
    assert "Steward (enrolled by itself)" in yes.sentence and "Alice (enrolled by Steward)" in yes.sentence
    no = _authorization(about, run(EVALS["G-2"]), d, "community", labels)
    assert no.result == "fail" and "1 did (Alice (enrolled by Steward))" in no.sentence
    assert "Bob (enrolled by Steward)" in no.sentence and "Dave (enrolled by Steward)" in no.sentence
    out = _authorization(about, run(EVALS["G-6"]), d, "community", labels)
    assert "not a member: Erin (enrolled by Mallory, a key the community did not appoint)" in out.sentence


def test_the_co_issued_edge_is_one_hop_named_by_its_members():
    """G-7: Faythe is reached through one edge that Alice and Bob co-issued."""
    got = run(EVALS["G-7"])
    c = got.covered[0]
    assert isinstance(c, Covered) and c.statement.says == KID["faythe"]
    assert len(c.path) == 1 and {s.says for s in c.path[0].co} == {KID["alice"], KID["bob"]}
    ans = Answer("community", ksatime.from_text(EVALS["G-7"]["at"]), ARTIFACT, [], [], [], got)
    hop = ans.to_json()["because"][0]["path"][1]
    assert len(hop["co-issued-by"]) == 2
    assert ans.to_json()["because"][0]["path"][0]["set"]["k"] == 2


def test_differing_terms_are_named():
    """G-8: the edge is not followed, and the answer says what differed."""
    got = run(EVALS["G-8"])
    first = got.stopped[0]
    assert first.code == "threshold-not-met" and "may-delegate" in first.detail
    assert first.link is not None


def test_no_edge_without_delegation():
    """§6.3 item 3 against the set state: TV-63 has no may-delegate, so even
    identical trusts by two members are not followed."""
    e = dict(EVALS["G-7"], anchor="TV-63")
    got = run(e)
    assert not got.yes


def test_a_hop_to_a_set_is_in_the_path():
    """G-9: the covered answer carries the hop that reached the set state."""
    got = run(EVALS["G-9"])
    c = got.covered[0]
    assert isinstance(c, ThresholdCovered) and len(c.path) == 1
    assert isinstance(c.th, Community) and c.th.key == KID["commons"] and c.n == 3
    ans = Answer("community", ksatime.from_text(EVALS["G-9"]["at"]), ARTIFACT, [], [], [], got)
    json.dumps(ans.to_json())  # serialisable
    assert ans.to_json()["because"][0]["path"][0]["via"][0]["set"]["community"]


def test_a_set_trust_by_another_key_is_not_a_hop():
    """§6.3 item 1: from Alice's state only Alice's statements are followed.
    TV-63 is Carol's community trust, so no set state is reached under TV-5."""
    e = dict(EVALS["G-9"], statements=MEMBERS + ["TV-63", "TV-17", "TV-19"])
    assert not run(e).yes


def test_another_contexts_community_anchor_is_not_used():
    e = EVALS["G-1"]
    tv = verified(e["anchor"])
    got = evaluate(ask(e["at"]), [verified(n) for n in e["statements"]],
                   [anchor_from(tv, "elsewhere", tv.says, 0)], DEFS, {DV1})
    assert not got.yes


# ---------------------------------------------------------------- the CLI's path
from engine import check as checking  # noqa: E402

DV6 = bytes.fromhex(VECTORS["definitions"]["DV-6"]["body"])
DV1_BYTES = bytes.fromhex(VECTORS["definitions"]["DV-1"]["body"])
ARTIFACT_BYTES = b"ksa example artifact\n"


def check_run(e, with_dv6=True):
    """`mofn check` minus the file handling: handed statements, the context's
    anchors, and the wallet's definitions (DV-6 holds the membership type)."""
    items = [checking.handed(n, bytes.fromhex(POS[n]["envelope"]), keystore())
             for n in e["statements"] + ["TV-3"]]
    tv = verified(e["anchor"])
    return checking.run(items, ARTIFACT_BYTES, DV1_BYTES, {}, [anchor_from(tv, "community", tv.says, 0)],
                        "community", ksatime.from_text(e["at"]),
                        wallet_definitions=[DV6] if with_dv6 else [])


@pytest.mark.parametrize("eid", sorted(EVALS, key=lambda e: int(e[2:])))
def test_check_gives_the_same_answer(eid):
    """What `mofn check` (and so the app) computes equals the vector."""
    e = EVALS[eid]
    ans = check_run(e)
    line = next(ln for ln in ans.lines if ln.name == "authorization")
    assert (line.result == "pass") == (e["answer"] == "yes"), line.sentence
    if e["reason"]:
        assert e["reason"] in line.sentence or e["reason"] in json.dumps(ans.to_json())


def test_without_the_membership_definition_nobody_is_a_member():
    """A wallet that does not hold DV-6 cannot read the enrollments (§5.2)."""
    ans = check_run(EVALS["G-1"], with_dv6=False)
    assert not ans.yes


def test_a_community_anchor_round_trips_through_the_store(tmp_path):
    from engine.store import Wallet
    from engine.reduce import Anchor
    import subprocess, sys
    from conftest import run_mofn
    w = tmp_path / "w"
    assert run_mofn("--wallet", w, "init").returncode == 0
    assert run_mofn("--wallet", w, "key", "gen", "me", "--passphrase-stdin",
                    stdin="correct horse battery staple\n").returncode == 0
    wal = Wallet.open(w)
    me = wal.find("me").kid
    about = [{1: {1: DV1, 2: "build-provenance"}, 3: ["reproducible"]}]
    wal.add_anchor(Anchor("community", Community(KID["commons"], 2), about, me, ksatime.from_text("2026-10-10T12:00:00Z")))
    got = wal.anchors("community")
    assert got[0].trusts == Community(KID["commons"], 2)
