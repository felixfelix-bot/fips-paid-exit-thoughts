---
title: "2. Signatures from hashes, keys from noisy equations"
description: "Lamport, Merkle trees, SLH-DSA and lattice cryptography without assuming a cryptography background."
status: "Educational series · toy examples are not implementations"
date: 2026-12-17
---

# Signatures from hashes, keys from noisy equations

[Start with the foundations](pq-one-foundations.md). We now need a signature that does not collapse when discrete logarithms become easy. Two major approaches use very different building blocks: revealing carefully chosen hash preimages, or solving structured mathematical problems involving short vectors and noise.

## Lamport: reveal one of two secrets

For every bit of a digest, generate two random secrets: one for zero, one for one. Publish their hashes. To sign, reveal only the secret selected by each bit. A verifier hashes each revealed secret and checks the corresponding published value. An attacker trying to flip a bit needs an unrevealed preimage.

![Toy two-bit Lamport signature: digest 01 reveals the zero secret in the first pair and the one secret in the second.](assets/pq-lamport.svg)

Our two-bit drawing is deliberately insecure: it teaches the selection rule, not suitable parameters. In a real scheme the message digest and secrets must be sized and constructed for the intended security level. Changing the message while retaining the same digest is also an attack; hashing the message does not remove that obligation.

The catch is reuse. If you sign different digests under the same one-time key, you reveal additional alternatives. Enough exposed alternatives let an attacker assemble signatures on other digests. The security promise is conditional on respecting the usage limit.

## Winternitz and Merkle: spend space more carefully

Winternitz schemes use hash chains. A digit selects how far along a chain to reveal a value; the verifier finishes hashing to the public endpoint. A checksum prevents an attacker from simply moving every selected value farther along its chain to sign a different message. Chain parameters trade signature bytes against hash work. LMS combines a Winternitz-style one-time signature with a Merkle tree.[4]

![A Merkle authentication path: a leaf and sibling hashes reconstruct one trusted root.](assets/pq-merkle.svg)

A Merkle tree hashes pairs of children up to one root. To authenticate one leaf, send its sibling at each level, not every leaf. With eight leaves, three sibling hashes suffice. A verifier recomputes the path and compares the root to a trusted value. The path proves membership, not that the leaf has never been used.

LMS and XMSS maintain state identifying which one-time keys are already consumed. A reset, duplicated device image or restored backup must not make a signer reuse a key. On a microcontroller, durable state reservation before releasing a signature is a security concern, not merely a reliability optimization.[4]

## SLH-DSA: avoid the persistent leaf counter

SLH-DSA, standardized in FIPS 205, derives from SPHINCS+ and combines hash-based components in a stateless construction.[3] It does not simply pick one leaf from a small tree and hope never to repeat it. Its few-time component and hypertree are designed and parameterized together. You retain the secret key, but not a monotonically increasing leaf counter whose rollback would cause the same failure as LMS key reuse.

The price is substantial signatures and hash computation. The small-signature 128s parameter sets have 7,856-byte signatures; 128f has 17,088 bytes and trades more bytes for faster signing.[3] Small public keys do not imply small packets. Hardware SHA acceleration only helps the hash operations it actually supports and the implementation actually routes to it.

The security rests on precisely specified hash-function properties and the construction using them correctly—not the slogan “hashes cannot be broken.” Side channels, key theft and bad randomness remain relevant.

**A cousin you will meet in the Cashu drafts: SHRINCS.** SHRINCS (“shrunken SPHINCS”) builds a SHA-256-only signature scheme by fusing a **stateful** tree component with a **stateless** SLH-DSA instance, so either path verifies. It is a hash-based signature scheme with the smaller-signature benefit of the stateful part — and the *same* anti-reuse counter discipline described for LMS and XMSS above. Cashu draft **PR `cashubtc/nuts#504`** uses SHRINCS keys as a post-quantum spending fallback on a proof's `secret`; it does **not** change the mint's blind issuance, which is draft **NUT-501** (PR `#501`). Don't read a secret-level fallback as evidence that issuance is post-quantum.

## Lattices: why add noise?

A lattice is a regular set of points formed by integer combinations of basis vectors. Cryptography uses high-dimensional structured problems, not the easy two-dimensional grid we might draw. A useful intuition for Learning With Errors is a public relation of the form b = A·s + e modulo q: s is secret and e is a small error. Without error, linear algebra can recover secrets from suitable equations. With carefully chosen noise, dimensions and parameters, the corresponding recovery problem is believed hard.

This is an intuition, not proof that any noisy equation is secure. Module structure saves space and computation while introducing specific assumptions that cryptanalysts study.

![ML-KEM establishes a shared key; ML-DSA authenticates a message. The two outputs serve different jobs.](assets/pq-kem-sign.svg)

**ML-KEM** is a key-encapsulation mechanism: the recipient generates a keypair; the sender uses the public key to produce a ciphertext and a shared secret; the recipient decapsulates using the private key to recover the shared secret. Use that secret through the protocol's key schedule for authenticated encryption. ML-KEM does not itself authenticate which person owns the public key.[1]

**ML-DSA** is a signature scheme, not encryption. It uses short vectors, commitments and a hash-derived challenge. Signing checks bounds and may reject an attempt and try again. These checks help ensure the published signature distribution does not expose the secret. Removing them for speed or adding an arbitrary blinding vector is not a harmless optimization.[2]

ML-DSA-44 signatures are 2,420 bytes, with a 1,312-byte public key.[2] These are standardized sizes, not a measured ESP32 implementation footprint. Stack, heap, code, buffers and wireless tasks must be measured separately.

## Does my paper backup need to get longer?

**Not necessarily. A recovery seed is not the same thing as an expanded private key.** A suitably designed wallet can regenerate larger operational keys from compact random starting material:

```text
PAPER BACKUP                    WALLET / DEVICE
Random recovery seed   →   specified derivation + key generation
                                  ↓                 ↓
                             private key       public key
                             keep secret       distribute
```

A kilobyte-sized private key does not necessarily require a kilobyte-sized paper backup. Conversely, expanding a short seed into thousands of bytes does not create entropy: an attacker can search the original seed space. Deterministic recovery must be deliberately supported; algorithm, parameter set, derivation version and key indices must also be recoverable. This is not a claim that existing Cashu wallets already implement PQ seed recovery.

For an idealized search of a uniformly random seed, **128 bits** gives roughly 2^128 classical work but 2^64 quantum queries using Grover. **256 bits** gives roughly 2^256 classical work or 2^128 quantum queries. These are generic query/work estimates, not practical quantum runtimes or a security proof for an entire wallet. Efficient verification of guesses and the cost of each trial matter.

Thus, if you already record **256 bits of random entropy**, a design targeting roughly 128-bit post-quantum resistance to seed search need not automatically lengthen that backup. If your starting point is 128 bits, increasing to 256 bits preserves that approximate search-security target. Higher security targets need their own analysis; a 256-bit seed does not guarantee every PQ algorithm's highest claimed level.

For **BIP39 specifically**, 12 words encode 128 entropy bits plus a checksum; 24 words encode 256 entropy bits plus a checksum. The checksum detects some mistakes but adds no secret entropy. BIP39 then derives a 512-bit seed using the mnemonic and an optional passphrase; that longer output does not manufacture entropy absent from the inputs.[11] A human-chosen sentence is not equivalent to randomly generated words. A passphrase may add protection if strong, but must also be backed up or remembered correctly.

**A longer seed does not fix a classical algorithm.** Shor attacks the public/private-key relationship of elliptic-curve cryptography, bypassing brute-force seed search. We need both a suitable PQ algorithm and sufficient entropy. A proposed ESP32 wallet could use a 256-bit master recovery seed with properly specified, domain-separated derivations, but it should use vetted recovery/key-generation procedures rather than an improvised hash expansion.

**Stateful-signature exception:** restoring an LMS/XMSS seed without safely tracking already-used one-time keys can reuse a signing key. A paper seed alone is not a sufficient recovery design for that signer.[4] Nor does recovering signing keys automatically recover ecash balances: tokens, counters and other protocol state may require separate recovery mechanisms.

**Short answer:** the backup can stay compact even when PQ keys grow. What matters is its random entropy, the chosen algorithm, and everything recovery must preserve—not the printed byte length of the expanded key.

## Which should we choose?

Hash-based signatures offer a different assumption base from lattices, but often higher bandwidth and signing costs. Lattice signatures offer a practical size/speed trade-off; their assumptions are not the same as those of hashes. Neither is a blanket winner for all applications. A firmware signing server and a solar-powered balloon do very different amounts of signing.

A hybrid signature policy can require both a classical and a PQ signature on the same correctly bound message. Accepting either one is not equivalent: an attacker then needs to defeat only the weaker option. Negotiation and downgrade resistance are part of the design.

**Exercise:** choose a firmware update and a live telemetry packet. Where does signing happen? How often? Which cost matters most: flash, RAM, transmission or verification latency? Keep those answers for [the project lesson](pq-four-projects.md). First, [why ordinary signatures are not private money](pq-three-blind-coins.md).

## Sources

[1] https://csrc.nist.gov/pubs/fips/203/final
[2] https://csrc.nist.gov/pubs/fips/204/final
[3] https://csrc.nist.gov/pubs/fips/205/final
[4] https://www.rfc-editor.org/rfc/rfc8554
[11] https://github.com/bitcoin/bips/blob/master/bip-0039.mediawiki
