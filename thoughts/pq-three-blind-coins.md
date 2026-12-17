---
title: "3. How can a mint sign something it cannot recognize?"
description: "Blindness, Cashu's versioned constructions and the real post-quantum choices."
status: "Educational series · specification snapshot, not deployment survey"
date: 2026-12-17
---

# How can a mint sign something it cannot recognize?

[Previous: PQ signature families](pq-two-signatures.md). A signed voucher can be quantum-resistant and still completely traceable. If the mint records the serial it signed, it recognizes that serial when it returns. Blindness asks for something stronger: even the signing party should not be able to match a redeemed coin to its issuance transcript, within the scheme's stated threat model.

## Five separate promises

A coin needs authenticity, a spending capability, value conservation, double-spend handling and privacy. A mint must not issue more value than was paid for; a recipient must not mistake a valid signature for proof that no copy has been spent. Coins remain claims on an issuer: cryptography does not prove its reserves or compel redemption. The asset and unit, fees and redemption rules belong to the instrument's specification.

![Withdrawal hides the coin's identifying message; redemption reveals a spend identifier and checks the spent set.](assets/pq-coin-flow.svg)

Blindness is not invisibility. Denomination, timing, IP addresses, unusual keysets and small anonymity sets can correlate payments even if the cryptographic protocol is blind. An unconditional property of an ideal transcript is not an unconditional privacy guarantee for an application.

## The cancellation trick: historical Cashu BDHKE

The historical construction uses curve points and a random scalar r. The mint has secret k and public K=kG. The wallet maps a secret x to a point Y, then sends B=Y+rG. The mint returns C'=kB. The wallet subtracts rK:

`C = C' - rK = kY + krG - rkG = kY`.

The random mask disappears, but the mint's contribution remains. The mint sees B during issuance, not Y. For uniformly random r, B masks Y in the group. That algebra illustrates blindness, while a complete security claim also needs the protocol's checks and adversary model. This construction is **BDHKE, not blind Schnorr**. Its basic redemption check uses the mint's secret k; additional proofs used by wallets are a separate layer.

## The current specification snapshot is different

The NUT-00 snapshot inspected for this lesson, commit `14cda7b1b5af4ad9d9c6e5dc029b7debb59572d3`, describes blind BLS on BLS12-381 and separately uses secp256k1 Schnorr transaction signatures. This is a specification statement, not evidence that every deployed wallet or mint supports it.[6]

The blinding is multiplicative: B=rY; the mint returns C'=aB; the wallet multiplies by the inverse of r to obtain C=aY. Here r is nonzero and the inverse is in the scalar field. A pairing allows public verification: e(C,g2)=e(Y,K), where K=a·g2.[6] A pairing is a special map between groups with a bilinear relation; it makes this equality check possible without publishing a. It does not make the discrete-log problem quantum-resistant.

In that snapshot the field named `secret` contains a public key, and spending requires authorization by the corresponding private key. Reading the field name as “all the secret bearer material” would be wrong.[6] Replacing only the mint signature with a PQ scheme would leave that classical authorization layer to migrate too.

**Plain-language follow-ups:** [Cashu cryptography from zero](pq-cashu-cryptography.md) and [the live post-quantum Cashu drafts](pq-blind-cashu.md).

## Why a hash commitment is not enough

A commitment is a sealed choice: hiding means outsiders cannot learn the choice; binding means its creator cannot later open it as a different choice. A properly constructed salted hash commitment can provide these properties under stated assumptions. But ask what happens when the mint signs C=H(s || r) and the wallet later reveals s, r and that signature. The mint recomputes exactly the C it recorded. The message was hidden at issuance, but the two events remain linkable.

![A revealed signed commitment is linkable; a zero-knowledge proof keeps the commitment hidden while proving a bound spend identifier.](assets/pq-hidden-proof.svg)

A different route is a **zero-knowledge proof**: demonstrate knowledge of a valid mint signature on a commitment to a secret, without showing that signature, commitment or opening. The public statement binds a spend identifier and denomination to the hidden signed material. The mint records that identifier to reject duplicates. A proof must not allow the same coin to generate arbitrarily different accepted identifiers.

Completeness means honest proofs verify. Soundness means false claims cannot be proved except with negligible probability under the model. Zero knowledge means the proof does not disclose the hidden witness beyond the statement. Those are independent obligations. A working verifier is not proof of privacy.

Hash-based blind-signature research instantiates a generic commitment/signature/proof approach with hash-based components, including MPC-in-the-head.[7] That technique simulates parties jointly checking a computation, commits to their views, and opens selected views. The unopened information preserves secrecy; repeated consistency challenges make cheating unlikely. It can be expensive because the proof must account for the verification computation, not merely one hash.

## Four paths, four different compromises

- **Hash-secret voucher:** the mint records H(s), value and spent status. Reveal s to redeem. Very small and cheap, but linkable and dependent on the mint for validity checking.
- **Ordinary PQ-signed voucher:** public authenticity using ML-DSA or SLH-DSA; still linkable if the mint records the serial or signed commitment. Useful engineering baseline, not a private Cashu replacement.
- **Hash-based blind signature:** hide the signed material inside a suitable proof. A genuine research route; not established here as an ESP32-capable implementation.[7]
- **Specialized PQ blind signature:** exploit lattice, multivariate or code-based structure and a suitable proof protocol. The hash-and-sign compiler literature includes UOV and Wave; “hash-and-sign” does not mean “hash-only.”[8]

Lattice rejection sampling makes naive blinding risky: an arbitrary shift changes distributions and can invalidate bounds or leak information. That is a reason to use a studied construction, not a proof that lattice blindness is impossible. Likewise, lacking an algebraic unblinding operation does not prove hash-based blindness impossible.

**A fifth move that is not blind issuance.** A post-quantum *spending condition* can be added to a coin's secret without touching the mint's blind signature at all — Cashu's PR #504 uses a SHRINCS hash-based signature as such a fallback. It protects how a coin can be spent, not whether issuance is private or post-quantum. The [drafts page](pq-blind-cashu.md) keeps the two apart; do not read a secret-level fallback as evidence that blind issuance is post-quantum.

## What to check in a paper or draft

**One-more unforgeability:** after q signing interactions, can an attacker produce more than q distinct valid signed messages? Ordinary signature security alone does not answer this. In ecash, denomination binding and accounting add further requirements.

**Concurrency:** does the guarantee survive maliciously interleaved signing sessions? A mint serves many wallets, not one polite experiment at a time.

**Quantum model:** a classical random-oracle-model proof (ROM) treats hashes as ideal random functions with classical queries. QROM permits quantum oracle queries. A paper using PQ-looking ingredients and proving a classical ROM theorem has not thereby established all the quantum guarantees we want. The hash-based paper's abstract specifies a programmable ROM claim; this lesson does not upgrade it into a QROM theorem.[7]

**Cost boundaries:** separate withdrawal traffic, final coin size, proof generation, verification, key size and peak RAM. A large issuance transcript need not reside entirely in RAM, and it need not be the transmitted coin. Streaming must still be demonstrated. No ESP32 blind-wallet feasibility result is claimed here.

**Exercise:** draw what the mint records at withdrawal and redemption. Circle any identical value. Is it a deliberate double-spend identifier or an accidental withdrawal link? Next: [projects worth building](pq-four-projects.md). New companions: [Cashu cryptography from zero: decoding the notation](pq-cashu-cryptography.md), [blind post-quantum signatures](pq-blind-signatures.md) and [how blind PQ fits in Cashu](pq-blind-cashu.md).

## Sources

[6] https://github.com/cashubtc/nuts/blob/14cda7b1b5af4ad9d9c6e5dc029b7debb59572d3/00.md
[7] https://eprint.iacr.org/2025/2097
[8] https://eprint.iacr.org/2025/895
