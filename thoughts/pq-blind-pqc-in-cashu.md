---
title: "Where blind PQC fits inside Cashu"
description: "How the learning guide relates to the live PQ proposals, what exists to run today, and what is worth building now."
status: "Orientation · maps the series onto real specs and code"
date: 2026-12-17
---

# Where blind PQC fits inside Cashu

You asked how the [learning guide](pq-four-projects.md) connects to what is being proposed in Cashu, what exists to use, and what is worth doing now. This page is the map.

**Short version:** the proposals exist and are further along than the guide implies. A hybrid post-quantum blind-signature keyset (NUT-501) is drafted, a reference C implementation and a Rust mint/wallet implementation are open. The guide's projects are the *learning track* that lets you contribute to those; they are not a substitute for them.

## Vocabulary first

- **NUT:** a Cashu specification document. NUT-00 is the base cryptography; NUT-501 is the post-quantum proposal.
- **Keyset V4:** a keyset that carries both the classical and post-quantum blind signature.
- **Hybrid:** both signatures required; break one and the coin is still protected by the other.
- **Blind authentication token (BAT):** a token that authorises a mint request, also moving to the V4 format.

## How the learning guide maps onto Cashu

| Guide piece | What it taught | Where it lands in Cashu |
|---|---|---|
| [Lesson 1](pq-one-foundations.md): hashes, MACs, signatures | the vocabulary | Cashu's proof, secret, signature fields |
| [Lesson 2](pq-two-signatures.md): SLH-DSA, ML-DSA | post-quantum signatures | not directly used—NUT-501 chose UOV, a multivariate scheme |
| [Lesson 3](pq-three-blind-coins.md): blinding and why commitment alone links | the core problem | the reason NUT-501 needs a zero-knowledge proof |
| [Hash functions](pq-hash-functions.md): collision vs preimage | attack goals | why scheme security depends on the *right* hash property |
| [Cashu primer](pq-cashu-primer.md) | the notation | how to read NUT-00 and NUT-501 |
| [Blind PQC](pq-blind-signature-options.md) | commit-and-prove | how NUT-501's PoMFRIT half works |
| [Projects](pq-four-projects.md) | build experiments | the on-ramp to contributing |

Two honest corrections to the guide, given what the proposals actually use:

1. **It is not lattices.** NUT-501's post-quantum half is **UOV** (multivariate) plus **FAEST** (VOLE-in-the-head). The guide's ML-DSA lesson is still the right way to learn what a post-quantum signature is, but the live proposal took a different road.
2. **The proof is the product.** The guide frames privacy as "hiding a signed commitment behind a proof". In NUT-501 that proof is the main computational cost and the main engineering work—not a detail bolted on at the end.

## What exists to use today

- **Specification:** [NUT-501 draft](https://github.com/cashubtc/nuts/pull/501), Keyset V4, open pull request (draft), 11 commits, last updated 16 Dec 2026. Includes a full protocol section, test vectors and error codes.
- **Reference crypto:** [`a1denvalu3/vole-mole`](https://github.com/a1denvalu3/vole-mole/tree/cashu-nut-501), a fork of Cloudflare Research's voluminous VOLE-in-the-head library, branch `cashu-nut-501`. C++23 with a C ABI; its own report is 22/22 tests passing.
- **Mint and wallet in Rust:** [CDK pull request #3150](https://github.com/cashubtc/cdk/pull/3150), draft, open, on top of the Nutroot stack. This is the most complete end-to-end demonstration: two wallets talking to a SQLite-backed mint, minting, swapping, melting with the hybrid proofs.
- **Mint performance data:** reported in the NUT-501 discussion thread (16 Dec), measured on a CDK commit from 14 Dec.

**What does not exist yet:** a merged spec, a merged implementation, mobile wallet support, or any hardware result. There is no published ESP32 measurement for the V4 proof path that I could find.

## What is worth implementing right now

Ordered by what teaches the most and risks the least:

1. **Read the spec against a real token.** Take a V4 token from the PR's test vectors and walk every field: `B_`, `B_pq`, `C_`, `C_pq_`, `pq_proof`. This is hours of work and makes the rest legible.
2. **Run the reference implementation's tests.** Build `vole-mole`'s `cashu-nut-501` branch, run its vector generator, and time proving and verifying on your own machine. You will get your own numbers for the table in [the blind PQC page](pq-blind-signature-options.md).
3. **Write the verification side for a different language.** The proof verification is a pure function of public inputs. A clean Rust or Python verifier that reproduces the test vectors is a genuinely useful contribution and a good cryptography exercise.
4. **Measure the wallet-side cost.** The spec's numbers are mint-side. Proving time and proof size on a mid-range phone, and on an ESP32, is an open question relevant to your own projects.
5. **Contribute the ESP32 data point.** If an ESP32 can verify a 9 KB FAEST proof in acceptable time, that is a concrete result nobody has published yet.

**What I would not do first:** implement the full scheme from scratch, or attempt to design a new post-quantum blind signature. The proposal is moving, the security assumptions are fresh, and the reference implementations are ahead of anything a solo first pass would produce.

## Honest status, December 2026

- NUT-501 is a **draft pull request**, not a merged standard.
- The reference implementation is a **fork on a branch**, not a release.
- The CDK integration is a **draft pull request**.
- The scheme is **hybrid**, so today's coins keep their classical protection while the new half is evaluated.
- No independent security audit of the full construction was found in this survey.

None of that is a reason to ignore it. It is the earliest point at which an interested outside contributor can read the whole thing, run the code, and ask useful questions.
