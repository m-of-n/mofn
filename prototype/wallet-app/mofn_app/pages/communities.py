"""Communities: keys whose members a steward enrolls (W-9, mofn#181;
`ADR-0009`; SPEC-0004 §5.4, §6.4).

A **community** is a key `C`. `C` appoints a steward. The steward enrolls a
persona, and the persona accepts. Membership needs both, and either side can
end it: the member by leaving, the steward by removing. Stewardship confers
the right to enroll and nothing else. A steward counts toward a threshold
only if it enrolled and accepted like anyone else.

Everything this page does is a `mofn community …` or `mofn delegate`
command, signed as the active identity. Who is a member is derived by the
engine (`mofn community show`); this page reimplements none of it. "Delegate
as the community" means each member signs a trust to one key on identical
terms; *k* such signatures are one co-issued edge (SPEC-0004 §6.4).
"""

from PySide6.QtWidgets import (
    QAbstractItemView,
    QComboBox,
    QHBoxLayout,
    QHeaderView,
    QLineEdit,
    QPushButton,
    QSpinBox,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from .. import core
from ..widgets import Card, FileField, Page, Rows, holder, label


def _table(headers: list[str]) -> QTableWidget:
    t = QTableWidget(0, len(headers))
    t.setHorizontalHeaderLabels(headers)
    t.verticalHeader().setVisible(False)
    t.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
    t.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
    t.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
    t.setShowGrid(False)
    t.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
    t.horizontalHeader().setStretchLastSection(True)
    return t


class Communities(Page):
    pill = "Communities"
    title = "Communities"
    sub = "A steward enrolls, the member accepts; a relying party can trust k of the members together."

    def build(self):
        note = self.add(Card("What a community is"))
        note.add(label(
            "<b>A community is a key.</b> It appoints a <i>steward</i>, who may enroll members "
            "and do nothing else. A persona is a <b>member</b> once a steward has enrolled it "
            "<b>and</b> it has accepted (SPEC-0004 §5.4). Nobody is counted without consent, and "
            "leaving takes effect at once wherever the revocation is held."))
        note.add(label(
            "Trust <i>any k members</i> of a community on the Trust page. Each counts only by its "
            "own signature, and the verdict names who enrolled each.", "cap"))

        self.box = QWidget()
        self.list = QVBoxLayout(self.box)
        self.list.setContentsMargins(0, 0, 0, 0)
        self.add(self.box)

        # ------------------------------------------------ acting as me
        f = self.form = self.add(Card("Act as you"))
        rows = Rows()
        self.community = rows.row("Community", QComboBox())
        self.community.currentIndexChanged.connect(self.offer_proposals)
        self.who = rows.row("Persona", QComboBox())
        self.passphrase = rows.row("Passphrase", QLineEdit())
        self.passphrase.setEchoMode(QLineEdit.EchoMode.Password)
        self.passphrase.setPlaceholderText("your identity's passphrase — never stored")
        f.add(holder(rows))
        line = QHBoxLayout()
        self.buttons = {}
        for key, text, run in (
            ("create", "Make me a community", self.create),
            ("appoint", "Appoint steward", self.appoint),
            ("enroll", "Enroll", self.enroll),
            ("remove", "Remove", self.remove),
            ("accept", "Accept", self.accept),
            ("leave", "Leave", self.leave),
        ):
            b = QPushButton(text)
            b.clicked.connect(run)
            line.addWidget(b)
            self.buttons[key] = b
        line.addStretch(1)
        f.add(holder(line))
        self.help = f.add(label("", "cap"))

        # ------------------------------------------------ delegate as the community
        d = self.dform = self.add(Card("Delegate as the community"))
        d.add(label(
            "Members delegate together by each signing a trust to the same key on <b>identical</b> "
            "terms. When k members have signed, a relying party that trusts k of them follows it as "
            "one edge. Co-sign a delegation another member started, or start one.", "cap"))
        self.proposals_table = _table(["TO", "ABOUT", "MAY DELEGATE", "SIGNED BY"])
        d.add(self.proposals_table)
        self.no_proposals = d.add(label("No member has signed a delegation yet.", "cap"))
        cosign = QPushButton("Co-sign the selected delegation")
        cosign.clicked.connect(self.cosign)
        d.add(cosign)
        pr = Rows()
        self.to = pr.row("To", QComboBox())
        self.vocab = pr.row("Vocabulary", FileField("a .def file", filter="Vocabularies (*.def)"))
        self.vocab.set(str(core.EXAMPLE_VOCABULARY))
        self.vocab.changed.connect(self.offer_claims)
        self.claim = pr.row("About", QComboBox())
        self.values = pr.row("Values", QLineEdit())
        self.values.setPlaceholderText("comma-separated; empty for any value")
        self.depth = pr.row("May delegate", QSpinBox())
        self.depth.setRange(0, 5)
        self.depth.setSuffix(" levels")
        self.days = pr.row("Valid for", QSpinBox())
        self.days.setRange(1, 365)
        self.days.setValue(30)
        self.days.setSuffix(" days")
        d.add(holder(pr))
        start = QPushButton("Sign a new delegation")
        start.clicked.connect(self.propose)
        d.add(start)
        self.offer_claims()
        self.rows: list[dict] = []
        self.shown_proposals: list[dict] = []
        self.reload()

    # ------------------------------------------------------------ reading

    def reload(self):
        s = self.app.session
        me = self.app.identity
        self.rows = s.community_rows()
        while self.list.count():
            w = self.list.takeAt(0).widget()
            if w:
                w.deleteLater()
        for r in self.rows:
            self.list.addWidget(self._card(r))
        if not self.rows:
            self.list.addWidget(label("No communities in this wallet yet. Make one with "
                                      "<b>Make me a community</b> below.", "cap"))
        cur = self.community.currentText()
        self.community.blockSignals(True)
        self.community.clear()
        for r in self.rows:
            self.community.addItem(r["community"], r["kid"])
        if cur:
            self.community.setCurrentText(cur)
        self.community.blockSignals(False)
        names = [p.label or p.kid.hex()[:16] for p in s.owned() + s.known()]
        for box in (self.who, self.to):
            keep = box.currentText()
            box.clear()
            box.addItems(names)
            if keep:
                box.setCurrentText(keep)
        self.subline.setText(f"Acting as {me.label}." if me else "Make an identity first: + New identity.")
        self.help.setText(self._help(me))
        self.offer_proposals()

    def _card(self, r: dict) -> Card:
        c = Card(r["community"].upper())
        if r.get("error"):
            c.add(label(r["error"], "cap"))
            return c
        stewards = ", ".join(s["key"] for s in r["stewards"]) or "none appointed"
        c.add(label(f"Steward: {stewards}. Members are derived from enrollments and acceptances, "
                    "not declared by anyone.", "cap"))
        t = _table(["KEY", "STANDING", "ENROLLED BY"])
        t.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
        t.setRowCount(len(r["keys"]))
        for i, k in enumerate(r["keys"]):
            by = k["enrolled-by"] or "—"
            if k["enrolled-by"] == k["key"]:
                by = "itself"
            for j, v in enumerate([k["key"], "member" if k["member"] else (k["why-not"] or "not a member"), by]):
                t.setItem(i, j, QTableWidgetItem(v))
        t.setFixedHeight(34 + 32 * max(len(r["keys"]), 1))
        c.add(t)
        return c

    def _row(self) -> dict | None:
        kid = self.community.currentData()
        return next((r for r in self.rows if r["kid"] == kid), None)

    def _help(self, me) -> str:
        if me is None:
            return ""
        mine = [r["community"] for r in self.rows if r["community"] == me.label]
        stewarding = [r["community"] for r in self.rows if any(s["key"] == me.label for s in r.get("stewards", []))]
        member = [r["community"] for r in self.rows
                  if any(k["key"] == me.label and k["member"] for k in r.get("keys", []))]
        invited = [r["community"] for r in self.rows
                   if any(k["key"] == me.label and not k["member"] and k["enrolled-by"] for k in r.get("keys", []))]
        out = []
        if mine:
            out.append(f"You are the community {', '.join(mine)}: appoint a steward.")
        if stewarding:
            out.append(f"You steward {', '.join(stewarding)}: enroll or remove a persona.")
        if invited:
            out.append(f"You are enrolled in {', '.join(invited)}: accept to become a member.")
        if member:
            out.append(f"You are a member of {', '.join(member)}: you may leave, or delegate with the others.")
        return " ".join(out) or "Make yourself a community, or ask a steward to enroll you."

    def offer_claims(self, *_):
        self.claim.clear()
        self.claim.addItems(core.claims(core.vocabulary(self.vocab.text())))

    def offer_proposals(self, *_):
        r = self._row()
        self.shown_proposals = self.app.session.proposals(r["kid"]) if r else []
        t = self.proposals_table
        t.setRowCount(len(self.shown_proposals))
        for i, p in enumerate(self.shown_proposals):
            depth = f"{p['depth']} level{'s' if p['depth'] > 1 else ''}" if p["depth"] else "no"
            for j, v in enumerate([p["to"], p["about"], depth, ", ".join(p["signers"])]):
                t.setItem(i, j, QTableWidgetItem(v))
        t.setVisible(bool(self.shown_proposals))
        t.setFixedHeight(34 + 32 * max(len(self.shown_proposals), 1))
        self.no_proposals.setVisible(not self.shown_proposals)

    # ------------------------------------------------------------ doing

    def _secret(self) -> bytes:
        secret = self.passphrase.text().encode("utf-8")
        self.passphrase.clear()
        return secret

    def _go(self, card, make):
        card.tone(None)
        me = self.app.identity
        if me is None:
            return self.error(card, "Make an identity first: + New identity.")
        r = self.app.run(make(me))
        if not r.ok:
            return self.error(card, r.error)
        card.tone("ok")
        self.reload()

    def _need_community(self) -> str | None:
        r = self._row()
        if r is None:
            self.error(self.form, "Pick a community first.")
            return None
        return r["kid"]

    def create(self):
        self._go(self.form, lambda me: self.app.session.community_create(me.label, self._secret()))

    def appoint(self):
        self._go(self.form, lambda me: self.app.session.community_appoint(
            self.who.currentText(), me.label, self._secret()))

    def enroll(self):
        c = self._need_community()
        if c:
            self._go(self.form, lambda me: self.app.session.community_enroll(
                self.who.currentText(), me.label, c, self._secret()))

    def remove(self):
        c = self._need_community()
        if c:
            self._go(self.form, lambda me: self.app.session.community_remove(
                self.who.currentText(), me.label, c, self._secret()))

    def accept(self):
        c = self._need_community()
        if c:
            self._go(self.form, lambda me: self.app.session.community_accept(me.label, c, self._secret()))

    def leave(self):
        c = self._need_community()
        if c:
            self._go(self.form, lambda me: self.app.session.community_leave(me.label, c, self._secret()))

    def _definition_file(self, definition_id: str) -> str | None:
        f = self.app.session.root / "definitions" / f"{definition_id}.def"
        if f.is_file():
            return str(f)
        ex = core.EXAMPLE_VOCABULARY
        return str(ex) if ex.is_file() else None

    def cosign(self):
        rows = self.proposals_table.selectionModel().selectedRows() if self.proposals_table.selectionModel() else []
        if not rows:
            return self.error(self.dform, "Select the delegation to co-sign.")
        p = self.shown_proposals[rows[0].row()]
        vocab = self._definition_file(p["definition_id"])
        if vocab is None:
            return self.error(self.dform, "This wallet does not hold the vocabulary that delegation uses.")
        # Identical terms: the same key, claim, values and depth as the others signed.
        self._go(self.dform, lambda me: self.app.session.delegate(
            p["to_kid"], me.label, vocab, p["type"], p["values"], p["depth"], self.days.value(), self._dsecret()))

    def propose(self):
        values = [v.strip() for v in self.values.text().split(",") if v.strip()]
        self._go(self.dform, lambda me: self.app.session.delegate(
            self.to.currentText(), me.label, self.vocab.text(), self.claim.currentText(), values,
            self.depth.value(), self.days.value(), self._dsecret()))

    def _dsecret(self) -> bytes:
        return self._secret()
