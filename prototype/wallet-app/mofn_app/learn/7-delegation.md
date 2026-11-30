# Delegation

<!-- go: delegate -->
A **delegation** passes on part of what you may say to another key, for a
while:

> **me** lets **key holder** say **build-provenance** is **reproducible**,
> for 30 days, and pass it on no further.

It is a signed `trust` statement (SPEC-0002 §8.6). The Delegate page runs
`mofn delegate`, and the status bar shows the command.

| part | what it means |
|---|---|
| to | the key you pass it on to, from the keys you know |
| as | your active persona: it signs, so it needs your passphrase |
| claim, values | what the key may say. Leave every value unticked to pass on any value of the claim |
| may delegate further | how many more hops the key may pass it on. 0 means it may not |
| valid for | days until it ends |

**You can pass on only what you hold.** A delegation counts only if a root
you trust reaches you first. That root must let you delegate (**May delegate**
on the Trust page, one level or more), and it must cover the claim and values
you pass on. The wallet signs whatever you ask. The verdict decides whether
the delegation counts, when the statements are checked.

**Depth limits how far a verifier will follow the chain.** It does not limit
what a key holder can do (ARCH-0001 R-M-10). The claim and values limit how
widely it spreads. Each hop may narrow them and must never widen them.

**Short expiry is how a delegation ends.** This wallet has no revocation
list. When a hop's validity ends, every verdict that goes through it fails
authorization and names that link. To renew a delegation, sign a new one.

## Checking a chain

On Verify, add the delegation statement to the statements that are checked
with the claim. The Standing card shows each link: your root, each
delegation, and the signer.

**All six pass:** you rooted yourself, may delegate one hop, and delegated
to the key holder.

<!-- golden: chain-green -->

**The same chain, 31 days on:** the delegation has ended.

<!-- golden: chain-expired -->

**A delegation outside what you hold:** you hold only `reproducible`, and the
delegation passes on `attested`.

<!-- golden: chain-widened -->
