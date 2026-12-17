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

The permutation itself is invertible. That does not make the hash invertible: an attacker sees only the output portion, not the complete internal state. But a hidden internal state is not, by itself, a security guarantee either. The capacity size, the permutation's analyzed properties and the construction determine the security bounds. This illustrates why “every internal operation must be one-way” is the wrong intuition.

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

## What does the square-root bound actually prove?

**The model.** Imagine a checker—an **oracle**—that takes a candidate input and answers “yes” only for the one marked answer among N possibilities. In the **black-box model**, an algorithm may call this checker but learns nothing else about the answer or the checker's implementation. **Bounded error** means the algorithm may fail with some fixed probability below one half; **query complexity** counts checker calls, not seconds or logic gates.

For one marked answer among N, the bounded-error quantum query complexity of this search task is **Θ(√N)** up to constants. The lower bound is Ω(√N) [11], Grover's algorithm supplies the matching O(√N) upper bound, and Zalka showed the constant is optimal for any desired success probability [12]. For near-certain success, the cost is about (π/4)√N queries.

**What it does not prove.** This is a theorem about a restricted model and one resource. It is not a guarantee that a deployed hash takes √N seconds to invert. Each oracle call is itself a reversible circuit for the hash, and state preparation, error correction, memory, circuit depth, parallel machines and classical checking all cost real resources. If there are k marked answers, the generic cost scales roughly as √(N/k), changing the arithmetic again.

It is also **not a hash-specific security proof**. The bound says no black-box algorithm can beat √N queries; it does not inspect SHA-256's compression function or Keccak's permutation. An attack that uses the public design is not a black-box search, so the generic lower bound does not rule it out. That distinction is the bridge to the next section.

<figure class="wide-scroll"><a class="fig-open" href="assets/pq-hash-models.png"><img src="assets/pq-hash-models.svg" alt="Two models compared: generic black-box search has a Θ(√N) bounded-error query bound; structural cryptanalysis uses the public algorithm and therefore sits outside the black-box assumptions. Neither is a full runtime or security proof."></a><figcaption><span class="hint">Scroll or tap for full size.</span> Two models compared: generic black-box search has a Θ(√N) bounded-error query bound; structural cryptanalysis uses the public algorithm and therefore sits outside the black-box assumptions. Neither is a full runtime or security proof.</figcaption></figure>

## Structural cryptanalysis: attacks that read the design

SHA-256 and SHA-3 are public algorithms. An attacker knows the round functions, constants, message schedule and sponge permutation. **Structural cryptanalysis** uses those details instead of treating the hash as an unopened box. Work in this area includes differential, linear, rotational, algebraic and meet-in-the-middle attacks, chosen-message collision search and analysis of reduced-round versions. A result on a reduced-round variant is evidence about the design's margin; it is not automatically a break of the full standard.

This does not contradict Grover's bound. The bound constrains an algorithm that receives only yes/no answers from a generic checker. A structural attack uses additional public information—the algorithm's equations—and often targets a different problem. It can beat the generic cost for its target without violating a theorem about the black-box model. It evades the model's assumptions, not the laws of quantum mechanics.

The attack goal matters:

- A **collision** attack finds any pair x ≠ y with H(x) = H(y). The attacker has great freedom, and generic collision search is cheaper than generic preimage search. Known structural collision breaks of older hashes such as MD5 and SHA-1 do not imply that the same technique inverts SHA-256.
- A **preimage** attack must hit a specified digest. A collision shortcut does not automatically provide a preimage, and a preimage result does not automatically give a collision. Grover's generic preimage estimate is about this second problem.

For full SHA-256 and SHA3-256, the current public record contains no known Shor-style shortcut that inverts the hash efficiently, and no known attack comparable to Shor's break of elliptic-curve keys. That is a statement about what has been published and scrutinized, **not a mathematical impossibility proof**. Cryptanalysis improves, and any future structural claim must be judged on its reduced-round evidence, assumptions and resource costs.

## Why do we trust these functions?

We do not have a general mathematical proof that SHA-256 or SHA-3 has no unexpectedly efficient attack. Confidence comes from a precise public design, extensive cryptanalysis, understood generic attacks, analysis of reduced-round variants and a security margin between attacked variants and the full construction. Standardization records the algorithm; it is not a promise of eternal invulnerability.

**Avalanche is a sanity check, not a proof.** Good bit mixing, heavy use of XOR and a random-looking digest do not establish preimage or collision resistance. A weak construction can pass those tests. Confidence comes from the wider process: public design rationale, repeated attempts at structural cryptanalysis, reduced-round results that stop short of the full construction, and a deliberate margin between the two.

A **random oracle** is an idealized model: every new input gets an independent random output, and repeated inputs get the same answer. Security proofs sometimes reason in that model. A deployed hash is a compact deterministic algorithm, not a literal table of independent random answers. The proof's model and the real function must not be conflated.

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

[9] https://doi.org/10.6028/NIST.FIPS.180-4
[10] https://doi.org/10.6028/NIST.FIPS.202
[11] Charles H. Bennett, Ethan Bernstein, Gilles Brassard and Umesh Vazirani, “Strengths and Weaknesses of Quantum Computing,” arXiv:quant-ph/9701001. [arxiv.org/abs/quant-ph/9701001](https://arxiv.org/abs/quant-ph/9701001) — black-box quantum lower bound used for the search-model discussion.
[12] Christof Zalka, “Grover's quantum searching algorithm is optimal,” arXiv:quant-ph/9711070. [arxiv.org/abs/quant-ph/9711070](https://arxiv.org/abs/quant-ph/9711070) — matching optimality bound for the queries.
