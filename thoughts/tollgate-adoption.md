---
title: TollGate adoption starts with a working connection
description: Community Wi-Fi offers a place to test paid access; cellular offers a hypothesis, not a shortcut past operator integration.
status: "Draft — sourced leads, cellular proposal, no pilot claimed"
date: 2026-12-10
---

The useful adoption question is not who might accept bitcoin. It is who can turn a payment into a working connection, measure what was delivered, and recover when those two things disagree. TollGate should be an open protocol that operators can implement, not a requirement to buy connectivity from our own mobile virtual network operator (MVNO) or reseller.

Start with two or three happy dogfood sites: small deployments where the people running and using the service can report what actually happened. Community Wi-Fi offers concrete leads. Cellular could eventually reach further, but an eSIM and a payment endpoint do not by themselves make a working service.

## Wi-Fi: leads, not deployments

[Common Room in Indonesia](https://commonroom.info/) describes community-internet work since 2019, a school beginning in October 2021, and activity across 11 regions. That makes it relevant to understanding locally operated networks. It does **not** establish that these networks sell Wi-Fi, that their routers support TollGate, or that anyone there wants a pilot.

In the Philippines, World Mobile's [CWC partnership announcement](https://worldmobile.io/blog/post/world-mobile-announces-a-partnership-with-cwc) describes a pipeline of 2,140 locations. A pipeline is not a live network count.

[BusinessMirror's September 28, 2026 report](https://businessmirror.com.ph/2026/09/28/remote-surigao-islands-now-wirelessly-wired/) describes four General Luna sites using the SSID `eSariSari WiFi`, with GCash, Maya, cards, load and cash among the payment options. This is company-attributed reporting, not an independent field audit. [eSariSari's own post](https://esarisari.net/blog/superwifi-siargao) describes the same four sites as its "first live rollout in the Philippines" and calls 2,140 locations a "planned" framework. BusinessMirror's publication date is September 28, 2026; no publication date was located on eSariSari's page. The actual launch date, including the January-versus-September question, remains unresolved.

The question for a future, authorized pilot is narrower than replacing those payment methods: can a site offer another way to buy access without making operation or support harder? We still need the router and controller inventory, authority to change access rules, and a clear account of how payment currently opens a session.

## Bitcoin branding is not an access protocol

The [Bitcoin Mobile launch announcement](https://worldmobile.io/blog/post/bitcoin-mobile-launches-on-world-mobile-a-new-mobile-service-for-a-new-era) advertises up to 8% bitcoin rewards. Rewards are not connectivity ecash.

World Mobile's [account-management announcement](https://worldmobile.io/blog/post/a-better-way-to-manage-your-connectivity-the-new-world-mobile-account-management-experience-is-live) describes x402 USDC checkout on Base and Polygon. Account checkout is not evidence that a phone can pay with Cashu from a restricted connection and immediately receive a data allowance. Neither announcement demonstrates TollGate compatibility.

These are useful distinctions, not criticisms of those products. The integration question concerns the path from payment to permission to send packets, rather than the currency displayed at checkout.

## Cellular: separate the SIM from the payment

A SIM authenticates a subscriber to the mobile network. A bearer payment would pay for an allowance. Keeping those roles separate does not remove subscriber provisioning, operator obligations, or any applicable identity requirements; it also does not make cellular use anonymous.

The proposed journey is straightforward to describe:

1. Discover a participating network and its offer.
2. Obtain and provision a suitable eSIM, satisfying the operator's prerequisites.
3. Reach a restricted service endpoint before buying general internet access.
4. Negotiate price, allowance, expiry and accepted mint; pay.
5. Have the operator authorize and meter that allowance, then renew when needed.

**This is an aspirational flow, not a demonstrated TollGate implementation.** Initial eSIM download may itself require connectivity. A phone with no profile, a provisioned subscriber with no balance, and a subscriber whose bundle has expired are three different starting conditions. Success in the last case does not solve the first.

[BetterRoaming's support page](https://www.betterroaming.com/support/what-if-my-plan-expires-or-i-run-out-of-data/) says users can top up without an internet connection using the link in their Welcome SMS. That documents a customer flow worth investigating. It does not disclose the exact zero-rating or core-network implementation, prove access to arbitrary endpoints or Cashu mints, or establish universal handset support, no-data eSIM bootstrap, or TollGate support.

[silent.link's rates page](https://silent.link/rates) describes pay-as-you-go service in more than 160 countries, network-dependent prices, and a balance and plan that never expire, including at zero balance. Those product terms are not proof that its restricted-access path could carry a third-party payment protocol. Specific regional per-GB prices are not verified here.

[1GLOBAL](https://www.1global.com/) markets eSIM, IoT, mobile-operator and embedded-connectivity services. Its [IoT Portal API reference](https://docs.things.1global.com/apireference/) documents automating operations that would otherwise be manual — activating a SIM or changing a rate plan. The observed unauthenticated `GET /api/v2.0/sims/` returned `401`; that response establishes neither functionality nor integration rights. The reference documents a SIM-management surface, not evidence that payment-to-access authorization is exposed, that an account with the needed rights would be granted, or that TollGate could be implemented on top of it.

## Spare capacity is a hypothesis, not a cost model

An operator might earn incremental revenue from otherwise unused capacity. But the tempting illustrative figure of $0.05 per GB is **not a measured cost** and is not a business case. Fixed-cost recovery, congestion opportunity cost, roaming terms and channel cannibalization can all change the answer.

Nor is the engineering just “add Cashu and an endpoint.” Someone must verify payments and control core-network authorization, usage metering, exhaustion and renewal. Mint trust, settlement, refunds, payment/access mismatches and the authority to change roaming access rules need explicit designs. A reseller may not control the relevant network functions at all.

A useful experiment would measure delivered bytes, access timing, failed payments, failed renewals and recovery, alongside the operator's real costs and restrictions. Until then, neither profitability nor turnkey integration is established.

## What not to do yet

Do not treat these organizations as partners, claim a first deployment, or pitch a nationwide rollout before small sites work reliably. Do not equate rewards, account checkout and packet-level paid access. Do not promise that payment replaces regulatory identity checks.

No outreach is part of this milestone. An optional interest form remains a design question: decide purpose, consent, data minimization, retention and who handles responses before deploying one. The available SIM conversation summary was truncated; its unread remainder is not evidence for this article.

## Proposed failure tests

Design only; none executed. Agree policy and limits before testing. Capture sanitized receipts, counters and timestamps, never bearer secrets.

| Case | Required outcome | Evidence |
|---|---|---|
| Duplicate redemption | No double credit; retries recover original receipt | Concurrent request and allowance logs |
| Payment accepted, access denied | Recover access or follow explicit refund policy | Payment receipt and failed traffic probe |
| Exhaustion | Enforce agreed limit within predefined tolerance | Counters and traffic capture |
| Renewal failure | No unverified extension; preserve purchased allowance | Before/after allowance and reachability |
| Mint unavailable | No unverified credit; handle existing allowance per policy | Timeout injection and state logs |
| Metering discrepancy | Reconcile agreed counting boundary and tolerance | Client/operator counters |
| Refund ownership | Named responsible party; no double refund | Receipt and reconciliation record |

## Current state

This checklist is the working state of the article, not a claim that the proposed systems have been built. Checked items establish only the evidence level stated.

- [x] **Verified documentation:** BetterRoaming describes top-up without internet via the Welcome SMS link; the source is linked above. Network mechanism and applicability to TollGate remain unverified.
- [x] **Verified documentation:** 1GLOBAL's IoT Portal API reference describes programmatic SIM activation and rate-plan changes. The observed unauthenticated `GET /api/v2.0/sims/` returned `401`, establishing neither functionality nor integration rights. Payment-to-access authorization is not shown.
- [x] **Verified product terms:** silent.link describes PAYG coverage and non-expiring balance/plan; no regional price or third-party endpoint capability is asserted.
- [x] **Sourced leads:** distinguish Common Room's self-description, CWC's announced pipeline and four reported sites; none constitutes a field audit or TollGate deployment.
- [x] **Scope clarified:** an open protocol, not our MVNO; SIM authentication and payment remain separate, with provisioning and regulatory prerequisites unresolved.
- [ ] **Unverified — reconcile the Philippine launch date:** close only with an attributable source resolving January versus September; do not infer rollout size from the pipeline.
- [ ] **Unverified — map Wi-Fi integration:** record hardware, controller APIs, session enforcement and support responsibilities; close with a reproducible payment-to-access test on an authorized site.
- [ ] **Blocked — cellular authorization and bootstrap:** identify an authorized operator integration path, provisioning prerequisites and applicable identity rules; document who can change core and roaming policy before proposing a test.
- [ ] **Unverified — restricted access and charging:** test endpoint and mint reachability, handset behavior, allowance activation, metering, exhaustion and renewal; close only with captures from the stated starting conditions.
- [ ] **Unexecuted — run failure and settlement tests:** define mint trust, duplicate-payment handling, refunds and recovery; require observed outcomes for payment accepted/access denied and renewal failure.
- [ ] **Next — establish two or three happy dogfood sites before broad outreach:** agree acceptance criteria and support ownership, then retain actual user and operator evidence; no such sites are claimed here.
- [ ] **Blocked — wider publication, outreach and interest form:** obtain separate approval; settle privacy and consent decisions before collecting contact information. This draft authorizes none of them.
