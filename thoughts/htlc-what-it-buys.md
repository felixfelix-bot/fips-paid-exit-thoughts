---
title: "What an HTLC can and cannot buy you"
description: "NUT-14 gives you a conditional claim on ecash. It does not give you delivery. Working through exactly where the boundary sits — including the one constraint most designs miss: the mint only ever signs Proof.secret."
status: "Analysis · 2026-11-30"
date: 2026-11-30
---

# What an HTLC can and cannot buy you

The question that started this: can we make packet delivery and packet payment
atomic, so the recipient only gets the bytes if the transporter got paid, and the
transporter only gets paid if the bytes arrived?

The short answer is that **one half of that is a payment problem and the other half
is not a payment problem at all**. NUT-14 is a good primitive and it solves the first
half. The second half is where the design has to make a choice it cannot engineer
away.

This note works through the primitive first, because a lot of designs get into
trouble by assuming the mint can see things it cannot.

## What NUT-14 actually is

NUT-14 is a hashed timelock contract over Cashu proofs, built on the NUT-10 spending
condition format and extended by NUT-11's P2PK machinery. Concretely:

- `Secret.data` is the **SHA-256 hash of a 32-byte preimage**, as 64 hex characters.
- A **receiver pathway** spends the proof by presenting that preimage in
  `Proof.witness.preimage`. The spec is emphatic: this pathway is **"ALWAYS available
  to the receivers, as possession of the preimage confirms performance of the
  Sender's wishes"**.
- A **sender pathway** lets the keys in the `refund` tag reclaim the proof after
  `locktime` expires, using the NUT-11 refund multisig rules.
- All the NUT-11 tags still apply on top: `pubkeys`, `locktime`, `refund`, `sigflag`,
  and multisig thresholds.

Two footguns worth stating plainly, because both are in the spec and both are quiet:

1. **No `refund` tag means anyone can spend after the locktime.** If you build an
   HTLC and forget the refund keys, your lock does not revert to you — it reverts to
   the world.
2. **NUT-14 is optional.** The spec header says so. Any design that depends on it
   has to check the mint's `/v1/info` first, and has to have an answer for mints that
   do not advertise it.

## The constraint most designs miss

Here is the thing to internalise before drawing any protocol diagram.

**The mint only ever verifies signatures over `Proof.secret`.** NUT-11 §52: spending a
P2PK-locked proof requires a Schnorr signature on the SHA-256 hash of the message to
sign, and "the message to sign is the field `Proof.secret` in the inputs, unless
otherwise indicated by `Secret.tags.sigflag`." With `SIG_ALL`, the signature covers
all swap inputs **and all outputs** — still not an arbitrary message.

There is no NUT, and no tag combination, in which the mint checks a signature over a
receipt you invented. A receipt is just bytes; the mint has no opcode that says "and
also verify the customer signed off on 4,096 delivered bytes."

That single fact invalidates the most attractive-sounding design: *put the delivery
receipt inside the HTLC so the mint enforces it.* The mint will settle the swap
happily and never learn whether a packet moved.

So the receipt, if you have one, is not enforced by the mint. It is enforced — if at
all — by whoever chooses to honour it. Which moves the question from cryptography to
governance.

## The two halves behave completely differently

### Half one: the transporter gets paid only if they delivered

This is achievable in the weak sense and **unprovable in the strong sense**.

The transporter controls forwarding. The mint sees ecash, not packets. The customer is
the only party who observes bytes arriving. So any payment the transporter can claim,
they can claim whether or not they delivered — *unless* the claim requires the
customer's cooperation.

That gives you one real lever: **make the claim require a customer signature over the
metered quantity.** Then:

- The transporter cannot be paid for bytes the customer does not acknowledge.
- The customer can refuse to acknowledge, and then the transporter has forwarded for
  free.
- The loss is bounded by one interval, not by the session.

This is the post-paid signed receipt option, and note what it is not: it is not
atomic. It is *bounded-loss release*. The transporter goes first, for one chunk.

### Half two: the recipient decrypts only if delivery was paid

I think this half is close to impossible, and it is worth being blunt about why.

Decryption is not a scarce resource that ecash can gate. Consider who holds the key:

- **If the transporter holds it**, they can hand it over before payment. The gate is
  a promise, not a lock.
- **If the recipient holds it**, they already have it. There is nothing to withhold.

An HTLC gates *redemption of value*. It does not gate *access to bytes*. And a
ciphertext the recipient cannot decrypt is not delivery — so to gate decryption on
payment you must transmit something whose usability you cannot verify, which
undermines the thing you were trying to guarantee.

There is also a liveness problem that matters for your transport more than for a
web service. Gating decryption on settlement means the link carries nothing useful
until the payment resolves. On a LoRa link where a mint round-trip is measured in
minutes, that is not a bounded loss — it is a stalled link with a customer who has
paid and a transporter who cannot prove anything until the round-trip finishes.

## Why the two-party case cannot be fully fixed

This is not an implementation gap. It is the fair-exchange problem, and it has a
literature.

Even, Goldreich and Lempel showed in *A Randomized Protocol for Signing Contracts*
(1983; CACM 1985) that fair exchange is achievable only with gradual release of
secrets, and that a correct protocol requires the parties' computational power to be
comparable, with termination only probabilistic. Pagnia and Gärtner's survey *Fair
Exchange* (The Computer Journal, 2003) is the standard map of the field and states the
optimistic-protocol result: without a trusted third party, an optimistically fair
exchange either needs a TTP in the abnormal case or accepts that the two-party case
has no deterministic fair solution.

Translated to your problem: **someone goes first, or someone is trusted.** There is no
third option. What you can engineer is which side goes first, and how much they lose
when the other side defects.

That is why the handover brief's own §11 is right that a negative result is a valid
result. The design space is not "find the atomic protocol"; it is "choose the loss
window and say who carries it."

## A capability matrix, so the table does the arguing

| Mechanism | Guarantees | Cannot guarantee | Residual risk |
|---|---|---|---|
| **Prepaid token** (status quo) | Seller paid before forwarding; customer cannot ride free | Seller may take a token and not forward | Customer: one prepaid increment. Seller: ~none |
| **NUT-14 HTLC, bare preimage** | Conditional claim; sender refunds after locktime | That delivery happened. Whoever holds the preimage spends | Both, bounded by locktime capital |
| **HTLC + customer receipt** | Claim requires customer's signed acknowledgement | Mint does not check the receipt — it only sees `Proof.secret` | Transporter: one interval of free forwarding |
| **Post-paid signed receipt** (no HTLC) | Customer pays only for bytes it acknowledges | Transporter is unpaid until the receipt arrives | Transporter: one interval |
| **Spilman channel** | Streaming micropayments with incremental signed balances | Customer can withhold the last update | Seller: value of the last unsigned increment |
| **Mint/escrow attestor** | Both sides made whole on dispute | Trustless-ness; the attestor must observe delivery it cannot see | Both: trust in a third party that cannot verify either |
| **Bonded challenge** | Economic penalty for cheating | That "non-delivery" is provable to an arbiter | Both: capital lockup and a dispute window |

Read the "cannot guarantee" column as the real content of the table. Every row has
something in it.

## What I would do with this

The HTLC is worth having in the toolbox, but for escrow and for coupling to a
Lightning HTLC — the use case the NUT was written for. It is not a delivery oracle,
and no amount of tag-wrangling makes it one.

The cheapest thing that actually moves you toward the stated goal is the **customer-
signed meter receipt**: it fits the existing session state machine, needs no mint
support, keeps offline admission intact, and shifts the residual risk to the
transporter for one measurable interval. Then measure that interval, because that
number is the whole argument.

The honest alternative is to keep prepaid and shorten the increment. That is not a
defeat. It is the same bounded-loss design with a smaller bound, and it does not add
a counterparty that breaks the privacy and liveness properties the rest of the design
works to preserve.

## The part I am not sure about

Two things in this note are argued rather than measured, and should be tested rather
than believed:

- **The decryption-gating claim.** I have argued it from the structure of the
  primitive. A prototype that actually tries to gate a key on an HTLC would either
  confirm it or find the loophole I have not seen.
- **The loss-window numbers.** "One interval" is doing a lot of work in the table
  above. Its size depends entirely on the transport, and I have not measured it here.

Both are cheap to test on a local mint. Neither needs a router.
