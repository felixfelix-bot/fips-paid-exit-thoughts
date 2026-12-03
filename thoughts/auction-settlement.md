---
title: "Who carries the auction payment?"
description: "External couriers, validator execution, and a seller-first settlement policy with bounded fallback."
status: "Analysis · 2026-12-03"
date: 2026-12-03
---

# Who carries the auction payment?

An auction can agree who won without delivering the seller's money. That gap is where settlement design matters: someone must carry an authorized request to the mint, handle an uncertain response, and preserve enough information for recovery.

Plebeian Arena's v0.6.0 external-courier design and its validator-execution PR1 put that responsibility in different places. This compares the pinned [main snapshot][main] and [PR1 snapshot][pr1], not a running deployment. My preference is seller-first execution with validator fallback: let the beneficiary collect promptly, without making their availability a condition of payment.

## Carrying is not spending

The main design fixes the outputs in the bidder's pre-signed SIG_ALL request. Once fully signed, anyone holding that exact request can submit it. Submission does not confer ownership: only the recipient wallet key can spend the resulting locked outputs.

## Two placements of responsibility

Main has no on-chain settlement record and one signing coordinator. That concentrates the handoff: one party is expected to hold the signed request and see it through. If that party is absent, the request survives, but nothing in the auction says who else should act.

PR1 adds validator rank takeover plus an on-chain settlement record. Takeover makes execution replaceable without re-signing.

## A seller-first policy

I would rather have the beneficiary collect promptly than have payment depend on a volunteer's uptime. So: prompt signing, with takeover kept separate; a short bounded grace period for the seller; and fallback well before locktime. Fallback needs margin for retries, a queue, clock skew, and takeover — a fallback at the last minute is not a fallback.

Outbid refunds should be immediate, not batched. A losing bidder's funds should not wait on the winner's settlement.

None of this turns a mint outage into a guarantee. If the mint is unreachable at the deadline, no policy can promise that payment lands on time; it can only decide what follows and record it.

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

A `SPENT` answer for an input does not mean the seller was paid. A proof can be spent into a different output, or the swap can fail after the input is consumed. So recovery has to check the expected outputs and verify the DLEQ proof: if they are absent, the state is unresolved, not failed and not paid. Offline DLEQ verification is possible — see the verification path in [`settle.go`][settle] and the helpers in [`cashu.go`][cashu]. But it establishes issuance, not current unspentness, and it does not independently link one input's consumption to one output's creation.

The layers are worth keeping distinct. The mint alone is the authority on spend status; the chain carries the auction outcome and template; wallets hold journals, caches, and recovery data, with optional audit receipts as evidence rather than authority.

A consensus record is unnecessary unless an explicit consensus rule needs historical issuance evidence. Settlement records are useful for coordination and audit; that is a different requirement.

The principle underneath is simple: stored immutable recovery bytes are not a mirrored authoritative balance. They let you re-derive a claim against the mint, and only the mint can say whether that claim is still unspent.

[main]: https://github.com/maxime-tt/plebeian-arena-auctions/tree/70d95c62
[pr1]: https://github.com/maxime-tt/plebeian-arena-auctions/tree/6cff8abe
[settle]: https://github.com/maxime-tt/plebeian-arena-auctions/blob/6cff8abe/chain/settle.go
[cashu]: https://github.com/maxime-tt/plebeian-arena-auctions/blob/6cff8abe/chain/cashu.go
