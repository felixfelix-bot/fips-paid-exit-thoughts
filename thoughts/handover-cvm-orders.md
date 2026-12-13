---
title: "Handover: sats-paid venue ordering"
description: The state of the restaurant-ordering work for whoever picks it up next — what is verified, what is merged but unwired, the traps that cost us days, and the order to do the rest in.
status: "Handover · verified 2026-12-09"
date: 2026-12-09
---

Written for someone who has not read the chat, cannot ask a follow-up question, and
will act on what is here. Every number below was produced by the command next to
it, on 2026-12-09, at these heads:

- `cvm-services/cvm-orders` @ `9708f6e`
- `cvm-services/contextvm-services` @ `9062585`
- `cvm-services/cvm-registry` @ `5e9373c`
- `cvm-services/cvm-service-kit` @ `03451aa`

The narrative version of this is the note
[Ordering a burger with a ring proof](ordering-with-a-ring-proof.html).

## 1. The constraint that shapes everything

**Everything is tested; almost nothing is connected.** Read that before planning.

The three components that decide whether money is safe are individually proven and
have never been exercised together outside two manual reference runs. Specifically:

| Component | Proven how | Wired to |
|---|---|---|
| exactly-once settlement | 252 tests, 4-process race | `cvm-orders` HTTP routes |
| venue menu + basket | 74 deno + 188 bun tests, live relay | `cvm-registry` PWA |
| ring gate (LSAG) | 25 tests (17 + 8 new) | **nothing** — no production caller. Key image fixed to per-order (`I = x·H(order_binding, P)`) in PR #109, **unmerged**; until it lands the image is linkable across orders |
| refund leg | unit tests against a real mint | **no HTTP route** |
| card payment at venue | two manual runs, real sats | a VNC session with a human |

A reader who assumes any row in the right column is "done" will plan against a
system that does not exist. That gap is the work.

## 2. What exists today

### Services, deployed

| What | Where | Verified by |
|---|---|---|
| Order lifecycle | `cvm-orders` behind `cvm-pwa.orangesync.tech/api/*` | `curl` 200 on `/order/`, 252 tests locally |
| Customer + facilitator PWAs | same host, `/order/` and `/console/` | `/order/` 200; `/console/` 302 to auth |
| Catalogue the PWAs read | `https://cvm-pwa.orangesync.tech/menu.json` | 17 venues in the served JSON |
| Venue CVM servers | x280, one systemd unit per announced key | live e2e against `relay.primal.net` |
| Discovery dashboard | `https://cvm.orangesync.tech/` | 200 |

### Repositories

- **`contextvm-services`** — the source of truth for *what a venue declares*:
  ADRs, CEP drafts (`docs/spec/`), the venue catalogue (`venues/<slug>/`), the venue
  CVM server (`services/restaurant-cvm/server.ts`) and the ring gate
  (`services/restaurant-cvm/trust/`). Start at `docs/INDEX.md`.
- **`cvm-orders`** — the order lifecycle and money safety. `README.md` is the
  contract, `PROGRESS.md` is the defect log.
- **`cvm-registry`** — collector, curator allow-list, cache, both PWAs.
- **`cvm-service-kit`** — the CEP-6 announcement emitter a venue operator runs.
  v0.1: 24 tests. CEP-8 payments and the ring gate are declared out of scope so far.
- **`2fiat-local-adapter`** — private, and it must stay private: it is the only
  component that ever reads a card number. No listener, no Nostr identity.

## 3. The two invariants you must not break

**Sats settle before any fiat moves** (ADR-0008). Cashu receive and Lightning
payment are final — there is no un-pay. So the ordering makes every failure mode
"we owe the customer", never "the venue was charged twice". Do not reorder this to
make a demo smoother.

**One payment request settles at most one order, forever.** This is enforced by a
`PRIMARY KEY` on the payment request in `settlement_proofs` plus a conditional
`UPDATE` inside `BEGIN IMMEDIATE`. It was broken once by two merged PRs that did not
compose — the poll claimed settlement, the sweep wrote a bare `transition(id,
"paid")` — and the same sats paid two orders. Any new code path that reaches `paid`
must go through `claimSettlement()`, not through a state transition.

## 4. Traps that will cost you time

1. **The ring gate is Python; the venue server is TypeScript.** `verify_order_proof`
   has no caller outside `trust/__init__.py` and its tests. Wiring it is a design
   decision (port vs sidecar), not a one-line import.
1a. **The key image was linkable until 2026-12-13.** It was `I = x_s·H(P_s)`,
   per key, so one signer's proofs shared an image across every order. Now
   `I = x_s·H(order_binding, P_s)` — PR #109, and `Amperstrand/dropshop`
   `packages/trust-ring` (#24) is the same lineage with a cleaner derivation,
   because their message does not commit to the image and ours does. If you port
   between the two, that difference is the thing to understand, not the hex.
2. **The gate's tests do not run on a fresh clone.** `trust/tests/keys.local.json`
   is gitignored. Run `python3 tests/gen_keys.py` first, or you get 17 fixture
   errors that look like a broken suite.
3. **`deno test` and `bun test` each cover half of `contextvm-services`.** That is
   why `scripts/test-all.sh` exists; it classifies by file content, not name. A
   single-runner green is not a green.
4. **strfry's `events.maxEventSize` is not `relay.maxWebsocketPayloadSize`, and
   putting the first in the `relay{}` block is silently ignored.** A ~110 KB menu
   needs both raised (262144). The venue announcements live on a relay whose
   long-lived sockets get reaped; conversation goes over `relay.primal.net`.
5. **Nostr npubs are x-only; LSAG needs full points.** The trust set publishes
   33-byte compressed keys for exactly this reason. Mixing encodings produces proofs
   that verify locally and fail everywhere else.
6. **Never re-quote an invoice for an order that already has one.** A second BOLT11
   for a paid order strands the sats with no retry possible. The store enforces this
   with a compare-and-set; do not "simplify" it away.
7. **The card never enters a server.** `assertNoCardMaterial` refuses Luhn-valid
   values in order payloads and receipts (422). It is a heuristic: a space-grouped
   PAN following a digit run is a known residual. Do not describe the guard as
   complete.
8. **`~/bin/gh` on this host forces a dead SOCKS proxy.** Use `/usr/bin/gh`, or the
   absolute path to whichever binary answers `gh auth status`.

## 5. What is not known

- Whether the ring gate, once wired, will meet the order path's latency budget. No
  measurement exists; `k_min` is 4 in the demo policy and 16 is the documented
  production floor.
- Whether a venue would accept an automated checkout in writing. Track A closed
  negative on basket prefill; driving someone's SPA remains a consent question, not
  a technical one.
- Whether the deployed la-mama announcement and unit carry the price-semantics fix
  from 6426f5b. `PROGRESS.md` records that production was still presenting 44 floor
  prices as exact when the fix landed; re-check before quoting a price from the live
  catalogue.
- Merchant of record for a German sale, and the refund policy. Commercial decisions
  that gate the first fully paid order.

## 6. Next steps, in execution order

1. Decide port-vs-sidecar for the ring gate, write the JSON contract between the
   order path and the gate, and make one real order fail with `not-in-set` and one
   succeed — both as tests at the seam.
2. Add the refund HTTP route and execute it once against a real mint, end to end.
   Record the evidence, not the intention.
3. Land the two venue PRs (#35 option groups, #36 delivery geometry), then republish
   the announcements from the served contract.
4. Build the Track C counter: a venue we run, which can confirm an order without
   anyone's permission. That is the only path to a receipt that does not depend on
   scraping a confirmation page.
5. Write the deploy contract for one-writer-per-store before any replica count above
   one is proposed.

## 7. Access notes

- All five repos are public and mirrored to ngit; clone URLs are in each README.
- **No licence is declared on any of the four `cvm-services` repos.** Measured
  2026-12-09: `NOASSERTION` on `cvm-orders`, empty on the other three. Public
  visibility is not a grant of rights; if you intend to redistribute or build a
  product on this, that is an operator decision, and it is unresolved.
- Secrets live in OpenBao under `secret/data/fleet/*` and are read by the node's
  AppRole. The food-order path needs `nwc_url`; see
  `docs/handover/OPENBAO-food-order.md` — its header corrects the first draft's
  wrong assumptions, including that the service was not deployed (it is).
- The 2fiat token and the venue phone number are operational secrets. Nothing in
  this handover or the post contains one, and nothing should.

## 8. One line

The money path is safe and tested, the privacy mechanism is tested but unwired, and
the last mile is a human solving a captcha — build the seams, not more components.
