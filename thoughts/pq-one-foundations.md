---
title: "1. What are we trying to keep secret?"
description: "Start here: a vocabulary guide, quantum attacks versus defenses, and the difference between key exchange, encryption and signatures."
status: "Educational series · concepts, not deployment advice"
date: 2026-12-17
---

# What are we trying to keep secret?

**The most important distinction: Shor is an attack. Post-quantum cryptography is a defense.** They are not two names for the same thing.

This page was revised after a beginner reader found the vocabulary came before the explanation. Start with the map below; the mathematics is optional.

## Vocabulary: read this first

- **Algorithm:** a step-by-step calculation. It can protect data or attack a protection.
- **Cryptography:** techniques for protecting information and checking who is authorized to create it.
- **Key:** a value used by a cryptographic algorithm. Some keys must stay secret; others are deliberately public.
- **Encryption:** hiding a message so someone without the right key cannot read it. **Decryption** restores the readable message.
- **Shared secret:** a secret value known to both communicating devices.
- **Key exchange / key establishment:** the process of arranging a shared secret. The devices can then use it to protect messages.
- **Digital signature:** evidence that a message was signed using a particular private key. It does not hide the message.
- **Authentication:** checking an identity or the source of a message. This needs a trustworthy connection between a key and its owner.
- **Classical computer:** an ordinary, non-quantum computer, including an ESP32.
- **Quantum computer:** a different kind of computer that can run certain special algorithms. It is not simply faster at everything.
- **Post-quantum cryptography (PQC):** protection designed to resist known attacks from both classical and quantum computers. It runs on ordinary hardware.

## Names: which are attacks, which are protections?

- **Shor's algorithm — ATTACK.** Pronounced “shore.” A quantum algorithm that threatens RSA and elliptic-curve cryptography. Not a post-quantum solution.
- **Grover's algorithm — ATTACK TOOL.** A quantum method that speeds up generic searching for secrets. It has a different effect from Shor.
- **Elliptic-curve cryptography (ECC) — EXISTING PROTECTION.** A mathematical family used for key exchange and signatures. Threatened by Shor on a sufficiently capable quantum computer.
- **ECDH — EXISTING KEY EXCHANGE.** Short for elliptic-curve Diffie–Hellman. A particular use of ECC.
- **Schnorr — EXISTING SIGNATURE.** A signature construction commonly used with elliptic curves. **Schnorr is not Shor.**
- **ML-KEM — POST-QUANTUM KEY ESTABLISHMENT.** Helps two devices obtain a shared secret. It does not itself encrypt your conversation or authenticate a person's identity.[1]
- **ML-DSA / SLH-DSA — POST-QUANTUM SIGNATURES.** Let devices sign messages and others check them. They are not encryption algorithms.[2][3]

You do not need to memorize every name. Keep the jobs separate: **establish a secret, protect a message, authenticate a message, or attack a system.**

## Contents

1. [Two different jobs: secrecy and authenticity](#two-different-jobs)
2. [Where key exchange fits](#where-key-exchange-fits)
3. [What Shor attacks](#what-shor-attacks)
4. [Shor versus Grover: inputs, method and mitigation](#shor-versus-grover-two-different-attacks)
5. [Hashes, MACs and signatures](#hashes-macs-and-signatures)
6. [Optional: the key-exchange picture](#optional-the-key-exchange-picture)
7. [What this means for our projects](#what-this-means-for-our-projects)

## Two different jobs

**A private conversation needs secrecy:** outsiders should not read it.

**A public balloon broadcast needs authenticity:** anyone may read its position, but nobody should be able to impersonate the balloon.

- Encryption addresses secrecy.
- Signatures address authenticity.
- Many systems need both.
- Neither automatically proves that a sensor reading is truthful.

## Where key exchange fits

Think of a private connection as three stages:

```text
1. ESTABLISH A SHARED SECRET
   Existing choice: ECDH
   Post-quantum alternative: ML-KEM
                 ↓
2. DERIVE MESSAGE-PROTECTION KEYS
   Turn the shared secret into keys for this connection
                 ↓
3. PROTECT THE MESSAGES
   Encrypt content and reject tampering
```

**Key derivation** means turning starting secret material into the keys a protocol needs. **Symmetric encryption** means both ends use shared secret key material, rather than a public/private keypair, to protect messages.

A **protocol** is the complete set of communication rules. It must also authenticate the other endpoint. Otherwise an attacker could establish one secret with you and another with your intended recipient, sitting between you.

**Authenticated encryption** combines secrecy with rejection of modified messages. One standardized example is ChaCha20-Poly1305.[5] You need not understand its internals yet: its job is different from ECDH or ML-KEM.

## What Shor attacks

In elliptic-curve systems:

- A **private key** is kept secret.
- A related **public key** can be shared.
- Computing the public key from the private key is easy.
- Recovering the private key from the public key is believed hard for classical computers at suitable sizes.
- Shor would make that recovery efficient on a sufficiently capable quantum computer.

**So yes: the key-exchange part can be vulnerable.** If an attacker recovers the secrets needed by an ECDH connection, its encrypted traffic can lose confidentiality—even without directly breaking the symmetric encryption algorithm.

**But not only key exchange:** elliptic-curve signatures are threatened too. Recovering a signing key allows impersonation.

The quantum computers needed for these attacks are not implied by every announcement about a quantum chip. The threat requires sufficient scale and error correction: techniques for making long quantum computations reliable.

**Grover is different:** it speeds up generic trial-and-error search. Very roughly, a search requiring N classical trials can require about the square root of N quantum queries in the idealized model. That is why secret sizes still matter. It does not mean all cryptography is broken or all practical attack times follow this simple formula.

**Post-quantum is the response:** choose algorithms designed to resist known quantum attacks, while preserving the jobs the application needs. See [the next lesson](pq-two-signatures.md).

## Shor versus Grover: two different attacks

**Shor exploits a mathematical structure. Grover speeds up searching guesses.** Neither is a post-quantum defense.

### Shor: work backwards from a public key

- **Input:** for the elliptic-curve case, an exposed public key and the curve parameters.
- **Method:** solve the mathematical problem connecting that public key to its private key.
- **Result:** recover a private key, then use it for the ordinary cryptographic operations.
- **Key-exchange consequence:** calculate the shared secret and potentially decrypt recorded traffic.
- **Signature consequence:** forge messages or authorized transactions. No connection handshake is necessary.

**Example:** a published Bitcoin verification key can be a target. If Shor recovers its private key, the attacker can create signatures satisfying that key's checks. Whether that permits a spend depends on the coin's complete spending conditions.

### Grover: search with a way to check the answer

Think of a combination lock:

- The possible combinations are candidate secrets.
- The lock provides a test: does this candidate work?
- Ordinary search tries candidates individually.
- Grover uses a quantum version of the test to make passing candidates more likely to appear when measured.

**A public key is optional. A usable checking rule is essential.** With no evidence distinguishing the target secret, Grover cannot identify which random secret belongs to you.

Possible checking rules include:

- **Known public key:** derive a public key from each candidate private key or seed and compare it with the target. For elliptic-curve private keys, Shor is the much stronger attack.
- **Known hash:** hash each candidate and compare with the target digest. This finds a matching input, not necessarily the original if multiple inputs match.
- **Encrypted data with known content:** check whether a candidate key reproduces the observed encryption. Enough evidence is needed to rule out accidental matches.
- **An authentication tag:** a cryptographic tamper-check attached to encrypted data can help test candidate keys. One short tag may admit many candidates; additional data can be necessary.

### What happens inside Grover?

1. **Prepare a superposition:** a quantum state representing possible candidates. This does not let the attacker read all answers at once.
2. **Mark passing candidates:** a checking circuit changes their quantum **phase**, a property governing how contributions combine.
3. **Amplify them through interference:** quantum contributions reinforce some outcomes and cancel others, increasing the chance of measuring a passing candidate.
4. **Repeat, measure, then check:** the measured candidate is tested normally.

The checking circuit is called an **oracle**. It is a calculation, not a magical source of the answer. It must support quantum operations: an ordinary website accepting one password attempt at a time is not automatically a Grover oracle. Offline attacks, where the attacker possesses the checking data, are the natural example.

### How much faster—and what do we do about it?

For N equally likely candidates with one passing answer:

- Ordinary generic search: work proportional to N.
- Grover: about the square root of N oracle queries.
- A query includes the checking computation; it is not one cheap CPU instruction.
- Multiple matching candidates change the search cost and what finding one actually proves.

For uniformly random secrets, the rough single-target query estimates are:

- **128 bits:** about 2^64 quantum queries.
- **256 bits:** about 2^128 quantum queries.
- **512 bits:** about 2^256 quantum queries.

These are idealized search costs, not practical quantum runtimes. Increasing from 128 to 256 bits of real random entropy provides a large generic-search margin. Expanding a short seed into a longer byte string does not create entropy. See [paper backup length](pq-two-signatures.md#does-my-paper-backup-need-to-get-longer).

Larger quantum computers do not automatically change the square-root law. In a simple parallel search split among P processors, time scales approximately as the square root of N/P: four times as many processors roughly halves time, assuming comparable checking circuits. Error correction and circuit cost also matter. This is not a prediction that every bigger quantum computer demands a longer key.

**Remember the different mitigations:** sufficient random entropy helps against Grover's generic guessing; replacing vulnerable ECC or RSA with suitable PQ algorithms addresses Shor. Hash collision attacks have different bounds—do not apply the seed-search numbers to every use of a hash.

## Hashes, MACs and signatures

A **hash** is a publicly computable, fixed-length summary of bytes. Its output is called a **digest**. Anyone can calculate it. For how it works internally, see [the hash-functions companion](pq-hash-functions.md).

![Three different promises: a public digest, a shared-secret MAC, and a public-key signature.](assets/pq-promises.svg)

For a packet saying `altitude=12000`:

- **Hash alone:** detects changes only if you already trust the expected digest. An attacker can replace both the packet and its digest.
- **MAC (message authentication code):** checks a message using a shared secret. Everyone holding that secret can also create valid MACs. HMAC is one widely used MAC construction.
- **Digital signature:** the private key signs; the public key verifies. Public listeners can check a balloon's messages without getting its signing power.

**Important:** a signature under an unknown attacker's key does not identify your balloon. Receivers must know which public key to trust.

A **replay attack** means resending a previously valid message. A signed old altitude is still signed. Use authenticated sequence numbers—message counters—and rules for rejecting old ones. Reboot recovery must preserve those rules.

## Optional: the key-exchange picture

Skip this section on your first read if the symbols distract you.

An elliptic curve supplies mathematical objects called **points** and a rule for combining them. In this picture:

- G is a public starting point.
- a and b are secret integers, also called **scalars**.
- A=aG and B=bG are public points.
- Multiplication here means repeated curve-point addition, not ordinary coordinate multiplication.

![Elliptic-curve key agreement: public points travel, private scalars stay home, both sides compute abG.](assets/pq-dh.svg)

Alice computes aB; Bob computes bA. Both get abG, without sending a or b. They derive message-protection keys from that result.

The hard reverse problem—recovering a from A and G—is called the **elliptic-curve discrete-logarithm problem**. That is the mathematical problem Shor attacks. You do not need its name to remember the consequence: the public information could reveal a private key to a sufficiently capable quantum attacker.

## What this means for our projects

- **Balloon:** signatures authenticate public telemetry. Message counters address replay. Encryption is optional if readings are intentionally public.
- **TollGate:** protect payment secrets in transit and verify payment authorization. A **bearer secret** is spending material whose possession gives spending power; do not expose it to listeners.
- **ESP32:** can run ordinary software implementing PQ algorithms. “Post-quantum” does not require a quantum chip.
- **Recorded encrypted traffic:** vulnerable key establishment can create a “record now, decrypt later” risk.

**Check your understanding:** Is Shor a defense? No. Is ML-KEM a signature? No. Does a signature hide the reading? No. Does a valid signature stop replay? Not on its own.

**Next:** [signatures from hashes and lattice cryptography](pq-two-signatures.md), then [private coins](pq-three-blind-coins.md) and [projects to build](pq-four-projects.md). All drawings here explain concepts, not measured hardware performance.

## Sources

[1] https://csrc.nist.gov/pubs/fips/203/final
[2] https://csrc.nist.gov/pubs/fips/204/final
[3] https://csrc.nist.gov/pubs/fips/205/final
[5] https://www.rfc-editor.org/rfc/rfc8439
