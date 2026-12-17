---
title: "Inside a cryptographic hash function"
description: "How SHA-256 and SHA-3 mix bytes, what makes a hash secure, and what quantum search changes."
status: "Visual learning series · foundations companion"
date: 2026-12-17
---

# Inside a cryptographic hash function

Read this alongside [lesson one](pq-one-foundations.md), before [hash-based signatures](pq-two-signatures.md). A hash is a public, deterministic machine: feed it bytes and it produces a fixed-size digest. No secret key is required. Identical bytes produce identical digests, on every conforming implementation.

SHA-256 produces 256 bits, often written as 64 hexadecimal characters. SHA3-256 also produces 256 bits but uses a different internal design and normally gives a different answer. SHA-256 belongs to SHA-2, not SHA-3.[9][10]

## Watch one byte change

These SHA-256 results were computed for the literal UTF-8 strings below, without a trailing newline:

```
altitude=12000
e63ff1a1ffdf09edefffd2a086a4de7bffe4d3ffa274d809565bc26383344389

altitude=12001
a839f8f68cf5d918902fb99b79ac8112028889c3ceb423926e5244bc5def5e16
```

A small input change causes a large output change. This is the **avalanche effect**: across many experiments, changing one input bit should change about half the output bits. It does not promise exactly half on every example, and it is not proof of security. A weak construction can look beautifully scrambled.

A newline, different character encoding or reordered JSON field is a different byte sequence. Before hashing structured messages, specify the encoding, field boundaries and canonicalization. Cryptography authenticates bytes, not what two humans think those bytes mean.

## Inside SHA-256: a chain of compression steps

SHA-256 pads the message, including its length, splits it into 512-bit blocks and maintains a 256-bit chaining state. Each block passes through a 64-round compression computation using the previous state. The final state is the digest.[9]

![SHA-256 processing: padded message blocks update a fixed-size chaining state until the final digest.](assets/pq-hash-chain.svg)

Inside those rounds, 32-bit words are rotated, shifted and combined with XOR, bitwise choice and majority operations, and addition modulo 2^32. The message schedule expands each input block into round words. Mixing addition with bitwise operations spreads dependencies in ways that resist simple linear rearrangement.[9]

The compression function takes a state and a message block and returns a state of the same size. This is not ZIP compression: you cannot decompress the digest to recover the document. Many different inputs necessarily have the same output because there are more possible messages than 256-bit digests. Security means finding useful coincidences is hard, not that coincidences do not exist.

## SHA-3: absorb, permute, squeeze

SHA-3 uses the Keccak sponge construction. Conceptually, split a large internal state into a **rate** part that interacts with input/output and a **capacity** part that is not directly exposed. Absorb padded input blocks into the rate part, applying the permutation between steps; then squeeze output from the rate part, permuting again when more output is required.[10]

![Sponge construction: input enters the rate portion, the permutation mixes the full state, and output is squeezed from the rate portion.](assets/pq-hash-sponge.svg)

The permutation itself is invertible. That does not make the hash invertible: an attacker sees only the output portion, not the complete internal state. The capacity and construction determine the security bounds. This illustrates why “every internal operation must be one-way” is the wrong intuition.

SHAKE128 and SHAKE256 are extendable-output functions in the same standard: the caller chooses how many output bytes to request.[10] Asking for an enormous output does not create unlimited security; the capacity and algorithm still impose bounds. Conversely, truncating a digest too far makes attacks cheaper.

## Three different ways to attack a hash

![Preimage, second preimage and collision attacks ask three distinct questions.](assets/pq-hash-attacks.svg)

**Preimage:** given a digest d, find any input x with H(x)=d. This matters when an instrument is redeemed by revealing a secret whose hash is already registered.

**Second preimage:** given one particular message x, find a different message y with the same digest. This matters when a specific legitimate document has already been selected.

**Collision:** choose both x and y, with x different from y, so their digests match. The attacker has much more freedom. This matters when an attacker can prepare two documents before asking someone to sign one of their digests.

For an ideal n-bit hash, generic classical preimage search takes work on the order of 2^n, while collision finding takes about 2^(n/2), because of the birthday effect. With many sampled outputs there are many pairs to compare. For 256-bit outputs, that gives rough classical targets of 2^256 and 2^128 respectively. These are idealized work factors, not measurements or proofs about every use of SHA-256; unusual message-length regimes and multi-target attacks require their own analysis.

Quantum generic preimage search gets a quadratic query improvement through Grover, giving roughly 2^(n/2). Generic quantum collision algorithms can achieve about 2^(n/3) queries in idealized models, with important memory and implementation qualifications. Do not reuse the preimage estimate as the collision estimate, or mistake query complexity for a machine's runtime. This is why a protocol designer must name the property needed rather than simply say “256-bit hash, therefore 128-bit PQ security.”

## Is the square-root effect on hashes Grover's algorithm?

**Yes, for generic preimage search. Not for every kind of hash attack.** **Grover** supplies this generic search speedup. **Shor** is the different algorithm that threatens elliptic-curve keys.

- **Preimage search:** you know a digest and want an input that matches. Hashing a candidate and comparing its digest supplies Grover's checking rule.
- **Square-root improvement:** if one matching answer is hidden among N equally likely candidates, classical generic search takes roughly N trials; Grover takes roughly √N quantum checking operations.
- **Example:** √(2^256) = 2^128. This halves the exponent, not the number of bits physically stored in a digest. It does not mean only 128 guesses.
- **Toy example:** searching a million candidates becomes roughly a thousand oracle queries in the idealized single-match case. Each oracle query still requires a quantum implementation of the checking calculation.

For an ideal 256-bit hash with a suitable search domain, this gives the familiar roughly 2^128 quantum preimage-query estimate. Multiple matching inputs or many acceptable targets change the calculation. Finding a matching input need not recover the original input.

**Collision finding is a different task:** the attacker chooses both messages. Even classically, the birthday effect already reduces generic collision work to about 2^128 for a 256-bit hash. Idealized quantum collision algorithms can achieve about 2^(256/3), or approximately 2^85.3, queries under their resource assumptions. That is not the same square-root calculation as preimage search, and it is not a forecast of practical attack cost.

**Contrast with elliptic curves:** Shor exploits their mathematical structure to recover private keys from public keys efficiently on a sufficiently capable quantum computer. It is not merely Grover guessing the key faster. SHA-256 and SHA-3 have no known analogous Shor-style inversion attack.

**Mitigation:** choose hash lengths and standardized constructions for the actual property needed—preimage resistance, collision resistance or something more specific. Do not label every SHA-256-based protocol “128-bit quantum secure” from the preimage estimate alone. For random seeds, increasing from 128 to 256 entropy bits supplies a large generic-search margin; it does not repair vulnerable elliptic-curve signatures.

**Scaling:** adding two independent random secret bits doubles Grover's approximate query requirement, since √(2^(n+2)) = 2 × √(2^n). Larger quantum computers do not automatically change this law. More parallel processors, faster checking circuits and better error correction change practical resources, not the basic single-target exponent. See the [Shor-versus-Grover comparison](pq-one-foundations.md#shor-versus-grover-two-different-attacks).

## Mixing bits is not the same as proving security

**XOR (exclusive OR)** combines two bits: equal bits give 0; different bits give 1. For example, `1010 XOR 1100 = 0110`. XOR alone is reversible if one operand is known: XOR the result with that operand to recover the other. It is not a magic one-way operation.

Other building blocks include:

- **Rotation:** move bits along a fixed-width word, wrapping the end back to the beginning.
- **AND:** output 1 only where both input bits are 1.
- **NOT:** flip each bit.
- **Fixed-width addition:** add numbers and discard overflow. Carries connect neighboring bit positions.

SHA-256 combines these kinds of operations repeatedly, rather than relying on any one of them to be secure.[9] Their interactions spread the influence of input bits and resist simple algebraic shortcuts. Nevertheless, a scrambled-looking output or a successful avalanche test does not prove resistance to a determined attacker.

**What makes a hash cryptographic is its intended resistance to deliberate preimage, second-preimage and collision attacks**, supported by analysis of the precise construction. Its recipe is public. A checksum that handles accidental corruption well may still be easy to manipulate deliberately.

## Why do we trust these functions?

We do not have a general mathematical proof that SHA-256 or SHA-3 has no unexpectedly efficient attack. Confidence comes from a precise public design, extensive cryptanalysis, understood generic attacks, analysis of reduced-round variants and a security margin between attacked variants and the full construction. Standardization records the algorithm; it is not a promise of eternal invulnerability.

A **random oracle** is an idealized model: every new input gets an independent random output, and repeated inputs get the same answer. Security proofs sometimes reason in that model. A deployed hash is a compact deterministic algorithm, not a literal table of independent random answers. The proof's model and the real function must not be conflated.

## Could a future attack beat Grover?

**For generic black-box search, there is a lower bound. For a particular real hash, there is no blanket guarantee.** These are two different claims.

### Case 1: the attacker treats the function as a sealed box

- The attacker can evaluate candidates, including through quantum queries.
- It cannot exploit the internal design.
- There are N possible candidates and one marked answer.
- The goal is to find that answer with a fixed, substantial probability of success.

In this unstructured-search model, algorithms need on the order of √N queries in the worst case. Grover achieves that scaling. This is a mathematical limit on **generic query complexity**—the number of times the checking function is used—not a lower bound on every conceivable attack against SHA-256.

### Case 2: the attacker exploits the actual construction

A real hash is not an unknowable sealed box. Its round operations and constants are public. A new discovery might exploit relationships among them to solve a problem more cheaply than generic search.

That would not contradict Grover's optimality: the attacker would be using structure excluded from the black-box model. Shor's attack on elliptic-curve cryptography is an example of why structural attacks matter, although it is not an attack on SHA-256 or SHA-3.

**No comparable Shor-style inversion shortcut is known for full SHA-256 or SHA-3. We cannot prove that none will ever be discovered.** Nor does the single-answer search bound settle collision finding, which asks a different question.

### What confidence means in practice

- **Cryptanalysis:** researchers actively look for shortcuts, rather than merely checking that outputs look random.
- **Reduced-round analysis:** attacks on weakened versions help assess the margin in the full algorithm. A reduced-round result is not automatically a break of the full hash.
- **Public scrutiny:** independent examination makes hidden weaknesses harder to overlook, but cannot guarantee their absence.
- **Algorithm replacement:** protocols should support a carefully authenticated transition if their assumptions fail. Allowing an attacker to select a weaker algorithm is not safe flexibility.

**Takeaway:** Grover describes the limits of generic searching. Cryptanalysis asks whether the real design lets an attacker avoid generic searching altogether. Established hashes are trusted because of accumulated evidence, not because mixing operations or Grover's theorem prove them unbreakable.

## Four traps to avoid

1. **A digest is not a password vault.** Passwords are often guessable. An attacker hashes likely passwords and compares. A unique salt defeats precomputed reuse across accounts, but does not make a weak password high-entropy. Use a purpose-built password-hashing scheme such as Argon2id with appropriate parameters, not a single fast SHA-256 call.
2. **A digest is not a signature.** Anyone can change a packet and compute its new digest. Authenticate a trusted digest using a signature or appropriate MAC. Downloading a file and its checksum from the same compromised source is not independent verification.
3. **A hash is not encryption.** It discards information and offers no decryption operation. But hashing a low-entropy secret does not hide it from guessing. A coin secret needs real entropy.
4. **Do not invent a MAC as H(key || message).** SHA-256's chaining structure enables length-extension attacks on this naive pattern when used without additional safeguards: a known digest and length let an attacker compute a digest for an extended, padded message without knowing the key. Use HMAC. SHA-3 does not have the same classic length-extension structure, but that is not permission to improvise an authentication protocol.

Checksums such as CRC are excellent for detecting accidental transmission corruption. They are not designed to prevent deliberate manipulation. Cryptographic integrity and radio error correction solve different problems and may both be needed.

## Where this shows up in our projects

- **Balloon packets:** a hash can summarize a batch; a signature authenticates its root. Sequence numbers and receiver state still provide replay protection.
- **Firmware:** hash the exact authenticated image and metadata, then verify the signature against a trusted key. A valid signature alone does not prevent rollback to old signed firmware.
- **Bearer instruments:** revealing a random preimage can authorize spending, but a mint that recorded its hash during issuance can still link redemption. Hashing is not blindness.
- **Merkle trees:** domain-separate leaves and internal nodes and specify ordering and encoding. Otherwise the application can accidentally give different structures the same byte representation without breaking the hash at all.

**Try it:** hash a text file, add a newline, and hash again. Then imagine an attacker changing both the file and its displayed digest. Which extra trusted value would let you detect that? Continue to [hash-based signatures](pq-two-signatures.md) to see how carefully revealing preimages can become public-key authentication.

## Sources

[9] https://csrc.nist.gov/pubs/fips/180-4/upd1/final
[10] https://csrc.nist.gov/pubs/fips/202/final
