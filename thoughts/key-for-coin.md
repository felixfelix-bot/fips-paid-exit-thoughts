---
title: "Key for coin"
description: "The half that can be built: a sender-signed manifest plus a hashlocked payment, where the transporter is paid only by publishing the decryption key. Includes the exact message sequence, every cheat it does and does not stop, and whether FIPS npubs help."
status: "Design · 2026-11-30"
date: 2026-11-30
---

# Key for coin

The [previous note](the-recipient-already-has-the-key.html) argued that
"the recipient can only decrypt if delivery was paid" is not buildable as written,
because decryption is not scarce and a key can be copied for free. It ended with four
places a key can live and the cost of each.

This note takes the third of those — **the sender holds the key** — and builds it out,
because it is the only one that is both achievable and useful. The result is not atomic.
It is something narrower and worth naming precisely, because the name is the whole
design:

> **Claim publishes the delivery key.** The transporter can only be paid by revealing
> the key that makes the payload readable, and the act of claiming makes that key public.

That is a real property. Whether it is *available* depends on one measured fact, stated
in full at the end — and the design should not be called buildable until that measurement
exists.

## The two layers

The first move is to stop having one key. Confidentiality and payment want opposite
things from it.

- **The inner layer is encrypted to the recipient's own key.** Only the recipient can
  ever read it, and it carries the sender's signature, so the recipient can tell who
  wrote the payload and that it is intact. This is the layer that makes the payload
  *useful*.
- **The outer layer is encrypted under a throwaway 32-byte key `k`.** `k` is the coin's
  preimage. Revealing it grants access to a box that contains only the inner layer.

The split is not cosmetic. Once the transporter claims, `k` becomes public — so a
single-layer design would publish the plaintext to anyone who kept the ciphertext. The
inner layer is what makes "the key becomes public" safe to rely on.

## The manifest

The second move is the one that makes verification possible at all, and it is the part
that answers *"what if the recipient could check that what it received really came from
the sender?"*

The sender signs one object before sending anything:

```
manifest = sign_sender {
  payload_hash : SHA256(outer ciphertext)
  key_hash     : SHA256(k)                 # == the HTLC hashlock
  lock_y       : hash_to_curve(secret)    # lets the recipient poll for the claim
  length       : bytes
  sender       : npub_sender
  recipient    : npub_recipient
  transporter  : npub_transporter
  price        : msat, mint, unit
  locktime     : unix seconds
  binding      : session or link identifier
}
```

**The manifest goes to both parties, not just the transporter.** This is not a detail.
If the manifest travelled only with the payload, a transporter could withhold it and the
recipient would have nothing to poll against and nothing to check.

Four things fall out of that signature, and each one kills a class of dispute:

- **Authenticity.** The payload is the sender's, not something the transporter
  fabricated. The recipient knows this *before* deciding anything.
- **Integrity.** `payload_hash` binds the exact bytes. A transporter that forwards
  garbage is caught by a hash comparison, not by an argument.
- **Coupling.** `key_hash` ties the manifest to the lock, so the key the recipient
  eventually learns is provably the key for *that* ciphertext and not another.
- **Freshness.** `binding` ties the payload to one link or session, so a payload cannot
  be replayed into a different one.

This does not make delivery provable to a third party. Nothing does, and the previous
note explains why. What it does is make delivery **checkable by the only party that can
check it**, cheaply and unarguably — and that turns "trust the transporter" into "the
transporter is caught within one payload."

### How the manifest reaches the recipient

This is the part a first draft gets wrong, and it is load-bearing: **if the manifest
travels only with the payload, the transporter suppresses it and the recipient has
nothing to check and nothing to poll.** The design needs a channel the transporter does
not control, and there are only two honest options.

- **In the payment preamble.** The recipient is already talking to the sender to agree a
  price. The manifest goes there, before the first byte. It is signed, so the channel does
  not need to be trusted — but it does need to *exist*, and a recipient who is not
  addressable before the transfer cannot use this design.
- **On a relay, addressed to the recipient's npub.** The design already treats a signed
  advert on a relay as a hint and the signature as the identity; the manifest is the same
  shape. It costs a publish, and it works when the recipient is unreachable directly.

The obvious objection is that if the sender has a direct channel to the recipient anyway,
the transporter is redundant. It is not, and the distinction matters: **the transporter
carries the ciphertext, and the manifest is not the ciphertext.** One is small, published
once, and useless on its own; the other is the payload. Sending a signed paragraph ahead
does not move the bytes.

If neither option exists — no pre-transfer exchange, no relay — then this design does not
apply, and the fallback is the prepaid increment it was meant to improve on.

## The sequence

```text
sender                        transporter                      recipient
  |  inner = AEAD(P) to R                                        |
  |  k random; h = SHA256(k)                                    |
  |  outer = AEAD(inner, key=k)                                 |
  |  manifest = sign(h, SHA256(outer), Y, price, ...)           |
  |  lock = HTLC(ecash, data=h, to=T, refund=S, locktime=L)     |
  |                                                              |
  |---- manifest (preamble or relay) --------------------------->|
  |                                                              |
  |---- outer, lock --------------------------->|                |
  |                                            | verify sig     |
  |                                            | verify hash    |
  |                                            | check keyset   |
  |                                            |                |
  |                                            |--- outer ----> |  check hash
  |                                            |                |  (has ciphertext)
  |   claim: spend lock with preimage k        |                |
  |<-------------------------------------------|                |
  |   mint records the witness → k is public   |                |
  |                                                              |
  |                                            |--- k --------> |  decrypt now
  |                                                              |  SHA256(k)==key_hash
  |                                                              |
  |                                            |    NUT-07 checkstate(Y)
  |                                            |    → SPENT, witness.preimage = k
  |                                            |    (verification, not the only source)
```

Note the two arrows out of the transporter. **It relays `k` directly *and* the claim
publishes it.** That is not belt-and-braces; it removes the round-trip.

- If the mint is up, both paths work and the recipient decrypts immediately.
- If the mint is down after the claim, the direct relay still delivers the key, and the
  recipient verifies `SHA256(k) == key_hash` against the manifest. Payment and delivery
  both succeeded, and nothing is stranded.
- If the transporter relays `k` but never claims, the recipient can *read* the payload,
  the sender sees an unclaimed lock and refunds after `L`, and the transporter has worked
  for nothing. That is the transporter's loss, not the recipient's.

So the mint dependency is a **verification** dependency, not an availability dependency.
That is the change which makes the design usable on a slow link: the recipient does not
wait for a mint round-trip to read.

Read the ordering carefully, because it is where the honesty lives.

**The transporter forwards first and claims second.** It must: claiming without
forwarding hands the recipient a key for a box it does not have. But nothing *forces*
that order — the transporter could claim in the same instant it receives, and the
design has to survive that. What it survives on is that the claim is **public and
permanent**. The sender learns of it — the spend is visible at the mint — and so does
anyone the sender tells. A transporter that claims without delivering has converted one
payload's fee into a reputation it cannot recover, and the sender stops funding.

**The recipient's decrypt no longer waits for the mint.** That was the first draft's
mistake and it is worth spelling out, because it inverted the conclusion. The
transporter relays `k` on the same link the payload rode; the mint is for the *payment*
and for anyone who wants independent proof of the claim. Time-to-first-byte is unchanged,
and time-to-plaintext is unchanged too. What the claim costs is one mint round-trip
somewhere in the session — not in the recipient's read path.

That also means the failure to test first is **link drop between payload and key**, not
"mint latency". If the link dies after the ciphertext and before `k`, the recipient waits
on the mint instead. Measured, that is a different number from the one this note first
guessed at, which is why it is in the list at the end.

## What it stops, and what it does not

| Cheat | Outcome | Bounded by |
|---|---|---|
| Transporter takes the money and never forwards | Spend is public at the mint; recipient holds a key and no ciphertext | One payload's fee, **per sender** |
| Transporter reveals `k` before forwarding | Recipient can decrypt the moment bytes arrive, but has nothing until they do. Delivery is still gated by forwarding, not by the key. | Nothing lost; no advantage to the transporter |
| Transporter forwards the payload but withholds the manifest | Only possible if the manifest travelled in-band, which the design forbids | Nothing lost, if the out-of-band channel exists |
| Transporter forwards garbage | Caught at the manifest hash. The fee is spent. | One payload's fee |
| Transporter replays an old payload | `binding` and `payload_hash` reject it | Nothing lost |
| Transporter forwards, relays `k`, never claims | Recipient reads the payload; sender refunds at `L`; transporter is unpaid | Transporter: one payload of transit |
| Transporter withholds the claim until `L`, sender refunds | The lock refunds and `k` stays inside it, so the recipient holds ciphertext it can never read | **Delivery is lost.** The recipient's signal is expiry with no witness; it re-requests or gives up |
| Sender never funds the lock | Transporter never forwards | Transporter: nothing |
| Sender withholds the key after the recipient confirms | Not possible — the key is in the lock, not in the sender's hand | — |
| Third party learns `k` | Gets the outer box; the inner layer stays shut | — |
| Mint is down after the claim | Direct relay of `k` carries the key; the manifest hash verifies it | Nothing lost |
| Mint lacks NUT-14 support | **Must be refused before a lock is built** — see the gate below | Would be a total loss if it happened |

Three rows deserve their own paragraph, because they are the ones that changed.

**The sender can no longer withhold.** In the previous note's abstract version, the
sender held `k` and could decline to release it. Here the sender does not hold it: the
key lives inside the lock, and the transporter's own claim is what publishes it. The
asymmetry is gone. This is the improvement over the version that a first pass at this
design usually lands on.

**The transporter can still be paid for nothing — but only once per sender.** There is
no mechanism that prevents it, and pretending otherwise would be the dishonest part. What
exists is a hard bound, immediate public detection, and a funding ladder that stops at the
first failure. That ladder is **per sender**: a transporter that cheats ten senders once
each has taken ten payloads, and the protocol imposes no ceiling on that. The only
aggregate backstop is reputation, which is a social property and not a protocol one. If
that is unacceptable, the honest fix is a shared denylist or a published non-delivery
proof — both of which are policy, not cryptography.

**One failure mode is simply lost, and it should not be hidden.** A transporter that
delivers the ciphertext and then walks away — never claims, lets `L` pass — leaves the
recipient holding bytes it can never decrypt, the sender refunded, and no one at fault
under the protocol. The refund protects the sender's money and destroys the delivery. The
recipient's only remedy is to ask again. This is the price of putting the key inside the
lock instead of in the sender's hand, and it is a fair price: the alternative was a sender
who could withhold at will.

## The runtime gate that must exist

NUT-14 is **optional**, and the spec's warning is not decorative: a mint that does not
support the spending condition **may treat such proofs as anyone-can-spend**. A lock
built against an unsupporting mint is not a weak lock; it is a gift to whoever sees the
proof first.

So this is not an advisory line in a document. It is a check that must run:

1. Before the first lock on a session, read `/v1/info` and confirm the mint advertises
   NUT-14.
2. Confirm it advertises **NUT-07** as well — without witness retrieval there is no
   public claim, and the only key path left is the transporter's own relay.
3. If either is missing, **refuse this payment method for that session** and fall back to
   a prepaid increment. Do not degrade quietly: the payer would not know which kind of
   lock it was paying into.
4. Re-check per session, not per deployment. Mints change versions, and an `info` response
   cached at install time is a claim about a mint that may no longer exist.

## Whether FIPS npubs help

Yes, and in three specific ways — plus two costs that should be stated.

**The key types already agree.** A FIPS node identity is a secp256k1 key, x-only, shown
as an `npub`. Cashu's P2PK lock is a Schnorr signature over `Proof.secret` on the same
curve. So the same secret can pay and be routed — no separate wallet identity, no
bridge.

**There is a known snag, and it is ours.** The lock needs the **33-byte compressed**
public key, and an `npub` is x-only: the parity bit is not in it. This is not a theory;
it is written down in `docs/0003-payer-binding.md` from an experiment where a reference
mint rejected an x-only lock as malformed.

The obvious workaround — "let the transporter send its compressed key" — is a hole if
left there, because nothing would tie it to the announced npub. A sender that embedded a
key it controls would build a lock the transporter can never spend, and then refund at
`L` having had the payload carried for free. So the compressed key must arrive with
**proof that it is the same secret** as the announced x-only npub: a Schnorr signature
over a message binding the two forms, made by the npub's own key, carried with the key
itself. Verify that, then build the lock.

**The link already gives you the binding.** A FIPS link has a handshake both ends
performed; `docs/0003` already proposes binding a payment to the msg1 ephemeral so a
captured preamble cannot be replayed onto another link. The manifest's `binding` field
is where that goes, and it costs nothing new.

**Cost one: one key, two roles.** A routing identity is announced — in mDNS, in tree
announcements, wherever a peer learns the npub. Using the same key as a payment identity
links "this npub bought bytes" to "this npub is at this address at this time". The design
already tolerates this for the *seller* (the advert is signed by the seller key). For a
*buyer* it is a new linkage, and it is worth deciding deliberately rather than discovering
later. It does **not** break the bearer-rotation invariant: rotation still works, because
what stops a fresh npub getting free service is the price, not the identity.

**Cost two: the manifest is a fingerprint.** It is signed by the sender, addressed to the
recipient, and published somewhere so it can arrive out of band. On a relay that is a
permanent record of who sent what to whom, when, and at what price. The ciphertext gets
deniability from the inner layer; the manifest does not.

## The parts I would not ship without measuring

Five claims in this note are argued rather than tested. In order of how much they would
change the design:

1. **That the claim really publishes `k`.** NUT-14 says the preimage "can be retrieved
   using NUT-07", and NUT-07's response carries a `witness` field. That is the spec.
   Whether *this* mint implementation returns it, and whether it is returned after the
   proof leaves the pending set, is empirical. Without it there is no public claim, and
   the only key path is the transporter's relay — which is a promise again.
2. **That NUT-14 and NUT-07 are supported at all.** See the gate above. Probe, never
   assume, and treat a mint that fails the probe as a mint that cannot take this payment.
   A smoke test that spends a NUT-14-locked proof and retrieves the preimage is the
   precondition for calling any of this buildable.
3. **That the direct relay of `k` survives the link.** It rides the same link the payload
   rode, after a successful forward. If the link has already dropped, the recipient is
   back to waiting on the mint. The interaction — link drop between payload and key — is
   the one to test first.
4. **What one payload costs to lose.** If a payload is 64 KB, the bound is not "one
   increment"; it is "one payload", and that may be too much for a small buyer to accept
   even once.
5. **Whether the out-of-band manifest channel exists.** Preamble, relay, or nothing. If
   the honest answer is "nothing", the design is for a different deployment than the one
   it was written for.

The first two are a local mint and an afternoon. The third needs the link. The fifth is a
product decision, not a measurement.

## Where this fits

It fits behind the existing gate, as a payment method, with no change to the session
state machine: `unpaid → paid` still happens on an accepted payment, and pause/renew
still works. What is new is that "the customer received something worth what it paid"
becomes a property of the ciphertext rather than a promise about the forwarding.

It does **not** supersede the treasury-plane decision. There is one voucher, one mint,
one hashlock, and no cross-mint swap anywhere in the path — which is exactly why this
shape was worth finding. The thing that made an atomic swap unacceptable in admission
was never the swap; it was the second counterparty. Here there is none.
