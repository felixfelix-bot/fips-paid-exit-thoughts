---
title: "The recipient already has the key"
description: "Why 'the recipient can only decrypt if delivery was paid' cannot be built as stated — and the one reformulation that can. Works through who could hold the key, and shows that each answer moves the problem rather than solving it."
status: "Analysis · 2026-11-30"
date: 2026-11-30
---

# The recipient already has the key

Take the requirement literally: *the recipient of a packet can only decrypt it if
delivery has been paid for, and the transporter can only be paid if it delivered.*

The second half has a known, boring answer: someone goes first, and the loss is
bounded. The first half is where the sentence stops being buildable, and the reason
is not that cryptography is missing a primitive. It is that the sentence contains a
contradiction.

**Decryption is not a scarce resource.** A packet is delivered when the bytes arrive.
Whether they can be turned into plaintext is a property of a key — and a key, unlike
a coin, is not consumed by being used, is not spent by being given away, and can be
copied for free. Ecash is a good gate because the mint enforces single use. Nothing
enforces single use of a decryption key. So the sentence "delivery has been paid for
*and only then* may the recipient decrypt" has to be cashed out as "and only then may
the recipient *obtain the key*". Everything below is about who could hold that key.

## Four answers, and what each one costs

The key is a 32-byte value. There are only four places it can live.

**1 · The recipient holds it.** Then the sentence is vacuous. If the payload is
end-to-end encrypted to the recipient's own key — which is what confidentiality
requires, and what any sane transport does — the recipient can decrypt the moment the
ciphertext lands. Payment gates nothing. This is not a loophole; it is the normal case,
and it means the requirement as stated is satisfied trivially or not at all.

**2 · The transporter holds it.** Then it is a promise, not a lock. The transporter can
hand the key over before payment, and no protocol detects it. Worse, it is a promise
that destroys the reason the payload was encrypted: a transporter that holds both the
ciphertext and its key has read the mail. A transport that can read what it carries is
a different product from the one the rest of this design describes.

**3 · The sender holds it.** This one actually works, and it is the interesting case.
The sender encrypts under a key it chooses, commits to that key's hash, and releases the
key only when the recipient confirms receipt. The recipient cannot decrypt until the
release; the transporter cannot be paid until the release; and the release is conditional
on the very event you wanted to condition on. See [the next note](key-for-coin.html) for
what that looks like concretely.

It has one hole, and it is worth naming precisely: **the sender can withhold.** It has
no incentive to — it has already agreed to pay, and withholding returns its own money —
but it has the ability, and ability is what a protocol has to survive.

The hole is not permanent. If the sender's chosen key is placed *inside* the payment
rather than kept in the sender's hand, then the transporter's own claim releases it and
the sender retains no veto. That is the construction in the next note, and it is the
reason (3) is worth writing down separately from (2): the sender is the one party whose
incentives point the right way, so giving it the key is safe in a way that giving it to
the transporter is not.

**4 · A third party holds it.** An escrow, a mint, or an attestor that releases on
proof of delivery. This closes the hole in (3) and reintroduces the counterparty that
the rest of this design spent a lot of effort keeping out: latency, a second
dependency in the admission path, and a party who sees who is talking to whom.

That is the whole space. There is no fifth place to put a key.

## The literature agrees, and it is older than ecash

This is the fair-exchange problem, and it was settled before any of this existed.
Even, Goldreich and Lempel showed in *A Randomized Protocol for Signing Contracts*
(1983; CACM 1985) that fair exchange without a trusted third party requires gradual
release of secrets, is only probabilistically terminating, and requires the parties'
computational power to be comparable. Pagnia and Gärtner's survey *Fair Exchange*
(The Computer Journal, 2003) is the standard map; it records that the deterministic
two-party case has no fair solution without a third party, and that "optimistic"
protocols move the third party off the common path rather than removing it.

Translated: **someone goes first, or someone is trusted.** What you can engineer is
which side goes first and how much they lose when the other defects. That is a
loss-window question, not an atomicity question.

## Why "just make it atomic with an HTLC" does not rescue it

An HTLC locks *value* against a hash preimage. It is a genuinely good primitive, and
the spec is explicit about what it does: NUT-14's receiver pathway spends with the
preimage and says the pathway is **"ALWAYS available to the receivers, as possession
of the preimage confirms performance of the Sender's wishes"**. Note the assumption
buried in that sentence — the spec's own words take it as given that holding the
preimage *is* the performance. For a Lightning payment that is true: the preimage is
the receipt. For a transport it is not: a preimage proves a secret was known, never
that a packet moved.

And the mint cannot be recruited to check. NUT-11 requires a signature over
`Proof.secret`, and with `sigflag` set to cover all inputs and outputs it still signs
a swap — never an arbitrary message of your invention. There is no tag combination in
which a mint verifies "and also the recipient acknowledged 4,096 bytes". So a receipt
is not enforced by the mint; it is enforced by whoever chooses to honour it.

Two more things the spec gives you that most designs miss, both of which matter here:

- **NUT-07 returns the witness.** The state check response includes a `witness` field,
  and the NUT-14 text says plainly that "the `preimage` used to spend a locked Proof
  can be retrieved using NUT-07". So a spent HTLC *publishes* its preimage to anyone
  who knows the proof's `Y`. That is a real, load-bearing property: the act of claiming
  is globally observable. Hold that thought for the next note — it is the mechanism,
  not a bug.
- **NUT-14 is optional**, is extended by NUT-28, and the spec warns that a mint which
  does not support the condition may treat the proofs as *anyone-can-spend*. A design
  that depends on it must check `/v1/info` and must have an answer for mints that do
  not advertise it. It also warns that a missing `refund` tag means the lock reverts
  to the world after the timeout, not to you.

## What this means for the ask

The honest restatement depends on who is paying, and the two topologies are genuinely
different. In the payer/transport case — a customer buying metered transit — it is:

> The transporter is paid when, and only when, the payer acknowledges the bytes it
> received; the loss in each failure mode is bounded by one interval.

In the postage case — a sender paying a transporter to carry a payload to a recipient —
the payer and the beneficiary are different parties, and the restatement is:

> The transporter is paid only by releasing a key it received from the sender, and the
> recipient can read the payload only once that key exists. The loss in each failure
> mode is bounded by one payload.

Both are achievable. Neither is atomic, and neither is symmetric — but both are strictly
better than the status quo for the party that was previously unprotected.

Two things must be stated with it, or the design is dishonest:

- **Who bears the residual risk.** In the construction in the next note, the
  transporter forwards one payload before it can be paid, and a transporter that
  delivers and then never claims leaves the recipient holding bytes it can never read.
  The transporter's exposure is one payload of airtime; the recipient's is one payload
  of delivery, unrecoverable. Neither is zero, and they are not the same size.
- **What "delivery" means.** Bytes arriving is not the same as bytes being useful. A
  transporter can forward well-formed frames that the recipient's application discards.
  For a transport that is still delivery — it carried what it was given — but it must
  be written down before anyone signs a receipt, or the first dispute is about the
  definition rather than the facts.

## The part I would want measured

Everything above is argued from the structure of the primitives plus the two fairness
results. Two claims deserve a prototype rather than a paragraph:

- **That the key-in-coin release actually publishes.** NUT-07 witness retrieval is in
  the spec, but "which mints implement it, and how long the witness survives" is an
  empirical question, and the whole construction rests on the affirmative answer.
- **That the loss window is one payload.** Nobody has measured what one payload costs
  in time on a LoRa link, and that number is the entire argument for or against
  bothering with any of this.

Neither needs a router. Both are a local mint and an afternoon.
