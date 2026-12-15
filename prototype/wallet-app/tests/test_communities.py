"""W-9 in the desktop app (mofn#181; SPEC-0004 §5.4, §6.4; DL-0060).

Every step is a `mofn community …` or `mofn delegate` command run by
`core.Session`. So the app's verdict for a community case is the CLI's,
and these tests check the app against the CLI in its own process."""

import json

import pytest

from conftest import FIXTURES, PASS, VOCAB, mofn

from mofn_app import core


@pytest.fixture
def town(tmp_path):
    """One wallet, every persona (W-8): me relies; commons is the community;
    steward enrolls; alice, bob and dave are members; faythe is a delegate."""
    s = core.Session(tmp_path / "wallet")
    assert s.init().ok
    for label, ctl in (("me", "person"), ("commons", "organisation"), ("steward", "person"),
                       ("alice", "person"), ("bob", "person"), ("dave", "person"), ("faythe", "service")):
        assert s.key_gen(label, ctl, PASS).ok
    assert s.key_import(str(FIXTURES / "tv-1-alice.pub.stmt"), "definer").ok
    assert s.community_create("commons", PASS).ok
    assert s.community_appoint("steward", "commons", PASS).ok
    for who in ("alice", "bob", "dave"):
        assert s.community_enroll(who, "steward", "commons", PASS).ok
        assert s.community_accept(who, "commons", PASS).ok
    (tmp_path / "app.bin").write_bytes(b"a community release\n")
    app = str(tmp_path / "app.bin")
    signed = {}
    for who in ("alice", "bob", "faythe"):
        out = str(tmp_path / f"{who}.stmt")
        r = s.sign(who, app, VOCAB, "build-provenance", "reproducible", 30, PASS, out)
        assert r.ok, r.err
        signed[who] = out
    assert s.root_add("commons", "me", VOCAB, "build-provenance", ["reproducible", "attested"],
                      depth=1, context="release", threshold=2).ok

    class Town:
        session = s
        root = tmp_path
        file = app
        stmts = signed

        @staticmethod
        def check(*stmts):
            files = [*stmts, str(FIXTURES / "tv-3-define.stmt")]
            r, j = s.check(files, app, VOCAB, context="release", as_="me")
            cli = mofn("--wallet", s.root, "check", *files, "--artifact", app, "--def", VOCAB,
                       "--context", "release", "--as", "me", "--format", "json")
            # The app's verdict is the CLI's verdict.
            assert json.loads(cli.stdout)["verdict"] == j["verdict"]
            return j["verdict"]["authorization"]

    return Town


def test_the_page_data_shows_steward_members_and_who_enrolled(town):
    (c,) = town.session.community_rows()
    assert c["community"] == "commons" and [s["key"] for s in c["stewards"]] == ["steward"]
    assert {k["key"]: k["enrolled-by"] for k in c["keys"] if k["member"]} == {
        "alice": "steward", "bob": "steward", "dave": "steward"}


def test_two_members_agree_in_app_and_cli(town):
    a = town.check(town.stmts["alice"], town.stmts["bob"])
    assert a["result"] == "pass" and "alice (enrolled by steward)" in a["sentence"]


def test_one_member_is_not_enough_in_app_and_cli(town):
    a = town.check(town.stmts["alice"])
    assert a["result"] == "fail" and "threshold-not-met" in a["sentence"]
    # #181: below k, the verdict names the members that did not count. They
    # are listed by kid, and kids are random, so the order is not fixed.
    missing = a["sentence"].split("; not counted: ")[1].removesuffix(" (threshold-not-met)")
    assert sorted(missing.split(", ")) == ["bob (enrolled by steward)", "dave (enrolled by steward)"]


def test_the_anchor_reads_as_k_members(town):
    rows = town.session.anchors("release", "me")
    assert rows[0].key == "any 2 members of commons"
    members = town.session.context_view("release", "me").members
    assert any(m.name == "commons" and m.threshold == "any 2 of its members" for m in members)


def test_delegate_as_the_community(town):
    """Alice starts a delegation to faythe; Bob co-signs it from the proposals
    list with identical terms; faythe's statement is then covered."""
    s = town.session
    ckid = s.community_rows()[0]["kid"]
    assert s.delegate("faythe", "alice", VOCAB, "build-provenance", ["reproducible"], 0, 30, PASS).ok
    (p,) = s.proposals(ckid)
    assert p["signers"] == ["alice"] and p["to"] == "faythe"
    assert s.delegate(p["to_kid"], "bob", VOCAB, p["type"], p["values"], p["depth"], 30, PASS).ok
    (p,) = s.proposals(ckid)
    assert sorted(p["signers"]) == ["alice", "bob"]
    a = town.check(town.stmts["faythe"], *p["files"])
    assert a["result"] == "pass" and "trusted by alice and bob together" in a["sentence"]


def test_leave_and_remove(town):
    s = town.session
    assert s.community_leave("bob", "commons", PASS).ok
    a = town.check(town.stmts["alice"], town.stmts["bob"])
    assert a["result"] == "fail" and "bob (left: acceptance revoked)" in a["sentence"]
    assert s.community_remove("dave", "steward", "commons", PASS).ok
    keys = {k["key"]: k for k in s.community_rows()[0]["keys"]}
    assert not keys["dave"]["member"] and keys["dave"]["why-not"].startswith("removed")


def test_standing_words_for_a_community_root():
    words = core.standing_words({
        "result": "standing",
        "chain": [{"role": "root", "key": "alice", "accepted-by": "me", "enrolled-by": "steward",
                   "threshold": {"k": 2, "n": 3, "community": "commons"}}],
    }, "alice")
    assert "any 2 members of commons together" in words and "enrolled by steward" in words


# ----------------------------------------------------------------- the page


@pytest.fixture
def win(qtbot, town):
    from mofn_app.window import Window

    w = Window(town.session.root)
    qtbot.addWidget(w)
    return w


def test_contexts_and_communities_are_two_pages(win):
    assert "Contexts" in win.pages and "Communities" in win.pages


def test_the_communities_page_lists_members(win):
    from PySide6.QtWidgets import QTableWidget

    win.go("Communities")
    page = win.pages["Communities"]
    card = page.list.itemAt(0).widget()
    table = card.findChildren(QTableWidget)[0]
    rows = {table.item(i, 0).text(): table.item(i, 2).text() for i in range(table.rowCount())}
    assert rows == {"alice": "steward", "bob": "steward", "dave": "steward"}


def test_accept_from_the_page(win, town, qtbot):
    """As erin, enrolled by the steward, accept from the page."""
    s = town.session
    assert s.key_gen("erin", "person", PASS).ok
    assert s.community_enroll("erin", "steward", "commons", PASS).ok
    win.refresh()
    win.pick_identity("erin")
    win.go("Communities")
    page = win.pages["Communities"]
    assert "accept to become a member" in page.help.text()
    page.community.setCurrentText("commons")
    qtbot.keyClicks(page.passphrase, PASS.decode())
    page.buttons["accept"].click()
    assert page.passphrase.text() == ""
    keys = {k["key"]: k for k in s.community_rows()[0]["keys"]}
    assert keys["erin"]["member"]
