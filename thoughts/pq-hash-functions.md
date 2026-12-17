---
title: "Inside a cryptographic hash function"
description: "How SHA-256 and SHA-3 mix bytes, what makes a hash secure, and what quantum search changes."
status: "Visual learning series · foundations companion"
date: 2026-12-17
---

# Inside a cryptographic hash function

Read this alongside [lesson one](pq-one-foundations.md), before [hash-based signatures](pq-two-signatures.md). A hash is a public, deterministic machine: feed it bytes and it produces a fixed-size digest. No secret key is required. Identical bytes produce identical digests, on every conforming implementation.

SHA-256 produces 256 bits, often written as 64 hexadecimal characters. SHA3-256 also produces 256 bits but uses a different internal design and normally gives a different answer. SHA-256 belongs to SHA-2, not SHA-3.[9][10]

## Quick navigation

- [SHA-256 internals](#inside-sha-256-a-chain-of-compression-steps)
- [SHA-3 internals](#sha-3-absorb-permute-squeeze)
- [The three attack goals](#three-different-ways-to-attack-a-hash)
- [Could an attack beat Grover?](#could-a-future-attack-beat-grover)
- [How structural attacks work](#how-structural-attacks-work)
- [Which hashes resist them—and why?](#which-hashes-resist-these-attacks)
- [Worked examples: reduced-round attacks](#worked-examples-what-reduced-round-attacks-actually-achieve)
- [How to read an attack announcement](#reading-a-new-attack-announcement)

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

More precisely, for one marked answer among N and a fixed bounded error (failure probability below one half), the bounded-error quantum query complexity is **Θ(√N)** up to constants. The Ω(√N) lower bound is due to Bennett, Bernstein, Brassard and Vazirani [11]; Grover supplies the matching O(√N) upper bound, and Zalka showed the constant is optimal for any desired success probability [12]. Near-certain success costs about (π/4)√N queries. This counts oracle calls only—not runtime, memory, error correction, circuit depth or parallel machines. If there are k marked answers, the generic count scales roughly as √(N/k).

### Case 2: the attacker exploits the actual construction

A real hash is not an unknowable sealed box. Its round operations and constants are public. A new discovery might exploit relationships among them to solve a problem more cheaply than generic search.

That would not contradict Grover's optimality: the attacker would be using structure excluded from the black-box model. Shor's attack on elliptic-curve cryptography is an example of why structural attacks matter, although it is not an attack on SHA-256 or SHA-3.

**No comparable Shor-style inversion shortcut is known for full SHA-256 or SHA-3. We cannot prove that none will ever be discovered.** Nor does the single-answer search bound settle collision finding, which asks a different question.

<figure class="wide-scroll"><a class="fig-open" href="assets/pq-hash-models.png"><img src="assets/pq-hash-models.svg" alt="Two models compared: generic black-box search has a Θ(√N) bounded-error query bound; structural cryptanalysis uses the public algorithm and therefore sits outside the black-box assumptions. Neither is a full runtime or security proof."></a><figcaption><span class="hint">Scroll or tap for full size.</span> Two models compared: generic black-box search has a Θ(√N) bounded-error query bound; structural cryptanalysis uses the public algorithm and therefore sits outside the black-box assumptions. Neither is a full runtime or security proof.</figcaption></figure>

### What confidence means in practice

- **Cryptanalysis:** researchers actively look for shortcuts, rather than merely checking that outputs look random.
- **Reduced-round analysis:** attacks on weakened versions help assess the margin in the full algorithm. A reduced-round result is not automatically a break of the full hash.
- **Public scrutiny:** independent examination makes hidden weaknesses harder to overlook, but cannot guarantee their absence.
- **Algorithm replacement:** protocols should support a carefully authenticated transition if their assumptions fail. Allowing an attacker to select a weaker algorithm is not safe flexibility.

**Takeaway:** Grover describes the limits of generic searching. Cryptanalysis asks whether the real design lets an attacker avoid generic searching altogether. Established hashes are trusted because of accumulated evidence, not because mixing operations or Grover's theorem prove them unbreakable.

## How structural attacks work

A **structural attack** uses relationships inside an algorithm to avoid some of the work required by blind guessing. There is no single structural attack: different techniques target different security properties.

### Differential attacks: steer two computations toward a meeting

Imagine hashing two carefully related messages side by side:

```text
Message A → state A1 → state A2 → ... → digest D
Message B → state B1 → state B2 → ... → digest D
             ↑           ↑
       track differences; arrange cancellations
```

A **state** is the algorithm's working memory. A **difference** might mean an XOR difference or a subtraction between corresponding words. The attacker searches for a useful sequence of differences through the rounds, often called a differential path.

- Choose how two message blocks differ.
- Identify conditions under which those differences propagate predictably.
- Adjust message words to satisfy some conditions deliberately.
- Search for the remaining conditions until the differences cancel at the output.

This can turn a collision search into something cheaper than finding two random matching digests. It is not necessarily a way to invert a particular digest. Practical MD5 and SHA-1 collision attacks illustrate why that distinction matters.[14][15]

### Meet-in-the-middle: replace one huge search with matching partial searches

If the construction permits a suitable split, compute partial internal states from one side and partial states from the other, then seek a match. Store intermediate results so work can be reused rather than repeated for every combination.

The difficult part is finding enough independent choices on the two sides. Real hash message schedules connect rounds together, frustrating simple splits. Hash preimage research uses sophisticated variants, often on reduced-round constructions. A backwards calculation may cover only some internal words—not invert the entire hash. Memory cost and the exact freedom allowed to the attacker are part of the result.

### Constraint solving: turn the rounds into equations

A **SAT solver** searches for bit assignments satisfying logical constraints. Researchers can encode additions, XORs and other round operations, then ask for inputs producing a target or a collision.

The solver exploits consequences of the equations instead of blindly trying every complete message. But encoding SHA-256 does not make full SHA-256 easy to solve. More rounds, nonlinear dependencies and carry conditions can make the search explode. Solver performance on a simplified version is not a full-hash break.

### Length extension: a structural property, not a preimage break

SHA-256's digest exposes its final chaining state. Given the digest and original message length, an attacker can continue the computation to obtain a digest for the original message followed by padding and extra data, without knowing the original message.

This endangers a naive authentication scheme such as `H(secret || message)`. It does **not** recover the secret, invert the original digest or demonstrate a collision. HMAC is designed differently; use it rather than inventing a prefix-keyed hash. SHA-3's sponge does not expose its entire state in the digest and does not have this classic length-extension behavior.

### Worked examples: what reduced-round attacks actually achieve

These are the concrete hash-attack records linked by [the Berlin archive survey](pq-berlin-hash-survey.md). Each attacks a **reduced-step** version: 31/64 means 31 of SHA-256's 64 steps, not a partial break of the deployed function. The companion survey has the agenda links, papers and access caveats; the costs below are its reported figures.

- **RIPEMD-160, 36/80 · fixed-IV collision · theoretical.** The 2023/277 paper estimates 2^64.5 and reports no concrete pair in its abstract. A new message-difference strategy plus MILP-based signed-difference search made the path findable.[17]
- **RIPEMD-160, 40/80 · fixed-IV collision · demonstrated.** 2023/285 reports a real colliding pair in 16 hours on 115 threads. SAT/SMT-assisted MILP search over different message differences; no hardware record.[16]
- **SHA-256, 39/64 · semi-free-start collision · demonstrated.** The same paper reports about 3 hours on 120 threads. The starting chaining value is attacker-chosen, so this is easier than a fixed-IV collision. Differential search with SAT/SMT assistance.[16]
- **SHA-256, 31/64 · fixed-IV collision · demonstrated.** ASIACRYPT 2024 reports 1.2 hours on 64 threads with memory 2^19.8. It uses a sparse signed differential characteristic and replaces the previous 2^48-memory bottleneck with memory-efficient meet-in-the-middle matching. The authors state SHA-256 is not threatened, with 33 of 64 steps unattacked.[20]
- **RIPEMD-160, 41/80 and 42/80 · semi-free-start collision · demonstrated; 44/80 · semi-free-start collision · theoretical first valid.** ASIACRYPT 2025 makes 41 and 42 steps practical for the first time (the survey records about 2^49.8 and 2^53.9) and presents the first valid 44-step attack at 2^76.9. Differential clustering and a dedicated message-modification strategy did it.[19]
- **RIPEMD-160, 42/80 · fixed-IV collision · three concrete pairs, theoretical 2^47.4.** ePrint 2026/1744 improves the best practical collision by two steps using a new continuous differential-characteristic structure plus parallel SAT search. This is a different, stronger attack model than the 42-step semi-free-start result above; do not compare them as one series.[18]

**A few more steps is not a few more bits.** The [survey's clearest example](pq-berlin-hash-survey.md#where-the-a-couple-more-bits-framing-comes-from) is the RIPEMD-160 semi-free-start line: 43 steps at 2^62.3 versus 44 steps at 2^76.9, about 14.6 bits for one step. Conversely, a small bit change at the *same* step count is often a complexity or memory tweak: the 31-step SHA-256 result became practical because its memory fell from 2^48 to 2^19.8, not because it reached more steps. "Two more bits" and "two more rounds" describe different things.

<figure class="wide-scroll"><a class="fig-open" href="assets/pq-steps-bits.png"><img src="assets/pq-steps-bits.svg" alt="Two bars compare RIPEMD-160 semi-free-start reports: 43 steps at 2^62.3 and 44 steps at 2^76.9, showing one extra step costs about 14.6 bits."></a><figcaption><span class="hint">Scroll or tap for full size.</span> The same RIPEMD-160 line: one extra step is about 14.6 bits of reported complexity. These are reduced-step estimates, not measured wall-clock time.</figcaption></figure>

**Anatomy of the 31-step SHA-256 result.** The paper first builds a 31-step semi-free-start collision, then hashes a second, identical message block. Equal internal states going in produce equal digests coming out. Its practical advance was not more rounds: it replaced a 2^48-memory matching step with memory-efficient meet-in-the-middle matching. It does not invert a given digest, and it does not apply to Bitcoin's fixed 80-byte header.

**Anatomy of the RIPEMD-160 results.** RIPEMD-160 has two parallel 80-step branches combined at the end. Its attack line uses signed differences between two messages and message modification. The 2026/1744 fixed-IV result adds a continuous differential-characteristic structure and parallel SAT search; its three concrete pairs are stronger evidence, while the 2^47.4 figure is still a theoretical cost.

**Why the starting value matters.**

- **Fixed-IV collision:** both messages start from the standard initial value. This is the ordinary collision goal.
- **Free-start / semi-free-start:** the attacker may choose part or all of the starting chaining value. Weaker assumption, easier attack.
- **Pseudo-preimage:** a relaxed target rather than an exact digest.
- **Bitcoin proof of work:** one fixed 80-byte header, full 64-step double-SHA-256, output below a target. None of the relaxed settings above transfers to it.

**What this means for Bitcoin, by role.**

- **Proof of work needs preimage and second-preimage hardness,** not collision resistance. Mining searches for a header whose full double-SHA-256 output is below a target. A collision attack on a reduced-round compression function does not speed that search up.
- **Addresses use RIPEMD-160(SHA-256(public key)),** so RIPEMD-160 collision resistance is the theoretical-relevance case. The records here reach 42 of 80 fixed-IV steps practically and 44 of 80 only as a semi-free-start theory; full 80-step RIPEMD-160 remains far off.
- **Commitments and Merkle trees rely on collision resistance** and on getting the construction right. No full-round SHA-256 collision is known; domain separation and canonical encoding still matter more than these reduced-step results.
- **Hash-based signatures care about the exact property.** SLH-DSA uses standardized hash parameters. A reduced-round collision result is not automatically a break of those parameters, but it is the kind of evidence that informs their security margin.
- **None of these is a full-round break.** The 31-step authors explicitly state that SHA-256 is not threatened. The margin is measured in whole steps, not announced bits.

**What the surveyed record does not contain.** There is no hardware-only record: the advances are cryptanalytic algorithms, search and implementation work, not a new machine. There is no concrete quantum hash shortcut; Grover remains a generic square-root search with enormous full-preimage cost. There is no AI-discovered hash attack in the archive. That last point is **absence of evidence in this survey, not proof that AI cannot help** find a differential path or solver strategy.

## Which hashes resist these attacks?

**No hash is certified resistant to every possible structural attack forever.** The useful classification is by algorithm, attack goal and known practical results—not “has structure” versus “has none.” All real algorithms have structure.

- **MD5: broken for collision resistance.** Deliberately constructed different inputs can share a digest. It should not be used where collision resistance is required, such as new digital-signature designs. This does not mean every arbitrary MD5 digest can be instantly inverted, or that collision attacks automatically forge HMAC-MD5. New designs should use modern alternatives.[14]
- **SHA-1: broken for collision resistance.** The SHAttered demonstration produced two different PDF files with the same full SHA-1 digest. This is a real collision, not merely fewer rounds or fewer output bits. Do not select SHA-1 for new collision-resistant applications.[15]
- **SHA-256 and SHA-512 (SHA-2): no practical full-function collision or preimage break is known in the assessment used here.** Their full-round mixing and message schedules have resisted attacks that succeed on weaker constructions or simplified variants. That is accumulated evidence, not proof of immunity. SHA-256 and SHA-512 still have length-extension behavior, so the surrounding construction matters.[9]
- **SHA3-256 and SHA3-512 (SHA-3): no practical full-function collision or preimage break is known in the assessment used here.** Their sponge construction and different permutation provide a distinct design from SHA-2. The capacity part of the state is not directly exposed; linear mixing spreads differences and a nonlinear step complicates their propagation. These features support security analysis, but none alone proves the real permutation has no shortcut.[10]

The SHA-2/SHA-3 statements are a qualitative summary, not an exhaustive leaderboard of every theoretical improvement. Output length, attack resources and the exact construction remain relevant. Choosing SHA3-256 instead of SHA-256 also does not remove generic quantum preimage or collision attacks.

### Why do stronger designs resist known techniques?

- **Diffusion:** spread changes across many internal bits, making local manipulations affect more conditions.
- **Nonlinearity:** avoid relations that collapse into simple linear equations. In SHA-2, carries and Boolean functions matter; SHA-3 has its own nonlinear layer.
- **Round count and scheduling:** leave less freedom to satisfy all the attack's conditions simultaneously.
- **Construction analysis:** examine what the chaining or sponge design guarantees under assumptions about its internal components.
- **Cryptanalytic scrutiny:** test whether the actual components meet those assumptions closely enough.

None is a standalone guarantee. MD5 and SHA-1 also mixed bits and had many rounds. Later research found paths through their particular designs that generic-search estimates did not capture.

## Reading a new attack announcement

Before interpreting “two more bits” or “a faster attack,” ask:

1. Is it a **preimage**, **collision**, or **partial digest match**?
2. Does it attack **all rounds**, or a reduced-round version?
3. Are the **normal initial state and padding** fixed, or can the attacker choose them?
4. Did the **operation count improve**, or did the researchers use faster hardware and more energy?
5. How much **memory and parallelism** are required?
6. Was it **executed**, or is it an estimated complexity supported by smaller experiments?

A fixed-prefix search gaining two bits at four times the hashing work is expected brute-force scaling. A differential shortcut reducing comparable work is cryptanalysis. An attack can combine both.

**AI could accelerate the search for differential paths, solver strategies and structural insights.** That is a plausible research risk, not evidence that AI has broken full SHA-256. Every claimed shortcut still needs a precise target, a defensible analysis and reproducible evidence. Grover's black-box bound does not prohibit a genuine structural discovery.

**Mitigation:** if the problem is generic guessing, choose appropriate security parameters. If a substantial structural weakness is found, more seed entropy may not fix it: migrate to an appropriate alternative algorithm or construction through an authenticated, downgrade-resistant upgrade. For PQ schemes, assess the exact hash property used; a collision break does not automatically imply a break of every signature, MAC or key derivation using that hash.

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
[11] Charles H. Bennett, Ethan Bernstein, Gilles Brassard and Umesh Vazirani, “Strengths and Weaknesses of Quantum Computing,” arXiv:quant-ph/9701001. [arxiv.org/abs/quant-ph/9701001](https://arxiv.org/abs/quant-ph/9701001) — black-box quantum lower bound used for the search-model discussion.
[12] Christof Zalka, “Grover's quantum searching algorithm is optimal,” arXiv:quant-ph/9711070. [arxiv.org/abs/quant-ph/9711070](https://arxiv.org/abs/quant-ph/9711070) — matching optimality bound for the queries.
[14] https://www.rfc-editor.org/rfc/rfc6151
[15] https://shattered.io
[16] https://eprint.iacr.org/2023/285
[17] https://eprint.iacr.org/2023/277
[18] https://eprint.iacr.org/2026/1744
[19] https://eprint.iacr.org/2025/1531
[20] https://link.springer.com/chapter/10.1007/978-981-96-0941-3_8
