---
title: "1. What are we trying to keep secret?"
description: "A visual first lesson in hashes, keys, signatures and the quantum threat, starting with a balloon radio packet."
status: "Educational series · concepts, not deployment advice"
date: 2026-12-17
---

# What are we trying to keep secret?

A balloon broadcasts its position. You want everyone to read it, but you do not want anyone to impersonate it. A TollGate client has a different problem: it wants to prove payment without exposing its bearer secret to a listener. Cryptography begins by separating these goals, not by choosing an algorithm.

**Reading path:** this lesson → [hash and lattice signatures](pq-two-signatures.md) → [blind coins](pq-three-blind-coins.md) → [projects to build](pq-four-projects.md). No mathematics beyond multiplication is assumed. The diagrams are conceptual, not benchmark results.

## A fingerprint is not a signature

For a closer look inside the algorithms, read the illustrated companion: [Inside a cryptographic hash function](pq-hash-functions.md).

A cryptographic hash turns arbitrary bytes into a fixed-length digest. Anyone can compute it. We want it to be hard to recover an input from its digest (preimage resistance), find another input matching a given one (second-preimage resistance), or find any two different inputs with the same digest (collision resistance). These are different attack games.

![Three different promises: a public digest, a shared-secret MAC, and a public-key signature.](assets/pq-promises.svg)

Suppose a radio packet says `altitude=12000`. Sending its hash alongside it can detect accidental changes, but an attacker can change the altitude and compute a new hash. Nothing in that process establishes who sent it. A checksum or a hash is not an identity.

A **MAC**, such as HMAC, adds a shared secret key. The receiver can verify that someone holding that key authenticated the bytes. This is efficient, but every verifier holding the key can also forge messages. A network of public balloon listeners should not all receive the balloon's authentication secret.

A **digital signature** separates the powers: the private key signs; the public key verifies. Receivers can check packets without gaining the ability to create them. The public key still needs a trustworthy association with the balloon: an attacker's valid signature under an attacker's key proves nothing about your payload.

## Encryption, freshness and randomness

Encryption hides content. **Authenticated encryption with associated data (AEAD)** also rejects tampering. Associated data, such as a packet type, is authenticated without being encrypted. ChaCha20-Poly1305 is one standardized example; its nonce must not repeat under a key.[5] A nonce is a value used once, not necessarily a secret. Encryption alone does not stop someone replaying a previously valid packet: the application must authenticate and track a counter or another freshness mechanism.

A random secret is only as good as its generator. A timestamp is not a private key. Use the platform's properly initialized cryptographic random generator, not a simulator's pseudorandom function. Domain separation means labeling inputs so a hash used for a coin cannot accidentally be interpreted as a hash used for a firmware update. Unambiguous serialization matters too: concatenating `ab,c` and `a,bc` without lengths creates the same bytes.

## Why elliptic curves work

A curve group supplies points and a special addition operation over a finite field. Real implementations are not drawing smooth curves on graph paper. Choose a public base point G and a secret integer a. Compute A = aG by repeated doubling and addition. This is fast. Recovering a from A and G is the elliptic-curve discrete-logarithm problem, believed hard classically for appropriately chosen groups and parameters.

![Elliptic-curve key agreement: public points travel, private scalars stay home, both sides compute abG.](assets/pq-dh.svg)

Alice computes aB; Bob computes bA. Both obtain abG without transmitting a or b. A key derivation function turns the shared result into symmetric keys. This is the intuition behind elliptic-curve Diffie–Hellman, not a complete secure handshake: without authentication, a middleperson can establish separate keys with each side.

Schnorr signatures use the same group differently. Conceptually, a signer chooses a fresh secret nonce k, publishes R=kG, computes a hash challenge e from R, the public key A and the message, then returns s=k+ea modulo the group order. Verification checks sG=R+eA. The equation balances because A=aG. Reusing k on distinct challenges exposes a: subtract the two responses and solve. Production schemes specify exact encodings, nonce derivation and checks; this paragraph is not an implementation recipe.

## What the quantum threat changes

Shor's algorithm would solve the discrete-log problem efficiently on a sufficiently capable fault-tolerant quantum computer. It would recover a from A, breaking both this key agreement and these signatures. It does not merely make every classical attack twice as fast.

Grover's algorithm instead gives a quadratic query advantage for unstructured search. Searching a uniform 256-bit secret has a rough generic quantum cost of 2^128 queries. That is not a universal security estimate for SHA-256: collision finding is a different problem, and practical resources also matter.

**Post-quantum does not mean quantum hardware.** It means ordinary software using mathematical problems believed to resist known classical and quantum attacks. Symmetric encryption can remain useful with appropriate parameters while the public-key layer changes.

For encrypted archives, an adversary can record now and decrypt later if the key exchange eventually breaks. For signed telemetry, a future forgery does not automatically rewrite a trusted historical archive, but it does threaten future authentication and evidence without trustworthy time anchoring. These are different migration problems.

**Try explaining it back:** why can a public balloon listener verify a signature but not a MAC without gaining forgery power? Why does a signed old altitude still need a replay check? Next: [two ways to build post-quantum signatures](pq-two-signatures.md).

## Sources

[5] https://www.rfc-editor.org/rfc/rfc8439
