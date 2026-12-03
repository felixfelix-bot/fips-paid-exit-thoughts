---
title: "Who carries the auction payment?"
description: "External couriers, validator execution, and a seller-first settlement policy with bounded fallback."
status: "Analysis · 2026-12-03"
date: 2026-12-03
---

# Who carries the auction payment?

An auction can agree who won without delivering the seller's money. That gap is where settlement design matters: someone must carry an authorized request to the mint, handle an uncertain response, and preserve enough information for recovery.

Plebeian Arena's v0.6.0 external-courier design and its validator-execution PR1 divide that responsibility differently. This compares the pinned [main snapshot][main] and [PR1 snapshot][pr1], not a running deployment. My preference is seller-first execution with validator fallback: let the beneficiary collect promptly, without making their availability a condition of payment.

## Carrying is not spending

The main design fixes the outputs in the bidder's pre-signed SIG_ALL request. Once fully signed, anyone holding that exact request can submit it. Submission does not confer ownership: only the recipient wallet key can spend the resulting locked outputs.

<figure class="wide-scroll"><a class="fig-open" href="assets/auction-who-executes.png"><img src="assets/auction-who-executes.png" alt="Actors and handoffs: main leaves the mint swap to a courier, PR1 gives it to validators, and the proposal lets the seller collect first with a validator backstop"></a><figcaption><span class="hint">Scroll or tap for full size.</span> Actors and handoffs: main leaves the mint swap to a courier, PR1 gives it to validators, and the proposal lets the seller collect first with a validator backstop</figcaption></figure>

## Two placements of responsibility

Main has no on-chain settlement record and one elected signing coordinator. The signature is produced; what is unowned is the step after it. If the courier is absent, the request survives, but nothing in the auction says who else should submit it.

In both snapshots the division is the same: the elected coordinator validator **signs** the committed template's digest and publishes the committee signature; an external executor — the courier, or the recipient's wallet — only **submits** the resulting swap to the mint. The chain makes no mint call.

PR1 adds a rank ladder so a lower-ranked validator can take over, plus an on-chain settlement record that validators verify at block time. The rank is just the validator npubs sorted as lowercase hex: rank 0 is the smallest, rank *k* waits *k* times a fixed offset before acting, and every node derives the same order from the committed roster, so there is no separate list to drift. It orders who goes first, not who counts for more — the FROST threshold is unchanged. Takeover makes execution replaceable without re-signing; it does not by itself make a signed move reach the mint.

## A seller-first policy

I would rather have the beneficiary collect promptly than have payment depend on a volunteer's uptime. So: prompt signing, with takeover kept separate; a short bounded grace period for the seller; and fallback well before locktime. Fallback needs margin for retries, a queue, clock skew, and takeover — a fallback at the last minute is not a fallback.

Outbid refunds should be immediate, not batched. A losing bidder's funds should not wait on the winner's settlement.

None of this turns a mint outage into a guarantee. If the mint is unreachable at the deadline, no policy can promise that payment lands on time; it can only decide what follows and record it.

<figure class="wide-scroll"><a class="fig-open" href="assets/auction-deadline.png"><img src="assets/auction-deadline.png" alt="Timeline from the committed outcome to locktime: the seller's grace period ends well before the fallback, which needs a margin for clock skew, queueing, takeover and retries"></a><figcaption><span class="hint">Scroll or tap for full size.</span> Timeline from the committed outcome to locktime: the seller's grace period ends well before the fallback, which needs a margin for clock skew, queueing, takeover and retries</figcaption></figure>

## What recovery data must survive

A seed restores the spend key and nothing else. In this construction the bidder chooses random output secrets and blinding factors, so restoring funds needs the template that carries them: NUT-09 restoration requires the blinded message `B_` and the unblinding factor `r`. Lose the template and the seed cannot reconstruct the proofs.

That is why "the wallet has a backup" is not the same claim as "this payment is recoverable".

## PROPOSED: a replicated recovery package

A newer proposal is that every participant retain recovery data until the seller confirms proofs received and successfully swapped, with anyone able to supply missing pieces. Frame this as a replicated recovery package, not a second ledger of balances.

The package should hold: the exact signed request and template, the output secret and `r`, the mint keyset identifier, and the resulting signatures once known — identified by content hash. No seeds, private keys, or FROST secret nonces.

Durable copies should exist at validators or independent archives before anyone relies on fallback. A fallback executor that cannot obtain the template has no more power than the missing coordinator.

Acknowledgement should be authenticated and bound to the auction, the bid, the outcome, the package hash, and the intended wallet or an explicitly authorized identity. Emit it only after the wallet has durably saved and verified the proofs — ideally after redeeming them into outputs it has backed up. The ACK means receipt, not current unspentness.

Keep a grace period after the ACK, plus an archive policy. Do not let a silent TTL delete unresolved recovery data, but address storage quotas and abuse: indefinite retention needs explicit terms, not an unbounded promise.

## What a record can and cannot prove

A `SPENT` answer for an input does not mean the seller was paid. A proof can be spent into a different output, the response can be lost after the input was consumed, or the bidder's own refund branch can have taken it. So recovery has to check the expected outputs and verify the DLEQ proof: if they are absent, the state is unresolved — not failed, and not paid. Offline DLEQ verification is possible — see the verification path in [`settle.go`][settle] and the helpers in [`cashu.go`][cashu]. But it establishes issuance, not current unspentness, and it does not independently link one input's consumption to one output's creation.

The layers are worth keeping distinct. The mint alone is the authority on spend status; the chain carries the auction outcome and template; wallets hold journals, caches, and recovery data, with optional audit receipts as evidence rather than authority.

A consensus record is unnecessary unless an explicit consensus rule needs historical issuance evidence. Settlement records are useful for coordination and audit; that is a different requirement.

The principle underneath is simple: stored immutable recovery bytes are not a mirrored authoritative balance. They let you re-derive a claim against the mint, and only the mint can say whether that claim is still unspent.

<figure class="wide-scroll"><a class="fig-open" href="assets/auction-authority.png"><img src="assets/auction-authority.png" alt="Four layers: the mint holds spend state, the chain holds the outcome and template, the recovery package holds the openings, and the wallet holds caches and acknowledgement"></a><figcaption><span class="hint">Scroll or tap for full size.</span> Four layers: the mint holds spend state, the chain holds the outcome and template, the recovery package holds the openings, and the wallet holds caches and acknowledgement</figcaption></figure>

## What still needs doing

A checklist, ordered by what blocks a launch rather than by what is interesting.
Status is read off the two snapshots, not a running deployment. Suggested owners
follow authorship and the handover, not commit counts: ChiefmonkeyArt wrote the
chain PR1, so signing and execution; Maxime maintains the chain and, per the
handover, authored the app and the courier — the app repository was not
independently reachable while writing this, so that half is unconfirmed here.
Policy and acceptance stay unassigned until both agree.

- [ ] **Signing takeover (rank ladder).** The ladder is the validator npubs
      sorted as lowercase hex; rank 0 is the smallest and acts first. Main
      elects that one coordinator and nothing else signs. *Status: absent on
      main `70d95c6`; proposed in PR1 `6cff8abe`; integration unverified.*
      *Owner: ChiefmonkeyArt (signing/execution port).* *Evidence: two
      validators, stop rank 0 mid-round, rank 1 produces a valid committee
      signature over the same committed digest.*
- [ ] **Land PR1's chain half.** Not a mechanical rebase: it needs design
      decisions. ADR `0012` collides with main's accepted "remove settlement
      record" ADR, and the branch re-adds the settlement fields and the 1452
      ingest that ADR removed. Decide whether the record returns before
      rebasing. *Status: open.* *Owner: ChiefmonkeyArt, review Maxime.*
      *Evidence: branch merges with the ADR renumbered and the record decision
      written down; existing suite green.*
- [ ] **Panic isolation in mint-facing code.** An engineering review item, not a
      demonstrated exploit: the chain package contains no `recover()`, and PR1
      puts ~318 lines of mint HTTP handling inside the validator process, so an
      unhandled panic there could stop a validator. *Status: open on both.*
      *Owner: chain maintainer (Maxime).* *Evidence: recover at the executor
      boundary, plus a test that a malformed mint response does not kill the
      process.*
- [ ] **Check the deadline before swapping.** The facilitator refuses a move it
      estimates cannot finish before locktime (`clock.ts` `deadlineRefusal`,
      sized by `estimatedSwapSeconds`). Neither main's signing pass nor PR1's
      executor carries that guard. These are estimates, not guarantees.
      *Status: guard exists in `facilitator/` only.* *Owner: ChiefmonkeyArt for
      the executor, Maxime for the courier.* *Evidence: executor declines a swap
      whose estimate crosses locktime, with a test.*
- [ ] **Stop abandoning escrows silently.** `settleWindowSec` (7 days,
      `settle.go`) drops due moves for lots closed longer ago, recording
      nothing. *Status: open on main and PR1.* *Owner: chain maintainer
      (Maxime).* *Evidence: a counted, visible failure counter, and a test that
      an aged unresolved move is reported rather than dropped.*
- [ ] **Give the chain an operator surface.** The facilitator counts `declined`
      and `failed`; the chain's own pass logs only failures. *Status: open.*
      *Owner: chain maintainer (Maxime).* *Evidence: signed, executed and
      failed counts exposed on `/status`.*
- [x] **Refuse non-denomination output amounts at admission.** Done on main:
      `sigAllAmountPinned` (`sigall.go`) rejects an amount the pinned keyset
      cannot sign, and `settle.go` re-checks before building the swap.
      *Evidence: a test rejecting an amount the keyset cannot sign — the defect
      class that stranded 72- and 80-sat escrows.*
- [ ] **Replicated recovery package.** The template is not missing: the bidder
      pre-signs it and the chain commits it. What does not exist is a durable
      copy outside the bid record, plus a receipt. Ship a content-addressed
      package holding the exact signed request and template, the output secret
      and `r`, the keyset identifier, and the resulting signatures once known —
      no seeds, private keys or FROST nonces — with durable copies at validators
      or independent archives before fallback is relied on. *Status: open.*
      *Owner: Maxime (app and courier).* *Evidence: restore the committed
      outputs from the package alone, with the seed, after wiping the wallet's
      local state.*
- [ ] **Authenticated seller acknowledgement and retention.** Bound to auction,
      bid, outcome, package hash and intended wallet or an explicitly authorized
      identity; emitted only after the wallet has durably saved and verified the
      proofs, ideally after redeeming them into backed-up outputs. The ACK means
      receipt, not current unspentness. Grace period after the ACK, explicit
      archive terms, no silent TTL deletion of unresolved data, bounded storage.
      *Status: open.* *Owner: Maxime.* *Evidence: negative tests for a forged
      or unbound ACK and for an ACK issued before the proofs were durably
      saved.*
- [ ] **Agree the policy numbers.** Seller grace, takeover offset and fallback
      margin are unset. Anything between five seconds and two minutes is
      currently a guess; measure signing, queue and mint latency first.
      *Status: unset.* *Owner: joint, unassigned until agreed.* *Evidence: one
      written table of the three values with the measurement behind each.*

Where these items are tracked: the blocking ones are raised as review threads on
[PR #1](https://github.com/maxime-tt/plebeian-arena-auctions/pull/1); the ones that
outlive that PR are tracked as issues. This list is a snapshot of the two commits
above and will drift — the PR threads are the live record.

[main]: https://github.com/maxime-tt/plebeian-arena-auctions/tree/70d95c62
[pr1]: https://github.com/maxime-tt/plebeian-arena-auctions/tree/6cff8abe
[settle]: https://github.com/maxime-tt/plebeian-arena-auctions/blob/6cff8abe/chain/settle.go
[cashu]: https://github.com/maxime-tt/plebeian-arena-auctions/blob/6cff8abe/chain/cashu.go
