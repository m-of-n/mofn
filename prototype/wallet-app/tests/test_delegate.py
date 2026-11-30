"""Delegation in the desktop app (#198), one group per acceptance box:

1. the Delegate form runs `mofn delegate`, and its statement gets the same
   verdict from the app as from the CLI
2. the passphrase is never in argv, the environment or the status bar
3. Verify shows the chain for the slice's ④–⑥: green, an expired hop, a
   widened hop, with the CLI's verdict and the broken link named
4. delegations given and received are listed, with when they end
5. a Learn page on delegation

The world is slice ④–⑥ in one wallet: `me` roots itself, may delegate one
hop, and delegates build provenance to `holder`, whose claim is checked."""

import json
import os

import pytest
from PySide6.QtWidgets import QApplication, QLabel

from conftest import PASS, VOCAB, mofn

from mofn_app import core

pytestmark = pytest.mark.usefixtures("settings")


def days_on(n: int) -> str:
    return core.ksatime.to_text(core.ksatime.add_days(core.ksatime.now(), n))


def texts(widget) -> str:
    QApplication.processEvents()
    return "\n".join(l.text() for l in widget.findChildren(QLabel) if l.isVisibleTo(widget))


@pytest.fixture
def chain(world):
    s = world.session
    world.add_persona("holder")
    # 90 days, so the claim outlives a 30-day delegation (slice ⑤).
    r = s.sign("holder", world.app, VOCAB, "build-provenance", "reproducible", 90, PASS,
               str(world.root / "holder.stmt"))
    assert r.ok, r.err
    assert s.root_add("me", "me", VOCAB, "build-provenance", ["reproducible"], depth=1).ok
    world.claim = str(world.root / "holder.stmt")
    return world


@pytest.fixture
def win(qtbot, chain):
    from mofn_app.window import Window

    w = Window(chain.session.root)
    qtbot.addWidget(w)
    w.show()
    w.pick_identity("me")  # owned personas sort by label, so "holder" comes first
    return w


def delegate(win, out, values=("reproducible",), days=30, depth=0):
    win.go("Delegate")
    p = win.pages["Delegate"]
    p.key.setCurrentText("holder")
    p.claim.setCurrentText("build-provenance")
    for c in p.checks:
        c.setChecked(c.text() in values)
    p.days.setValue(days)
    p.depth.setValue(depth)
    p.out.set(str(out))
    p.passphrase.setText(PASS.decode())
    p.delegate()
    return p


def cli_check(chain, delegation, at):
    p = mofn("--wallet", chain.session.root, "check", chain.claim, delegation, str(core.EXAMPLE_DEFINE),
             "--artifact", chain.app, "--def", VOCAB, "--as", "me", "--at", at, "--format", "json")
    return json.loads(p.stdout)


# ------------------------------------------- 1. the form runs `mofn delegate`


def test_the_form_runs_mofn_delegate(win, chain):
    p = delegate(win, chain.root / "d.stmt")
    assert p.done.isVisibleTo(p), win.state.text()
    assert p.written.text() == str(chain.root / "d.stmt")
    assert "me trusts holder about build-provenance ∈ {reproducible} for 30 days" in p.sentence.text()
    assert " delegate holder --as me " in win.cmd.text()
    assert "--values reproducible" in win.cmd.text() and "--valid-days 30" in win.cmd.text()
    assert "--depth" not in win.cmd.text()


def test_depth_and_any_value_reach_the_command(win, chain):
    delegate(win, chain.root / "d.stmt", values=(), depth=2)
    assert "--depth 2" in win.cmd.text() and "--values" not in win.cmd.text()


def test_the_active_persona_is_not_offered_as_the_key(win):
    p = win.pages["Delegate"]
    offered = [p.key.itemText(i) for i in range(p.key.count())]
    assert "me" not in offered and {"holder", "Alice"} <= set(offered)


def test_the_apps_delegation_matches_the_clis(win, chain):
    """Same inputs, same verdict: a delegation made by the app and one made
    by `mofn delegate` in its own process are judged alike."""
    delegate(win, chain.root / "app.stmt")
    p = mofn("--wallet", chain.session.root, "delegate", "holder", "--as", "me", "--def", VOCAB,
             "--type", "build-provenance", "--values", "reproducible", "--valid-days", "30",
             "-o", chain.root / "cli.stmt", "--passphrase-stdin", input=PASS.decode())
    assert p.returncode == 0, p.stderr
    at = days_on(1)
    app, cli = cli_check(chain, str(chain.root / "app.stmt"), at), cli_check(chain, str(chain.root / "cli.stmt"), at)
    assert app["answer"] == cli["answer"] == "yes"
    assert {k: v["result"] for k, v in app["verdict"].items()} == {k: v["result"] for k, v in cli["verdict"].items()}


# ------------------------------------------------------- 2. the passphrase


def test_the_passphrase_is_cleared_and_never_shown(win, chain, monkeypatch):
    seen = []
    real = core.runner.run
    monkeypatch.setattr(core.runner, "run", lambda argv, secret=None: (seen.append((argv, dict(os.environ))), real(argv, secret))[1])
    p = delegate(win, chain.root / "d.stmt")
    assert p.passphrase.text() == ""
    argv, env = seen[-1]
    assert PASS.decode() not in " ".join(map(str, argv))
    assert PASS.decode() not in " ".join(env.values())
    assert PASS.decode() not in win.cmd.text() + win.state.text()


def test_a_wrong_passphrase_writes_nothing(win, chain):
    win.go("Delegate")
    p = win.pages["Delegate"]
    p.key.setCurrentText("holder")
    p.out.set(str(chain.root / "d.stmt"))
    p.passphrase.setText("not it")
    p.delegate()
    assert not p.done.isVisibleTo(p)
    assert not (chain.root / "d.stmt").exists()


# ------------------------------------------------- 3. the chain in Verify


CASES = {
    # slice ④–⑥ (demo/slice.sh)
    "green": (("reproducible",), 1, "yes", None),
    "expired": (("reproducible",), 31, "no", "the delegation me → holder is broken"),
    "widened": (("attested",), 1, "no", "the delegation me → holder is broken"),
}


@pytest.mark.parametrize("case", CASES)
def test_verify_shows_the_chain(win, chain, case):
    values, day, answer, broken = CASES[case]
    p = delegate(win, chain.root / "d.stmt", values=values)
    p.verify_with_it()
    v = win.pages["Verify"]
    assert win.stack.currentWidget() is v
    assert v.statements.files() == [str(chain.root / "d.stmt")]
    v.statements.set("; ".join([chain.claim, str(chain.root / "d.stmt"), str(core.EXAMPLE_DEFINE)]))
    v.subject.set(chain.app)
    at = days_on(day)
    v.at.setText(at)
    v.verify()
    cli = cli_check(chain, str(chain.root / "d.stmt"), at)
    assert v.json == cli
    assert cli["answer"] == answer
    shown = texts(v.result)
    assert cli["verdict"]["authorization"]["sentence"] in shown
    assert "holder" in shown and "me" in shown
    if broken:
        assert broken in cli["verdict"]["authorization"]["sentence"]
        assert "Broken link: me → holder" in shown
    else:
        assert "✓ in scope" in shown


# ---------------------------------------------- 4. given and received


def test_delegations_given_and_received_are_listed(win, chain):
    p = delegate(win, chain.root / "d.stmt", depth=1)
    t = p.table
    assert t.rowCount() == 1
    row = [t.item(0, i).text() for i in range(t.columnCount())]
    assert row[:5] == ["given", "me", "holder", "build-provenance ∈ {reproducible}", "1 level"]
    assert row[5] == chain.session.delegations("me")[0].not_on_or_after and row[6] == "valid"
    assert not p.none.isVisibleTo(p)
    win.pick_identity("holder")
    assert [t.item(0, i).text() for i in (0, 1, 2)] == ["received", "me", "holder"]


def test_an_ended_delegation_is_shown_as_expired(win, chain, monkeypatch):
    delegate(win, chain.root / "d.stmt", days=1)
    later = core.ksatime.add_days(core.ksatime.now(), 2)
    monkeypatch.setattr(core.ksatime, "now", lambda: later)
    [d] = chain.session.delegations("me")
    assert d.expired and d.given


def test_no_delegations_says_so(win):
    p = win.pages["Delegate"]
    win.go("Delegate")
    assert p.table.rowCount() == 0 and p.none.isVisibleTo(p)


# ------------------------------------------------------------- 5. Learn


def test_learn_has_a_delegation_page_that_goes_to_delegate(win):
    win.go("Learn")
    l = win.pages["Learn"]
    l.list.setCurrentRow(l.list.count() - 1)
    text = l.doc.toPlainText()
    assert text.startswith("Delegation")
    assert "no revocation list" in text and "R-M-10" in text
    assert "the delegation me → key holder is broken" in text  # the chain-widened golden
    l.goto()
    assert win.stack.currentWidget() is win.pages["Delegate"]
