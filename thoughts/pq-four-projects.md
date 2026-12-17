---
title: "4. A learning lab for balloons, TollGate and ESP32"
description: "Projects that turn cryptographic concepts into measured engineering without claiming a research prototype is money."
status: "Proposals · none of these experiments is claimed implemented here"
date: 2026-12-17
---

# A learning lab for balloons, TollGate and ESP32

[Start at lesson one](pq-one-foundations.md), or review [blind issuance](pq-three-blind-coins.md). New companions: [Cashu cryptography from zero: decoding the notation](pq-cashu-cryptography.md), [blind post-quantum signatures](pq-blind-signatures.md) and [how blind PQ fits in Cashu](pq-blind-cashu.md). These are proposed experiments, not new deployed features. The goal is to learn while answering questions our projects actually face. We have not selected an ESP32 model; original Xtensa devices, S3 and RISC-V variants are not interchangeable benchmark targets.

## Project 1: a signed balloon packet you can attack

Start with a bench transmitter and receiver. Serialize device ID, boot epoch, sequence number, measurement and protocol version unambiguously. Sign with a maintained ML-DSA implementation using a standardized parameter set. Pin the public key at the receiver. Deliberately alter a reading, swap the public key and replay an earlier packet. Record which check rejects each attack.

![Balloon authenticity pipeline with separate signature and replay checks before accepting telemetry.](assets/pq-balloon.svg)

**What you learn:** authenticity is not freshness; a valid signature does not establish a correct sensor reading; identity requires a trusted key binding. A reset must not silently reopen the old replay window. Public reception can remain unencrypted.

**Measure:** signing time distribution, peak stack and heap, total flash, radio bytes, end-to-end delay, and energy from current measurements. Do not equate elapsed time with energy or RAM with free heap. Include wireless tasks and the real packet parser in the final run.

## Project 2: spend fewer signatures, not weaker signatures

ML-DSA-44 adds 2,420 signature bytes before framing or public-key transmission.[2] At an illustrative net payload rate of 1,200 bits/s, the signature alone costs 2,420×8/1,200 = 16.13 seconds. At 50 bits/s it costs 387.2 seconds. These are arithmetic examples, not measured balloon-link rates; baud is symbols/s and is not automatically bits/s.

Compare signing each packet against signing a batch's Merkle root. Give each packet its membership path. You amortize the root signature, but add path bytes, buffering and authentication latency. The batch cannot be finalized until its contents are known; a lost signed root may make every received member unusable until that root is recovered. A Merkle path is not a replacement for the root's signature.

**Success criterion:** fewer total transmitted bytes and acceptable time-to-authenticate under a recorded packet-loss trace. Include headers, coding, retries and paths. This is a more interesting experiment than timing a signature in isolation.

## Project 3: a PQ-authenticated TollGate receipt

Keep the existing payment rail unchanged. Add an experimental receipt binding an accepted payment reference, gateway identity, purchased allowance, unit, expiry and protocol version. A PQ signature can authenticate this statement without claiming that the ecash itself has become PQ-safe.

Avoid publishing raw bearer secrets or a globally correlatable user identifier in receipts. Decide whether the receipt is only evidence or also an authorization capability. If it grants access, binding it to a session and rejecting replay become enforcement requirements.

**What you learn:** replacing one signature does not migrate the entire system. Transport authentication, token issuance, spending conditions, accounting and settlement are separate dependencies. A PQ receipt does not prove that the gateway actually delivered bytes; it proves the gateway signed a statement.

**Success criterion:** a modified allowance, wrong gateway, expired receipt and replayed authorization are rejected at the real enforcement point. Never describe a standalone verifier as deployed access control.

## Project 4: measure the price of private coins

![Three ESP32 roles: receiving and checking, private wallet operations, and mint accounting. Costs must be measured separately.](assets/pq-roles.svg)

Build a local test-value voucher baseline with a PQ signature, explicit denomination and atomic spent-state handling. Label it linkable at the mint. Then evaluate one published blind-signature implementation on a desktop before attempting a port. Record the exact revision, parameters, security model and license.

Separate **withdrawal client**, **mint signer**, **recipient verifier** and **refresh client** measurements. The difficult proof generation may be on the wallet, not the server. An ESP32 that can verify phone-prepared tokens has not demonstrated an independent private wallet. Offloading a proof to a helper can disclose the coin's witness or spending capability; it is a trust change, not merely acceleration.

Measure serialized coin bytes, issuance traffic, rounds, peak memory and latency. Reject candidates based on a stated device budget and measured operation—not “lattice is fast” or “862 KB cannot fit.” Large transcripts may stream; whether a particular implementation streams is an empirical question.

**Success criterion:** a reproducible feasibility report, including failure. Do not reduce security parameters to make a demonstration fit and then call it a secure solution. Do not use real value until the construction and implementation have appropriate independent review.

**See also:** [Cashu cryptography from zero](pq-cashu-cryptography.md), [blind post-quantum signatures](pq-blind-signatures.md) and [how blind PQ fits in Cashu](pq-blind-cashu.md) — the live NUT-501 and NUT-504 drafts and what exists to run today.

**Note on the two Cashu drafts, because they are easy to confuse:** NUT-501 changes the mint's blind signature (hybrid Keyset V4). PR #504 adds a SHRINCS hash-based fallback to the coin's *spending condition* and leaves issuance classical. Project 4 below is aimed at the first question — whether private issuance can be measured on-device — not at the second.

## A useful order

1. Run the signed-packet attack lab; understand keys and replay first.
2. Compare individual signatures with signed batches on the actual radio.
3. Add a test-only TollGate receipt without changing payment semantics.
4. Evaluate private issuance as a separate research/porting task.

For every result record board and chip revision, clock, toolchain, optimization flags, library revision, parameters, sample count, wireless workload, failure cases and measurement method. Report signing tails as observed statistics, not hard worst-case bounds. Preserve the raw traces.

## Corrections that shape this series

Earlier discussion called Cashu's historical primitive blind Schnorr; the cancellation construction is BDHKE, and the current specification snapshot is described separately in lesson three. It also treated issuance communication as if it were the final coin and declared PQ blind schemes unusable on-device without a port measurement. Those conclusions were too strong. No borrowed cross-chip timing figures or claims of unexplored novelty are used here.

The question is not whether we can attach the letters PQ to a project. It is **which security property the project needs, where the computation happens, and whether the complete system fits its energy, memory and trust budget**.

## Sources

[2] https://csrc.nist.gov/pubs/fips/204/final
