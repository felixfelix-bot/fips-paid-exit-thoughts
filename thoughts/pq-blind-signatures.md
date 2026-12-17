---
title: "6. Blind post-quantum signatures: no subtraction trick"
description: "Why PQ signatures need commitments and proofs, what the four published families assume, and what their sizes do and do not say."
status: "Educational series · literature snapshot, no audited deployment"
date: 2026-12-17
---

# Blind post-quantum signatures: no subtraction trick

[Previous: decoding the Cashu notation](pq-cashu-cryptography.md). Lesson 3 showed how classical blind issuance uses algebra to remove a mask, and left the post-quantum problem open. This page explains the pattern behind the published options and compares four research families. Nothing here is audited or deployed.

![Generic blind post-quantum signature pattern: commit, ordinary signature, keep hidden, prove and spend.](assets/pq-blind-signature-flow.svg)

## Glossary first

- **Ordinary signature** — A signature that authenticates a message. It is not blind: the signer sees the message it signs.
- **Blind signature** — A protocol where the signer signs a hidden or committed message without learning which message it signed. Later, the holder can show a valid signature without letting the signer link it to the issuance session. Unforgeability and blindness are separate promises.
- **Commitment** — A sealed envelope in cryptographic form. **Hiding** means the signer cannot read the choice; **binding** means the wallet cannot later open it as a different choice. The **opening** is the secret data used to open it.
- **NIZK (non-interactive zero-knowledge proof)** — A one-shot proof that a statement is true without revealing the hidden data, called the **witness**. Completeness means honest proofs verify; soundness means false statements cannot be proved except with negligible probability; zero knowledge means the proof reveals nothing beyond the statement.
- **Fischlin-style pattern** — A generic compiler that builds a blind signature from three pieces: a commitment, an ordinary signature, and a NIZK proof. It does not need a group operation that removes a blind mask.
- **ROM and QROM** — In the **random-oracle model (ROM)**, a hash function is treated as an ideal public random function and the attacker makes classical queries. In the **quantum random-oracle model (QROM)**, the attacker may query on quantum superpositions. A proof in the ROM is not automatically a proof in the QROM.
- **One-more unforgeability** — Suppose an attacker completes `q` signing interactions, where `q` counts the sessions it finished. It must not be able to produce `q + 1` distinct valid signed messages except with negligible probability. Ordinary signature unforgeability does not answer this blind-signing game.
- **Concurrency** — Security survives many interleaved or simultaneous signing sessions, including a malicious wallet that reorders messages or opens sessions in parallel. A sequential-session proof is not automatically a concurrency proof.
- **VOLE-in-the-Head / MPC-in-the-Head** — A proof technique that has parties simulate a computation, commit to their views, and open selected views; the unopened information preserves secrecy. It is used to prove statements about hashes and signatures.
- **Issuance communication vs showing size** — Issuance communication is the traffic exchanged to obtain the blind signature. Showing size is the signature or proof sent later to a verifier. They are different measurements and must not be added or compared as if they were one number.

## Why there is no mask to subtract

The historical cancellation in lesson 3 depended on linear group algebra: the wallet added a random group element, the mint multiplied the result by its secret scalar, and the wallet subtracted the public mask. The signature lived in the same group and the operation distributed over addition. That gave a direct unblinding formula.

Post-quantum signatures such as hash-based, multivariate, code-based and lattice schemes do not provide a general public operation that takes a signature on a blinded message and turns it into a valid signature on an unseen message while removing the blinding. Blind the input bytes naively before hashing or signing, and the signer's signature is over those blinded bytes; changing the message later breaks the signature. Seal the message in a plain hash commitment, and the issuance transcript is hidden until the commitment, opening and signature are revealed at spend — and then the mint can match its record (lesson 3).

This does not prove that blind post-quantum signatures are impossible. It says the simple cancellation route is not available, so constructions use commitments and proofs, change the signature scheme, or exploit a trapdoor and a proof system. Lattice schemes also have a distribution issue: an arbitrary shift of a sampled secret can change the distribution, invalidate bounds, or leak information. For that reason, published constructions analyse the shifted distribution rather than assuming naive blinding is safe.

## The generic pattern in words

The figure shows the workflow. Read it as five steps, with no symbols:

1. **Commit.** The wallet seals the coin secret in a commitment. The mint receives only the sealed value. Hiding stops the mint reading the coin; binding stops the wallet swapping in a different coin later.
2. **Sign.** The mint applies an ordinary post-quantum signature to the commitment, or to a target derived from it. The mint never needs to see the coin secret.
3. **Keep hidden.** The wallet keeps the opening and the signature secret. There is no group-algebra mask to subtract here; the hidden data simply never travels with the later proof.
4. **Prove and spend.** The wallet sends a NIZK proof that a valid signature exists on a commitment to this coin, bound to the claimed spend identifier and denomination. The mint or verifier checks the proof and records the identifier in the spent set. Revealing the commitment or signature instead would restore the link to issuance.
5. **Check the binding.** The proof must bind the spend identifier to the same hidden signed material. Otherwise one issuance could generate several accepted identifiers, turning one coin into many.

This is the Fischlin-style idea. The hash-and-sign compiler of ePrint 2025/895 adds a **commit-append-and-prove** system, a commitment that can be updated before proving, so the framework can be applied to existing post-quantum hash-and-sign signatures rather than requiring a special blinding formula.[2]

## What the security words actually require

- **One-more unforgeability** is stronger than “the mint cannot forge its own coins” and different from ordinary signature security. The attacker chooses what to get signed during blind sessions; after `q` completed sessions it must still fail to produce more than `q` distinct valid signed messages. Denomination binding and accounting are additional requirements in ecash.
- **Concurrency** asks whether that guarantee survives interleaving. A mint serves many wallets at once, and a malicious wallet can open multiple sessions, delay replies, and order messages to try to share one issuance across several outputs. “Concurrently secure” in a construction's title refers to this adversarial scheduling, not to ordinary parallel implementation speed.
- **Blindness** protects the honest holder from a signer that records the issuance transcript and later sees the spent signature. Unforgeability without blindness gives a signature scheme that is not private ecash; blindness without unforgeability lets a wallet mint extra coins.

## Hashes are modeled, so do not overclaim the quantum model

The ROM and QROM are proof assumptions, not implementation details. Treating a hash as an ideal random function with classical queries is a model; a quantum attacker can query superpositions, and reductions that only work for classical queries may not transfer. The fetched abstracts make the limit visible:

- The hash-based blind-signature paper states a proof in the **programmable random-oracle model**.[1]
- The hash-and-sign compiler paper states its guarantee relies on the underlying signature's unforgeability and the **random-oracle model**.[2]
- The PoMFRIT paper that we fetched uses the random-oracle model in its proofs; the fetched text does not claim a QROM theorem.[3][4]
- The BRaccoon abstract makes no QROM claim; its security assumptions are stated for its lattice construction, and the full proof was not audited here.[5]

None of these results should be upgraded to “proven in the QROM” from the fetched material. A PQ ingredient plus a classical ROM theorem is not a QROM theorem.

## Four published families

### 1. Hash-based blind signatures — ePrint 2025/2097

- **What it is:** “Hash-Based Blind (Multi)Signatures”, instantiating Fischlin's generic construction, proving security in the programmable random-oracle model, and extending the result to blind multisignatures. The fetched page lists PKC 2027 publication info, a last revision on 2026-12-16, and three proof-of-concept instantiations.[1]
- **Trust assumption:** security based only on symmetric-key primitives such as hash functions and pseudorandom functions, a conservative assumption profile among quantum-resistant options. The fetched proof model is a programmable ROM, not QROM.[1]
- **Sizes and status:** the fetched abstract gives no byte sizes; this page does not invent any. Research prototype, not audited or deployed.

### 2. Blinding post-quantum hash-and-sign — ePrint 2025/895

- **What it is:** “Blinding Post-Quantum Hash-and-Sign Signatures”. Compiles any post-quantum hash-and-sign signature into a blind signature using commit-append-and-prove systems and MPC-in-the-Head NIZK proofs. The fetched page lists IEEE S&P 2026.[2]
- **Sizes:** blind UOV signatures range from **3.8 KB to 11 KB**, which the abstract reports as smaller than the 22 KB lattice-based blind signatures it compares against. Wave sizes are not stated in the fetched abstract; no numbers are supplied here.[2]
- **Trust assumption:** unforgeability of the underlying hash-and-sign signature plus the random-oracle model. It does not claim QROM security in the fetched abstract. Research prototype, not audited or deployed.

### 3. PoMFRIT — USENIX Security 2026 and ePrint 2026/109

- **What it is:** “Concretely Efficient Blind Signatures Based on VOLE-in-the-Head Proofs and the MAYO Trapdoor”. Combines VOLE-in-the-Head zero-knowledge proofs with the MAYO signature trapdoor, and implements multiple security/performance variants. The ePrint page lists a preprint; the USENIX Security 26 page lists the 35th USENIX Security Symposium (2026) with the same title and abstract.[3][4]
- **Sizes:** issuance needs **0.45 KB** of communication for blind signatures of size **6.7 KB**; showing a blind signature takes **under 76 ms** for the conservative 128-bit construction in the abstract.[4]
- **Trust assumption:** VOLE-in-the-Head proof for SHA-3-family hashes plus MAYO; the fetched USENIX text discusses one-more preimage assumptions and models hashes as random oracles. No QROM claim appears in the fetched text.[3][4]
- **NUT-501 variant:** the NUT-501 draft adopts the PoMFRIT approach with a different instantiation: NIST Round 3 UOV `ov-Ip-pkc` signatures plus FAEST-EM-128s v3 VOLE-in-the-Head proofs over `Keccak-p[800, 12]`. The draft lists a **46,591 B** PQ key, **119 B** raw `C_pq_`, and proofs of **2,696 + 6,413·k bytes** for `k = 1..16` notes (9,109 B for one note, 15,522 B for two). These are draft specifications, not audit results; page 7 covers the Cashu integration.[6]
- **Status:** published paper and open draft integration; no audited deployment.

### 4. BRaccoon — ePrint 2026/1084

- **What it is:** “BRaccoon: Concurrently Secure Blind Lattice Signatures from Raccoon”. The fetched abstract calls it the first concurrently secure lattice-based realization of the “blind signatures from a signature assumption” paradigm of Fuchsbauer and Wolf. It builds on the rejection-free Raccoon lattice signature; signatures keep Raccoon's algebraic format and verification relation. Blinding is introduced at the commitment stage, with linearly homomorphic encryption and NIZK proofs, and a modified Raccoon* analysis accounts for the distributional shift from Gaussian sampling.[5]
- **Sizes and model:** for up to **2^32 signing queries**, the abstract estimates **approximately 862 KB total communication**. That is total communication over the stated query bound, not a single signature size. The concrete instantiation retains SHA3-256 and SHAKE256 and uses the ZK-LaBRADOR toolkit. The abstract does not claim QROM security; the printed protocol retains rounding while the one-more-unforgeability analysis uses non-rounded versions.[5]
- **Trust assumption:** lattice assumptions around the Raccoon signature family plus NIZK soundness; concurrency is addressed by the construction and proof claimed in the paper, not independently audited here. Research preprint; not audited or deployed.

## Practical reading of the sizes

- **Do not compare unlike bytes.** PoMFRIT's 0.45 KB is issuance traffic; 6.7 KB is the blind signature size; 862 KB in BRaccoon is total communication for up to 2^32 signing queries; NUT-501's 9,109 B is a one-note spend proof in a draft integration. They are different measurements on different schemes.[3][5][6]
- **Do not infer device fit from a byte count.** A large transcript may stream, proof generation may dominate CPU and peak RAM, and the hardest operation may be on the wallet rather than the mint. Measure the exact implementation, parameter set and device.
- **Do not infer post-quantum security from a post-quantum-looking ingredient.** Check the unforgeability notion, blindness definition, concurrency model, random-oracle model and whether anything has been independently reviewed or deployed. None of the four families above is audited or deployed here.

**Exercise:** for each published family, write one sentence saying what the signer sees at issuance, what the verifier sees at spend, and what assumption the proof still needs. If a sentence contains “QROM”, check where that claim came from. Next: [how blind PQ fits in Cashu](pq-blind-cashu.md).

## A different kind of proposal: a post-quantum fallback for the spend path

Not every post-quantum proposal in Cashu is about blind issuance. The other live draft, PR `cashubtc/nuts#504` ("SHRINCS leaves", leaf version `0x01`), keeps the mint's blind signature exactly as it is and adds a **hash-based spending condition** to the proof's secret.

- **What SHRINCS is:** a hash-based signature scheme built from SHA-256, so its security rests on hash functions rather than on curves or lattices.
- **What the draft adds:** a proof keeps its normal secp256k1 key path and gains a SHRINCS leaf alongside it, usable once the mint stops accepting secp256k1 spends.
- **Why it exists:** the coin's `secret` field is itself a secp256k1 public key. If a quantum attacker can break that curve, the spend path is exposed even if issuance was fine.
- **What it does not do:** it does not change issuance, does not hide the issuance transcript, and does not make the mint's blind signature post-quantum. It is a fallback on *spending conditions*, not a blind signature.[7]

The draft carries its own warnings: a SHRINCS key reused across several proofs is linkable by the mint, and reusing a stateful counter value lets anyone who holds two signatures forge a third. The SHRINCS BIP is still a draft and its security proof is marked TODO.[7]

**Keep the two separate:** NUT-501 changes what the mint signs (hybrid blind issuance). PR #504 changes what the secret can be spent with (a hash-based fallback). A post-quantum fallback on the secret is not evidence that issuance is post-quantum, and a hybrid keyset is not automatically a fallback for every old secret.

## Sources

[1] https://eprint.iacr.org/2025/2097 — fetched 2026-12-17; abstract, programmable ROM claim, PKC 2027 metadata.
[2] https://eprint.iacr.org/2025/895 — fetched 2026-12-17; abstract, CAP systems, 3.8–11 KB UOV range, IEEE S&P 2026 metadata.
[3] https://eprint.iacr.org/2026/109 — fetched 2026-12-17; abstract and history (received 2026-01-23, approved 2026-01-25).
[4] https://www.usenix.org/conference/usenixsecurity26/presentation/baum and https://www.usenix.org/system/files/usenixsecurity26-baum.pdf — fetched 2026-12-17; USENIX Security 26 metadata, 0.45 KB / 6.7 KB / <76 ms figures, random-oracle model text.
[5] https://eprint.iacr.org/2026/1084 — fetched 2026-12-17; abstract, ~862 KB for up to 2^32 queries, Raccoon/Raccoon* and concurrency claims.
[6] https://github.com/cashubtc/nuts/pull/501 and https://raw.githubusercontent.com/cashubtc/nuts/refs/pull/501/head/501.md — fetched 2026-12-17; open NUT-501 draft, UOV + FAEST-EM-128s v3 instantiation and byte sizes.
[7] https://github.com/cashubtc/nuts/pull/504 — opened 2026-12-12 by robwoodgate, open draft; SHRINCS leaves (leaf version 0x01), fallback on spending conditions and its warnings. Discussed in [how blind PQ fits in Cashu](pq-blind-cashu.md).
