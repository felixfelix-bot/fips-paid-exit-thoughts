---
title: "Who carries the auction payment?"
description: "External couriers, validator execution, and a seller-first settlement policy with bounded fallback."
status: "Analysis · updated 2026-12-03"
date: 2026-12-03
---

# Who carries the auction payment?

An auction can agree who won without delivering the seller's money. That gap is where settlement design matters: someone must carry an authorized request to the mint, handle an uncertain response, and preserve enough information for recovery.

Plebeian Arena's v0.6.0 external-courier design and two generations of validator-execution work divide that responsibility differently. This compares the pinned [main snapshot][main], the original [PR1 snapshot][pr1], and the [record-free PR][pr2] that replaced it, not a running deployment. My preference is seller-first execution with validator fallback: let the beneficiary collect promptly, without making their availability a condition of payment.

*Updated after review.* The first version of this note compared main against PR1. PR1 was then
closed and replaced by a record-free branch, which changes the status of most of what was open —
so the list at the end now reports what landed rather than what to ask for.

## Carrying is not spending

The main design fixes the outputs in the bidder's pre-signed SIG_ALL request. Once fully signed, anyone holding that exact request can submit it. Submission does not confer ownership: only the recipient wallet key can spend the resulting locked outputs.

<figure class="wide-scroll"><a class="fig-open" href="assets/auction-who-executes.png"><img src="assets/auction-who-executes.png" alt="Actors and handoffs: main leaves the mint swap to a courier, PR1 gives it to validators, and the proposal lets the seller collect first with a validator backstop"></a><figcaption><span class="hint">Scroll or tap for full size.</span> Actors and handoffs: main leaves the mint swap to a courier, PR1 gives it to validators, and the proposal lets the seller collect first with a validator backstop</figcaption></figure>

## Two placements of responsibility

Main has no on-chain settlement record and one elected signing coordinator. The signature is produced; what is unowned is the step after it. If the courier is absent, the request survives, but nothing in the auction says who else should submit it.

In both snapshots the division is the same: the elected coordinator validator **signs** the committed template's digest and publishes the committee signature; an external executor — the courier, or the recipient's wallet — only **submits** the resulting swap to the mint. The chain makes no mint call.

PR1 added a rank ladder so a lower-ranked validator can take over, so the role can be replaced without re-signing — but it also kept an on-chain settlement record, and it predated a decision to remove one. The [record-free PR][pr2] that replaced it keeps the ladder and drops the record, which is the shape the project settled on. Takeover makes execution replaceable; it does not by itself make a signed move reach the mint.

The rank is the validator npubs sorted as lowercase hex, and it orders who goes first, not who counts for more.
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
Status is read off three pinned commits — main `d20f9b9`, PR1 `6cff8abe`, PR2 `41e08e4` — not a
running deployment. Suggested owners follow authorship, not commit counts; they are suggestions, not
assignments.

- [x] **Validators execute, with failover.** PR2 `41e08e4`; the rank ladder is in
      `settlement_execute.go`, and `go test -count=1 ./...` passes on the branch merged with
      current main.
- [x] **No chain settlement record.** PR2 drops `Bid.Settled`, the 1452 ingest and the 1443/1444
      receipts; `chainFormat` stays `"7"`, so the earlier "no wipe" claim is now true rather than
      premature.
- [x] **ADR numbering.** ADR 0013, with main's 0012 untouched.
- [x] **Locktime guard before swapping.** `executionDeadlineOK` refuses a move that cannot finish
      with margin.
- [x] **Panic containment at the executor boundary.** `recover()` in both `node.go` and
      `settlement_execute.go`; mint redirects refused.
- [x] **Operator surface.** `/status` now carries `{signed, executed, completedElsewhere, failed,
      unresolved, pastLocktime, expired}`, `inflight`, and a bounded unresolved list.
- [x] **No silent expiry.** A move leaving the 7-day window is counted and logged, not dropped.
- [x] **Non-denomination outputs refused at admission.** `sigAllAmountPinned` on main.
- [ ] **Failover offset is shorter than the mint timeout.** `settlementFailoverSec = 5` against a
      `10 * time.Second` client timeout, so on a slow mint two validators submit the same swap by
      construction. Safe, but it doubles round-trips and makes the ladder mean "duplicate
      tolerance". *Owner: PR author.*
- [ ] **Deadline check uses a local clock.** Escrow locktime is chain time. *Owner: PR author.*
- [ ] **Journal durability is undocumented.** `append` has no `fsync`; recovery relies on
      `spent()` → `restore()`. One sentence in ADR 0013, not a code change. *Owner: PR author.*
- [ ] **Replicated recovery package and seller ACK.** Nothing preserves a retrievable copy of the
      committed template outside the bid record, and there is no acknowledgement to retire it. This
      is the one item genuinely still out of scope. *Owner: app side.*
- [ ] **Agree the policy numbers.** Seller grace, takeover offset and fallback margin are unset;
      measure signing, queue and mint latency before choosing. *Owner: joint.*

Where these are tracked: the open items live as review threads on [PR #2][pr2]; issues are disabled
on that repository, so the PR thread is the durable record.

[main]: https://github.com/maxime-tt/plebeian-arena-auctions/tree/70d95c62
[pr1]: https://github.com/maxime-tt/plebeian-arena-auctions/tree/6cff8abe
[pr2]: https://github.com/maxime-tt/plebeian-arena-auctions/pull/2
[settle]: https://github.com/maxime-tt/plebeian-arena-auctions/blob/6cff8abe/chain/settle.go
[cashu]: https://github.com/maxime-tt/plebeian-arena-auctions/blob/6cff8abe/chain/cashu.go
