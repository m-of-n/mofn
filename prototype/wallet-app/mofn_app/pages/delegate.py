"""Delegate: pass on part of what the active persona may say to another key,
for a while (`mofn delegate`, #198). Its own page, not a form on Trust:
an anchor is a decision written in your wallet and signed by nobody, and a
delegation is a statement you sign and hand on (DL-0058).

The passphrase is a masked field, handled as on Sign: its bytes go to
`cli.main` in this process and the field is cleared straight after.

The wallet signs whatever is asked. Whether a delegation counts — inside
what the delegator holds, deep enough, not expired — is the verdict's call
when the statements are checked, so nothing here judges it."""

from PySide6.QtWidgets import (
    QAbstractItemView,
    QCheckBox,
    QComboBox,
    QHBoxLayout,
    QHeaderView,
    QLineEdit,
    QPushButton,
    QSpinBox,
    QTableWidget,
    QTableWidgetItem,
    QWidget,
)

from .. import core
from ..widgets import Card, FileField, Page, Rows, holder, label

COLUMNS = ["", "FROM", "TO", "ABOUT", "FURTHER", "ENDS", ""]


class Delegate(Page):
    pill = "Delegate"
    title = "Delegate"
    sub = ""

    def build(self):
        f = self.form = self.add(Card("Pass it on"))
        rows = Rows()
        self.key = rows.row("To", QComboBox())
        self.vocab = rows.row("Vocabulary", FileField("a .def file", filter="Vocabularies (*.def)"))
        self.vocab.set(str(core.EXAMPLE_VOCABULARY))
        self.vocab.changed.connect(self.offer_claims)
        self.claim = rows.row("About", QComboBox())
        self.claim.currentTextChanged.connect(self.offer_values)
        self.values_box = QWidget()
        self.values_row = QHBoxLayout(self.values_box)
        self.values_row.setContentsMargins(0, 0, 0, 0)
        rows.row("Values", self.values_box)
        rows.row("", label("none ticked: any value of the claim", "cap"))
        self.depth = rows.row("May delegate further", QSpinBox())
        self.depth.setRange(0, 5)
        self.depth.setSuffix(" levels")
        self.days = rows.row("Valid for", QSpinBox())
        self.days.setRange(1, 3650)
        self.days.setValue(30)
        self.days.setSuffix(" days")
        rows.row("", label("when it ends, it ends: there is no revocation list", "cap"))
        self.out = rows.row("Save to", FileField("default: the wallet's statements folder", mode="save"))
        self.passphrase = rows.row("Passphrase", QLineEdit())
        self.passphrase.setEchoMode(QLineEdit.EchoMode.Password)
        self.passphrase.setPlaceholderText("your identity's passphrase — never stored")
        self.passphrase.returnPressed.connect(self.delegate)
        f.add(holder(rows))
        f.add(label("You can pass on only what you hold: a root you trust must reach you, let you "
                    "delegate (May delegate on Trust) and cover this claim. The verdict checks it.", "cap"))
        go = QPushButton("Sign delegation")
        go.setObjectName("primary")
        go.clicked.connect(self.delegate)
        f.add(go)

        self.done = self.add(Card("Delegated", tone="ok"))
        self.sentence = self.done.add(label(""))
        dr = Rows()
        self.written = dr.row("Written to", label("", "mono"))
        nxt = QHBoxLayout()
        use = QPushButton("Verify with it")
        use.clicked.connect(self.verify_with_it)
        nxt.addWidget(use)
        nxt.addStretch(1)
        dr.row("Next", holder(nxt))
        dr.row("", label("hand this file on with the claims the key signs", "cap"))
        self.done.add(holder(dr))
        self.done.setVisible(False)

        tc = self.add(Card("Delegations held in this wallet"))
        self.table = QTableWidget(0, len(COLUMNS))
        self.table.setHorizontalHeaderLabels(COLUMNS)
        self.table.verticalHeader().setVisible(False)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        self.table.horizontalHeader().setStretchLastSection(True)
        tc.add(self.table)
        self.none = tc.add(label("None yet: this persona has given no delegation and holds none to it.", "cap"))

        self.checks: list[QCheckBox] = []
        self.offer_claims()
        self.reload()

    def reload(self):
        s, me = self.app.session, self.app.identity
        cur = self.key.currentText()
        self.key.clear()
        for p in s.known() + s.owned():
            if me is None or p.kid != me.kid:
                self.key.addItem(p.label or p.kid.hex()[:16])
        if cur:
            self.key.setCurrentText(cur)
        self.subline.setText(
            f"As {me.label}: let another key say part of what you may, until it expires."
            if me
            else "You have no identity in this wallet yet: + New identity."
        )
        self.fill_table()

    def fill_table(self):
        me = self.app.identity
        rows = self.app.session.delegations(me.label) if me else []
        self.table.setRowCount(len(rows))
        for i, d in enumerate(rows):
            further = f"{d.further} level{'s' if d.further > 1 else ''}" if d.further else "no"
            cells = ["given" if d.given else "received", d.by, d.to, d.about, further,
                     d.not_on_or_after, "expired" if d.expired else "valid"]
            for j, v in enumerate(cells):
                item = QTableWidgetItem(v)
                item.setToolTip(d.path)
                self.table.setItem(i, j, item)
        self.table.setVisible(bool(rows))
        self.table.setFixedHeight(34 + 32 * max(len(rows), 1))
        self.none.setVisible(not rows)

    def offer_claims(self, *_):
        self.claim.clear()
        self.claim.addItems(core.claims(core.vocabulary(self.vocab.text())))

    def offer_values(self, claim: str):
        for c in self.checks:
            c.deleteLater()
        self.checks = []
        for v in core.values(core.vocabulary(self.vocab.text()), claim):
            c = QCheckBox(v)
            self.values_row.addWidget(c)
            self.checks.append(c)

    def delegate(self):
        self.form.tone(None)
        me = self.app.identity
        if me is None:
            return self.error(self.form, "Make an identity first: + New identity.")
        if not (self.key.currentText() and self.claim.currentText()):
            return self.error(self.form, "Pick the key and what you pass on to it.")
        values = [c.text() for c in self.checks if c.isChecked()]
        secret = self.passphrase.text().encode("utf-8")
        self.passphrase.clear()
        r = self.app.run(
            self.app.session.delegate(
                self.key.currentText(), me.label, self.vocab.text(), self.claim.currentText(),
                values, self.depth.value(), self.days.value(), secret, self.out.text() or None,
            )
        )
        del secret
        if not r.ok:
            self.done.setVisible(False)
            return self.error(self.form, r.error)
        lines = r.out.strip().splitlines()
        self.written.setText(lines[0].removeprefix("wrote ") if lines else "")
        self.sentence.setText(f"“{lines[1]}”" if len(lines) > 1 else "")
        self.done.setVisible(True)

    def verify_with_it(self):
        """Open Verify with the delegation among the statements, for the
        claim and file the delegated key signed to be added there."""
        self.app.go("Verify", statements=[self.written.text()], vocab=self.vocab.text())
