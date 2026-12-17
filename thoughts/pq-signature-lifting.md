---
title: "Signature lifting: can a seed outlive a broken signing key?"
description: "A beginner's guide to seed lifting, hidden-public-key lifting, their limits, and open migration research."
status: "Research explainer · not a Bitcoin recovery feature"
date: 2026-12-17
---

# Signature lifting: can a seed outlive a broken signing key?

**Short answer:** sometimes a wallet contains a secret that remains hard to recover even after its elliptic-curve signing key is broken. Signature lifting changes how authorization is proved, using that surviving secret. It does not repair elliptic curves or automatically return stolen bitcoins.

This explains the research idea, not a feature you can assume Bitcoin nodes accept. Start with [the vocabulary-first introduction](pq-one-foundations.md) if Shor, signatures or public keys are unfamiliar.

**Status:** the two papers discussed below are Cryptology ePrint Archive preprints; the newer one reports a prototype implementation. Neither changes Bitcoin's consensus rules, and no seed-lifting recovery feature is deployed in Bitcoin.

## Vocabulary first

- **Signature:** evidence authorizing a message using secret key material; it does not encrypt the message.
- **Shor:** a quantum attack that could recover an elliptic-curve private key from its public key.
- **Private key (scalar):** the integer used to sign; Shor can recover this curve scalar from an exposed public key.
- **Seed phrase / mnemonic:** words encoding random entropy; in BIP39 a checksum is appended, and the phrase is usually the human-readable recovery backup.
- **Seed:** secret starting value for key derivation. In BIP39 it is derived from the mnemonic and an optional passphrase.
- **BIP32 / BIP39:** widely used Bitcoin standards for hierarchical key derivation and mnemonic seed phrases.
- **Entropy:** unpredictable randomness measured in bits. Expanding a short seed into a longer value does not create more.
- **HD wallet:** a hierarchical deterministic wallet; a tree of keys reproducibly generated from starting secrets.
- **Derivation path:** the sequence selecting one key in that tree.
- **Hardened derivation:** derivation that uses private parent material, so a public parent key alone cannot derive the child.
- **Extended public key (xpub):** a public key plus a chain code from which non-hardened child public keys can be derived.
- **One-way function:** easy to compute forward, believed hard to reverse. Here we need hardness against quantum attackers too.
- **Grover:** a quantum search method that can reduce an unstructured N-candidate search to about √N checks, given a way to test each candidate.
- **ML-DSA:** a standardized post-quantum signature scheme.
- **Witness:** the secret information that makes a proof's claim true.
- **Zero-knowledge proof:** demonstrates a claim about a hidden witness without revealing that witness.
- **UTXO:** an unspent transaction output—a particular coin with spending conditions.
- **Consensus rules:** the transaction-validation rules enforced by the network.

## Reading map

1. [The secret that Shor does not automatically recover](#the-surviving-secret)
2. [What lifting changes](#what-lifting-changes)
3. [Two different routes](#two-routes-not-one)
4. [Why an attacker cannot simply search the seed](#why-an-attacker-cannot-simply-search-the-seed)
5. [Bitcoin: seed holder versus attacker](#bitcoin-example-the-seed-holder-versus-the-quantum-attacker)
6. [What is not possible](#what-this-does-not-do)
7. [Research and open questions](#research-and-open-questions)
8. [A useful learning experiment](#a-useful-learning-experiment)

## The surviving secret

The chain is **seed → derivation (path plus hash steps) → private key (a curve scalar) → public key → address/output**:

<figure class="wide-scroll"><a class="fig-open" href="assets/pq-lift-secret.png"><img src="assets/pq-lift-secret.svg" alt="A seed generates a signing key and public key; Shor reverses the curve relationship, not automatically the seed derivation."></a><figcaption><span class="hint">Scroll or tap for full size.</span> A seed generates a signing key and public key; Shor reverses the curve relationship, not automatically the seed derivation.</figcaption></figure>

- **Owner:** knows the seed and the required derivation information.
- **Quantum attacker:** may recover the individual signing key (curve scalar) from the exposed public key.
- **Remaining obstacle:** finding seed material that satisfies the prescribed derivation is a different problem from solving the curve relationship.

This is not a guarantee about every wallet. Address reuse, exposed extended public keys, non-hardened derivation and missing metadata all change the exposure model. The next sections make those distinctions concrete.

## What lifting changes

The signature-lifting paper asks whether an existing secret-to-public relationship contains a quantum-resistant one-way step. If so, an appropriate proof-based signature can use that step instead of relying on the now-vulnerable curve relationship. Its construction builds on Picnic, a proof-based signature framework.[12]

Signature lifting is the general technique. **Seed lifting** is one instance: the one-way step is HD key derivation. **Hidden-public-key lifting** is another: the step is a hash of a not-yet-published public key. The routes below separate them.

Conceptually, a lifted signature says:

> I know the qualifying hidden material behind this existing public value, and I authorize this exact message.

- The **existing public value** anchors the proof; an attacker cannot choose an unrelated one.
- The **message** must be bound to the proof; copying a proof must not authorize a new destination.
- The **hidden material** must remain inaccessible after the assumed quantum break.
- The **proof system** must itself provide the needed quantum-security guarantees.

Simply making a fresh ML-DSA key and signing it with the old Bitcoin key does not achieve this. After Shor recovers the old key, the attacker can perform that same binding with their own new key.

## Two routes, not one

### Route A: hidden-public-key lifting

Some coin formats initially expose a hash of a public key rather than the public key itself. A **hash** is a fixed-length summary; a **preimage** is an input that produces it.

- Public anchor: the existing public-key hash.
- Hidden material: the public key that hashes to it.
- Idea: prove knowledge of that preimage without exposing it through the proof.
- Limitation: this particular advantage disappears if the attacker already knows that public key. An address being hashed does not prove its key was never exposed elsewhere.[12]

Surprisingly, the witness here can be something called a *public* key: it functions as a secret only while it has not actually been published. The security budget also depends on the hash's length and exact construction, not merely the label “hash-based.”

### Route B: seed lifting

Seed lifting uses a one-way step in the derivation of wallet keys. It can apply even when the leaf public key is exposed, provided the required earlier secret remains protected under the construction's assumptions.[12]

**Important correction to the simple explanation:** seed lifting does not necessarily mean a zero-knowledge proof of the entire BIP39/BIP32 calculation with every intermediate kept hidden.

In Definition 3 of the original paper's v2, the lifted signature includes a proof, the master-secret value `msk`, and the derivation path. The verifier checks the derivation from that master value openly, while the proof protects an earlier preimage in the key-derivation process.[12]

That choice can make proving less expensive, but discloses sensitive material. **Do not export a live master secret to try this.** Protecting the original seed is not the same as protecting every descendant classical signing key. A construction's transition assumptions and exposure consequences must be examined together.

## Why an attacker cannot simply search the seed

**Grover's algorithm** speeds up unstructured search, but only when the attacker has a **checking predicate**: a way to test whether a candidate seed produces the target key. For a known Bitcoin output, that test could derive the candidate seed along the suspected path and compare the resulting key or address with the UTXO. This is different from Shor: Shor exploits the curve equation to recover a scalar; Grover tries candidate secrets.

- **Predicate:** without a usable check, a quantum search has no target to recognize. Wallet type, path, passphrase rule and output script can all affect it.
- **Entropy:** a uniformly random 128-bit seed gives about 2^128 classical guesses but roughly 2^64 Grover queries; 256 bits gives about 2^128 quantum queries. These are idealized query counts, not wall-clock attack times.
- **BIP39 checksum:** the mnemonic checksum detects some transcription errors; it does not add secret entropy.[15] A weak human passphrase may be easier to guess than the mnemonic.
- **Derivation:** the candidate must be run through the exact derivation. If the path or wallet metadata is unknown, the attacker may have to search those possibilities too.

![A candidate seed must be derived and checked against the target UTXO; entropy sets the size of the search space.](assets/pq-lift-search.svg)

Seed entropy alone is not a proof of safety, and a strong one-way derivation alone is not a proof either. The paper's security argument assumes specific one-wayness and proof properties; practical resistance depends on the exact wallet and parameters.[12]

## Bitcoin example: the seed holder versus the quantum attacker

**The use case:** you still control the recovery material for a Bitcoin wallet, but a sufficiently capable quantum attacker has recovered one exposed elliptic-curve private key. Can Bitcoin distinguish you?

- **Under an ordinary signature-only spending condition:** no. Both of you can create an accepted signature with that private key.
- **Under a suitably designed seed-lifting recovery rule:** potentially. You may know an earlier derivation secret that the attacker cannot recover from the leaf private key.
- **With no rule change:** possessing that extra secret does not give you an extra spending right that nodes recognize.

A conceptual full-derivation proof would say:

> I know hidden seed material and an allowed derivation path that produce the key controlling this specific UTXO. I authorize this exact transaction, including its destination and amounts.

This statement must match the actual output's spending conditions, not merely a displayed address. In practice the proof must bind the **exact UTXO** (the output being spent) and the **exact transaction** (its inputs, outputs, amounts and fee), so that a valid proof cannot be replayed to a different destination. For outputs involving scripts, multiple keys or key tweaks, it must also establish the relevant connection to the output. A simple single-key sketch does not cover every Bitcoin output type.

**What stays private in this conceptual version:** the seed and other witness material. **What becomes public:** the UTXO being spent, the authorized transaction and the proof. A transaction-bound proof cannot simply be copied and redirected to an attacker's address. Broadcasting the same authorized transaction is not the same as stealing its outputs.

This full-derivation sketch explains the owner's extra knowledge; it is **not the exact original seed-lifting construction**. As explained above, that construction reveals a master-secret intermediate and proves knowledge of an earlier preimage.[12] Different constructions trade proof cost against disclosure. Do not treat them as equivalent wallet recovery procedures.

### Which Bitcoin coins could qualify?

- **Exposed public key, qualifying seed derivation:** the seed route may retain a protected witness even after Shor recovers the leaf key. This is the case motivating your question.
- **Public-key hash, key still unknown to the attacker:** hidden-public-key lifting is a different possible route. Address reuse or prior disclosures can remove this advantage.
- **Standalone imported private key with no qualifying earlier secret:** seed lifting cannot manufacture a seed history. Knowing only the same private key the attacker recovered gives no extra distinction.
- **Multisignature or more complex scripts:** recovery must preserve the intended authorization policy. One participant proving their seed is not automatically permission to bypass the other participants.

These are eligibility categories, not an exhaustive audit of Bitcoin script types or deployed wallets.

### Derivation paths are part of the rule

A recovery rule cannot say only “a seed that reaches this key.” It must define the allowed derivation path and output type: network/coin type, account, change and address index, plus the script or address format.[14] Missing or ambiguous metadata can make a valid proof impossible to check, or let it authorize the wrong output.

- **Hardened steps** require private parent material and stop an xpub from generating that branch. They can limit what an attacker derives from a leaked xpub, but they do not make a leaked seed or private parent key safe.
- **Non-hardened steps** allow child public keys to be derived from an xpub. If one non-hardened child private key later leaks, someone who also has the parent xpub can recover the parent private key and thereby sibling keys. The child key alone does not expose the parent; the xpub is the extra ingredient.
- **Imported keys** may have no seed, path or derivation history at all. A seed phrase elsewhere in the wallet does not supply a witness for them.

### Before theft, during migration, after theft

1. **Before old signatures become breakable:** move funds under an available, agreed PQ spending mechanism or establish an accepted recovery commitment. This is the cleaner migration window; do not assume such a mechanism exists merely because a research paper describes one.
2. **After the break, with the UTXO still unspent:** a consensus-adopted recovery rule might require a qualifying lifted proof. It must also disable or restrict the old vulnerable spending route for those coins; otherwise the attacker simply uses that route first.
3. **After a confirmed attacker spend:** the original UTXO is consumed. Proving knowledge of its seed does not recreate it or give you the private key for the attacker's new output. Restitution, rollback or exceptional reassignment would require separate network policy, with consequences for subsequent recipients and transaction history.

**Bitcoin-specific bottom line:** lifting can potentially distinguish knowledge of surviving derivation material from knowledge of a recovered curve key. It does not prove legal ownership, protect a stolen seed, or override Bitcoin's ledger and validation rules. Adoption requires a fully specified consensus proposal and agreement; this article does not claim an activated Bitcoin recovery feature.

## What this does not do

<figure class="wide-scroll"><a class="fig-open" href="assets/pq-lift-rules.png"><img src="assets/pq-lift-rules.svg" alt="A recovery proof needs network recognition: unspent coins and already-spent coins are different cases."></a><figcaption><span class="hint">Scroll or tap for full size.</span> A recovery proof needs network recognition: unspent coins and already-spent coins are different cases.</figcaption></figure>

- **Not a repair for bare ECC.** If the only secret is the curve scalar that Shor recovers, the attacker knows the same secret as the owner. There is no surviving seed witness to assume into existence.
- **Not an automatic consensus upgrade.** Keeping the same public key or address does not mean keeping the same verification rules. The network must accept the new proof and close any vulnerable alternative spending route.
- **Not an extra optional lock.** If a coin can still be spent using only a forgeable old signature, the attacker ignores the stronger proof route.
- **Not retroactive recovery.** An already-confirmed spend consumes the old UTXO. A later seed proof cannot spend it again under normal rules. Undoing that history is a separate governance and recovery-policy decision.
- **Not proof of personal identity or purchase history.** It proves knowledge of a qualifying secret. A thief who stole the seed may also qualify.
- **Not universal wallet coverage.** Imported keys, old independently random keys, multisignature arrangements and unusual derivations need their own treatment. A seed phrase somewhere in a wallet does not establish that every imported key came from it.
- **Not a reason to postpone migration.** Availability, costs, consensus acceptance and usable recovery procedures are not guaranteed.

## Research and open questions

### 1. Original signature lifting and spending protocols

The original work develops both hashed-key and seed-derived cases. Its guarantees depend on stated assumptions, including idealized hash models that permit quantum queries. That is more specific than “hashes survive quantum computers.”[12]

It also studies **lifted FawkesCoin**, a spending protocol using commit–wait–reveal. A commitment fixes a transaction before it is revealed; a waiting period prevents an attacker from simply substituting a freshly chosen transaction after seeing the secret material. Lifted signatures help address miner payment and spam problems, and their on-chain use differs between normal and failure paths.[12]

This is not just adding a delay to existing Bitcoin. Fees, expiry, censorship, failed reveals and what secret information is disclosed all require explicit rules.

### 2. Newer work: separate derivation from signing

The ZKPoSP preprint, ePrint 2026/1508, proposes a reusable derivation proof plus a message-dependent signing proof. The goal is to avoid repeating the full derivation work for every message. It also introduces QBIP32, a new derivation scheme that explicitly maintains a secret witness.[13]

**Version matters:** the landing-page abstract inspected on 17 December 2026 reports a 7 December revision claiming hierarchical unforgeability in the quantum random oracle model, conditional on proof-system assumptions and specified key exposure. Older indexed text described quantum security as conjectured. This article reports the current abstract's claim; it is not an independent audit of that theorem.[13]

The abstract reports implementations and substantial proof sizes: roughly 0.50–0.55 MB for one derivation-proof implementation and 0.35 MB for its signing proof. Those are the authors' reported figures, not measurements performed here and not ESP32 benchmarks.[13] A fast desktop proof does not establish an inexpensive on-chain transaction or a microcontroller-capable prover.

QBIP32 is a proposal for a new derivation scheme, not proof that existing Bitcoin seeds were already generated using it. Separate backward-compatible claims from new-wallet design claims.

### 3. Questions still needing answers for a deployment

These are evaluation questions, not a claim that no researcher has addressed them:

- **Security:** which exact witness survives each combination of exposed public keys, chain codes and compromised child keys? Does security cover many related wallet keys and many observed proofs?
- **Proof assumptions:** are quantum zero knowledge and quantum-resistant soundness—the inability to prove a false claim—established for the exact instantiated system and parameters?
- **Privacy:** can derivation information reveal other addresses or endanger other coins? Can sensitive intermediate secrets stay hidden at an acceptable cost?
- **Compatibility:** which real wallet derivation standards, paths and script types qualify? How are missing metadata and backups handled?
- **Economics:** proof bytes, verifier work, spam resistance, fees, block capacity and failure-path costs.
- **Activation:** when are vulnerable old spends rejected, what recovery routes remain, and who is excluded by that choice?
- **Hardware:** prover and verifier RAM, runtime, side-channel behavior and implementation maturity. No ESP32 result is established in this article.

## A useful learning experiment

Use **disposable test secrets**, not a funded wallet:

1. Generate a seed-derived keypair using a specified derivation.
2. Give the test attacker the leaf private key. This simulates the *result* of a Shor attack; it is not a quantum-computing demonstration.
3. Show that both parties can make ordinary valid signatures.
4. Identify exactly which earlier secret the owner retains and the attacker lacks.
5. Evaluate a published proof implementation against a fixed message and destination. Test a changed destination, wrong derivation and reused proof.
6. Measure proof bytes, proving time, verification time and peak RAM separately.

A toy hash commitment can teach the idea but does not demonstrate Bitcoin recovery. The meaningful deliverable would be a reproducible security-boundary and feasibility report, followed by expert review—not a claim that coins are safe.

**Takeaway:** signature lifting changes what secret a signature proves you know. Seed lifting is one application. It can preserve a distinction between a seed holder and a curve-key attacker, but only where the mathematics, wallet history and spending rules all preserve that distinction.

Related: [paper backup length](pq-two-signatures.md#does-my-paper-backup-need-to-get-longer), [hash functions](pq-hash-functions.md), [blind coins](pq-three-blind-coins.md), and [ESP32 learning projects](pq-four-projects.md).

## Sources

[12] Or Sattath and Shai Wyborski, “Protecting Quantum Procrastinators with Signature Lifting: A Case Study in Cryptocurrencies,” Cryptology ePrint Archive, paper 2023/362 (revised 23 July 2024). [eprint.iacr.org/2023/362](https://eprint.iacr.org/2023/362) — research preprint; also [arXiv:2303.06754](https://arxiv.org/abs/2303.06754).

[13] Vincenzo Botta, Michal Pospieszalski, Emanuele Ragnoli and Justus Ranvier, “ZKPoSP: Post-Quantum Zero-Knowledge Proofs for Hierarchical Deterministic Wallets,” Cryptology ePrint Archive, paper 2026/1508 (last revised 7 December 2026). [eprint.iacr.org/2026/1508](https://eprint.iacr.org/2026/1508) — research preprint reporting a prototype; not a deployed Bitcoin rule.

[14] Bitcoin BIP32, “Hierarchical Deterministic Wallets.” [BIP32 specification](https://github.com/bitcoin/bips/blob/master/bip-0032.mediawiki) — deployed wallet derivation standard used for the path and exposure discussion.

[15] Bitcoin BIP39, “Mnemonic code for generating deterministic keys.” [BIP39 specification](https://github.com/bitcoin/bips/blob/master/bip-0039.mediawiki) — mnemonic entropy and checksum definition used above.

The two ePrint papers were read from their public landing pages, and the BIP32/BIP39 specifications from their public repositories, on 17 December 2026. The papers' claims are the authors'; this article does not independently verify the proofs or implementations.
