#!/usr/bin/env python3
"""Generate the KSA core test vectors (SPEC-0002 Appendix A, SPEC-0003 Appendix A).

    python3 generate.py            # writes vectors.json and vectors.md beside this file

Requires `cryptography` (Ed25519, SHA-256) and `cbor2` (deterministic CBOR).
No cryptographic primitive is implemented here: signing and hashing come from
`cryptography`. Every positive vector is encoded twice — by cbor2's canonical
mode and by the independent encoder `ksa_cbor()` below — and the two MUST agree.

Keys are derived from fixed seeds so every byte is reproducible. Alice and Bob
use the RFC 8032 §7.1 TEST 1 and TEST 2 secret keys.
"""
import hashlib, json, pathlib, struct, datetime
import cbor2
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives import serialization

HERE = pathlib.Path(__file__).resolve().parent
DS = b"KSA-STMT-SIG-v1\x00"          # SPEC-0002 §6.4
L = 2**252 + 27742317777372353535851937790883648493

# ---------------------------------------------------------------- encoding
def ksa_cbor(v) -> bytes:
    """Independent deterministic CBOR encoder for the KSA data model
    (SPEC-0002 §4): unsigned/negative ints, byte strings, text, arrays, maps
    with keys sorted by their encoded bytes, true/false. Nothing else."""
    def head(major, n):
        if n < 24: return bytes([major << 5 | n])
        if n < 2**8: return bytes([major << 5 | 24, n])
        if n < 2**16: return bytes([major << 5 | 25]) + struct.pack(">H", n)
        if n < 2**32: return bytes([major << 5 | 26]) + struct.pack(">I", n)
        return bytes([major << 5 | 27]) + struct.pack(">Q", n)
    if v is True: return b"\xf5"
    if v is False: return b"\xf4"
    if isinstance(v, int):
        assert -(2**53 - 1) <= v <= 2**53 - 1, "integer outside KSA range"
        return head(0, v) if v >= 0 else head(1, -1 - v)
    if isinstance(v, bytes): return head(2, len(v)) + v
    if isinstance(v, str):
        b = v.encode("utf-8"); return head(3, len(b)) + b
    if isinstance(v, list): return head(4, len(v)) + b"".join(ksa_cbor(x) for x in v)
    if isinstance(v, dict):
        items = sorted(((ksa_cbor(k), ksa_cbor(x)) for k, x in v.items()), key=lambda kv: kv[0])
        assert len({k for k, _ in items}) == len(items), "duplicate map key"
        return head(5, len(items)) + b"".join(k + x for k, x in items)
    raise TypeError(f"not in the KSA data model: {type(v).__name__}")

def enc(v) -> bytes:
    a, b = ksa_cbor(v), cbor2.dumps(v, canonical=True)
    assert a == b, "encoders disagree"
    return a

# ---------------------------------------------------------------- time (SPEC-0002 §4.4)
EPOCH = datetime.datetime(2026, 1, 1, tzinfo=datetime.timezone.utc)
def t(text: str) -> int:
    d = datetime.datetime.strptime(text, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=datetime.timezone.utc)
    s = int((d - EPOCH).total_seconds())
    return 2 * (s // 86400) + 1 if s % 86400 == 0 else 2 * s

# ---------------------------------------------------------------- keys
def key(seed_hex):
    sk = Ed25519PrivateKey.from_private_bytes(bytes.fromhex(seed_hex))
    pub = sk.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)
    return sk, pub, hashlib.sha256(pub).digest()

SEEDS = {
    "alice": "9d61b19deffd5a60ba844af492ec2cc44449c5697b326919703bac031cae7f60",  # RFC 8032 TEST 1
    "bob":   "4ccd089b28ff96da9db6c346ec114e0f5b8a319f35aba624da8cf6ed4fb8a6fb",  # RFC 8032 TEST 2
    "carol": hashlib.sha256(b"ksa-test-carol").hexdigest(),
    "bob2":  hashlib.sha256(b"ksa-test-bob2").hexdigest(),
    "dave":  hashlib.sha256(b"ksa-test-dave").hexdigest(),
    # Communities (SPEC-0004 §5.4; ADR-0009; T-095). Added after every earlier
    # key, so no earlier vector's bytes move.
    "commons": hashlib.sha256(b"ksa-test-commons").hexdigest(),
    "steward": hashlib.sha256(b"ksa-test-steward").hexdigest(),
    "mallory": hashlib.sha256(b"ksa-test-mallory").hexdigest(),
    "erin":    hashlib.sha256(b"ksa-test-erin").hexdigest(),
    "faythe":  hashlib.sha256(b"ksa-test-faythe").hexdigest(),
}
K = {n: key(s) for n, s in SEEDS.items()}
kid = lambda n: K[n][2]

# ---------------------------------------------------------------- codes (SPEC-0002 §7, SPEC-0003 §5)
KIND = {"key-publish": 1, "self": 2, "speaks": 3, "attestation": 4, "trust": 5,
        "revoke": 6, "rotate": 7, "define": 8, "review": 9, "approve": 10, "aggregate": 11}
SUITE_ED25519 = 1
T_KEY, T_DIGEST, T_STATEMENT, T_DEFINITION = 1, 2, 3, 4
SHA256 = 1

def statement(kind, says, this, body, valid):
    s = {1: KIND[kind], 2: SUITE_ED25519, 3: kid(says), 6: body}
    if this is not None: s[4] = this
    if valid: s[5] = valid
    return s

def sign(signer, tbs: bytes) -> bytes:
    return K[signer][0].sign(DS + tbs)

def envelope(says_kid, tbs, sig, suite=SUITE_ED25519, pub=None):
    """SPEC-0002 §5: [suite, says, tbs, sig, ? pub]. `pub` is an unauthenticated
    hint so that verify-before-decode works even for key-publish."""
    return enc([suite, says_kid, tbs, sig] + ([pub] if pub is not None else []))

# ---------------------------------------------------------------- definition DV-1 (SPEC-0003)
DV1 = {
    1: kid("alice"), 2: "supply-chain", 3: "1",
    5: [
        [1, {1: "build-provenance", 2: 1,
             3: {"en": "Build provenance", "es": "Procedencia de la compilación"},
             4: {"en": "How the artifact was built.", "es": "Cómo se compiló el artefacto."},
             6: [{1: "reproducible", 2: {"en": "Reproducible", "es": "Reproducible"},
                  3: {"en": "built reproducibly from published sources",
                      "es": "compilado de forma reproducible desde fuentes publicadas"}},
                 {1: "attested", 2: {"en": "Attested"},
                  3: {"en": "built by an attested pipeline"}},
                 {1: "unverified", 2: {"en": "Unverified"},
                  3: {"en": "origin not verified"}}],
             8: 2,
             9: [{1: "provenance", 2: {"en": "Does the provenance name the expected builder?"}}]}],
        [1, {1: "outcome", 2: 1,
             3: {"en": "Review outcome"},
             4: {"en": "What a reviewer concluded."},
             6: [{1: "approve", 2: {"en": "Approve"}, 3: {"en": "ready to publish as built"}},
                 {1: "changes", 2: {"en": "Request changes"}, 3: {"en": "not ready; changes needed"}},
                 {1: "reject", 2: {"en": "Reject"}, 3: {"en": "must not be published"}}],
             8: 0}],
        [2, {1: "release-attestation", 2: 4,
             3: {1: [T_DIGEST]},
             4: [{1: {2: "build-provenance"}, 2: True}],
             5: 2592000,
             8: {"en": "{says} attests that {this} was {build-provenance}.",
                 "es": "{says} atestigua que {this} fue {build-provenance}."},
             9: {"en": "Release attestation"}}],
    ],
}
DV1_BYTES = enc(DV1)
DV1_ID = hashlib.sha256(DV1_BYTES).digest()
tref = lambda label: {1: DV1_ID, 2: label}

# ---------------------------------------------------------------- definition DV-2 (SPEC-0003)
# DV-1 is hashed into every vector above, so a name type cannot join it.
DV2 = {
    1: kid("alice"), 2: "names", 3: "1",
    5: [
        [1, {1: "name", 2: 3,          # base kind 3: text (SPEC-0003 §6)
             3: {"en": "Name"},
             4: {"en": "What the speaker calls the target."},
             8: 0}],
    ],
}
DV2_BYTES = enc(DV2)
DV2_ID = hashlib.sha256(DV2_BYTES).digest()
DEFS = {"DV-1": ("definition `supply-chain` v1, definer Alice", DV1_BYTES, DV1_ID),
        "DV-2": ("definition `names` v1, definer Alice", DV2_BYTES, DV2_ID)}

ARTIFACT = hashlib.sha256(b"ksa example artifact\n").digest()

# ---------------------------------------------------------------- positive vectors
V = {}
def add(name, signer, stmt, note, carry_pub=False):
    tbs = enc(stmt)
    sig = sign(signer, tbs)
    V[name] = {"note": note, "signer": signer, "tbs": tbs, "sig": sig,
               "envelope": envelope(kid(signer), tbs, sig, pub=K[signer][1] if carry_pub else None),
               "digest": hashlib.sha256(tbs).digest(), "expect": "accept"}
    return V[name]

add("TV-1", "alice", statement("key-publish", "alice", [T_KEY, kid("alice")],
    {1: {1: 1, 2: K["alice"][1]}},
    {1: t("2026-10-05T00:00:00Z"), 3: t("2026-10-05T16:00:00Z")}),
    "key-publish: Alice publishes her Ed25519 key; this = says = SHA-256(pub); the envelope carries pub", carry_pub=True)
add("TV-2", "alice", statement("self", "alice", [T_KEY, kid("alice")],
    {2: "Alice", 3: [1], 5: 1},
    {1: t("2026-10-05T00:00:00Z"), 3: t("2026-10-05T16:00:00Z")}),
    "self: label Alice, uses [statements], controller person (a self-claim)")
add("TV-3", "alice", statement("define", "alice", [T_DEFINITION, DV1_ID],
    {1: "supply-chain", 2: "1"},
    {1: t("2026-10-06T00:00:00Z"), 3: t("2026-10-06T09:00:00Z")}),
    "define: Alice publishes definition DV-1 by its DefinitionId")
tv4 = add("TV-4", "alice", statement("attestation", "alice", [T_DIGEST, SHA256, ARTIFACT],
    {1: [{1: tref("build-provenance"), 2: "reproducible"}]},
    {1: t("2026-10-06T00:00:00Z"), 2: t("2026-11-01T00:00:00Z"), 3: t("2026-10-06T10:30:00Z")}),
    "attestation about an ARTIFACT digest (not a key): build-provenance = reproducible")
add("TV-5", "carol", statement("trust", "carol", [T_KEY, kid("alice")],
    {1: [{1: tref("build-provenance"), 3: ["reproducible", "attested"]}],
     2: {1: 1, 2: [{1: tref("build-provenance"), 3: ["reproducible"]}],
         5: t("2026-12-01T00:00:00Z")}},
    {1: t("2026-10-06T00:00:00Z"), 3: t("2026-10-06T11:00:00Z")}),
    "trust: Carol trusts Alice about build-provenance in {reproducible, attested}; may delegate depth 1 within {reproducible}")
add("TV-6", "bob", statement("review", "bob", [T_STATEMENT, tv4["digest"]],
    {1: [{1: tref("outcome"), 2: "approve"}], 2: "provenance names the expected builder"},
    {1: t("2026-10-06T12:00:00Z"), 2: t("2026-10-20T00:00:00Z"), 3: t("2026-10-06T12:00:00Z")}),
    "review: Bob reviews statement TV-4 (target is a statement digest): outcome approve")
add("TV-7", "alice", statement("revoke", "alice", [T_KEY, kid("alice")],
    {1: tv4["digest"]},
    {1: t("2026-10-21T00:00:00Z"), 3: t("2026-10-20T08:00:00Z")}),
    "revoke: Alice revokes TV-4 by digest, effective 2026-10-21")
add("TV-8", "bob", statement("rotate", "bob", [T_KEY, kid("bob2")],
    {1: "laptop reinstall"},
    {1: t("2026-10-20T00:00:00Z"), 3: t("2026-10-19T18:00:00Z")}),
    "rotate: Bob's old key names its successor; valid.issued orders statements around the rotation")

# Threshold form (SPEC-0002 §8.6): k is `threshold`, n is len(trusts). Members are
# listed in bytewise kid order so these vectors survive whatever order rule
# condition (5) settles on; nothing yet requires that order.
def threshold_trust(k, members):
    body = {1: [{1: tref("build-provenance"), 3: ["reproducible", "attested"]}],
            3: sorted(kid(m) for m in members), 4: k}
    return statement("trust", "carol", None, body,
                     {1: t("2026-10-06T00:00:00Z"), 3: t("2026-10-06T11:30:00Z")})

add("TV-9", "carol", threshold_trust(2, ["alice", "bob", "dave"]),
    "trust, threshold form: Carol trusts any 2 of {Alice, Bob, Dave}; this is absent; k = 2, n = 3")
add("TV-10", "carol", threshold_trust(3, ["alice", "bob", "dave"]),
    "trust, threshold form at the upper bound: k = n = 3")
add("TV-11", "carol", threshold_trust(1, ["alice", "bob"]),
    "trust, threshold form at the lower bound: k = 1, and the fewest members allowed, n = 2")
add("TV-12", "alice", statement("define", "alice", [T_DEFINITION, DV2_ID],
    {1: "names", 2: "1"},
    {1: t("2026-10-06T00:00:00Z"), 3: t("2026-10-06T12:30:00Z")}),
    "define: Alice publishes definition DV-2 by its DefinitionId")
add("TV-13", "alice", statement("attestation", "alice", [T_KEY, kid("bob")],
    {1: [{1: {1: DV2_ID, 2: "name"}, 2: "fred"}]},
    {1: t("2026-10-06T00:00:00Z"), 3: t("2026-10-06T13:00:00Z")}),
    "attestation about a KEY: Alice says Bob's key has name \"fred\" (the NameCert role, ARCH-0002 P6)")

# Delegation (SPEC-0004 §6.3; ARCH-0001 R-M-10; mofn#136). TV-5 trusts Alice about
# build-provenance in [reproducible, attested] with may-delegate depth 1 within
# [reproducible]. These statements exercise the two ways a hop fails.
BP_VALID = {1: t("2026-10-06T00:00:00Z"), 2: t("2026-11-01T00:00:00Z")}
def bp_trust(signer, to, rng, issued, deleg=None):
    body = {1: [{1: tref("build-provenance"), 3: rng}]}
    if deleg is not None: body[2] = deleg
    return statement("trust", signer, [T_KEY, kid(to)], body, {**BP_VALID, 3: t(issued)})
def bp_attest(signer, value, issued):
    return statement("attestation", signer, [T_DIGEST, SHA256, ARTIFACT],
                     {1: [{1: tref("build-provenance"), 2: value}]}, {**BP_VALID, 3: t(issued)})

add("TV-14", "alice", bp_trust("alice", "bob", ["attested"], "2026-10-07T09:00:00Z"),
    "trust: Alice trusts Bob about build-provenance in {attested}; outside TV-5's may-delegate ranges, so widening (SPEC-0004 §6.3 item 4)")
add("TV-15", "bob", bp_attest("bob", "attested", "2026-10-07T10:00:00Z"),
    "attestation: Bob says the artifact's build-provenance is attested")
add("TV-16", "alice", bp_trust("alice", "bob", ["reproducible"], "2026-10-07T09:30:00Z"),
    "trust: Alice trusts Bob about build-provenance in {reproducible}, no may-delegate: within TV-5, one hop only")
add("TV-17", "bob", bp_attest("bob", "reproducible", "2026-10-07T10:30:00Z"),
    "attestation: Bob says the artifact's build-provenance is reproducible")
add("TV-18", "bob", bp_trust("bob", "dave", ["reproducible"], "2026-10-07T11:00:00Z"),
    "trust: Bob trusts Dave about build-provenance in {reproducible}; Bob holds no delegation, so depth (§6.3 item 3)")
add("TV-19", "dave", bp_attest("dave", "reproducible", "2026-10-07T11:30:00Z"),
    "attestation: Dave says the artifact's build-provenance is reproducible")
add("TV-20", "alice", bp_trust("alice", "bob", ["reproducible"], "2026-10-07T12:00:00Z",
                               deleg={1: 1}),
    "trust: Alice trusts Bob about {reproducible} with may-delegate depth 1; TV-5 left Alice depth 1, so at most 0 may pass on: widening (§6.3 item 6)")

# Expected SPEC-0004 answers over these statements. The anchor is TV-5 in Carol's
# context `releases`; the ask is: is ARTIFACT build-provenance = <value> at the
# time below. Declared, not computed: no evaluator is run here.
ASK_AT = "2026-10-10T12:00:00Z"
EVALS = [
    ("E-1", ["TV-14", "TV-15"], "attested", "no", "widening", "TV-14",
     "a hop's about [attested] is not within the delegator's may-delegate ranges [reproducible]"),
    ("E-2", ["TV-16", "TV-17"], "reproducible", "yes", None, None,
     "TV-5 → TV-16: one hop within ranges; Bob may attest"),
    ("E-3", ["TV-16", "TV-18", "TV-19"], "reproducible", "no", "depth", "TV-18",
     "TV-16 carries no may-delegate, so Bob's own trust statement is not followed"),
    ("E-4", ["TV-20", "TV-17"], "reproducible", "no", "widening", "TV-20",
     "TV-20 asks for depth 1 where at most 0 remains; widening fails the hop, it is not clipped to 0"),
]

# ---------------------------------------------------------------- archives / library (ARCH-0001 §2.3.2)
# The second in-scope target (MD-1). Dave is the library lead and defines DV-3;
# Bob is a student reviewer; Carol is a reader. Nothing below is supply-chain
# specific, and DV-1 and DV-2 are untouched.
DV3 = {
    1: kid("dave"), 2: "library-review", 3: "1",
    5: [
        [1, {1: "reviewed", 2: 1,
             3: {"en": "Reviewed", "es": "Revisado"},
             4: {"en": "Whether a person has checked the record against its source.",
                 "es": "Si una persona ha cotejado el registro con su fuente."},
             6: [{1: "yes", 2: {"en": "Yes", "es": "Sí"},
                  3: {"en": "checked in full against its source",
                      "es": "cotejado por completo con su fuente"}},
                 {1: "partial", 2: {"en": "Partly", "es": "En parte"},
                  3: {"en": "checked in part against its source",
                      "es": "cotejado en parte con su fuente"}},
                 {1: "no", 2: {"en": "No", "es": "No"},
                  3: {"en": "not checked against its source",
                      "es": "no cotejado con su fuente"}}],
             8: 2}],
        [1, {1: "title", 2: 3, 3: {"en": "Title"}, 4: {"en": "The work's title as published."}, 8: 0}],
        [1, {1: "work", 2: 9,
             3: {"en": "Work", "es": "Obra"},
             4: {"en": "A published work, identified by its description.",
                 "es": "Una obra publicada, identificada por su descripción."},
             8: 0,
             11: [{1: "title", 2: {2: "title"}, 3: True,
                   4: {"en": "Title"}, 5: {"en": "The title as published."}}]}],
        [1, {1: "locator", 2: 3,
             3: {"en": "Locator", "es": "Localizador"},
             4: {"en": "Where a copy may be found. Evidence, not identity.",
                 "es": "Dónde puede hallarse una copia. Indicio, no identidad."},
             8: 0}],
        [2, {1: "record-reviewed", 2: 4,
             3: {1: [T_DIGEST, 6]},
             4: [{1: {2: "reviewed"}, 2: True}, {1: {2: "locator"}, 2: False}],
             8: {"en": "{says} says {this} is reviewed: {reviewed}.",
                 "es": "{says} dice que {this} está revisado: {reviewed}."},
             9: {"en": "Record reviewed", "es": "Registro revisado"}}],
    ],
}
DV3_BYTES = enc(DV3)
DV3_ID = hashlib.sha256(DV3_BYTES).digest()
DEFS["DV-3"] = ("definition `library-review` v1, definer Dave", DV3_BYTES, DV3_ID)
lref = lambda label: {1: DV3_ID, 2: label}
RECORD = hashlib.sha256(b"ksa example library record\n").digest()
WORK = [6, lref("work"), {"title": "Simple Public Key Certificate"}]
LIB_VALID = {1: t("2026-10-08T00:00:00Z"), 2: t("2026-12-01T00:00:00Z")}
REC_TPL = {1: DV3_ID, 2: "record-reviewed"}
def rec_attest(signer, value, issued, this=None, extra=()):
    body = {1: [{1: lref("reviewed"), 2: value}, *extra], 3: REC_TPL}
    return statement("attestation", signer, this or [T_DIGEST, SHA256, RECORD], body,
                     {**LIB_VALID, 3: t(issued)})
def rev_trust(signer, to, rng, issued, deleg=None):
    body = {1: [{1: lref("reviewed"), **({3: rng} if rng else {})}]}
    if deleg is not None: body[2] = deleg
    return statement("trust", signer, [T_KEY, kid(to)], body, {**LIB_VALID, 3: t(issued)})

add("TV-21", "dave", statement("define", "dave", [T_DEFINITION, DV3_ID],
    {1: "library-review", 2: "1"},
    {1: t("2026-10-08T00:00:00Z"), 3: t("2026-10-08T09:00:00Z")}),
    "define: Dave, the library lead, publishes definition DV-3 `library-review`")
add("TV-22", "carol", rev_trust("carol", "dave", None, "2026-10-08T09:30:00Z", deleg={1: 1}),
    "trust: Carol, a reader, trusts Dave about reviewed (unbounded), may delegate depth 1; her anchor in context `library`")
add("TV-23", "dave", rev_trust("dave", "bob", ["partial"], "2026-10-08T10:00:00Z"),
    "trust: Dave delegates reviewed in {partial} to Bob, a student reviewer")
add("TV-24", "bob", rec_attest("bob", "yes", "2026-10-08T11:00:00Z"),
    "attestation: Bob says the record has reviewed = yes, from template record-reviewed; outside his scope")
add("TV-25", "bob", rec_attest("bob", "partial", "2026-10-08T11:30:00Z"),
    "attestation: Bob says the record has reviewed = partial, from template record-reviewed")
add("TV-26", "dave", rec_attest("dave", "yes", "2026-10-08T12:00:00Z", this=WORK,
    extra=({1: lref("locator"), 2: "https://www.rfc-editor.org/rfc/rfc2693"},)),
    "attestation about a DESCRIPTION target (R-M-11): Dave says the work titled \"Simple Public Key Certificate\" is reviewed = yes; its locator rides as an attribute")

LIB_AT = "2026-10-15T12:00:00Z"
LIB_EVALS = [
    ("E-5", ["TV-23", "TV-25"], "record", "partial", "yes", None, None,
     "TV-22 → TV-23: Bob is within scope for partial"),
    ("E-6", ["TV-23", "TV-24"], "record", "yes", "no", "no-path", "TV-24",
     "UC-3's must-fail: Bob, delegated only {partial}, asserts yes"),
    ("E-7", ["TV-26"], "work", "yes", "yes", None, None,
     "Dave, anchored directly, attests a description target"),
]

# ---------------------------------------------------------------- SDSI names (SPEC-0004 §5.3; mofn#143)
# DV-4's `name` has base kind 12, `name` (SPEC-0003 §6), so an attribute of it is
# a name binding: "says's <label> is this". DV-2's `name` is base kind 3, text,
# and stays a plain attribute: TV-13 is not a binding. DV-1…DV-3 are untouched.
T_NAME = 7
DV4 = {
    1: kid("alice"), 2: "naming", 3: "1",
    5: [
        [1, {1: "name", 2: 12,         # base kind 12: name (SPEC-0003 §6)
             3: {"en": "Name", "es": "Nombre"},
             4: {"en": "What the speaker calls the target, in the speaker's own namespace.",
                 "es": "Cómo llama el hablante al destino, en su propio espacio de nombres."},
             8: 0}],
    ],
}
DV4_BYTES = enc(DV4)
DV4_ID = hashlib.sha256(DV4_BYTES).digest()
DEFS["DV-4"] = ("definition `naming` v1, definer Alice; `name` has base kind 12", DV4_BYTES, DV4_ID)
NAME_VALID = {1: t("2026-10-08T00:00:00Z"), 2: t("2026-12-01T00:00:00Z")}
def name_target(issuer, labels):
    return [T_NAME, kid(issuer), list(labels)]
def bind(signer, this, label, issued):
    """`signer`'s <label> is `this` (a key target or a name target)."""
    return statement("attestation", signer, this,
                     {1: [{1: {1: DV4_ID, 2: "name"}, 2: label}]}, {**NAME_VALID, 3: t(issued)})

add("TV-27", "alice", statement("define", "alice", [T_DEFINITION, DV4_ID],
    {1: "naming", 2: "1"},
    {1: t("2026-10-08T00:00:00Z"), 3: t("2026-10-08T13:00:00Z")}),
    "define: Alice publishes definition DV-4 `naming`, whose `name` type has base kind name")
add("TV-28", "alice", bind("alice", [T_KEY, kid("bob")], "fred", "2026-10-08T13:30:00Z"),
    "name binding: Alice's fred is Bob's key (one hop; SPEC-0004 §5.3)")
add("TV-29", "bob", bind("bob", [T_KEY, kid("dave")], "sam", "2026-10-08T14:00:00Z"),
    "name binding: Bob's sam is Dave's key; with TV-28, Alice's fred's sam is Dave (a compound name)")
add("TV-30", "carol", bind("carol", name_target("alice", ["fred", "sam"]), "builder", "2026-10-08T14:30:00Z"),
    "name binding to a NAME target (SPEC-0002 §7.2 type 7): Carol's builder is Alice's fred's sam")
add("TV-31", "carol", statement("trust", "carol", name_target("carol", ["builder"]),
    {1: [{1: tref("build-provenance"), 3: ["reproducible"]}]},
    {**NAME_VALID, 3: t("2026-10-08T15:00:00Z")}),
    "trust to a NAME: Carol trusts Carol's builder about build-provenance in {reproducible}, one hop")
add("TV-32", "bob", bind("bob", [T_KEY, kid("dave")], "fred", "2026-10-08T15:30:00Z"),
    "name binding: Bob's fred is Dave's key. It is in Bob's namespace, never Alice's")
add("TV-33", "alice", bind("alice", name_target("alice", ["loop"]), "loop", "2026-10-08T16:00:00Z"),
    "name binding: Alice's loop is Alice's loop, a cycle")
add("TV-34", "alice", bind("alice", [T_KEY, kid("dave")], "fred", "2026-10-08T16:30:00Z"),
    "name binding: Alice's fred is also Dave's key; with TV-28, Alice's fred is the set {Bob, Dave}")
add("TV-35", "bob2", statement("key-publish", "bob2", [T_KEY, kid("bob2")],
    {1: {1: 1, 2: K["bob2"][1]}},
    {1: t("2026-10-19T00:00:00Z"), 3: t("2026-10-19T18:30:00Z")}),
    "key-publish: bob2 publishes its key, so TV-8 links Bob to bob2 (SPEC-0004 §7.2)", carry_pub=True)

# Threshold reduction (SPEC-0004 §6.4; T-043; DL-0042). TV-36 is TV-9's form with
# Bob and his successor bob2 both listed; TV-37 is bob2's attestation after TV-8.
add("TV-36", "carol", threshold_trust(2, ["bob", "bob2", "dave"]),
    "trust, threshold form: Carol trusts any 2 of {Bob, bob2, Dave}; TV-8 links Bob to bob2, so they count once (SPEC-0004 §6.4)")
add("TV-37", "bob2", bp_attest("bob2", "reproducible", "2026-10-21T09:00:00Z"),
    "attestation: bob2 says the artifact's build-provenance is reproducible")

# Expected SPEC-0004 §5.3 resolutions. Declared, not computed here; the wallet
# engine's resolver (engine/names.py, T-040) is checked against them. DV-4 is held; every statement is verified and unrevoked.
NAME_AT = "2026-10-10T12:00:00Z"
ROTATED_AT = "2026-10-25T12:00:00Z"
RESOLUTIONS = [
    ("R-1", ("alice", ["fred"]), ["TV-28"], ["bob"], None, "one hop"),
    ("R-2", ("alice", ["fred", "sam"]), ["TV-28", "TV-29"], ["dave"], None,
     "a compound name: Alice's fred is Bob, Bob's sam is Dave"),
    ("R-3", ("carol", ["builder"]), ["TV-30", "TV-28", "TV-29"], ["dave"], None,
     "a binding to a name: Carol's builder is Alice's fred's sam"),
    ("R-4", ("alice", ["fred"]), ["TV-28", "TV-34"], ["bob", "dave"], None,
     "two bindings of one label: the name is a set (SDSI group), not an error"),
    ("R-5", ("alice", ["fred", "sam"]), ["TV-28"], [], "name-unresolved",
     "missing link: Bob binds no sam"),
    ("R-6", ("alice", ["loop"]), ["TV-33"], [], "name-cycle",
     "Alice's loop is defined as itself"),
    ("R-7", ("alice", ["fred"]), ["TV-32"], [], "name-foreign",
     "the only fred binding is Bob's; Bob cannot bind a label in Alice's namespace"),
    ("R-8", ("alice", ["fred"]), ["TV-28", "TV-8", "TV-35"], ["bob2"], None,
     "names follow rotation: TV-8 with TV-35 links Bob to bob2 from 2026-10-20", ROTATED_AT),
    ("R-9", ("alice", ["fred", "sam"]), ["TV-28", "TV-29", "TV-8", "TV-35"], ["dave"], None,
     "Bob's namespace continues as bob2's: TV-29 was issued before TV-8, so it is still used", ROTATED_AT),
    ("R-10", ("alice", ["fred"]), ["TV-28", "TV-8"], ["bob"], None,
     "no key-publish for bob2, so TV-8 links nothing and fred is still Bob", ROTATED_AT),
]
RESOLUTIONS = [r if len(r) == 7 else r + (NAME_AT,) for r in RESOLUTIONS]
NAME_EVALS = [
    ("E-8", ["TV-30", "TV-28", "TV-29", "TV-19"], "reproducible", "yes", None, None,
     "TV-31 trusts Carol's builder, which resolves to Dave (R-3); Dave attests"),
    ("E-9", ["TV-30", "TV-28", "TV-19"], "reproducible", "no", "name-unresolved", "TV-31",
     "without TV-29 Carol's builder resolves to no key, so TV-31 starts no path"),
    ("E-10", ["TV-30", "TV-28", "TV-29", "TV-17"], "reproducible", "no", "no-path", "TV-17",
     "Bob is Alice's fred, not Carol's builder: a name grants nothing to the keys it passes through"),
]

# Expected SPEC-0004 §6.4 answers: the anchor is the threshold trust statement
# shown, in Carol's context `releases-panel`. `counted` is every member that
# counted, in member order. Declared, not computed; the wallet engine
# (`reduce.py`, T-043) is checked against them.
TH_EVALS = [
    ("E-11", "TV-9", ["TV-4", "TV-17"], "reproducible", ASK_AT, "yes", None, ["alice", "bob"],
     "2 of {Alice, Bob, Dave}: Alice (TV-4) and Bob (TV-17) agree"),
    ("E-12", "TV-9", ["TV-4"], "reproducible", ASK_AT, "no", "threshold-not-met", ["alice"],
     "only Alice: one member is not two"),
    ("E-13", "TV-9", ["TV-4", "TV-15"], "reproducible", ASK_AT, "no", "threshold-not-met", ["alice"],
     "Bob said attested (TV-15), not reproducible: members must agree on the same value"),
    ("E-14", "TV-10", ["TV-4", "TV-17", "TV-19"], "reproducible", ASK_AT, "yes", None, ["alice", "bob", "dave"],
     "k = n = 3: all three agree"),
    ("E-15", "TV-10", ["TV-4", "TV-17"], "reproducible", ASK_AT, "no", "threshold-not-met", ["alice", "bob"],
     "k = n = 3: two of three is not enough"),
    ("E-16", "TV-11", ["TV-17"], "reproducible", ASK_AT, "yes", None, ["bob"],
     "k = 1 of {Alice, Bob}: Bob alone"),
    ("E-17", "TV-11", ["TV-19"], "reproducible", ASK_AT, "no", "threshold-not-met", [],
     "Dave attests, but Dave is not a member of {Alice, Bob}"),
    ("E-18", "TV-36", ["TV-8", "TV-35", "TV-17", "TV-37"], "reproducible", ROTATED_AT, "no", "threshold-not-met", ["bob"],
     "Bob and bob2 both attest, but TV-8 links them, so they are one member"),
    ("E-19", "TV-36", ["TV-8", "TV-35", "TV-17", "TV-37", "TV-19"], "reproducible", ROTATED_AT, "yes", None, ["bob", "dave"],
     "Bob (once, with bob2) and Dave: two distinct members"),
]

# ---------------------------------------------------------------- archives v2 (W-2b; DL-0046)
# One archives vocabulary: DV-5 `library-review` v2 takes the wallet demo's
# `record-review` (reviewed · summarized · unverified) in place of DV-3's
# `reviewed` (yes · partial · no), and keeps DV-3's `work`, `title` and
# `locator` and its digest-or-description template. DV-3 and TV-21…26 stay
# published and byte-identical; v2 supersedes v1 by version, not by edit.
RR_VALUES = [
    {1: "reviewed", 2: {"en": "Reviewed", "es": "Revisado"},
     3: {"en": "read against its source and confirmed",
         "es": "cotejado con su fuente y confirmado"}},
    {1: "summarized", 2: {"en": "Summarized", "es": "Resumido"},
     3: {"en": "summarized, but not read against its source",
         "es": "resumido, pero no cotejado con su fuente"}},
    {1: "unverified", 2: {"en": "Unverified", "es": "Sin verificar"},
     3: {"en": "not checked against its source",
         "es": "no cotejado con su fuente"}},
]
DV5 = {
    1: kid("dave"), 2: "library-review", 3: "2",
    5: [
        [1, {1: "record-review", 2: 1,
             3: {"en": "Record review", "es": "Revisión del registro"},
             4: {"en": "How far a library record was checked against its source.",
                 "es": "Hasta qué punto se cotejó un registro de la biblioteca con su fuente."},
             6: RR_VALUES,
             8: 2,
             9: [{1: "source",
                  2: {"en": "Do the bytes that were read have the digest the record names?",
                      "es": "¿Tienen los bytes leídos el resumen que nombra el registro?"}}]}],
        [1, {1: "title", 2: 3, 3: {"en": "Title"}, 4: {"en": "The work's title as published."}, 8: 0}],
        [1, {1: "work", 2: 9,
             3: {"en": "Work", "es": "Obra"},
             4: {"en": "A published work, identified by its description.",
                 "es": "Una obra publicada, identificada por su descripción."},
             8: 0,
             11: [{1: "title", 2: {2: "title"}, 3: True,
                   4: {"en": "Title"}, 5: {"en": "The title as published."}}]}],
        [1, {1: "locator", 2: 3,
             3: {"en": "Locator", "es": "Localizador"},
             4: {"en": "Where a copy may be found. Evidence, not identity.",
                 "es": "Dónde puede hallarse una copia. Indicio, no identidad."},
             8: 0}],
        [2, {1: "record-reviewed", 2: 4,
             3: {1: [T_DIGEST, 6]},
             4: [{1: {2: "record-review"}, 2: True}, {1: {2: "locator"}, 2: False}],
             5: 365 * 86400,
             8: {"en": "{says} attests that {this} was {record-review}.",
                 "es": "{says} atestigua que {this} fue {record-review}."},
             9: {"en": "Record reviewed", "es": "Registro revisado"}}],
    ],
}
DV5_BYTES = enc(DV5)
DV5_ID = hashlib.sha256(DV5_BYTES).digest()
DEFS["DV-5"] = ("definition `library-review` v2, definer Dave; supersedes DV-3", DV5_BYTES, DV5_ID)
l2ref = lambda label: {1: DV5_ID, 2: label}
WORK2 = [6, l2ref("work"), {"title": "Simple Public Key Certificate"}]
REC2_TPL = {1: DV5_ID, 2: "record-reviewed"}
def rec2_attest(signer, value, issued, this=None, extra=()):
    body = {1: [{1: l2ref("record-review"), 2: value}, *extra], 3: REC2_TPL}
    return statement("attestation", signer, this or [T_DIGEST, SHA256, RECORD], body,
                     {**LIB_VALID, 3: t(issued)})
def rr_trust(signer, to, rng, issued, deleg=None):
    body = {1: [{1: l2ref("record-review"), **({3: rng} if rng else {})}]}
    if deleg is not None: body[2] = deleg
    return statement("trust", signer, [T_KEY, kid(to)], body, {**LIB_VALID, 3: t(issued)})

add("TV-38", "dave", statement("key-publish", "dave", [T_KEY, kid("dave")],
    {1: {1: 1, 2: K["dave"][1]}},
    {1: t("2026-10-09T00:00:00Z"), 3: t("2026-10-09T08:30:00Z")}),
    "key-publish: Dave, definer of DV-3 and DV-5, publishes his key, so a wallet can know it before it trusts anything he says", carry_pub=True)
add("TV-39", "dave", statement("define", "dave", [T_DEFINITION, DV5_ID],
    {1: "library-review", 2: "2"},
    {1: t("2026-10-09T00:00:00Z"), 3: t("2026-10-09T09:00:00Z")}),
    "define: Dave publishes definition DV-5 `library-review` v2")
add("TV-40", "carol", rr_trust("carol", "dave", None, "2026-10-09T09:30:00Z", deleg={1: 1}),
    "trust: Carol trusts Dave about record-review (unbounded), may delegate depth 1; her v2 anchor in context `library`")
add("TV-41", "dave", rr_trust("dave", "bob", ["summarized", "unverified"], "2026-10-09T10:00:00Z"),
    "trust: Dave delegates record-review in {summarized, unverified} to Bob: he may summarise, not review")
add("TV-42", "bob", rec2_attest("bob", "reviewed", "2026-10-09T11:00:00Z"),
    "attestation: Bob says the record has record-review = reviewed, from template record-reviewed; outside his scope")
add("TV-43", "bob", rec2_attest("bob", "summarized", "2026-10-09T11:30:00Z"),
    "attestation: Bob says the record has record-review = summarized, from template record-reviewed")
add("TV-44", "dave", rec2_attest("dave", "reviewed", "2026-10-09T12:00:00Z", this=WORK2,
    extra=({1: l2ref("locator"), 2: "https://www.rfc-editor.org/rfc/rfc2693"},)),
    "attestation about a DESCRIPTION target under DV-5: Dave says the work titled \"Simple Public Key Certificate\" has record-review = reviewed")

LIB2_EVALS = [
    ("E-20", ["TV-41", "TV-43"], "record", "summarized", "yes", None, None,
     "TV-40 → TV-41: Bob is within scope for summarized"),
    ("E-21", ["TV-41", "TV-42"], "record", "reviewed", "no", "no-path", "TV-42",
     "UC-3's must-fail under v2: Bob, delegated only {summarized, unverified}, asserts reviewed"),
    ("E-22", ["TV-44"], "work-v2", "reviewed", "yes", None, None,
     "Dave, anchored directly, attests a description target under DV-5"),
]

# ---------------------------------------------------------------- delegation: chains and expiry
# Delegation is a requirement (PLAN-0002 §4.1.1). E-1…E-4 cover widening and
# depth over one hop; these add the two cases they leave out: a hop that has
# expired (SPEC-0004 §6.3 item 2) and a chain of two hops that is followed to
# the end (§6.3, `deleg.depth` counting down). Added after TV-44, so no earlier
# vector's bytes move.
add("TV-45", "alice", statement("trust", "alice", [T_KEY, kid("bob")],
    {1: [{1: tref("build-provenance"), 3: ["reproducible"]}]},
    {1: t("2026-10-06T00:00:00Z"), 2: t("2026-10-09T00:00:00Z"), 3: t("2026-10-07T09:45:00Z")}),
    "trust: Alice trusts Bob about build-provenance in {reproducible}, as TV-16, but valid only until 2026-10-09: expired at the ask (SPEC-0004 §6.3 item 2)")
add("TV-46", "carol", statement("trust", "carol", [T_KEY, kid("alice")],
    {1: [{1: tref("build-provenance"), 3: ["reproducible", "attested"]}],
     2: {1: 2, 2: [{1: tref("build-provenance"), 3: ["reproducible"]}],
         5: t("2026-12-01T00:00:00Z")}},
    {1: t("2026-10-06T00:00:00Z"), 3: t("2026-10-06T11:30:00Z")}),
    "trust: Carol trusts Alice about build-provenance in {reproducible, attested}; may delegate depth 2 within {reproducible}")
add("TV-47", "alice", bp_trust("alice", "bob", ["reproducible"], "2026-10-07T12:30:00Z",
                               deleg={1: 1}),
    "trust: Alice trusts Bob about {reproducible} with may-delegate depth 1; under TV-46 (depth 2) at most 1 may pass on, so it is not widening")

DELEG_EVALS = [
    ("E-23", "TV-5", ["TV-45", "TV-17"], "reproducible", "no", "not-valid-at-time", "TV-45",
     "TV-45 is TV-16 with an earlier not-on-or-after: an expired hop is not followed, though Bob's attestation is still valid"),
    ("E-24", "TV-46", ["TV-47", "TV-18", "TV-19"], "reproducible", "yes", None, None,
     "TV-46 → TV-47 → TV-18: two hops, depth 2 then 1 then 0; Dave may attest"),
    ("E-25", "TV-46", ["TV-16", "TV-18", "TV-19"], "reproducible", "no", "depth", "TV-18",
     "under TV-46, as E-3 under TV-5: TV-16 carries no may-delegate, so the second hop is not followed"),
]

# ---------------------------------------------------------------- communities (T-095; DL-0059)
# SPEC-0004 §5.4 and §6.4; ARCH-0001 R-M-13…R-M-16, R-O-08; ADR-0009. The
# community is the key `commons`. It appoints `steward` (TV-49). The steward
# enrolls Alice, Bob and Dave (TV-50…52), and each accepts (TV-53…55).
# Carol's anchors trust 2 of the community's members. Added after TV-47, so no
# earlier vector's bytes move.
DV6 = {
    1: kid("commons"), 2: "communities", 3: "1",
    5: [
        [1, {1: "member", 2: 13,       # base kind 13: member (SPEC-0003 §6.5)
             3: {"en": "Member of", "es": "Miembro de"},
             4: {"en": "The community whose key is the value counts the target as a member.",
                 "es": "La comunidad cuya clave es el valor cuenta al destino como miembro."},
             8: 2}],
    ],
}
DV6_BYTES = enc(DV6)
DV6_ID = hashlib.sha256(DV6_BYTES).digest()
DEFS["DV-6"] = ("definition `communities` v1, definer commons; `member` has base kind 13", DV6_BYTES, DV6_ID)
mref = {1: DV6_ID, 2: "member"}
MEM_VALID = {1: t("2026-10-08T00:00:00Z"), 2: t("2026-11-07T00:00:00Z")}  # 30 days (SPEC-0004 §11.9)
def member_of(signer, who, issued):
    """`signer` says `who` is a member of commons: an enrollment, or, when
    signer == who, an acceptance (SPEC-0004 §5.4)."""
    return statement("attestation", signer, [T_KEY, kid(who)],
                     {1: [{1: mref, 2: kid("commons")}]}, {**MEM_VALID, 3: t(issued)})
def community_trust(signer, k, rng, issued, deleg=None):
    body = {1: [{1: tref("build-provenance"), 3: rng}], 4: k, 5: kid("commons")}
    if deleg is not None: body[2] = deleg
    return statement("trust", signer, None, body, {1: t("2026-10-08T00:00:00Z"), 3: t(issued)})

add("TV-48", "commons", statement("define", "commons", [T_DEFINITION, DV6_ID],
    {1: "communities", 2: "1"},
    {1: t("2026-10-08T00:00:00Z"), 3: t("2026-10-08T09:00:00Z")}),
    "define: commons publishes definition DV-6 `communities`, whose `member` type has base kind member")
add("TV-49", "commons", statement("trust", "commons", [T_KEY, kid("steward")],
    {1: [{1: mref, 3: [kid("commons")]}]},
    {**MEM_VALID, 3: t("2026-10-08T09:30:00Z")}),
    "trust: commons appoints steward, about member in {commons} and nothing else, with no may-delegate (a steward)")
for i, (who, hh) in enumerate([("alice", "10"), ("bob", "11"), ("dave", "12")]):
    add(f"TV-{50 + i}", "steward", member_of("steward", who, f"2026-10-08T{hh}:00:00Z"),
        f"attestation: steward enrolls {who.capitalize()} in commons (member = commons)")
for i, (who, hh) in enumerate([("alice", "13"), ("bob", "14"), ("dave", "15")]):
    add(f"TV-{53 + i}", who, member_of(who, who, f"2026-10-08T{hh}:00:00Z"),
        f"attestation: {who.capitalize()} accepts membership of commons, saying of itself what the steward said")
add("TV-56", "bob", statement("revoke", "bob", [T_KEY, kid("bob")],
    {1: V["TV-54"]["digest"]},
    {1: t("2026-10-09T00:00:00Z"), 3: t("2026-10-08T20:00:00Z")}),
    "revoke: Bob revokes his acceptance TV-54, effective 2026-10-09; he leaves commons")
add("TV-57", "steward", member_of("steward", "steward", "2026-10-08T16:00:00Z"),
    "attestation: steward enrolls itself in commons")
add("TV-58", "steward", member_of("steward", "steward", "2026-10-08T16:30:00Z"),
    "attestation: steward accepts its own enrollment; it is a member only by these two, never by stewardship")
add("TV-59", "steward", bp_attest("steward", "reproducible", "2026-10-09T09:00:00Z"),
    "attestation: steward says the artifact's build-provenance is reproducible")
add("TV-60", "mallory", member_of("mallory", "erin", "2026-10-08T17:00:00Z"),
    "attestation: mallory, whom commons never appointed, enrolls Erin")
add("TV-61", "erin", member_of("erin", "erin", "2026-10-08T17:30:00Z"),
    "attestation: Erin accepts membership of commons")
add("TV-62", "erin", bp_attest("erin", "reproducible", "2026-10-09T09:30:00Z"),
    "attestation: Erin says the artifact's build-provenance is reproducible")
add("TV-63", "carol", community_trust("carol", 2, ["reproducible", "attested"], "2026-10-08T18:00:00Z"),
    "trust, community form: Carol trusts any 2 members of commons about build-provenance in {reproducible, attested}; this and trusts are absent")
add("TV-64", "carol", community_trust("carol", 2, ["reproducible", "attested"], "2026-10-08T18:30:00Z",
                                      deleg={1: 2, 2: [{1: tref("build-provenance"), 3: ["reproducible"]}]}),
    "trust, community form: as TV-63, and the members may delegate together, depth 2 within {reproducible}")
add("TV-65", "alice", bp_trust("alice", "faythe", ["reproducible"], "2026-10-09T10:00:00Z"),
    "trust: Alice trusts Faythe about build-provenance in {reproducible}")
add("TV-66", "bob", bp_trust("bob", "faythe", ["reproducible"], "2026-10-09T10:30:00Z"),
    "trust: Bob trusts Faythe on exactly TV-65's terms; with it, a co-issued edge (SPEC-0004 §6.4)")
add("TV-67", "bob", bp_trust("bob", "faythe", ["reproducible"], "2026-10-09T11:00:00Z", deleg={1: 1}),
    "trust: Bob trusts Faythe about {reproducible} and lets her delegate one hop; not TV-65's terms")
add("TV-68", "faythe", bp_attest("faythe", "reproducible", "2026-10-09T12:00:00Z"),
    "attestation: Faythe says the artifact's build-provenance is reproducible")
add("TV-69", "alice", community_trust("alice", 2, ["reproducible"], "2026-10-09T08:00:00Z"),
    "trust, community form: Alice trusts any 2 members of commons about {reproducible}; under TV-5 it is a hop to a set (SPEC-0004 §6.4)")

MEMBERS = ["TV-49", "TV-50", "TV-51", "TV-52", "TV-53", "TV-54", "TV-55"]
# Expected SPEC-0004 §5.4 and §6.4 answers. Declared, not computed here; the
# wallet engine (`communities.py`, `reduce.py`, T-095) is checked against them.
# `counted` lists the members that counted; `not_members` maps a key that
# attested but is not a member to the start of its §5.4 sentence.
COMMUNITY_EVALS = [
    ("G-1", "TV-63", MEMBERS + ["TV-4", "TV-17"], "yes", None, ["alice", "bob"], {},
     "Alice, Bob and Dave are members; Alice and Bob attest: 2 of 3"),
    ("G-2", "TV-63", MEMBERS + ["TV-4"], "no", "threshold-not-met", ["alice"], {},
     "only Alice attests; Bob and Dave are named as not counted, each with the steward that enrolled them"),
    ("G-3", "TV-63", MEMBERS[:-1] + ["TV-4", "TV-19"], "no", "threshold-not-met", ["alice"],
     {"dave": "enrolled by"},
     "Dave was enrolled but never accepted (no TV-55), so his attestation is not-a-member"),
    ("G-4", "TV-63", MEMBERS + ["TV-56", "TV-4", "TV-17"], "no", "threshold-not-met", ["alice"],
     {"bob": "left: acceptance revoked"},
     "Bob revoked his acceptance (TV-56), so he has left and his attestation is not-a-member"),
    ("G-5", "TV-63", MEMBERS + ["TV-57", "TV-58", "TV-59", "TV-4"], "yes", None, ["alice", "steward"], {},
     "the steward enrolled and accepted itself, so it counts as a member; the verdict says it enrolled itself"),
    ("G-6", "TV-63", MEMBERS + ["TV-60", "TV-61", "TV-62", "TV-4"], "no", "threshold-not-met", ["alice"],
     {"erin": "enrolled by"},
     "mallory was never appointed, so Erin's enrollment does not count, though she accepted"),
    ("G-7", "TV-64", MEMBERS + ["TV-65", "TV-66", "TV-68"], "yes", None, [], {},
     "the community delegates: Alice and Bob each trust Faythe on identical terms, one co-issued edge, and Faythe attests"),
    ("G-8", "TV-64", MEMBERS + ["TV-65", "TV-67", "TV-68"], "no", "threshold-not-met", [], {},
     "Bob's trust to Faythe has a may-delegate that Alice's lacks: no two members agree, so the edge is not followed"),
    ("G-9", "TV-5", MEMBERS + ["TV-69", "TV-17", "TV-19"], "yes", None, ["bob", "dave"], {},
     "a hop to a set: Carol's TV-5 lets Alice delegate one hop, Alice trusts 2 members of commons (TV-69), and Bob and Dave attest; Carol trusts neither directly"),
]

# ---------------------------------------------------------------- negative vectors
N = {}
def bad(name, env, why, step):
    N[name] = {"envelope": env, "expect": "reject", "why": why, "step": step}

# N-1: non-canonical TBS (map keys out of order), correctly signed over those bytes
good = V["TV-4"]
noncanon = bytearray(good["tbs"])
# re-encode the same statement with keys 6 and 4 swapped in position: hand-built, deliberately non-deterministic
s4 = statement("attestation", "alice", [T_DIGEST, SHA256, ARTIFACT],
               {1: [{1: tref("build-provenance"), 2: "reproducible"}]},
               {1: t("2026-10-06T00:00:00Z"), 2: t("2026-11-01T00:00:00Z"), 3: t("2026-10-06T10:30:00Z")})
items = [(1, s4[1]), (2, s4[2]), (3, s4[3]), (6, s4[6]), (4, s4[4]), (5, s4[5])]   # 6 before 4: not sorted
nc = bytes([0xa0 | len(items)]) + b"".join(ksa_cbor(k) + ksa_cbor(v) for k, v in items)
bad("N-1", envelope(kid("alice"), nc, sign("alice", nc)),
    "TBS map keys are not in deterministic order; the signature over those bytes is valid", "V5 canonical decode")
# N-2: one byte of TBS changed after signing
t2 = bytearray(good["tbs"]); t2[-1] ^= 0x01
bad("N-2", envelope(kid("alice"), bytes(t2), good["sig"]), "TBS altered after signing", "V4 signature")
# N-3: outer says names Bob and Bob signs, but the inner says is Alice
bad("N-3", envelope(kid("bob"), good["tbs"], sign("bob", good["tbs"])),
    "outer says (Bob) does not equal inner says (Alice)", "V6 outer/inner agreement")
# N-4: key-publish of a small-order public key (the identity point)
ident = bytes([1]) + bytes(31)
s = {1: KIND["key-publish"], 2: 1, 3: hashlib.sha256(ident).digest(),
     4: [T_KEY, hashlib.sha256(ident).digest()], 6: {1: {1: 1, 2: ident}}}
tb = enc(s)
bad("N-4", envelope(hashlib.sha256(ident).digest(), tb, bytes(64), pub=ident),
    "public key is a small-order point (the identity); MUST be rejected before any verification", "V3 strict key check")
# N-5: S + L — a malleated signature that a lax verifier accepts
sig = good["sig"]; S = int.from_bytes(sig[32:], "little") + L
bad("N-5", envelope(kid("alice"), good["tbs"], sig[:32] + S.to_bytes(32, "little")),
    "signature S >= L (malleated); MUST be rejected even though R and the equation may verify", "V4 strict signature")
# N-6: a float in the TBS
fl = good["tbs"][:-1] + b""   # placeholder replaced below
s6 = dict(s4); s6[6] = {1: [{1: tref("build-provenance"), 2: 1.5}]}
fb = cbor2.dumps(s6, canonical=True)
bad("N-6", envelope(kid("alice"), fb, sign("alice", fb)),
    "TBS contains a floating-point value; outside the KSA data model", "V5 canonical decode")
# N-7, N-8: the range 1 <= k <= n. Well-formed and correctly signed; only V8 can see it.
def bad_threshold(name, stmt, why, step):
    tb = enc(stmt)
    bad(name, envelope(kid("carol"), tb, sign("carol", tb)), why, step)
members = ["alice", "bob", "dave"]
bad_threshold("N-7", threshold_trust(0, members),
              "threshold form with k = 0, below the range 1 <= k <= n", "V8 threshold form")
bad_threshold("N-8", threshold_trust(4, members),
              "threshold form with k = 4 and n = 3, above the range 1 <= k <= n", "V8 threshold form")
# N-9, N-10: n != len(members). SPEC-0002 has no n field, so these are the only two
# ways to write it, and neither can reach V8. N-9 adds an n of 4 beside three members.
s9 = threshold_trust(2, members); s9[6][5] = 4
bad_threshold("N-9", s9,
              "n = 4 beside three members needs a body field that does not exist; closed map",
              "V7 closed map")
# N-10: n is the array head of `trusts`; here the head says 4 and three members follow.
head = b"\x03\x83\x58\x20"
assert V["TV-9"]["tbs"].count(head) == 1
lying = V["TV-9"]["tbs"].replace(head, b"\x03\x84\x58\x20")
bad("N-10", envelope(kid("carol"), lying, sign("carol", lying)),
    "the array head of trusts says n = 4 and three members follow; not well-formed CBOR, correctly signed",
    "V5 canonical decode")
# N-11: TV-4's attestation, but about a bare locator. Target type 5 was withdrawn in
# SPEC-0002 0.6.0: a locator binds no digest (ARCH-0001 R-M-07, R-M-11; mofn#144).
# Well-formed CBOR, correctly signed; only V7 can see it.
s11 = dict(s4); s11[4] = [5, "https://example.org/releases/demo-1.0.tar.gz"]
tb11 = enc(s11)
bad("N-11", envelope(kid("alice"), tb11, sign("alice", tb11)),
    "attestation whose target is a bare locator [5, uri]; target type 5 is reserved, so no digest is bound",
    "V7 structure")
# N-12, N-13: TV-28's binding with a malformed name target (SPEC-0002 §7.2 type 7).
# Well-formed CBOR, correctly signed; only V7 can see either.
def bad_name(name, labels, why):
    s = bind("alice", [T_NAME, kid("alice"), labels], "fred", "2026-10-08T13:30:00Z")
    tb = enc(s)
    bad(name, envelope(kid("alice"), tb, sign("alice", tb)), why, "V7 structure")
bad_name("N-12", [], "name target with an empty label list; a name has at least one label")
bad_name("N-13", ["Fred"], "name target whose label \"Fred\" is outside [a-z][a-z0-9-]{0,62}")
# N-14…N-16: SPEC-0002 0.12.0 §8.6. Well-formed CBOR, correctly signed; only V8 can see them.
s14 = threshold_trust(2, ["alice"]); s14[6][3] = [kid("alice"), kid("alice")]
bad_threshold("N-14", s14, "threshold form whose trusts lists Alice twice; trusts must not repeat a kid",
              "V8 threshold form")
s15 = threshold_trust(2, members); s15[6][5] = kid("commons")
bad_threshold("N-15", s15, "trust carrying both trusts and community; a trust carries one or the other",
              "V8 threshold form")
s16 = community_trust("carol", 2, ["reproducible"], "2026-10-08T18:00:00Z"); del s16[6][4]
bad_threshold("N-16", s16, "community form without threshold; a 1-of-n trust to a community is written threshold: 1",
              "V8 threshold form")

# ---------------------------------------------------------------- output
hx = lambda b: b.hex()
out = {
    "ds_label": hx(DS),
    "time_epoch": "2026-01-01T00:00:00Z",
    "keys": {n: {"seed": SEEDS[n], "pub": hx(K[n][1]), "kid": hx(K[n][2])} for n in K},
    "definitions": {n: {"body": hx(b), "id": hx(i)} for n, (_, b, i) in DEFS.items()},
    "artifact_sha256": hx(ARTIFACT),
    "positive": {n: {"note": v["note"], "signer": v["signer"], "tbs": hx(v["tbs"]), "sig": hx(v["sig"]),
                     "envelope": hx(v["envelope"]), "digest": hx(v["digest"]), "expect": "accept"} for n, v in V.items()},
    "negative": {n: {"why": v["why"], "step": v["step"], "envelope": hx(v["envelope"]), "expect": "reject"} for n, v in N.items()},
    "evaluations": {e: {"anchor": "TV-5", "context": "releases", "statements": s,
                        "ask": {"this": "artifact", "build-provenance": val}, "at": ASK_AT,
                        "answer": ans, "reason": why, "at_statement": at_s, "note": note}
                    for e, s, val, ans, why, at_s, note in EVALS}
                   | {e: {"anchor": "TV-22", "context": "library", "statements": s,
                          "ask": {"this": this, "reviewed": val}, "at": LIB_AT,
                          "answer": ans, "reason": why, "at_statement": at_s, "note": note}
                      for e, s, this, val, ans, why, at_s, note in LIB_EVALS}
                   | {e: {"anchor": "TV-40", "context": "library", "statements": s,
                          "ask": {"this": this, "record-review": val}, "at": LIB_AT,
                          "answer": ans, "reason": why, "at_statement": at_s, "note": note}
                      for e, s, this, val, ans, why, at_s, note in LIB2_EVALS}
                   | {e: {"anchor": anc, "context": "releases", "statements": s,
                          "ask": {"this": "artifact", "build-provenance": val}, "at": ASK_AT,
                          "answer": ans, "reason": why, "at_statement": at_s, "note": note}
                      for e, anc, s, val, ans, why, at_s, note in DELEG_EVALS},
    "record_sha256": hx(RECORD),
    # Kept out of `evaluations`: those are walked by the test-only delegation walker,
    # these by the engine (T-040).
    "resolutions": {r: {"name": {"issuer": iss, "labels": labels}, "statements": s, "at": at,
                        "keys": keys, "reason": why, "note": note}
                    for r, (iss, labels), s, keys, why, note, at in RESOLUTIONS},
    "name_evaluations": {e: {"anchor": "TV-31", "context": "releases-by-name", "statements": s,
                             "ask": {"this": "artifact", "build-provenance": val}, "at": NAME_AT,
                             "answer": ans, "reason": why, "at_statement": at_s, "note": note}
                         for e, s, val, ans, why, at_s, note in NAME_EVALS},
    # Kept out of `evaluations` for the same reason: the engine reads these (T-043).
    "threshold_evaluations": {e: {"anchor": anc, "context": "releases-panel", "statements": s,
                                  "ask": {"this": "artifact", "build-provenance": val}, "at": at,
                                  "answer": ans, "reason": why, "at_statement": anc if why else None,
                                  "counted": counted, "note": note}
                              for e, anc, s, val, at, ans, why, counted, note in TH_EVALS},
    # SPEC-0004 §5.4 and §6.4 over communities; the engine reads these (T-095).
    "community_evaluations": {e: {"anchor": anc, "context": "community", "statements": s,
                                  "ask": {"this": "artifact", "build-provenance": "reproducible"},
                                  "at": ASK_AT, "answer": ans, "reason": why, "counted": counted,
                                  "not_members": nm, "note": note}
                              for e, anc, s, ans, why, counted, nm, note in COMMUNITY_EVALS},
}
(HERE / "vectors.json").write_text(json.dumps(out, indent=2) + "\n")

md = ["<!-- generated by spec/vectors/ksa-core/generate.py — do not edit by hand -->", ""]
md += ["### Keys", "", "| name | seed | public key | kid = SHA-256(pub) |", "|---|---|---|---|"]
md += [f"| {n} | `{SEEDS[n]}` | `{hx(K[n][1])}` | `{hx(K[n][2])}` |" for n in K]
md += ["", f"Domain-separation label (hex): `{hx(DS)}`", ""]
for n, (title, b, i) in DEFS.items():
    md += [f"### {n} — {title}", "", f"DefinitionId = SHA-256(body) = `{hx(i)}`", "", "```", hx(b), "```", ""]
for n, v in V.items():
    md += [f"### {n} — {v['note']}", "", f"- signer: {v['signer']}",
           f"- statement digest = SHA-256(TBS): `{hx(v['digest'])}`", "- TBS:", "```", hx(v["tbs"]), "```",
           "- signature over DS ‖ TBS:", "```", hx(v["sig"]), "```",
           "- envelope `[suite, says, tbs, sig, ? pub]`:", "```", hx(v["envelope"]), "```", "- expected: **accept**", ""]
md += ["### Negative vectors", ""]
for n, v in N.items():
    md += [f"#### {n} — reject at {v['step']}", "", v["why"] + ".", "```", hx(v["envelope"]), "```", ""]
md += ["### Delegation evaluations (SPEC-0004 Appendix A)", "",
       f"Anchor TV-5 in context `releases`; ask: is the artifact's build-provenance the value shown, at {ASK_AT}.", "",
       "| eval | statements | value | answer | reason | at |", "|---|---|---|---|---|---|"]
md += [f"| {e} | {', '.join(s)} | {val} | **{ans}** | {why or '—'} | {at_s or '—'} |" for e, s, val, ans, why, at_s, _ in EVALS]
md += ["", "### Delegation evaluations — expiry and chains (SPEC-0004 §6.3)", "",
       f"Anchor as shown, in context `releases`; ask: is the artifact's build-provenance the value shown, at {ASK_AT}.", "",
       "| eval | anchor | statements | value | answer | reason | at |", "|---|---|---|---|---|---|---|"]
md += [f"| {e} | {anc} | {', '.join(s)} | {val} | **{ans}** | {why or '—'} | {at_s or '—'} |" for e, anc, s, val, ans, why, at_s, _ in DELEG_EVALS]
md += ["", "### Archives evaluations (ARCH-0001 §2.3.2; UC-3)", "",
       f"Anchor TV-22 in context `library`; ask: does the subject have `reviewed` = the value shown, at {LIB_AT}. "
       "`record` is the digest target `sha-256:` of the record; `work` is TV-26's description target.", "",
       "| eval | statements | subject | value | answer | reason | at |", "|---|---|---|---|---|---|---|"]
md += [f"| {e} | {', '.join(s)} | {this} | {val} | **{ans}** | {why or '—'} | {at_s or '—'} |" for e, s, this, val, ans, why, at_s, _ in LIB_EVALS]
md += ["", "### Archives v2 evaluations (DV-5; W-2b)", "",
       f"Anchor TV-40 in context `library`; ask: does the subject have `record-review` = the value shown, at {LIB_AT}. "
       "`record` is as above; `work-v2` is TV-44's description target.", "",
       "| eval | statements | subject | value | answer | reason | at |", "|---|---|---|---|---|---|---|"]
md += [f"| {e} | {', '.join(s)} | {this} | {val} | **{ans}** | {why or '—'} | {at_s or '—'} |" for e, s, this, val, ans, why, at_s, _ in LIB2_EVALS]
md += ["", "### Name resolutions (SPEC-0004 §5.3; mofn#143)", "",
       "DV-4 held; every statement listed is in the statement set.", "",
       "| res | name | statements | at | keys | reason | case |", "|---|---|---|---|---|---|---|"]
md += [f"| {r} | {iss}'s {' '.join(labels)} | {', '.join(s)} | {at} | {', '.join(keys) or '∅'} | {why or '—'} | {note} |"
       for r, (iss, labels), s, keys, why, note, at in RESOLUTIONS]
md += ["", "### Name evaluations (SPEC-0004 Appendix A)", "",
       f"Anchor TV-31 (Carol's own trust to Carol's builder) in context `releases-by-name`; ask: is the artifact's "
       f"build-provenance the value shown, at {NAME_AT}.", "",
       "| eval | statements | value | answer | reason | at |", "|---|---|---|---|---|---|"]
md += [f"| {e} | {', '.join(s)} | {val} | **{ans}** | {why or '—'} | {at_s or '—'} |" for e, s, val, ans, why, at_s, _ in NAME_EVALS]
md += ["", "### Threshold evaluations (SPEC-0004 §6.4; T-043)", "",
       "The anchor is the threshold trust statement shown, in context `releases-panel`; ask: is the artifact's "
       "build-provenance the value shown. `counted` lists the members that counted.", "",
       "| eval | anchor | statements | value | at | answer | reason | counted |", "|---|---|---|---|---|---|---|---|"]
md += [f"| {e} | {anc} | {', '.join(s)} | {val} | {at} | **{ans}** | {why or '—'} | {', '.join(counted) or '∅'} |"
       for e, anc, s, val, at, ans, why, counted, _ in TH_EVALS]
md += ["", "### Community evaluations (SPEC-0004 §5.4, §6.4; T-095)", "",
       "The anchor is the trust statement shown, in context `community`; ask: is the artifact's "
       f"build-provenance reproducible, at {ASK_AT}. `counted` lists the members that counted; "
       "`not a member` names a key that attested but is not one.", "",
       "| eval | anchor | statements | answer | reason | counted | not a member | case |",
       "|---|---|---|---|---|---|---|---|"]
md += [f"| {e} | {anc} | {', '.join(s)} | **{ans}** | {why or '—'} | {', '.join(counted) or '∅'} | "
       f"{', '.join(f'{k} ({v}…)' for k, v in nm.items()) or '—'} | {note} |"
       for e, anc, s, ans, why, counted, nm, note in COMMUNITY_EVALS]
(HERE / "vectors.md").write_text("\n".join(md) + "\n")
print(f"{len(V)} positive, {len(N)} negative; DV-1 id {hx(DV1_ID)[:16]}…; encoders agree on all positive vectors")
