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

That is a real property, it is available today, and it is the closest thing to what was
asked for.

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
recipient would have nothing to poll against and nothing to check. Sent directly by the
sender — and verifiable by signature, so the channel it arrives on does not matter — the
manifest becomes the thing the transporter cannot suppress. The transporter's only
remaining lever is the ciphertext itself.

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

## The sequence

```text
sender                        transporter                      recipient
  |  inner = AEAD(P) to R                                        |
  |  k random; h = SHA256(k)                                    |
  |  outer = AEAD(inner, key=k)                                 |
  |  manifest = sign(h, SHA256(outer), Y, price, ...)           |
  |  lock = HTLC(ecash, data=h, to=T, refund=S, locktime=L)     |
  |                                                              |
  |---- manifest (direct) -------------------------------------->|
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
  |                                            |    NUT-07 checkstate(Y)
  |                                            |    → SPENT, witness.preimage = k
  |                                            |                |
  |                                            |   decrypt outer with k
  |                                            |   decrypt inner with own key
  |                                            |   verify manifest
```

Read the ordering carefully, because it is where the honesty lives.

**The transporter forwards first and claims second.** It must: claiming without
forwarding hands the recipient a key for a box it does not have. But nothing *forces*
that order — the transporter could claim in the same instant it receives, and the
design has to survive that. What it survives on is that the claim is **public and
permanent**. The sender learns of it — the spend is visible at the mint — and so does
anyone the sender tells. A transporter that claims without delivering has converted one
payload's fee into a reputation it cannot recover, and the sender stops funding.

**The recipient's decrypt waits for one mint round-trip.** This is the real cost and it
is not the cost the design brief worried about. Time-to-first-byte is unchanged; the
transporter can forward immediately. What changes is **time-to-plaintext**: the
recipient must wait for the claim to be visible before it can read. On a LoRa link where
a round-trip is measured in minutes, that is minutes of a link carrying traffic that
cannot be read yet. That number, not the admission latency, is the one that decides
whether this ships.

## What it stops, and what it does not

| Cheat | Outcome | Bounded by |
|---|---|---|
| Transporter takes the money and never forwards | Spend is public at the mint; recipient holds a key and no ciphertext | One payload's fee |
| Transporter reveals `k` before forwarding | Recipient can decrypt the moment bytes arrive, but has nothing until they do. Delivery is still gated by forwarding, not by the key. | Nothing lost; no advantage to the transporter |
| Transporter forwards the payload but withholds the manifest | Cannot — the manifest is sender-signed and arrives direct | Nothing lost |
| Transporter forwards garbage | Caught at the manifest hash. The fee is spent. | One payload's fee |
| Transporter replays an old payload | `binding` and `payload_hash` reject it | Nothing lost |
| Transporter withholds until the locktime, sender refunds | Transporter loses the airtime it spent | Transporter: one payload of transit |
| Sender never funds the lock | Transporter never forwards | Transporter: nothing |
| Sender withholds the key after the recipient confirms | Not possible — the key is in the lock, not in the sender's hand | — |
| Third party learns `k` | Gets the outer box; the inner layer stays shut | — |
| Recipient refuses to pay after decrypting | Not possible — payment is the claim, and the claim is what releases the key | — |

Two rows deserve their own paragraph, because they are the ones that changed.

**The sender can no longer withhold.** In the previous note's abstract version, the
sender held `k` and could decline to release it. Here the sender does not hold it: the
key lives inside the lock, and the transporter's own claim is what publishes it. The
asymmetry is gone. This is the improvement over the version that a first pass at this
design usually lands on.

**The transporter can still be paid for nothing — but only once.** There is no
mechanism that prevents it, and pretending otherwise would be the dishonest part. What
exists is a hard bound (one payload), immediate public detection, and a funding ladder
that stops at the first failure. That is exactly the same shape as the prepaid
increment it replaces — the loss moves from the payer to the transporter, and it stays
small.

## Whether FIPS npubs help

Yes, and in three specific ways — plus one cost that should be stated.

**The key types already agree.** A FIPS node identity is a secp256k1 key, x-only, shown
as an `npub`. Cashu's P2PK lock is a Schnorr signature over `Proof.secret` on the same
curve. So the same secret can pay and be routed — no separate wallet identity, no
bridge.

**There is a known snag, and it is ours.** The lock needs the **33-byte compressed**
public key, and an `npub` is x-only: the parity bit is not in it. This is not a theory;
it is written down in `docs/0003-payer-binding.md` from an experiment where a reference
mint rejected an x-only lock as malformed. The seller must derive the compressed key
from its own secret, or the manifest must carry it. A design that passes npubs around
and expects someone else to build the lock does not work.

**The link already gives you the binding.** A FIPS link has a handshake both ends
performed; `docs/0003` already proposes binding a payment to the msg1 ephemeral so a
captured preamble cannot be replayed onto another link. The manifest's `binding` field
is where that goes, and it costs nothing new.

**The cost: one key, two roles.** A routing identity is announced — in mDNS, in tree
announcements, wherever a peer learns the npub. Using the same key as a payment
identity links "this npub bought bytes" to "this npub is at this address at this time".
The design already tolerates this for the *seller* (the advert is signed by the seller
key). For a *buyer* it is a new linkage, and it is worth deciding deliberately rather
than discovering later. Note that it does **not** break the bearer-rotation invariant:
rotation still works, because what stops a fresh npub from getting free service is the
price, not the identity.

## The parts I would not ship without measuring

Four claims in this note are argued rather than tested. In order of how much they would
change the design:

1. **That the claim really publishes the key.** NUT-14 says the preimage "can be
   retrieved using NUT-07", and NUT-07's response has a `witness` field. That is the
   spec. Whether *this* mint implementation returns it, how long it keeps it, and
   whether it is returned after the proof leaves the pending set — is empirical. The
   whole construction collapses if the answer is no.
2. **That NUT-14 is supported at all.** It is marked optional, and the spec warns that
   a mint without support may treat such proofs as *anyone-can-spend*. Every mint has to
   be probed, not assumed.
3. **Time-to-plaintext.** The number that decides whether this is a transport feature or
   a demo trick.
4. **What one payload costs to lose.** If a payload is 64 KB, the bound is not "one
   increment" — it is "one payload", and that may be too much for a small buyer to
   accept even once.

Three of the four are a local mint and an afternoon. The fourth needs the link.

## Where this fits

It fits behind the existing gate, as a payment method, with no change to the session
state machine: `unpaid → paid` still happens on an accepted payment, and pause/renew
still works. What is new is that "the customer received something worth what it paid"
becomes a property of the ciphertext rather than a promise about the forwarding.

It does **not** supersede the treasury-plane decision. There is one voucher, one mint,
one hashlock, and no cross-mint swap anywhere in the path — which is exactly why this
shape was worth finding. The thing that made an atomic swap unacceptable in admission
was never the swap; it was the second counterparty. Here there is none.
