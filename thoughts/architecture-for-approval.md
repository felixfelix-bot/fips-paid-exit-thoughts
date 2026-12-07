---
title: Existing ecash first — the architecture for approval
description: Three diagrams separating first-token payment, optional eHash funding, and collaboration with freaky.
status: Proposal for review — not an implementation approval
date: 2026-12-07
---

# Existing ecash first — the architecture for approval

**Recommendation:** finish a reliable payment-and-delivery path using existing customer ecash. Keep the phone prototype in our fork. Do not add mining-based funding or proof-of-work admission puzzles yet. This note is the review package, not a claim that the entire roadmap works.

## 1. Who pays whom?

![First-token settlement sequence](assets/approval-payment.svg)

The customer supplies an already-issued, compatible Cashu token. Before invoking the buyer, the router durably records the intent and token identity. It forwards the whole token to the selected exit. The exit redeems at the accepted mint; confirmed settlement must precede upstream access. The router then records one downstream credit, with crash/replay recovery rather than a second spend.

**Zero-float means no router-funded reserve is required for this transaction. It does not mean free access or newly created money.** The router may lack internet reach before purchase; the exit still needs a working route to its mint. Mesh reach to the exit is a prerequisite.

The minimal router forwarding path has no token splitting, swap or margin. Token value, unit, fees and package bounds must fit. This does not prohibit the exit using the mint's redemption/swap protocol to settle proofs. An ambiguous timeout enters reconciliation, never an assumed failure followed by another payment.

Native FIPS remains the dataplane owner. Our local adapter reports measured path evidence and entitlement state. Unknown or stale delivery evidence stops new sales; notices report that decision rather than enforcing it.

## 2. Is this eHash or Hashpool?

![Payment, mining claims and admission puzzles are different mechanisms](assets/approval-funding.svg)

**No: eHash is not required by the recommended path.** [Hashpool's own explainer](https://hashpool.dev/articles/what-is-hashpool/) describes an accountless pool issuing ecash representing mining shares. It distinguishes eHash from bitcoin-backed ecash and describes variable-value claims accruing value as the pool finds blocks. That is a different asset and risk model, not automatically a sat-denominated token accepted by our exits.

An optional funding adapter could eventually redeem or convert those claims into accepted payment ecash. Before recommending it we need explicit issuer trust, units, valuation, maturity/redemption conditions, fees, liquidity and failure recovery. Who bears the conversion risk? Who funds any subsidy? Without answers, connecting the arrows would conceal a financial dependency.

My earlier phone-hashing estimate did **not** justify dismissing all eHash/Hashpool designs. Nor is the claim that outsourced work cannot support a payment system correct. The relevant question is what backs the claim and how the exit settles it.

A proof-of-work **admission puzzle** is separate again: work buys request-processing permission, not ecash or internet access. I recommend neither implementing it now nor prescribing an 18–22-bit difficulty without device benchmarks and an observed abuse problem.

## 3. Where does collaboration happen?

![Our fork and upstream agreement boundary](assets/approval-ownership.svg)

We have [our collaboration issue #1](https://github.com/felixfelix-bot/fips-phone-exit/issues/1) and [our draft implementation PR #2](https://github.com/felixfelix-bot/fips-phone-exit/pull/2). Updates include the prototype investigation and shared-mint proposal. These are **not issues or PRs on fr34aky's repositories**. We have respected the instruction not to open those upstream.

Publishing in our repo and inviting freaky does not prove he saw, reviewed or agreed to the work. My earlier wording implied more coordination than was verified. Recommendation: continue in our fork, provide a short review package, then seek feedback through an agreed channel before proposing upstream integration.

**Questions for freaky:** Is an optional authenticated-peer exit role something you want to review? Which existing interfaces should we reuse? Would you prefer a library seam, an optional app role, or an independent fork? Would you consider a shared accepted-mint profile, while preserving operator choice?

## Shared mints: published is not adopted

The [published shared-list proposal](https://github.com/felixfelix-bot/fips-phone-exit/blob/main/docs/shared-default-mints.md) currently contains `https://mint.coinos.io`, already in the inventoried TollGate defaults. fips-exit requires operator configuration. This is a minimum compatibility proposal, not upstream adoption, a mint health check, or an endorsement of issuer solvency. One shared issuer also provides no multi-mint resilience.

## Evidence boundaries and corrections

The router paid-exit bench previously demonstrated purchase, traffic and cutoff. The phone prototype has individual forwarding observations, but **repeatable positive/negative pin-policy acceptance is NOT ESTABLISHED**. A positive response alone does not prove rejection of an unpinned peer.

Two earlier explanations were overstated. Android emulator `10.0.2.2` is the [host loopback alias](https://developer.android.com/studio/run/emulator-networking), not the phone itself; using it does not inherently cause erroneous local delivery. MMP transmit/receive counter asymmetry does not isolate emulator NAT loss from transport, decryption or dispatch rejection. The slirp cause remains unproven. These claims must not be used to approve the prototype.

## Approval requested

Approve the architecture and priority, not an unverified deployment: **existing-token payment first; our fork for phone development; upstream changes only by agreement; eHash funding and abuse puzzles separate and deferred.** The next acceptance gate is repeatable controlled-endpoint traffic, live-session negative controls, settlement/reconciliation safety and device lifecycle tests—not another isolated byte count.

