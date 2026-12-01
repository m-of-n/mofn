"""mofn — the wallet engine's command line (#65, v0).

This file parses arguments, calls the engine, prints, and sets the exit
code. It does no cryptography, no encoding and no evaluation of its own.

    mofn [--wallet DIR] [--codec ksa-cbor|review-yaml] [--lang TAG] COMMAND ...

    init
    key gen LABEL [--controller KIND] [--passphrase-stdin] [-o OUT]
    key import FILE [--label NAME]
    root add KEY --as LABEL --def FILE --type TYPE [--values V1,V2] [--depth N] [--context NAME] [--note TEXT]
    root list [--context NAME] [--as LABEL]
    make --as LABEL (--subject FILE | --subject-key KEY) --def FILE --type TYPE --value VALUE
         [--valid-days N] [-o OUT] [--passphrase-stdin]
    delegate KEY --as LABEL --def FILE --type TYPE [--values V1,V2] [--depth N] [--valid-days N]
         [-o OUT] [--passphrase-stdin]
    check STMT [STMT ...] (--artifact FILE | --subject-key KEY) --def FILE [--context NAME]
          [--as LABEL] [--format text|json] [--at TIME]
    show FILE

`--subject-key KEY` makes or checks a statement about a key instead of a file:
`this = [1, kid]` (SPEC-0002 §7.2, target type 1), the form a persona's
received tags take. KEY is your label for a key, a kid prefix of at least 8 hex
digits, or a full 64-digit kid for a key this wallet does not hold. With a key
subject there is no copy of yours to hash, so the integrity line reports
verification alone (SPEC-0004 §10.4).

`check --as LABEL` and `root list --as LABEL` use one owned persona's anchors.
A context is a scope in which an owned persona acts and relies (SPEC-0001
§6.3), and every evaluation is relative to one context (SPEC-0004 §4.1).
Without `--as`, every owned persona's anchors are used, as before.

`--lang TAG` picks the language of the vocabulary's names and sentences
(`make`, `check`), falling back to English; the engine's own words stay
English.

A bare `mofn` prints the same menu as `mofn -h`; `mofn --version` says what
this mofn is built from.

Exit codes: 0 yes or done, 1 answer no, 2 usage or wallet error, 3 a handed
statement was invalid.
"""

import argparse
import json
import os
import sys
from pathlib import Path

from engine import (
    check as checking,
    communities as comm,
    definition as defs,
    envelope as env,
    ksatime,
    render,
    signer,
    statement,
    suite,
    unlock,
)
from engine.codecs import CODECS, DEFAULT
from engine.encoding.ksa_cbor import decode
from engine.encoding.review_yaml import emit
from engine.errors import (
    DefinitionError,
    EncodingError,
    Rejected,
    StructureError,
    WalletError,
)
from engine.reduce import Anchor, Community
from engine.schema import DIGEST_ALGS as SCHEMA_DIGESTS, STATEMENT, SUITES
from engine.store import CONTROLLERS, Wallet, locate
from engine.verifier import verify

import engine

ISSUES = "https://github.com/m-of-n/mofn/issues"
COMMANDS = [
    ("run", "open the wallet as a terminal app (start here)"),
    ("init", "create an empty wallet"),
    ("key gen LABEL", "create a persona with one key"),
    ("key import FILE", "know a key, without trusting it"),
    ("key list", "your keys and the keys you know, with fingerprints"),
    ("key export LABEL", "write your public key again, to send to someone"),
    ("root add KEY --as YOU ...", "trust a key about one kind of claim"),
    ("root add KEY --threshold K ...", "trust any K members of the community whose key is KEY"),
    ("root list", "print your anchors in words"),
    ("make --as LABEL --subject FILE", "make and sign one attestation"),
    ("community create --as LABEL", "make a persona a community: it, or its steward, enrolls members"),
    ("community enroll KEY ...", "as a steward, enroll a key; it is a member once it accepts"),
    ("community show", "every community here, its stewards and its members"),
    ("delegate KEY --as YOU ...", "let another key say what you may, for a few days"),
    ("check STMT... --artifact FILE", "check the statements you were handed"),
    ("show FILE", "print a statement or definition, decoded"),
    ("hash FILE", "print a file's SHA-256, as a statement names it"),
]
OPTIONS = [
    ("-h, --help", "show this menu (same as mofn with no command)"),
    ("    --version", "show what this mofn is built from"),
    ("    --wallet DIR", "wallet directory (default: $MOFN_WALLET, else ./wallet)"),
    ("    --codec NAME", "statement file form: ksa-cbor (default), review-yaml"),
    ("    --lang TAG", "language of the vocabulary's words, e.g. es (default: en)"),
]
EXAMPLES = [
    ("mofn run", "use your wallet through forms"),
    ("mofn key gen me", "make your own key (asks for a passphrase)"),
    (
        "mofn check prov.stmt --artifact app.bin --def dv-1.def",
        "is this file vouched for, by someone you trust?",
    ),
]

def short(kid: bytes) -> str:
    return kid.hex()[:8] + "…"


def cmd_init(a):
    root = locate(a.wallet)
    Wallet.init(root)
    print(f"initialized wallet at {root}")


def cmd_key_gen(a):
    w = Wallet.open(locate(a.wallet))
    codec = CODECS[a.codec]
    passphrase = unlock.passphrase(a.passphrase_stdin, confirm=True, given=a.given)
    seed, pub = suite.generate()
    p = w.add_owned(a.label, a.controller, seed, pub, passphrase)
    envelope = signer.sign(
        seed, statement.key_publish(pub, ksatime.now()), carry_pub=True
    )
    v = verify(envelope, {})
    w.put_statement(v.digest, envelope)
    out = Path(a.out or f"{a.label}.pub{codec.suffix}")
    out.write_bytes(codec.dump(envelope))
    print(
        f"persona {p.label}  kid {short(p.kid)}  controller {p.controller} (self-claimed)"
    )
    print(f"wrote {out} — the key-publish statement to hand to others")


def cmd_key_import(a):
    w = Wallet.open(locate(a.wallet))
    envelope = CODECS[a.codec].load(Path(a.file).read_bytes())
    v = verify(envelope, {})
    if v.kind == 1 or (v.kind == 2 and 1 in v.body):
        pub = v.body[1][2]
    else:
        raise WalletError(f"{a.file} is not a key-publish statement")
    p = w.add_known(
        a.label,
        pub,
        {
            "how": "imported",
            "from": str(a.file),
            "when": ksatime.to_text(ksatime.now()),
            "statement": v.digest.hex(),
        },
    )
    name = f" ({p.label})" if p.label else ""
    print(f"known: {short(p.kid)}{name} — not trusted for anything")


def key_rows(w: Wallet) -> list[dict]:
    ps = w.personas()
    return [
        {
            "label": p.label,
            "kid": p.kid.hex(),
            "fingerprint": render.fingerprint(p.kid),
            "yours": p.owned,
            "kind": p.controller,
            "from": p.provenance.get("from"),
            "when": p.provenance.get("when"),
        }
        for p in [p for p in ps if p.owned] + [p for p in ps if not p.owned]
    ]


def cmd_key_list(a):
    rows = key_rows(Wallet.open(locate(a.wallet)))
    if a.format == "json":
        sys.stdout.write(json.dumps({"keys": rows}, indent=2, ensure_ascii=False) + "\n")
        return
    if not rows:
        print("no keys in this wallet: make one with key gen")
    width = max([len(r["label"] or r["fingerprint"]) for r in rows] + [4])
    for r in rows:
        line = (
            f"{r['label'] or r['fingerprint']:<{width}}  "
            f"{'yours' if r['yours'] else 'known':<5}  {r['kind'] or '—':<12}  "
            f"{r['fingerprint']}"
        )
        if r["from"]:
            line += f"  from {r['from']} on {r['when']}"
        print(line)


def key_publish_of(w: Wallet, kid: bytes):
    found = []
    for f in sorted((w.root / "statements").glob("*.stmt")):
        try:
            v = verify(f.read_bytes(), {})
        except (EncodingError, Rejected, StructureError):
            continue
        if v.kind == 1 and v.says == kid:
            found.append(v)
    return max(found, key=lambda v: v.statement[5][3], default=None)


def cmd_key_export(a):
    w = Wallet.open(locate(a.wallet))
    codec = CODECS[a.codec]
    p = w.find(a.label)
    if not p.owned:
        raise WalletError(
            f"{a.label} is a key you know, not one of yours; mofn keeps only "
            "the digest of a statement you import"
        )
    v = key_publish_of(w, p.kid)
    if v is None:
        raise WalletError(f"no key-publish statement for {a.label} in this wallet")
    out = Path(a.out or f"{p.label or p.kid.hex()[:16]}.pub{codec.suffix}")
    out.write_bytes(codec.dump(v.envelope))
    if a.format == "json":
        sys.stdout.write(
            json.dumps(
                {
                    "wrote": str(out),
                    "label": p.label,
                    "kid": p.kid.hex(),
                    "statement": v.digest.hex(),
                },
                indent=2,
                ensure_ascii=False,
            )
            + "\n"
        )
        return
    print(
        f"wrote {out} — the key-publish statement for {p.label} "
        f"({render.fingerprint(p.kid)}), to hand to others"
    )


def cmd_hash(a):
    t = statement.digest_target(Path(a.file).read_bytes())
    alg = SCHEMA_DIGESTS[t[1]]
    if a.format == "json":
        sys.stdout.write(
            json.dumps(
                {"file": a.file, "this": {"digest": {"alg": alg, "value": "0x" + t[2].hex()}}},
                indent=2,
            )
            + "\n"
        )
        return
    print(f"{alg}:{t[2].hex()}  {a.file}")


def kid_of(w: Wallet, ref: str) -> bytes:
    """A key named on a command line: a persona of this wallet, by label or by
    a kid prefix (`Wallet.find`), else a full 64-digit kid — so a statement
    about a key this wallet has not met can still be made or checked."""
    try:
        return w.find(ref).kid
    except WalletError:
        # Not a persona here. A full kid is still a key we can name, so a tag
        # given to a key this wallet never met can be checked. Anything else
        # keeps `find`'s own message, which says what the user got wrong.
        try:
            kid = bytes.fromhex(ref.lower().removeprefix("0x"))
        except ValueError:
            kid = b""
        if len(kid) != 32:
            raise
        return kid


def owned_persona(w: Wallet, ref: str | None) -> bytes | None:
    """`--as LABEL`: the owned persona whose anchors an evaluation uses."""
    if not ref:
        return None
    p = w.find(ref)
    if not p.owned:
        raise WalletError(f"{ref} is not a persona this wallet owns")
    return p.kid


def anchor_line(an: Anchor, labels: dict[bytes, str]) -> str:
    scope = anchor_line_scope(an.about)
    depth = (an.may_delegate or {}).get(1, 0)
    onward = f", may delegate {depth} hop{'s' if depth > 1 else ''}" if depth else ""
    if isinstance(an.trusts, Community):
        c = an.trusts.key
        who = f"any {an.trusts.k} members of community {short(c)} ({render.key_name(c, labels)})"
        return (
            f"anchor: {who} trusted together in {an.context} "
            f"about {scope}{onward} — accepted by {render.key_name(an.accepted_by, labels)}"
        )
    return (
        f"anchor: {short(an.trusts)} ({render.key_name(an.trusts, labels)}) trusted in {an.context} "
        f"about {scope}{onward} — accepted by {render.key_name(an.accepted_by, labels)}"
    )


def about_range(d, label: str, values: str | None) -> dict:
    tref = d.type_ref(label)
    vs = [v for v in (values or "").split(",") if v]
    return {1: tref, 3: d.canonical_range(label, vs)} if vs else {1: tref}


def cmd_root_add(a):
    w = Wallet.open(locate(a.wallet))
    key, acceptor = w.find(a.key), w.find(a.as_)
    d = defs.load(Path(a.def_).read_bytes())
    tref = d.type_ref(a.type)
    if a.threshold is not None and a.threshold < 1:
        raise WalletError("--threshold is at least 1: a 1-of-n trust is written --threshold 1")
    anchor = Anchor(
        a.context,
        Community(key.kid, a.threshold) if a.threshold else key.kid,
        [about_range(d, a.type, a.values)],
        acceptor.kid,
        ksatime.now(),
        note=a.note,
        may_delegate={1: a.depth} if a.depth else None,
    )
    w.add_anchor(anchor)
    w.put_definition(d.id, d.data)
    print(anchor_line(anchor, w.labels()))


def cmd_root_list(a):
    w = Wallet.open(locate(a.wallet))
    persona = owned_persona(w, a.as_)
    anchors, labels = w.anchors(a.context, persona), w.labels()
    if not anchors:
        who = f" for {render.key_name(persona, labels)}" if persona else ""
        print(
            f"no anchors in context {a.context}{who}: "
            f"you trust no key about anything here"
        )
    for an in anchors:
        print(f"{anchor_line(an, labels)} on {ksatime.to_text(an.accepted_at)}")
        if an.note:
            print(f"  note: {an.note}")


def cmd_make(a):
    w = Wallet.open(locate(a.wallet))
    codec = CODECS[a.codec]
    p = w.find(a.as_)
    if not p.owned:
        raise WalletError(f"{a.as_} is not a persona this wallet owns")
    d = defs.load(Path(a.def_).read_bytes())
    if not d.valid_assignment(a.type, a.value):
        allowed = ", ".join(v[1] for v in d.type(a.type).get(6, []))
        raise WalletError(f"{a.value!r} is not a value of {a.type}; allowed: {allowed}")
    now = ksatime.now()
    this = (
        statement.key_target(kid_of(w, a.subject_key))
        if a.subject_key
        else statement.digest_target(Path(a.subject).read_bytes())
    )
    s = statement.attestation(
        p.kid,
        this,
        [{1: d.type_ref(a.type), 2: a.value}],
        now,
        ksatime.add_days(now, a.valid_days),
        now,
    )
    seed = w.unlock(p, unlock.passphrase(a.passphrase_stdin, given=a.given))
    envelope = signer.sign(seed, s)
    v = verify(envelope, w.keystore())
    w.put_statement(v.digest, envelope)
    out = (
        Path(a.out)
        if a.out
        else w.root / "statements" / f"{v.digest.hex()}{codec.suffix}"
    )
    out.write_bytes(codec.dump(envelope))
    print(f"wrote {out}")
    print(render.sentence(d, v.statement, w.labels(), a.lang))


def cmd_delegate(a):
    """Sign a trust statement (SPEC-0002 §8.6) from an owned persona to a
    known key. Its validity window is how it ends: there is no revocation
    list (W-3, mofn#67)."""
    w = Wallet.open(locate(a.wallet))
    codec = CODECS[a.codec]
    p, to = w.find(a.as_), w.find(a.key)
    if not p.owned:
        raise WalletError(f"{a.as_} is not a persona this wallet owns")
    if a.valid_days < 1:
        raise WalletError("--valid-days must be at least 1")
    d = defs.load(Path(a.def_).read_bytes())
    now = ksatime.now()
    s = statement.trust(
        p.kid,
        [1, to.kid],
        [about_range(d, a.type, a.values)],
        now,
        ksatime.add_days(now, a.valid_days),
        now,
        {1: a.depth} if a.depth else None,
    )
    seed = w.unlock(p, unlock.passphrase(a.passphrase_stdin, given=a.given))
    v = verify(signer.sign(seed, s), w.keystore())
    w.put_statement(v.digest, v.envelope)
    out = (
        Path(a.out)
        if a.out
        else w.root / "statements" / f"{v.digest.hex()}{codec.suffix}"
    )
    out.write_bytes(codec.dump(v.envelope))
    print(f"wrote {out}")
    print(
        f"{render.key_name(p.kid, w.labels())} trusts {render.key_name(to.kid, w.labels())} "
        f"about {anchor_line_scope(s[6][1])} for {a.valid_days} days"
        + (f", and lets it delegate {a.depth} hop(s) further" if a.depth else "")
    )


def anchor_line_scope(about: list[dict]) -> str:
    return "; ".join(
        r[1][2] + (" ∈ {" + ", ".join(r[3]) + "}" if 3 in r else " (any value)")
        for r in about
    )


# ---------------------------------------------------------------- communities
# SPEC-0004 §5.4, ADR-0009 (W-9, mofn#181). A community is a key C. C appoints
# a steward; the steward enrolls; the member accepts; membership needs both.
# Every command signs as an owned persona and stores what it signs in the
# wallet, where `check` reads membership from.


def held_statements(w: Wallet) -> list:
    """Every statement this wallet holds that verifies against its keys."""
    keystore, out = w.keystore(), []
    for f in sorted((w.root / "statements").glob("*")):
        codec = CODECS["review-yaml"] if f.name.endswith(".yaml") else CODECS[DEFAULT]
        try:
            out.append(verify(codec.load(f.read_bytes()), keystore))
        except (EncodingError, Rejected, StructureError, ValueError, OSError):
            continue
    return list({v.digest: v for v in out}.values())


def wallet_definitions(w: Wallet) -> dict:
    out = {}
    for f in sorted((w.root / "definitions").glob("*.def")):
        try:
            d = defs.load(f.read_bytes())
        except DefinitionError:
            continue
        out[d.id] = d
    return out


def _membership(w: Wallet, community: bytes):
    d = comm.membership_definition(community, wallet_definitions(w).values())
    if d is None:
        raise WalletError(
            f"this wallet holds no membership definition for {render.key_name(community, w.labels())}: "
            "the community makes one with `community create`"
        )
    return d


def _sign_and_keep(w: Wallet, a, p, s: dict, what: str) -> None:
    seed = w.unlock(p, unlock.passphrase(a.passphrase_stdin, given=a.given))
    v = verify(signer.sign(seed, s), w.keystore())
    w.put_statement(v.digest, v.envelope)
    codec = CODECS[a.codec]
    out = Path(a.out) if getattr(a, "out", None) else w.root / "statements" / f"{v.digest.hex()}{codec.suffix}"
    out.write_bytes(codec.dump(v.envelope))
    print(f"wrote {out}")
    print(what)


def _owned(w: Wallet, label: str):
    p = w.find(label)
    if not p.owned:
        raise WalletError(f"{label} is not a persona this wallet owns")
    return p


def cmd_community_create(a):
    """The persona `--as` becomes a community: it publishes its own
    membership definition, signed (SPEC-0003 §6.5)."""
    w = Wallet.open(locate(a.wallet))
    c = _owned(w, a.as_)
    body = comm.definition_body(c.kid)
    d = defs.load(body)
    w.put_definition(d.id, body)
    now = ksatime.now()
    _sign_and_keep(
        w, a, c, statement.define(c.kid, d.id, d.name, d.version, now),
        f"{render.key_name(c.kid, w.labels())} is a community: its members are the keys it, or a steward "
        f"it appoints, enrolls and that accept (definition {d.id.hex()[:16]}…)",
    )


def cmd_community_appoint(a):
    w = Wallet.open(locate(a.wallet))
    c = _owned(w, a.as_)
    d = _membership(w, c.kid)
    s_kid = kid_of(w, a.steward)
    now = ksatime.now()
    s = statement.trust(
        c.kid, [1, s_kid], [{1: d.type_ref(comm.MEMBER_LABEL), 3: [c.kid]}],
        now, ksatime.add_days(now, a.valid_days), now,
    )
    labels = w.labels()
    _sign_and_keep(w, a, c, s, f"{render.key_name(s_kid, labels)} is a steward of "
                   f"{render.key_name(c.kid, labels)} for {a.valid_days} days: it may enroll members, and nothing else")


def _member_statement(w: Wallet, a, signer_label: str, who: bytes, community: bytes, what: str):
    p = _owned(w, signer_label)
    d = _membership(w, community)
    now = ksatime.now()
    s = statement.attestation(
        p.kid, [1, who], [{1: d.type_ref(comm.MEMBER_LABEL), 2: community}],
        now, ksatime.add_days(now, a.valid_days), now,
    )
    _sign_and_keep(w, a, p, s, what)


def cmd_community_enroll(a):
    w = Wallet.open(locate(a.wallet))
    c, who = kid_of(w, a.community), kid_of(w, a.member)
    labels = w.labels()
    _member_statement(w, a, a.as_, who, c, f"{render.key_name(w.find(a.as_).kid, labels)} enrolls "
                      f"{render.key_name(who, labels)} in {render.key_name(c, labels)} for {a.valid_days} days; "
                      "it is a member once it accepts")


def cmd_community_accept(a):
    w = Wallet.open(locate(a.wallet))
    c, me = kid_of(w, a.community), w.find(a.as_).kid
    labels = w.labels()
    _member_statement(w, a, a.as_, me, c, f"{render.key_name(me, labels)} accepts membership of "
                      f"{render.key_name(c, labels)} for {a.valid_days} days")


def _revoke_all(w: Wallet, a, p, targets: list, what: str) -> None:
    if not targets:
        raise WalletError("there is nothing of yours to withdraw here")
    now = ksatime.now()
    for v in targets:
        _sign_and_keep(w, a, p, statement.revoke(p.kid, v.digest, now, now), what)


def _membership_by(w: Wallet, says: bytes, about: bytes, community: bytes) -> list:
    ds = wallet_definitions(w)
    return [
        v for v in held_statements(w)
        if v.kind == 4 and v.says == says and v.this == [1, about] and comm._memberships(v, ds, community)
    ]


def cmd_community_leave(a):
    """Revoke your own acceptance: you leave at once wherever the revocation
    is held (SPEC-0004 §5.4)."""
    w = Wallet.open(locate(a.wallet))
    p, c = _owned(w, a.as_), kid_of(w, a.community)
    labels = w.labels()
    _revoke_all(w, a, p, _membership_by(w, p.kid, p.kid, c),
                f"{render.key_name(p.kid, labels)} leaves {render.key_name(c, labels)}")


def cmd_community_remove(a):
    """A steward (or the community) revokes its enrollment of a member."""
    w = Wallet.open(locate(a.wallet))
    p, c, who = _owned(w, a.as_), kid_of(w, a.community), kid_of(w, a.member)
    labels = w.labels()
    _revoke_all(w, a, p, _membership_by(w, p.kid, who, c),
                f"{render.key_name(p.kid, labels)} removes {render.key_name(who, labels)} "
                f"from {render.key_name(c, labels)}")


def community_rows(w: Wallet, at: int | None = None) -> list[dict]:
    """Each community this wallet holds a definition for, its stewards, and the
    standing of every key with an enrollment or an acceptance (§5.4)."""
    at = at or ksatime.now()
    ds, held, labels = wallet_definitions(w), held_statements(w), w.labels()
    name = lambda k: render.key_name(k, labels)
    rows = []
    for c in comm.communities_of(ds.values()):
        try:
            m = comm.members(c, held, ds, at)
        except comm.Bound as e:
            rows.append({"community": name(c), "kid": c.hex(), "error": str(e)})
            continue
        rows.append({
            "community": name(c),
            "kid": c.hex(),
            "stewards": [{"key": name(s.this[1]), "kid": s.this[1].hex()} for s in comm.stewards(c, held, ds, at)],
            "keys": [
                {
                    "key": name(k), "kid": k.hex(), "member": st.member,
                    "enrolled-by": name(st.enrolled_by) if st.enrolled_by else None,
                    "accepted": st.acceptance is not None,
                    "why-not": checking._named(st.why_not, labels) if st.why_not else None,
                }
                for k, st in sorted(m.standings.items(), key=lambda kv: name(kv[0]))
            ],
        })
    return rows


def cmd_community_show(a):
    w = Wallet.open(locate(a.wallet))
    rows = community_rows(w, ksatime.from_text(a.at) if a.at else None)
    if a.format == "json":
        sys.stdout.write(json.dumps({"communities": rows}, indent=2, ensure_ascii=False) + "\n")
        return
    if not rows:
        print("no communities in this wallet: make one with community create --as LABEL")
    for r in rows:
        print(f"community {r['community']} ({r['kid'][:16]}…)")
        for s in r.get("stewards", []):
            print(f"  steward  {s['key']}")
        for k in r.get("keys", []):
            print(f"  {'member ' if k['member'] else 'not yet'}  {k['key']}"
                  + (f" — enrolled by {k['enrolled-by']}" if k["member"] and k["enrolled-by"] else "")
                  + ("" if k["member"] else f" — {k['why-not']}"))


def cmd_check(a):
    w = Wallet.open(locate(a.wallet))
    codec, keystore = CODECS[a.codec], w.keystore()
    items = []
    for f in a.stmt:
        try:
            items.append(checking.handed(f, codec.load(Path(f).read_bytes()), keystore))
        except EncodingError as e:
            items.append(checking.handed(f, None, keystore, str(e)))
    at = ksatime.from_text(a.at) if a.at else ksatime.now()
    persona = owned_persona(w, a.as_)
    answer = checking.run(
        items,
        Path(a.artifact).read_bytes() if a.artifact else None,
        Path(a.def_).read_bytes(),
        w.labels(),
        w.anchors(a.context, persona),
        a.context,
        at,
        a.lang,
        subject_key=kid_of(w, a.subject_key) if a.subject_key else None,
        wallet_definitions=[f.read_bytes() for f in sorted((w.root / "definitions").glob("*.def"))],
        wallet_statements=held_statements(w),
    )
    sys.stdout.write(
        render.verdict_json(answer)
        if a.format == "json"
        else render.verdict_text(answer)
    )
    return answer.exit_code


def cmd_run(a):
    if not (sys.stdin.isatty() and sys.stdout.isatty()):
        raise WalletError("run needs a terminal")
    try:
        from screens import app
    except ModuleNotFoundError as e:
        if (e.name or "").split(".")[0] not in ("textual", "rich"):
            raise
        raise WalletError(
            f"mofn run needs Textual; install the requirements: {sys.executable} "
            f"-m pip install -r {Path(__file__).resolve().parent / 'requirements.txt'}"
        )
    return app.main(a.wallet, a.codec)


def cmd_show(a):
    data = Path(a.file).read_bytes()
    if a.file.endswith(".def"):
        d = defs.load(data)
        print(f"definition {d.id.hex()}")
        print(
            f"  the SHA-256 of these {len(data)} bytes. A definition is not signed "
            f"itself; a define statement names it by this id\n"
        )
        sys.stdout.write(emit(defs.to_h(d)))
        return
    e = env.split(CODECS[a.codec].load(data))
    s = decode(e.tbs)
    STATEMENT.check(s)
    pub = f"0x{e.pub.hex()}" if e.pub is not None else "absent"
    print(
        "envelope — what is sent. suite and says are hints, checked against the statement"
    )
    print(f"  suite  {SUITES.get(e.suite, e.suite)}")
    print(f"  says   0x{e.says.hex()}")
    print(
        f"  tbs    {len(e.tbs)} bytes, the statement below as signed: {e.tbs[:16].hex()}…"
    )
    print(f"  sig    0x{e.sig.hex()}")
    print(f"  pub    {pub}")
    print(
        f"\nstatement — the {len(e.tbs)} signed bytes, decoded. Not verified: use check"
    )
    sys.stdout.write(emit(STATEMENT.to_h(s)))


def rows(pairs, width: int) -> list[str]:
    out = []
    for left, right in pairs:
        if len(left) < width:
            out.append(f"  {left:<{width}}{right}")
        else:
            out += [f"  {left}", f"  {'':<{width}}{right}"]
    return out


def menu() -> str:
    return "\n".join(
        [
            f"mofn {engine.__version__} (prototype: "
            f"{' and '.join(engine.OPEN)} are open; do not use real keys)",
            "",
            "Syntax: mofn [options] COMMAND [args]",
            "Sign a file, and check what you were handed: who said it, and "
            "whether you trust them to say it",
            "",
            "Commands:",
            *rows(COMMANDS, 33),
            "",
            "Options:",
            *rows(OPTIONS, 33),
            "",
            "Examples:",
            *rows(EXAMPLES, 44),
            "",
            f"Report problems at {ISSUES}",
            "",
        ]
    )


def shown(path: Path) -> str:
    text = str(path)
    if path.is_absolute() or text.startswith("."):
        return text
    return os.path.join(".", text)


def version(a) -> str:
    codecs = [DEFAULT + " (default)"] + sorted(set(CODECS) - {DEFAULT})
    return "\n".join(
        [
            f"mofn {engine.__version__} (prototype)",
            f"Follows: {', '.join(engine.FOLLOWS)}; {', '.join(engine.ADRS)}",
            f"Open:    {', '.join(engine.OPEN)}",
            f"Codecs:  {', '.join(codecs)}",
            f"Suite:   {SUITES[suite.CODE]}, over {suite.library()}",
            f"Wallet:  {shown(locate(a.wallet))}",
            "",
        ]
    )


def language(text: str) -> str:
    """A BCP 47 tag in the canonical case the definitions use (SPEC-0003)."""
    if not defs.LANG_TAG.fullmatch(text):
        raise argparse.ArgumentTypeError(
            f"{text!r} is not a language tag in canonical case, such as es or pt-BR"
        )
    return text


class Menu(argparse.Action):
    def __init__(self, option_strings, dest, **kw):
        super().__init__(option_strings, dest, nargs=0, **kw)

    def __call__(self, parser, namespace, values, option_string=None):
        sys.stdout.write(menu())
        parser.exit(0)


def parser() -> argparse.ArgumentParser:
    top = argparse.ArgumentParser(prog="mofn", add_help=False)
    top.add_argument("-h", "--help", action=Menu, help="show the menu")
    top.add_argument(
        "--version", action="store_true", help="show what this mofn is built from"
    )
    top.add_argument(
        "--wallet",
        metavar="DIR",
        help="wallet directory (default: $MOFN_WALLET, else ./wallet)",
    )
    top.add_argument(
        "--codec", choices=sorted(CODECS), default=DEFAULT, help="statement file form"
    )
    top.add_argument(
        "--lang",
        type=language,
        metavar="TAG",
        help="language of the vocabulary's names and sentences (default: en)",
    )
    sub = top.add_subparsers(dest="command")

    run = sub.add_parser(
        "run",
        help="open the wallet as a terminal app",
        description="Open your wallet as a terminal app: forms for keys, trust, "
        "signing and checking, each showing the mofn command it runs, and Learn, "
        "which explains each and runs nothing. The wallet is --wallet, else "
        "$MOFN_WALLET, else ./wallet.",
    )
    run.set_defaults(run=cmd_run)

    sub.add_parser("init", help="create an empty wallet").set_defaults(run=cmd_init)

    key = sub.add_parser("key", help="personas and keys").add_subparsers(
        dest="key_command", required=True
    )
    gen = key.add_parser("gen", help="create an owned persona with one key")
    gen.add_argument("label")
    gen.add_argument("--controller", choices=CONTROLLERS, default="person")
    gen.add_argument("--passphrase-stdin", action="store_true")
    gen.add_argument("-o", dest="out", metavar="OUT")
    gen.set_defaults(run=cmd_key_gen)
    imp = key.add_parser("import", help="know a key, without trusting it")
    imp.add_argument("file")
    imp.add_argument("--label")
    imp.set_defaults(run=cmd_key_import)
    kl = key.add_parser("list", help="your keys and the keys you know, with fingerprints")
    kl.add_argument("--format", choices=("text", "json"), default="text")
    kl.set_defaults(run=cmd_key_list)
    ke = key.add_parser(
        "export", help="write your key-publish statement again, to send to someone"
    )
    ke.add_argument("label")
    ke.add_argument("-o", dest="out", metavar="OUT")
    ke.add_argument("--format", choices=("text", "json"), default="text")
    ke.set_defaults(run=cmd_key_export)

    root = sub.add_parser("root", help="anchors").add_subparsers(
        dest="root_command", required=True
    )
    add = root.add_parser("add", help="anchor a known key in a context")
    add.add_argument("key")
    add.add_argument("--as", dest="as_", required=True, metavar="LABEL")
    add.add_argument("--def", dest="def_", required=True, metavar="FILE")
    add.add_argument("--type", required=True)
    add.add_argument("--values")
    add.add_argument("--depth", type=int, default=0, help="how many further hops it may delegate")
    add.add_argument(
        "--threshold", type=int, metavar="K",
        help="KEY is a community: trust any K of its members together (SPEC-0004 §5.4)",
    )
    add.add_argument("--context", default="default")
    add.add_argument("--note")
    add.set_defaults(run=cmd_root_add)
    ls = root.add_parser("list", help="print the anchors of a context")
    ls.add_argument("--context", default="default")
    ls.add_argument(
        "--as", dest="as_", metavar="LABEL", help="only this owned persona's anchors"
    )
    ls.set_defaults(run=cmd_root_list)

    make = sub.add_parser("make", help="make and sign one attestation")
    make.add_argument("--as", dest="as_", required=True, metavar="LABEL")
    about = make.add_mutually_exclusive_group(required=True)
    about.add_argument(
        "--subject", metavar="FILE", help="the file this statement is about"
    )
    about.add_argument(
        "--subject-key",
        dest="subject_key",
        metavar="KEY",
        help="a key this statement is about: your label, a kid prefix, or a full kid",
    )
    make.add_argument("--def", dest="def_", required=True, metavar="FILE")
    make.add_argument("--type", required=True)
    make.add_argument("--value", required=True)
    make.add_argument("--valid-days", type=int, default=30)
    make.add_argument("-o", dest="out", metavar="OUT")
    make.add_argument("--passphrase-stdin", action="store_true")
    make.set_defaults(run=cmd_make)

    dlg = sub.add_parser(
        "delegate",
        help="sign a trust statement: let another key say what you may, until it expires",
    )
    dlg.add_argument("key")
    dlg.add_argument("--as", dest="as_", required=True, metavar="LABEL")
    dlg.add_argument("--def", dest="def_", required=True, metavar="FILE")
    dlg.add_argument("--type", required=True)
    dlg.add_argument("--values")
    dlg.add_argument("--depth", type=int, default=0, help="how many further hops it may delegate")
    dlg.add_argument("--valid-days", type=int, default=30)
    dlg.add_argument("-o", dest="out", metavar="OUT")
    dlg.add_argument("--passphrase-stdin", action="store_true")
    dlg.set_defaults(run=cmd_delegate)

    com = sub.add_parser(
        "community", help="communities: a steward enrolls, the member accepts (SPEC-0004 §5.4)"
    ).add_subparsers(dest="community_command", required=True)

    def signs(p, days=30):
        p.add_argument("--valid-days", type=int, default=days)
        p.add_argument("-o", dest="out", metavar="OUT")
        p.add_argument("--passphrase-stdin", action="store_true")

    cc = com.add_parser("create", help="make an owned persona a community")
    cc.add_argument("--as", dest="as_", required=True, metavar="LABEL", help="the persona that becomes the community")
    cc.add_argument("--passphrase-stdin", action="store_true")
    cc.add_argument("-o", dest="out", metavar="OUT")
    cc.set_defaults(run=cmd_community_create)
    ca = com.add_parser("appoint", help="as the community, appoint a steward who may enroll members")
    ca.add_argument("steward", metavar="KEY")
    ca.add_argument("--as", dest="as_", required=True, metavar="COMMUNITY")
    signs(ca, 90)
    ca.set_defaults(run=cmd_community_appoint)
    ce = com.add_parser("enroll", help="as a steward (or the community), enroll a key")
    ce.add_argument("member", metavar="KEY")
    ce.add_argument("--as", dest="as_", required=True, metavar="STEWARD")
    ce.add_argument("--community", required=True, metavar="KEY")
    signs(ce)
    ce.set_defaults(run=cmd_community_enroll)
    cac = com.add_parser("accept", help="accept membership of a community, as yourself")
    cac.add_argument("--as", dest="as_", required=True, metavar="LABEL")
    cac.add_argument("--community", required=True, metavar="KEY")
    signs(cac)
    cac.set_defaults(run=cmd_community_accept)
    cl = com.add_parser("leave", help="revoke your acceptance: you leave the community")
    cl.add_argument("--as", dest="as_", required=True, metavar="LABEL")
    cl.add_argument("--community", required=True, metavar="KEY")
    cl.add_argument("--passphrase-stdin", action="store_true")
    cl.set_defaults(run=cmd_community_leave)
    cr = com.add_parser("remove", help="as a steward, revoke your enrollment of a member")
    cr.add_argument("member", metavar="KEY")
    cr.add_argument("--as", dest="as_", required=True, metavar="STEWARD")
    cr.add_argument("--community", required=True, metavar="KEY")
    cr.add_argument("--passphrase-stdin", action="store_true")
    cr.set_defaults(run=cmd_community_remove)
    cs = com.add_parser("show", help="every community here, its stewards and members")
    cs.add_argument("--at", metavar="TIME")
    cs.add_argument("--format", choices=("text", "json"), default="text")
    cs.set_defaults(run=cmd_community_show)

    chk = sub.add_parser("check", help="evaluate the statements you were handed")
    chk.add_argument("stmt", nargs="+")
    ask = chk.add_mutually_exclusive_group(required=True)
    ask.add_argument(
        "--artifact", metavar="FILE", help="your own copy of the file they are about"
    )
    ask.add_argument(
        "--subject-key",
        dest="subject_key",
        metavar="KEY",
        help="check statements about a key instead: your label, a kid prefix, or a full kid",
    )
    chk.add_argument("--def", dest="def_", required=True, metavar="FILE")
    chk.add_argument("--context", default="default")
    chk.add_argument(
        "--as",
        dest="as_",
        metavar="LABEL",
        help="evaluate with this owned persona's anchors (default: every owned persona's)",
    )
    chk.add_argument("--format", choices=("text", "json"), default="text")
    chk.add_argument(
        "--at",
        metavar="TIME",
        help="evaluation time, YYYY-MM-DDTHH:MM:SSZ (default: now)",
    )
    chk.set_defaults(run=cmd_check)

    show = sub.add_parser(
        "show", help="print a statement or a .def definition, decoded, for reading"
    )
    show.add_argument("file")
    show.set_defaults(run=cmd_show)

    hsh = sub.add_parser(
        "hash", help="print a file's SHA-256, in the form a statement's this carries"
    )
    hsh.add_argument("file")
    hsh.add_argument("--format", choices=("text", "json"), default="text")
    hsh.set_defaults(run=cmd_hash)
    return top


def plain_streams() -> None:
    for s in (sys.stdin, sys.stdout, sys.stderr):
        if hasattr(s, "reconfigure"):
            s.reconfigure(encoding="utf-8", newline="\n")


def main(argv=None, passphrase: bytes | None = None) -> int:
    """Run one command. `passphrase` is for a caller in the same process,
    such as `mofn run`, so it never goes on a command line or in the
    environment."""
    a = parser().parse_args(argv)
    a.given = passphrase
    if a.version:
        sys.stdout.write(version(a))
        return 0
    if a.command is None:
        sys.stdout.write(menu())
        return 0
    try:
        return a.run(a) or 0
    except (
        WalletError,
        DefinitionError,
        EncodingError,
        Rejected,
        StructureError,
        OSError,
        ValueError,
    ) as e:
        print(f"mofn: error: {e}", file=sys.stderr)
        return 2
