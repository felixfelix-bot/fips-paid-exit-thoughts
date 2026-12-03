---
title: "Review for Maxime: settlement reliability and validator trust"
description: "Agreement on execution, four reconciliation questions, and the evidence still needed before deployment."
status: "Document review · 2026-12-03"
date: 2026-12-03
---

Maxime — this reviews **Plebeian Arena — Settlement Security Programme v1.3**, dated 2026-12-03, supplied for independent review. It is a response to that document, not a new security audit or an owner decision record. The original attachment is not republished here.

## Where we agree

Reliable execution and trustworthy authorization are different problems. Validators should take responsibility for promptly executing authorized outcomes, with failover. Anyone holding the complete authorized request may also submit it. Carrying a refund does not confer ownership of its outputs.

The mint remains authoritative for spend status. A consensus settlement mirror is not necessary for this design. That does not make all receipts worthless: mint signatures and DLEQ can establish issuance, but not current unspentness or, by themselves, the complete input-to-output transaction history.

The programme therefore complements [the settlement explainer](auction-settlement.html): it adds accountability, independent operation and membership transitions.

## Four reconciliation questions

**1. Refresh the implementation baseline (§1, §3 and WS1).** The document still references PR1 and main `b830d944`. Reviewed [PR2 at `41e08e49`](https://github.com/maxime-tt/plebeian-arena-auctions/tree/41e08e4960d02366cc7fcc4a5d9c03761252fdc6) already contains record-free execution, takeover, expected-output checks, deadline handling and counters. Mark these *implemented in the reviewed branch*, not missing—and not deployed merely because code exists. [PR2](https://github.com/maxime-tt/plebeian-arena-auctions/pull/2) is the place to follow subsequent changes.

**2. Bound the bidder-exclusion claim (§2.3 and P5).** Refusing bids from known validator identities can enforce a disclosed conflict-of-interest rule. It cannot stop an operator creating another bidder key. Without an additional ownership or admission mechanism, it does not prevent quorum collusion. Please state that residual explicitly rather than presenting the identity check as closing the attack.

**3. Reconcile the evidence claims (§0.2 versus §2.8 and §6).** The document warns that round messages lack attributable signatures, yet also describes divergence as cryptographically provable. Distinguish authenticated transport, locally observed behaviour, and evidence another party can verify. A signed accusation alone does not authenticate the accused's words. Transferable evidence needs the relevant authenticated statements and their round, cohort and digest context. This is a document-level concern, not a claim that the deployed mesh was penetration-tested.

**4. Choose one recovery and timing scope (WS1 versus P10/P11).** WS1 proposes replicated packages and seller grace; later rulings favour published bid material, browser copies and a 30-day backstop. The subsequent execution discussion favours immediate validator action. Please reconcile these explicitly. Published data is not automatically retained data: name the retention provider, retrieval path and what happens after expiry. Wallet recovery can remain a separate workstream without delaying the executor PR.

## Reliability does not remove quorum trust

The programme's important warning is that a malicious threshold quorum may authorize the wrong pre-signed outcome: refunding a winning bidder instead of paying the seller. That is different from a courier redirecting an already signed swap, which it cannot do. My earlier broad suggestion that neither design could steal was too strong.

Independent machines reduce shared failures; independent operators reduce shared control. Neither a larger validator count nor cohort rotation alone supplies Sybil resistance. Admission and threshold assumptions still need stating.

## Evidence boundary and next steps

Earlier local builds and Go tests passed on PR2 and on a local merge with main `d20f9b9`. These were not a multi-server live settlement test. This review adds no deployment verification and does not independently reproduce the programme's operational measurements. The alternate-key objection and independence discussion are architectural reasoning, not reproduced attacks.

- [ ] Share `OWNER-DECISIONS-2026-12-03.md` and `ISSUE-REGISTER.md` at a pinned revision; they were not supplied with this review.
- [ ] Reconcile the four points above and identify the authoritative wording.
- [ ] Map outstanding work to existing implementation, without upgrading branch status to deployed status.
- [ ] Run the independent multi-server test: absent coordinator, offline seller, lost swap response, restart recovery and mint outage. Verify expected outputs and recipient spendability, not only input `SPENT`.

The immediate executor fix and the wider security programme can progress separately, provided their claims remain equally precise.

