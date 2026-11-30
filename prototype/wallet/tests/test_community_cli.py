"""Communities through the `mofn` command line, end to end (W-9, mofn#181;
SPEC-0004 §5.4, §6.4; DL-0058). One wallet holds every persona (W-8): the
community, its steward, three members, a delegate and the relying party.
The desktop app runs these same commands, so its verdicts are these."""

import json

import pytest

from conftest import FIXTURES, run_mofn

PASS = "correct horse battery staple"
DV1 = FIXTURES / "dv-1.def"
ARTIFACT = b"a community release\n"


def ok(p):
    assert p.returncode == 0, p.stderr + p.stdout
    return p


@pytest.fixture(scope="module")
def world(tmp_path_factory):
    root = tmp_path_factory.mktemp("community")
    w = root / "w"
    (root / "app.bin").write_bytes(ARTIFACT)

    def m(*args, signs=False):
        return run_mofn("--wallet", w, *args, *(["--passphrase-stdin"] if signs else []),
                        stdin=PASS + "\n" if signs else "", cwd=root)

    ok(m("init"))
    for label, controller in (("me", "person"), ("commons", "organisation"), ("steward", "person"),
                              ("alice", "person"), ("bob", "person"), ("dave", "person"),
                              ("faythe", "service")):
        ok(m("key", "gen", label, "--controller", controller, signs=True))
    # DV-1's definer (Alice of the vectors) and her define statement, so the
    # vocabulary is attributed, as in test_cli.
    ok(m("key", "import", FIXTURES / "tv-1-alice.pub.stmt", "--label", "definer"))
    ok(m("community", "create", "--as", "commons", signs=True))
    ok(m("community", "appoint", "steward", "--as", "commons", signs=True))
    for who in ("alice", "bob", "dave"):
        ok(m("community", "enroll", who, "--as", "steward", "--community", "commons", signs=True))
        ok(m("community", "accept", "--as", who, "--community", "commons", signs=True))

    def attest(who):
        out = root / f"{who}.stmt"
        ok(m("make", "--as", who, "--subject", "app.bin", "--def", DV1, "--type", "build-provenance",
             "--value", "reproducible", "-o", out, signs=True))
        return out

    stmts = {who: attest(who) for who in ("alice", "bob", "faythe")}
    ok(m("root", "add", "commons", "--threshold", "2", "--as", "me", "--def", DV1, "--type",
         "build-provenance", "--values", "reproducible,attested", "--depth", "1", "--context", "release"))
    return {"m": m, "root": root, "stmts": stmts}


def check(world, *stmts):
    p = world["m"]("check", *map(str, stmts), FIXTURES / "tv-3-define.stmt", "--artifact", "app.bin", "--def", DV1,
                   "--context", "release", "--as", "me", "--format", "json")
    assert p.stdout, p.stderr
    j = json.loads(p.stdout)
    return j["verdict"]["authorization"], j


def test_show_lists_the_steward_and_three_members(world):
    j = json.loads(ok(world["m"]("community", "show", "--format", "json")).stdout)
    (c,) = j["communities"]
    assert c["community"] == "commons"
    assert [s["key"] for s in c["stewards"]] == ["steward"]
    assert sorted(k["key"] for k in c["keys"] if k["member"]) == ["alice", "bob", "dave"]
    assert {k["enrolled-by"] for k in c["keys"]} == {"steward"}


def test_two_members_agree(world):
    auth, _ = check(world, world["stmts"]["alice"], world["stmts"]["bob"])
    assert auth["result"] == "pass", auth
    assert "2 of 3 members of community commons" in auth["sentence"]
    assert "alice (enrolled by steward)" in auth["sentence"]


def test_one_member_is_not_two(world):
    auth, j = check(world, world["stmts"]["alice"])
    assert auth["result"] == "fail" and "threshold-not-met" in auth["sentence"]
    assert "bob (enrolled by steward)" in auth["sentence"]


def test_co_issued_delegation(world):
    """The community delegates: alice and bob each trust faythe identically
    (`mofn delegate`), and faythe's attestation is covered through one edge."""
    m, root = world["m"], world["root"]
    trusts = []
    for who in ("alice", "bob"):
        out = root / f"{who}-faythe.stmt"
        ok(m("delegate", "faythe", "--as", who, "--def", DV1, "--type", "build-provenance",
             "--values", "reproducible", "-o", out, signs=True))
        trusts.append(out)
    auth, _ = check(world, world["stmts"]["faythe"], *trusts)
    assert auth["result"] == "pass", auth
    assert "trusted by alice and bob together" in auth["sentence"]
    one, _ = check(world, world["stmts"]["faythe"], trusts[0])
    assert one["result"] == "fail" and "threshold-not-met" in one["sentence"]


def test_leaving_ends_membership(world):
    """Last: bob revokes his acceptance, and his attestation no longer counts."""
    m = world["m"]
    ok(m("community", "leave", "--as", "bob", "--community", "commons", signs=True))
    auth, _ = check(world, world["stmts"]["alice"], world["stmts"]["bob"])
    assert auth["result"] == "fail"
    assert "not a member: bob (left: acceptance revoked)" in auth["sentence"]
    j = json.loads(ok(m("community", "show", "--format", "json")).stdout)
    bob = next(k for k in j["communities"][0]["keys"] if k["key"] == "bob")
    assert not bob["member"] and bob["why-not"] == "left: acceptance revoked"


def test_only_a_steward_or_the_community_enrolls(tmp_path):
    w = tmp_path / "w"
    m = lambda *a, signs=False: run_mofn("--wallet", w, *a, *(["--passphrase-stdin"] if signs else []),
                                         stdin=PASS + "\n" if signs else "")
    ok(m("init"))
    for label in ("c", "x", "y"):
        ok(m("key", "gen", label, signs=True))
    p = m("community", "enroll", "y", "--as", "x", "--community", "c", signs=True)
    assert p.returncode != 0 and "community create" in p.stderr
    ok(m("community", "create", "--as", "c", signs=True))
    ok(m("community", "enroll", "y", "--as", "x", "--community", "c", signs=True))  # x was never appointed
    ok(m("community", "accept", "--as", "y", "--community", "c", signs=True))
    j = json.loads(ok(m("community", "show", "--format", "json")).stdout)
    y = next(k for k in j["communities"][0]["keys"] if k["key"] == "y")
    assert not y["member"] and "did not appoint" in y["why-not"]
