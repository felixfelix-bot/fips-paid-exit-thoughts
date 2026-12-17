---
title: "What the BitDevs Berlin archive actually records about hash attacks"
description: "A survey of every agenda from 2019 to 2026: what improved, what did not, and why none of it threatens Bitcoin mining."
status: "Research survey · archive snapshot, not a security assessment"
date: 2026-12-17
---

# What the BitDevs Berlin archive actually records about hash attacks

This is the follow-up to [how structural hash attacks work](pq-hash-functions.md#how-structural-attacks-work). It replaces the general answer with what the Berlin seminar archive actually contains.

**Scope:** all 87 agendas on [bitdevs.berlin](https://bitdevs.berlin), from seminar #0 (16 October 2019) to #86 (9 December 2026). Every outbound link was keyword-scanned; plausible items were read to primary text. The full manifest is recorded separately from this article.

**Verdict: every hash-cryptanalysis result in that archive is a collision attack on a reduced-round function. Bitcoin mining needs preimage resistance. Nothing in the archive reduces Bitcoin's mining security, and nothing in it is a hardware, AI or quantum shortcut.**

## The one distinction that settles most confusion

- **Preimage attack:** given a digest, find an input that produces it. This is what proof-of-work mining requires, because miners must find a block header whose double-SHA-256 output falls below a target.
- **Collision attack:** find two different inputs with the same digest. Useful for protocol tricks or for judging signature parameters. Mostly irrelevant to mining.

A collision result is not a weaker preimage attack. They are different goals with different costs.

![Rounds attacked by the strongest Berlin-linked results, against each function's full round count. Bitcoin's proof of work requires the full 64 rounds of SHA-256.](assets/pq-rounds.svg)

## The results, in order

- **#41, 14 March 2023** — [agenda](https://bitdevs.berlin/2023/03/14/socratic-seminar-41.html). ePrint [2023/285](https://eprint.iacr.org/2023/285) reported the first *actually computed* colliding pairs for 40-step RIPEMD-160 (about 16 hours, 115 threads) and a 39-step semi-free-start SHA-256 collision (about 3 hours, 120 threads). A companion paper, ePrint [2023/277](https://eprint.iacr.org/2023/277), estimated 36-step RIPEMD-160 at 2^64.5 but did not run it.
- **#53, 13 March 2024** — [agenda](https://bitdevs.berlin/2024/03/13/socratic-seminar-53.html). A “partial pre-image attack on proof-of-work blockchains” paper. The claimed “56 leading zeros” means 56 hexadecimal digits, or 224 bits, and the paper demonstrates no mining speed-up. Its SAT experiments search only thousands of nonces. This is the one item whose headline sounds like mining progress; on inspection it is not.
- **#54, 10 April 2024** — [agenda](https://bitdevs.berlin/2024/04/10/socratic-seminar-54.html). The tweet about a practical 31-step SHA-256 collision refers to the ASIACRYPT paper below. The other link, arXiv 2403.08023, is a quantum *difficulty-manipulation* result, not a hash shortcut.
- **#61, 13 November 2024** — [agenda](https://bitdevs.berlin/2024/11/13/socratic-seminar-61.html). ColliderScript uses 160-bit collisions constructively, grinding roughly 2^80, to build covenants. It does not break Bitcoin's hashes.
- **#63, 8 January 2025** — [agenda](https://bitdevs.berlin/2025/01/08/socratic-seminar-63.html). The first practical 31-step SHA-256 collision, found in about 1.2 hours on 64 threads with negligible memory. The improvement over EUROCRYPT 2024 was removing a 2^48 memory bottleneck, not reaching more rounds. The authors state the attack is “still far from threatening” full SHA-256 with its 64 steps.
- **#75, 14 January 2026** — [agenda](https://bitdevs.berlin/2026/01/14/socratic-seminar-75.html). ePrint [2025/1531](https://eprint.iacr.org/2025/1531) computed 41-step and 42-step semi-free-start RIPEMD-160 collisions at about 2^49.8 and 2^53.9, and gave the first valid 44-step attack at 2^76.9 as theory. The same agenda listed reservoir computing on SHA-256 ASICs, which repurposes mining hardware for a different task and reports no mining acceleration.
- **#83, 9 September 2026** — [agenda](https://bitdevs.berlin/2026/09/09/socratic-seminar-83.html). ePrint [2026/1744](https://eprint.iacr.org/2026/1744) reports three colliding message pairs for 42-step RIPEMD-160 at a theoretical complexity near 2^47.4, two steps beyond the previous practical record.
- **#86, 9 December 2026** — [agenda](https://bitdevs.berlin/2026/12/09/socratic-seminar-86.html). The SPHINCS security-formula item, an Anthropic lattice FAQ and discrete-logarithm rumours are all signature-side. None is a hash-preimage advance.

Everything else matching “hash” was implementation plumbing: sighash caches, MuHash, ASIC overclocking, Lightning preimage bugs. Those are not cryptanalytic progress.

## Where the “a couple more bits” framing comes from

The papers report **steps plus a log2 complexity**. A one-step gain can be worth many bits: 43-step RIPEMD-160 at 2^62.3 versus 44-step at 2^76.9 is roughly 14 bits for one step. Conversely, small announced “bit” improvements are often complexity tweaks inside the *same* step count—such as replacing a 2^48-memory bottleneck with a practical implementation.

So “two more bits” does not mean “two rounds closer to full SHA-256,” and neither unit measures distance to breaking Bitcoin. The margin there is measured in **whole rounds**, not bits.

## Attack models matter

Free-start and semi-free-start collisions let the attacker choose part or all of the starting chaining value. Pseudo-preimages relax the target. Bitcoin's proof of work fixes an 80-byte header and asks for a specific full-round double-SHA-256 result below a target. Reduced-round, semi-free-start and pseudo-preimage results do not transfer to that setting.

The practical runtimes in the papers—1.2 hours, 16 hours—are cluster times for those weakened variants. They are real computation, not estimates, but they are not attacks on the deployed function.

## What would actually matter for Bitcoin

- **A practical full-round SHA-256 preimage or partial-preimage speed-up** would change mining economics immediately. No such result appears in the archive.
- **A collision break of full SHA-256 or RIPEMD-160** would matter for address and protocol constructions that rely on collision resistance. Not achieved.
- **The known margin** is that attacks reach roughly half to two-thirds of the rounds, and the cost per additional round rises steeply in the papers' own tables.

Grover's quadratic speed-up would still leave enormous work for a full preimage. It appears nowhere in the archive as a concrete hash result. The 2026 AI, lattice and discrete-log items concern signatures, not hashing.

## Coverage and limits

- 87 of 87 agendas fetched successfully; 156 keyword matches triaged; roughly 25 read to full primary text.
- ePrint blocked direct access from the survey host, so PDFs came from archived copies of the same documents. Springer chapters were paywalled; authors' full ePrint versions were used instead.
- One link in #86, a stacker.news post, returned an empty body with no archived copy and remains unclassified.
- This is a survey of what the archive links to, not an independent audit of each paper's proofs. Meeting recordings were not available or linked.

**Bottom line:** the Berlin archive records genuine cryptanalytic progress in collision attacks on reduced-round SHA-256 and RIPEMD-160. It records no progress against the preimage problem Bitcoin's mining depends on. If a seminar item claims preimage or mining progress, check its target, round count and attack model before believing the headline.
