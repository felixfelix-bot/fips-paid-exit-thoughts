---
title: "Blind post-quantum signatures without calculus"
description: "Why the blinding trick dies, what replaced it, and how the live Cashu proposal (NUT-501) actually works."
status: "Educational explainer · based on the NUT-501 draft, Dec 2026"
date: 2026-12-17
---

# Blind post-quantum signatures without calculus

Read [the Cashu primer](pq-cashu-primer.md) first. It ends with a cancellation trick: blind, sign, unblind. This page explains why that trick does not survive the move to post-quantum signatures, and what people are doing instead.

**The short version:** classical blinding cancels algebraically. Post-quantum signatures have no such cancellation, so the modern answer is **commit, have the mint sign the commitment, then prove in zero knowledge that you hold a valid signature**—without ever showing the signed object. It is slower and larger, and a live proposal now exists for Cashu.

## Vocabulary

- **Commitment:** a sealed value that fixes a choice without revealing it. Hiding and binding.
- **Zero-knowledge proof:** demonstrating a statement is true without revealing the witness.
- **VOLE-in-the-head:** a modern, hash-based way to build those proofs. No elliptic curves.
- **UOV:** a multivariate signature scheme that resists known quantum attacks.
- **FAEST:** a VOLE-in-the-head zero-knowledge proof system.
- **PoMFRIT:** a 2026 construction combining these into one post-quantum blind signature.

## Why the cancellation trick dies

Classical blinding works because the signature operation is *linear* in a suitable sense: the mint multiplies your blinded point by its key, and you divide your own random factor back out. In the notation of the primer, `a·(r·Y)` simplifies to `r·(a·Y)`—multiplication commutes, so the mask slides off.

![Classical blinding cancels algebraically; a lattice signature has no such linear cancellation, so the signed object must be hidden behind a proof.](assets/pq-blind-cancel.svg)

Post-quantum signatures generally do not offer a mask you can slide off:

- **Hash-based** signatures are collections of hash outputs; there is no algebraic structure to blind.
- **Lattice** signatures involve rejection sampling and exact distributions; an arbitrary mask shifts the distribution and breaks the security reduction.
- **UOV/MAYO** are multivariate quadratic maps; no linear blinding falls out.

So instead of trying to cancel the mask, the newer designs **never reveal the signed object**.

## The commitment-and-proof recipe

1. **Alice commits** to her secret `x` with random `r_pq`: `B_pq = H(r_pq || x)`.
2. **Bob signs the commitment** with a post-quantum signature, returning `s` (the signature).
3. **Alice keeps `B_pq` and `s` secret.**
4. **At spend, Alice proves** in zero knowledge: "I hold `(x, r_pq, s)` such that `B_pq = H(r_pq || x)` and `s` is a valid mint signature on `B_pq` for this amount and keyset."

Bob never sees `B_pq` again, so he cannot link. The proof convinces a verifier that a valid signature exists on a coin bound to the claimed amount and keyset.

## Now the concrete Cashu proposal: NUT-501

As of December 2026 there is a live specification draft, [NUT-501](https://github.com/cashubtc/nuts/pull/501), Keyset V4 (version byte `03`). It is **hybrid**: every coin carries both the classical BLS signature and a post-quantum one.

| Piece | What it uses |
|---|---|
| Classical half | BLS12-381 blind signature `C` |
| Post-quantum signature | UOV `ov-Ip-pkc`, NIST Round 3 |
| Post-quantum proof | FAEST-EM-128s v3, VOLE-in-the-head |
| Underlying construction | PoMFRIT, ePrint 2026/109 |
| Hash inside the proof | Keccak-p[800, 12] |

**Why hybrid?** Forging a coin requires breaking both the classical and the post-quantum half, so the coin is safe if either survives. It also lets the system degrade to today's security if the new half is later found weak.

**Sizes from the proposal:** one keyset-level PQ public key of 46,591 bytes (shared across denominations, unlike BLS), a 119-byte raw signature, and proofs of about 9,109 bytes for a single note—about 0.5 MB for a full derivation proof in a related wallet scheme. These are the proposal's own figures, not measurements performed here.

**Performance from the draft CDK implementation:** the proposal's author reported that hybrid V4 adds roughly 0.15 ms to mint issuance for a single output and about 5 ms to verification of a single transferred note (vs 0.55 ms for the current v3), and about 52 ms to verify a 16-note aggregate (vs 7.3 ms for the 16 v3 inputs). Issuance stays cheap; **verification is the expensive half.**

**What changes in the wallet:** the blinding factor for the PQ half is separate (`r_pq`, derived via NUT-13 type `0x05`), the PQ proof travels in tokens and spend requests, and the transaction transcript commits to it. The BLS half is untouched, so a wallet that ignores the PQ fields still sees a valid classical coin—but a mint enforcing V4 requires both.

**Status:** the NUT pull request is open (not merged), the CDK implementation is open (not merged), and a reference fork of `vole-mole` exists on a branch. Treat all of it as a proposal.

## What the proof actually stands for

At verification, the proof shows three equations hold for the hidden values. In the spec's own shorthand:

```text
B_pq = keccak_p800(DST || r_pq || x || zeros)[0:32]
t    = keccak_p800(DST || B_pq || id || amount || zeros)[0:45]
uov_verify(pk_pq, s, t) == true
```

Read that as: *there exists a commitment that hashes from the secret and blinding value; a signing target bound to the keyset and amount; and a UOV signature that verifies on that target.* **[I skipped the algebra here on purpose.]** You do not need to evaluate those lines; you need to know that the proof establishes their truth without revealing any of the inputs.

## Where the costs land

- **Mint issuance:** cheap, one extra signature and a hash.
- **Wallet proving:** the expensive part, done per spend; aggregate proofs amortise it.
- **Verifier:** must check the proof for every input; batch verification helps.
- **Token size:** grows by kilobytes per note, which matters for QR codes and small devices.

That last row is the open engineering question for your [ESP32 and balloon projects](pq-four-projects.md): a 9 KB proof per note is comfortable on a phone and awkward on a serial link.

## Sources

- NUT-501 draft: https://github.com/cashubtc/nuts/pull/501
- PoMFRIT: https://eprint.iacr.org/2026/109
- FAEST: https://eprint.iacr.org/2023/996
- UOV: https://www.uovsig.org
- Reference implementation: https://github.com/a1denvalu3/vole-mole/tree/cashu-nut-501
- CDK implementation PR: https://github.com/cashubtc/cdk/pull/3150
