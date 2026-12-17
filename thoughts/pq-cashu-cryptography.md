---
title: "5. Cashu cryptography from zero: decoding the notation"
description: "A plain-words decoder for groups, scalars, blind signatures, pairings and the field names Cashu reuses."
status: "Educational series · notation decoder for the specification snapshot"
date: 2026-12-17
---

# Cashu cryptography from zero: decoding the notation

[Previous: How can a mint sign something it cannot recognize?](pq-three-blind-coins.md). The last lesson used symbols before defining them. This page is the decoder: read the plain words first, then the symbols, then the two different Cashu constructions that reuse the same letters. Everything below describes the NUT-00 snapshot at commit `14cda7b1b5af4ad9d9c6e5dc029b7debb59572d3` unless it names the legacy BDHKE text or the live NUT-501 draft.[1][2][5]

![Two eras of Cashu notation: historical additive cancellation and current multiplicative unblinding with a pairing check.](assets/pq-cashu-notation.svg)

## Glossary first: the objects in reading order

Use this as the map. A symbol is defined once here and reused below.

### Mathematical building blocks

- **Group and point** — A group is a set with an operation you can undo. On an elliptic curve the elements are **points**, and the operation is adding points. NUT-00 calls the two BLS12-381 prime-order groups `G1` and `G2`; `G_T` is the pairing target group.[1]
- **Scalar** — A whole number modulo the group order, called `Fr` for BLS12-381. A scalar is not a point; multiplying a point by a scalar repeats the group addition. Every nonzero scalar has an inverse `r⁻¹` with `r · r⁻¹ = 1`.[1]
- **Generator `G` (or `g2`)** — A fixed public point whose multiples generate the group. Historical BDHKE writes `G`; current BLS12-381 writes `g2` for the fixed generator of `G2`.[1][2]
- **`hash_to_curve`** — A deterministic public function that turns bytes into a curve point. It is not encryption. NUT-00 maps decoded secret bytes `x` to `Y` using the RFC 9380 BLS12-381 G1 suite with Cashu's domain-separation tag; writing `hash_to_curve_G1(x)` states the input bytes and output group.[1]
- **Random scalar** — A value sampled uniformly from the scalar field by a cryptographically secure random generator. NUT-00 requires a random **nonzero** scalar `r`; the NUT-501 draft separately requires a fresh 32-byte `r_pq` per output.[1][5]
- **Blinding factor `r`** — The random scalar that hides the coin's point before the mint sees it. In historical BDHKE it adds a mask; in current BLS it multiplies one. **Blinding** applies the mask; **unblinding** removes it after signing.

### The coin and the signer

- **`x`** — In the current snapshot, the decoded 33 bytes of the proof's `secret` field. In the legacy BDHKE text, `x` was the secret message string. The name is similar; the encoding changed.[1][2]
- **`Y`** — The wallet's coin point, `Y = hash_to_curve_G1(x)`. It is what the mint's signature ultimately covers, even though the mint does not see `Y` during issuance.[1]
- **Mint secret scalar `a` (current) or `k` (historical)** — The mint's private signing scalar. In current BLS there is one `a` per denomination, with public key `K = a·g2` in `G2`; historical BDHKE writes secret `k` and public `K = k·G` on secp256k1.[1][2]
- **`K`** — The mint's public verification key: `K = a·g2` in `G2` for current BLS, or `K = k·G` for historical BDHKE. Careful: NUT-00 also writes the user's secp256k1 spend key as `K = k·G` in the `secret` section. Same letters, different layer.[1][2]
- **`B` / `B_` (read “B-blind”)** — The blinded message the mint signs. Historical: `B = Y + rG`. Current: `B_ = r·Y` (prose often drops the underscore). The mint sees this, not `Y`.[1][2]
- **`C′` (C-prime) or `C_` (“C-blind”)** — The mint's blind signature returned on `B`/`B_`, before the wallet removes `r`. Historical: `C′ = kB`. Current: `C_ = a·B_`.[1][2]
- **`C`** — The final unblinded signature on `Y`. Historical: `C = C′ − rK = kY`. Current: `C = r⁻¹·C_ = aY`. The wallet stores `(x, C)` in a proof.[1][2]
- **`rY` (scalar times point)** — Group-scalar multiplication, not ordinary multiplication of two numbers: add `Y` to itself `r` times. It is hard to invert without `r`, and it blinds `Y` multiplicatively in the current spec.[1]
- **`Y + rG` (point addition)** — Adds a one-time group element `rG` to `Y`. This is the historical additive mask; because `rK = r(kG) = k(rG)`, subtracting `rK` cancels it.[2]
- **`r⁻¹` (scalar inverse)** — The scalar satisfying `r · r⁻¹ = 1` modulo the group order. Multiplying `C_` by `r⁻¹` removes the multiplicative mask: `r⁻¹(a r Y) = aY`.[1]
- **Pairing `e(C, g2) = e(Y, K)`** — A bilinear map from `G1 × G2` into a target group. In plain words: “the signature `C` on coin point `Y` matches this mint public key `K` for this amount.” It lets anyone verify without learning the mint's secret `a`, because `e(aY, g2) = e(Y, a·g2)`. It does not make discrete logarithms quantum-resistant.[1]
- **`DLEQ` (discrete-log equality proof)** — A proof that two group elements share the same hidden scalar without revealing it, for example that `K = aG` and `C = aY` use one `a`. It is a proof layer, not a curve operation. In the snapshot's v3 BLS flow, `dleq` is forbidden in both `BlindSignature` and `Proof`; the pairing equality is the check.[1]

### The names people confuse

- **Key** — Generic. Cashu has mint denomination keys (`K`/`a`), a user's spend keypair (`k`, `K = k·G` on secp256k1), and a keyset's collection of mint keys.[1][3]
- **Secret (field name)** — `Proof.secret` is **a public key**: 66 lowercase hex characters encoding a compressed 33-byte secp256k1 public key, not the private scalar. Its decoded bytes are `x`. Spending also requires a **Schnorr signature** by the corresponding private key `k` over the transaction input digest.[1]
- **Blind signature** — The signature the mint produces on the blinded point (`C′`/`C_`). The wallet unblinds it to `C`. A blind signature is not yet a coin entry.
- **Proof** — One coin entry: amount, keyset id, `secret`, and its signature `C`, plus witness/spend info (v4 adds post-quantum authentication). It is the thing spent.[1]
- **Token** — A serialized container of one or more proofs (for example a `cashuB` V4 token) that a wallet sends to someone.[1]
- **Denomination** — The coin's amount or value. In current BLS v3 the mint publishes a different key `K` per amount; `Y` itself does not encode the amount.[1][3]
- **Keyset id** — Identifier of the exact mint keyset that signed the proof; it appears in outputs, promises and proofs. V3 keyset ids start with version byte `02`; the NUT-501 draft adds V4 with version byte `03`.[3][4]

## Historical BDHKE withdrawal, line by line

This is the construction in the legacy NUT-00 text and lesson three: **BDHKE, not blind Schnorr**.[2] Read the words, then the symbols.

1. **Setup.** The mint picks secret scalar `k` and publishes `K = k·G`. The wallet maps its secret `x` to point `Y` and picks a random scalar `r`.  
   Symbols: `K = k·G`, `Y = hash_to_curve(x)`.
2. **Blind.** The wallet adds the one-time mask `r·G` to `Y` and sends the result to the mint. The mint sees a point it cannot link to `Y`.  
   Symbols: `B = Y + r·G`.
3. **Sign.** The mint multiplies the blinded point by its secret `k` and returns the blinded signature. Scalar multiplication distributes over addition, so the mask appears as `rK`.  
   Symbols: `C′ = k·B = kY + rK`.
4. **Unblind.** The wallet subtracts `rK` using its saved `r` and the mint's public `K`. The mask cancels, leaving the mint's signature on `Y`.  
   Symbols: `C = C′ − rK = kY`.
5. **Redeem.** The wallet or recipient presents `x` and `C`. The mint checks that `k·hash_to_curve(x) = C`, and if valid and not already spent adds `x` to the spent-secret list and accepts the spend.[2]

The mint never saw `Y` at issuance, but it sees `x` at redemption. That is deliberate: redemption must reveal a **spend identifier** so the mint can look it up in its **spent set** and reject a second spend. Blindness separates issuance from spend; it does not hide the spend identifier from the mint at redemption.

## Current snapshot: BLS12-381 v3 multiplicative blinding

The v3 snapshot keeps the “blind, sign, unblind” shape but replaces additive masks with multiplicative ones and adds a pairing check.[1]

1. **Setup per amount.** The mint has secret scalar `a` for each denomination and publishes `K = a·g2` in `G2`. The wallet computes `Y = hash_to_curve_G1(x)` in `G1`.
2. **Blind.** The wallet picks a random nonzero scalar `r` and sends `B_ = r·Y`, scalar multiplication in `G1`.
3. **Sign.** The mint returns `C_ = a·B_`. It still never sees `Y`.
4. **Unblind.** The wallet multiplies by the inverse of `r`: `C = r⁻¹·C_ = a·Y`. No subtraction is used; the mask disappears because `r⁻¹·r = 1` in the scalar field.
5. **Verify.** Anyone holding the mint's `K` for that amount checks the pairing equality `e(C, g2) = e(Y, K)`. By bilinearity it holds exactly when `C = aY`, without revealing `a`.[1]

In prose shorthand the whole line is `B = rY`, `C′ = aB`, `C = r⁻¹C′ = aY`; the snapshot's JSON field names are `B_` and `C_`.

**Two different keys on two different curves.** In this snapshot the mint's blind signature is on BLS12-381 (`a`, `K = a·g2`), while `Proof.secret` is a secp256k1 public key (`K = k·G`) whose private scalar `k` signs the spending transaction with Schnorr. Verifying the blind signature proves the coin was issued; verifying the Schnorr witness proves the spender may spend it. They are separate layers, and both are classical in the v3 snapshot.[1]

## What paying reveals, and what it does not

- At **issuance**, the mint sees `B_` for v3 (or `B_` and `B_pq` for v4) plus the amount and keyset id; it does not see `Y` or `x` in the v3 construction.[1][5]
- At **spend**, the proof exposes the secret bytes `x` and the signature, and the mint checks the spent set keyed by the coin's `Y`/secret. This is the spend identifier. The mint must see it to stop double spends.[1]
- A spent set is not a record of identity; it is a list of already-spent coin identifiers. Privacy fails if one identifier can be linked back to its issuance transcript, or if metadata correlates the events. A zero-knowledge spend proof keeps the issuance transcript hidden while still revealing a spend identifier the mint can record.
- A **proof** carries the spendable coin data; a **token** is a container of proofs; a **key** verifies or authorizes; a **secret field** that names a public key is still bearer material — whoever learns its private key can spend the coin.

**Two post-quantum drafts, two different questions.** Cashu has two live proposals and they touch different parts of this page's vocabulary. **NUT-501** changes the mint's blind signature: Keyset V4 makes it hybrid, with a post-quantum half alongside BLS12-381. **PR #504** leaves issuance alone and adds a SHRINCS hash-based fallback to the `secret` spend path. A fallback on the secret is not post-quantum issuance; [the drafts page](pq-blind-cashu.md) separates them.

**Exercise:** cover the right side of the figure. Say out loud what `B`, `C′`, `C`, `r⁻¹` and `e(C, g2)` do in each era. Then check whether your sentence matches the version byte on the keyset. Next: [blind post-quantum signatures](pq-blind-signatures.md), then [how blind PQ fits in Cashu](pq-blind-cashu.md).

## Sources

[1] https://github.com/cashubtc/nuts/blob/14cda7b1b5af4ad9d9c6e5dc029b7debb59572d3/00.md — v3 BLS12-381 notation, `hash_to_curve_G1`, secret bytes, Schnorr signing rule, pairing check (fetched 2026-12-17).
[2] https://github.com/cashubtc/nuts/blob/14cda7b1b5af4ad9d9c6e5dc029b7debb59572d3/legacy/00.md — historical BDHKE equations and redemption (fetched 2026-12-17).
[3] https://github.com/cashubtc/nuts/blob/14cda7b1b5af4ad9d9c6e5dc029b7debb59572d3/02.md — keysets, per-amount keys, V3 keyset id version byte `02` (fetched 2026-12-17).
[4] https://raw.githubusercontent.com/cashubtc/nuts/refs/pull/501/head/02.md — V4 keyset id version byte `03` in the open NUT-501 draft (fetched 2026-12-17).
[5] https://raw.githubusercontent.com/cashubtc/nuts/refs/pull/501/head/501.md — NUT-501 draft, fresh `r_pq` and v4 fields (fetched 2026-12-17).
