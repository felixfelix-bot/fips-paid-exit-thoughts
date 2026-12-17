---
title: "Cashu's cryptography: a visual primer"
description: "What a Cashu coin actually is, why the mint can sign without linking, and why the notation is simpler than it looks."
status: "Educational primer · notation without the algebra"
date: 2026-12-17
---

# Cashu's cryptography: a visual primer

This page assumes you have read [lesson one](pq-one-foundations.md) and, ideally, [lesson three](pq-three-blind-coins.md). It exists because the algebra in the Cashu specifications looks like gibberish to most newcomers. It turns out you can follow almost all of it with three pictures and no symbols.

**The one sentence version:** a Cashu coin is a secret number that the mint has promised to honour, and the promise is a signature the mint cannot match to the moment it gave it.

## Vocabulary, before any maths

- **Mint:** the server that issues and redeems ecash. Called Bob in the specs.
- **Wallet / user:** you. Called Alice in the specs.
- **Proof:** one coin. Two fields matter: `secret` and `C` (the mint's signature on it).
- **Keyset:** a named batch of mint keys. Keysets have IDs so a wallet knows which keys signed what.
- **Denomination key:** the mint has a separate private key for each amount (1, 2, 4, 8…).
- **Blinding:** disguising a message with a random value that can later be removed.
- **Spent set:** the mint's list of coin secrets already redeemed.

![A Cashu coin consists of a secret and a mint signature; the mint keeps a spent set to reject repeats.](assets/pq-cashu-anatomy.svg)

## What a coin is, in three parts

1. **A secret.** Alice picks a large random number `x`. Nobody else knows it. It is the bearer instrument: whoever knows `x` can spend it.
2. **A mint signature on a disguised form of `x`.** The mint never sees `x`, only a blinded version.
3. **A redemption event.** Someone shows `(x, C)` to the mint; the mint checks its signature and that `x` is not in the spent set.

**Why blind?** If the mint signed `x` directly, it would recognise the coin on return. The whole game is that the mint signs something it cannot later recognise.

## The trick, with a string and a padlock

Do not worry about curves yet. Imagine the mint's signature is a stamp, and you want the stamp on your own document without the mint reading it.

1. **Alice seals her secret in an envelope** (the blinded message `B_ = r·Y`).
2. **Bob stamps the envelope**, not the paper (signs the blinded value, `C_ = a·B_`).
3. **Alice opens the envelope**, carrying the stamp onto her own secret (`C = r⁻¹·C_`).

Bob's stamp is valid on the opened document; he never saw the document. The random envelope factor `r` is multiplied in at step 1 and cancelled by its inverse at step 3. That cancellation is the entire point of the scheme, and it is why "blindness" is a mathematical property rather than a policy promise.

## The notation, translated

| Spec symbol | Plain English |
|---|---|
| `G` | a fixed public starting point on the curve |
| `a` | the mint's private key for an amount |
| `K = a·g2` | the mint's public key for that amount |
| `x` | your coin secret |
| `Y = hash_to_curve(x)` | a curve point derived from `x` |
| `r` | a random blinding factor you pick |
| `B_ = r·Y` | your blinded message, sent to the mint |
| `C_` | the mint's blinded signature returned to you |
| `C = r⁻¹·C_` | your final unblinded signature |
| `e(C, g2) = e(Y, K)` | the public check that `C` is a valid signature |

Read the multiplication signs as "apply the combined operation", not ordinary arithmetic. Points can be added and scaled by whole numbers in such systems, and these rules behave like multiplication of exponents: `r⁻¹ · (a · (r · Y)) = a · Y`. Nothing more exotic than cancellation is happening.

**`hash_to_curve`** deserves a word: it turns arbitrary bytes like your secret into a point on the curve, in a way that anyone can recompute and that does not leak `x`. It is a hash whose output happens to live on the curve.

## What the mint stores, and why that is safe

For each blinded output, the mint records `(B_, amount, C_)` so it can answer restore requests. When you spend, it sees `(x, C)`.

- `B_` is not `x`, and cannot be turned back into `x` without `r`.
- `x` is random, so it looks like every other `x`.
- Therefore the mint cannot link the coin it signed to the coin it now sees.

**What the mint learns anyway:** the amount, the timing and the network address it spoke to. Blindness is about the cryptographic transcript, not about metadata.

## The current construction, in one picture

The specification snapshot we wrote about in [lesson three](pq-three-blind-coins.md) uses blind BLS on BLS12-381, with secp256k1 Schnorr for transaction signatures. The shape is the same envelope trick: multiply by a random scalar, have the mint sign, cancel the scalar by multiplying by its inverse.

![Three parties: Alice blinds a fresh secret, the mint signs the blinded value, Carol redeems after checking the pairings.](assets/pq-cashu-triangle.svg)

## The three checks a mint performs

1. **The signature verifies:** the pairing equation holds for `(x, C)` under the right amount key.
2. **Not already spent:** `x` is absent from the spent set. Adding it is atomic with accepting the spend.
3. **The proof matches the rules:** right keyset, right amount, spending conditions if any.

And the wallet's own checks: verify the mint's signature before trusting an incoming coin, and never accept a coin whose signature fails.

## Why the maths is worth keeping, but not essential

The symbols exist because the security argument needs them: blindness and one-more unforgeability are theorems about exact distributions. But to *use* and *understand* Cashu, you only need the three ideas—secret, blinded signature, spent set—and the cancellation picture. The next page, [blind post-quantum signatures](pq-blind-signature-options.md), asks what survives if that cancellation trick disappears.
