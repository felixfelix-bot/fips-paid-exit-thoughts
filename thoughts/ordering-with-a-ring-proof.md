---
title: Ordering a burger with a ring proof
description: A sats-paid restaurant order, end to end — what runs today, what the ring signature actually proves, what failed, and the five repositories a friend can build on.
status: "Handover · verified 2026-12-09"
date: 2026-12-09
---

This is the handover for the restaurant-ordering work: a customer picks food in a
PWA, pays a Lightning invoice, and the sats are turned into a card payment at the
venue's own checkout. The venue-facing half carries **ContextVM** services —
a restaurant's menu and basket exposed as an MCP server announced on Nostr — and a
**linkable ring signature** gate that proves "one of this pinned set of vendors
asked for this order" without saying which one.

If you are picking this up: **almost everything is tested, and almost nothing is
connected.** That sentence is the whole document, and the status board at the end
is the version you can check yourself.

<figure class="wide-scroll">
<img src="assets/cvm-repo-map.svg" alt="Five repositories: contextvm-services holds the specs, catalogue, venue server and ring gate; cvm-orders holds pricing, invoicing and exactly-once settlement; cvm-registry holds the collector and both PWAs; cvm-service-kit emits CEP-6 announcements; this site holds the notes and handovers" width="960" height="400"
     style="width:960px;max-width:100%;height:auto">
<figcaption>Five repositories, one axis each. The split is deliberate: build-side and
discover-side fail differently, have different consumers, and ship independently.</figcaption>
</figure>

## What actually runs

The pipeline exists and has taken real money — small amounts, mainnet sats, two
deliberate test orders.

<figure class="wide-scroll">
<img src="assets/cvm-order-flow.svg" alt="Customer PWA, cvm-orders, treasury and venue checkout in sequence, and the three places money can be stranded with the fix for each" width="960" height="410"
     style="width:960px;max-width:100%;height:auto">
<figcaption>Four hops and three ways to lose money. All three are closed in code at
the SHAs below — the third only at the library level, not over HTTP.</figcaption>
</figure>

Concretely, as measured on 2026-12-09:

- **`cvm-orders`** prices every line from its own committed catalogue, never from the
  client. A request claiming `amount: 1` for a €12 pizza is refused. Exactly-once
  settlement is one conditional `UPDATE` plus a single-use `settlement_proofs` row
  inside one `BEGIN IMMEDIATE` transaction, so a second poll, a second process and a
  restart replay all lose the claim. `deno task test`: **252 passed, 0 failed**,
  87.9 % line coverage.
- **`contextvm-services`** serves the venue side: **74 deno + 188 bun tests, 0 failed**
  through `scripts/test-all.sh`, which exists because neither runner covers the repo
  alone. The committed anchor covers **7 venues / 791 items**; the live catalogue the
  PWAs read carries **17 venues**, and `https://cvm-pwa.orangesync.tech/order/`
  answers 200.
- **The checkout** is a real browser driven through the venue's own SPA to the
  captcha, then a human finishes over VNC. First paid run: card `$17.10 → $14.88`
  (a `$2.22` charge on a €1.50 item), treasury `46,252 sats`, and the session left
  `awaiting_human` because no completion signal existed yet. Second run: the venue
  skipped the phone modal, placed the order, charged `$2.22` again, and showed
  reference `4` — which the launcher read off the confirmation page.

Sats settle before any fiat moves (ADR-0008). That ordering is not cosmetic: it
means every failure mode is "we owe the customer", never "the venue was charged
twice".

## The ring proof, and the honest half

The gate is in `contextvm-services/services/restaurant-cvm/trust/`: secp256k1
LSAG on the curve, a pinned trust set, and an ordered policy where the **first**
failure wins.

<figure class="wide-scroll">
<img src="assets/cvm-ring-gate.svg" alt="Seven ordered checks in verify_order_proof, the non-member attack where a ring of attacker plus scraped keys fools a contains-based verifier, and the limits of what the proof claims" width="960" height="452"
     style="width:960px;max-width:100%;height:auto">
<figcaption>Three rules carry the scheme: the ring must be a <em>subset</em> of the
pinned set, the verifier rebuilds the signed message from its own copy of the order
before checking the signature, and the key image must be derived per <em>order</em>
rather than per key — which it was not, until the correction below.</figcaption>
</figure>

Two details are worth stealing even if you never use LSAG (and one warning about a
third, corrected below):

**Subset, not "contains".** The regression test builds `ring = {attacker key,
three scraped member keys}`, signs with the attacker, and first asserts that the
naive check — *is a trusted key present?* — **passes**. Then it asserts the real
policy refuses with `not-in-set`. A test that only asserts the refusal would still
pass against a verifier that got the rule wrong for the wrong reason.

**The verifier holds the order.** `order-mismatch` fires before the signature check,
because the verifier rebuilds `order_id`, `total_sats`, `verifier_id`, `set_id`,
`set_hash`, `expiry` and `key_image` from **its own** authoritative order. A
perfectly valid signature that binds 1 sat is refused. Verifying a payload the
prover supplied is a signature over a self-declared replay.

And the part we have to keep saying out loud: the proof does not tell you **which**
member signed, whether that member is solvent, whether the key is a stolen hot key,
or whether they are still listed today. Anonymity is capped by the pinned set — a
one-key set is a signature with extra arithmetic, and ADR-0001 D12 requires the UI
to label that rather than imply privacy.

**A third limit, and it is a defect, not a design choice.** The key image is what
makes the scheme *linkable* — and where we derive it wrong, it makes it linkable
too much. Ours is `I = x_s·H(P_s)`: a function of the signer's key alone, so the
same vendor emits the **same 33-byte image for every order**. Anyone reading the
public feed can then count *"this member signed forty orders"* without ever
learning which member it was — the set stops being an anonymity set and becomes a
pseudonym. Measured, in `trust/lsag.py` at `main`: signing `order-A:1000sats` and
`order-B:9999sats` with one key yields an identical `key_image`.

The fix is the one Amperstrand's `mcp-cashu-exchange` shipped as its issue #24:
domain-separate the hash-to-curve by the order, `I = x_s·H(m, P_s)`, and dedup on
the pair `(order, key image)`. Their `dropshop` engine
(`packages/trust-ring/src/lsag.ts:183`) does exactly that, and its
`docs/PROVENANCE.md` names cross-order linkability as the security reason for the
refresh. **Their engine is ahead of ours here**, and their code comment is what
turned our own defect from "unexamined" into "reproduced". ADR-0001 D10 already
chose per-order scoping; the implementation did not follow it. Worth saying plainly
in a handover: the tests were green, the construction was still wrong, and no test
we had could see it — because every test signed one message.

### How it was fixed, and the one place our message layout forces a different shape

`cvm-services/contextvm-services` PR #109, merged 2026-12-13 as `8c89456` with 25
tests green on `main`. Their engine derives the
image from the **full signed message**, which is the cleaner arrangement. Ours
cannot: our message **commits to the key image**, so deriving the image from the
message would be circular. Ours derives it from an *order binding* — every message
field except the image, under its own domain tag — which still differs per order
and still commits to amount, verifier, pinned set and expiry, so an image cannot
be transplanted between orders. If you port between the two implementations, that
difference is the thing to understand, not the hex.

The original test is corrected rather than deleted: it was named
`test_key_image_is_deterministic_and_scoped_per_order` and asserted
`proof_a["key_image"] == proof_b["key_image"]` for two different orders, i.e. it
encoded the defect as a requirement. It now asserts they differ, and its docstring
says what it used to claim and why that was wrong.

Two honest notes on the fix itself. First, two tests went red before the change,
and the second was **the same defect, not a second one**: I spliced order A's image
into a proof bound to order B expecting a refusal, and it verified — because the
two images were identical, so the splice was a no-op. Second, the property holds
only on the `(order, image)` dedup scope; a verifier that dedups globally would
still link, which is why the seen-set stays per order deliberately.

## What worked

- **Exactly-once settlement survived the boring attacks.** Four independent OS
  processes racing one claim: exactly one wins. A restart cannot re-quote a second
  BOLT11 for an order whose first invoice was already paid — that was the bug that
  would have stranded sats with no retry possible.
- **The catalogue is data, and it is anchored.** Every served venue must be
  reproducible from committed evidence on disk (raw responses, a rendered page,
  provenance hashes). We planted a hand-typed `venue.json` with 999.99 prices and a
  `captured_at` in 2099; before the anchor existed it was **served** (6 venues, 611
  items) and the suite stayed green. After the anchor it fails — 4 tests by the
  worker's count, 9 when the manager reproduced it independently, which is its own
  small lesson about trusting a single count.
- **Discovery rides existing ContextVM kinds** (CEP-6 `11316`–`11320`), with class
  and location as single-letter tags. No new event kind, so existing clients still
  see a service that adopts it.
- **The fiat leg was proven before it was trusted**: exact-amount top-up, balance
  read back, card delta and treasury delta reconciled.

## What did not work

Each of these cost real time, and each is recorded where the next person will hit
it.

- **A shared relay that carries discovery but not conversation.** `relay2` accepted
  fresh publishes and then reaped long-lived sockets — counted at 2,635× `1006/EAGAIN`,
  215× ping timeout and >128 KiB frame rejections in 90 minutes. Venues were
  announced there and unusable there. Fixed by serving conversation over
  `relay.primal.net` and recording the finding rather than retrying.
- **strfry's 64 KiB default silently capped menus.** A ~110 KB menu reply was
  rejected; the fix is `events.maxEventSize` **and** `relay.maxWebsocketPayloadSize`
  raised to 262144. Our first attempt put `maxEventSize` in the `relay{}` block,
  where strfry ignores it — a config that looks applied and changes nothing.
- **No venue accepts a pre-filled basket.** Both storefronts were inspected: one
  keeps the basket in a Redux slice with no query-string entry point, the other mints
  the basket server-side. An `order` tool can hand over a menu link, never a loaded
  cart.
- **The captcha is not automatable, and we stopped pretending.** Two attempts failed.
  A human solving hCaptcha/Turnstile over VNC is the design, and the UI says so.
- **A hardcoded FX rate overcharged by 3.1×.** The old path derived sats from a
  BTC price of ~$25.8k against a real ~$80.2k. The rule now is: pay the invoice's own
  amount, with the factor configured and its provenance required — a factor without
  provenance refuses to boot.
- **"A quote is not a payment."** The refund leg's first version created a melt
  quote and called it a refund. Three live-only defects surfaced when the proofs
  were actually spent, and the melt quote's `fee_reserve` had been discarded, so
  every melt guessed at its fee.
- **A composition hole between two merged PRs.** The poll settled through
  `claimSettlement()`, the sweep through a bare `transition(id, "paid")` — so a
  sweep-settled order left `settlement_proofs` empty and **the same payment could
  settle a second order**. Found by reverting exactly one file and watching
  `report.paid === 1` for the second order. Both now go through the same claim.
- **The ring gate has never had a production caller.** This is the biggest honest
  gap: `verify_order_proof` is imported by `trust/__init__.py` and by tests. Nothing
  in `server.ts` calls it — the venue server is Deno/TypeScript, the gate is Python.
  The tests are real (17 pass), the wiring does not exist, and one of the open
  decisions below follows directly from that mismatch.
- **A fresh clone cannot run the gate's tests.** They need
  `trust/tests/keys.local.json`, which is gitignored and generated by
  `tests/gen_keys.py`. Run that first or you get 17 fixture errors, which read like
  a broken suite.

## What still needs doing, in order

1. **Wire the ring gate into the order path.** Either port `lsag.py`/`gate.py` to
   TypeScript beside `server.ts`, or run the Python gate as a sidecar and define the
   JSON contract between them. Nothing else in the trust story matters until a real
   order is actually refused or accepted by it.
2. **Give the refund an HTTP route.** `src/refund.ts` and its tests exist; `main.ts`
   exposes `POST /orders`, `GET /orders/:id`, `/invoice`, `/transition`, `/queue` and
   `/auth/challenge` — and no refund endpoint. A refund path that has never been
   executed is not a refund path.
3. **A venue that can confirm an order.** None of these venues exposes an order API,
   webhook or account. The reference number is read off the confirmation page, which
   is honest but brittle. Track C in PLAN-0005 — a counter we run ourselves — is the
   only version that ends at a receipt without someone else's consent.
4. **Merchant of record and a written refund policy.** Commercial, not technical,
   and it gates the first paid order rather than the design.
5. **Republish the announcements** once the served contract is final, and land the
   two venue PRs open since 9 October (#35 option groups, #36 delivery geometry).
6. **Single writer per store.** The settlement claim is atomic within a process;
   a multi-replica deploy would run one sweep per replica. Say so in any deploy doc.
7. **Submit the CEP** after the spike that proves it. The drafts are explicitly
   provisional and must not be cited as an assigned number.

## The repositories

- [`cvm-services/contextvm-services`](https://github.com/cvm-services/contextvm-services)
  — specs, ADRs 0001–0020, CEP drafts, the venue catalogue, the venue CVM server and
  the ring gate. Start at `docs/INDEX.md`, then `docs/adr/0001-discovery-and-trust.md`
  and `docs/plans/PLAN-0005-orderable-venues.md`.
- [`cvm-services/cvm-orders`](https://github.com/cvm-services/cvm-orders) — order
  lifecycle and money safety. `README.md` is the specification; `PROGRESS.md` is the
  defect log, including every live-only bug found by spending real sats.
- [`cvm-services/cvm-registry`](https://github.com/cvm-services/cvm-registry) —
  collector, curator allow-list, cache, and the customer/facilitator PWAs.
- [`cvm-services/cvm-service-kit`](https://github.com/cvm-services/cvm-service-kit)
  — the announcement emitter a venue operator can actually run (v0.1: 24 tests; CEP-8
  payments and the ring gate still to come).
- [`felixfelix-bot/fips-paid-exit-thoughts`](https://github.com/felixfelix-bot/fips-paid-exit-thoughts)
  — this site, and the handover document that goes with this post.
- [`Amperstrand/dropshop`](https://github.com/Amperstrand/dropshop) — **private,
  by invitation.** The clean-room extraction of the shop-adapter framework: 15
  adapters under a five-level conformance matrix (read / cache / quote / stage /
  track), a leak gate that scans full history and fails closed, and the
  `@dropshop/rail` payment boundary the adapters hand off to. Its `trust-ring`
  engine is **ahead of ours** on the key-image defect above, and it is the place
  to read if you want the per-order form done correctly. I reviewed it on
  2026-12-13: 533 tests pass, and the packages that build without its four private
  dependencies run 249 green.

**Before you build on these:** none of the four `cvm-services` repositories
declares a licence. `gh api repos/<owner>/<repo> --jq .license.spdx_id` returns
`NOASSERTION` for `cvm-orders` and nothing at all for the other three, measured
2026-12-09. Public is not the same as licensed — ask the operator before you
redistribute.

Live: the customer app at `https://cvm-pwa.orangesync.tech/order/`, the discovery
dashboard at `https://cvm.orangesync.tech/`. Every repo above is also mirrored to
ngit, so it is reachable without GitHub — clone URLs are in each README.

## Check it in ten minutes

```bash
git clone https://github.com/cvm-services/cvm-orders && cd cvm-orders
deno task test                      # 252 passed, 0 failed
cd ../contextvm-services
bash scripts/test-all.sh            # 74 deno + 188 bun, both green
cd services/restaurant-cvm/trust
python3 tests/gen_keys.py           # writes the gitignored keys.local.json
cd ../.. && python3 -m pytest trust/tests -q    # 17 passed
```

If any of those disagree with this page, the page is wrong — the numbers here were
produced by those commands on 2026-12-09 at `cvm-orders@9708f6e` and
`contextvm-services@9062585`.

## What we are not claiming

The ring gate is **not** protecting any live order. The refund is **not** reachable
over the API. The venue does **not** confirm orders through a machine interface. The
fiat leg is **not** unattended: the card rail has no authorize endpoint and 3-D
Secure needs a human. And a proof over a four-member demo set is a **demonstration**,
not an anonymity guarantee.

<figure class="wide-scroll">
<img src="assets/cvm-status.svg" alt="Three columns: verified by running it, merged but not wired, and not built" width="960" height="392"
     style="width:960px;max-width:100%;height:auto">
<figcaption>The gap between the middle column and the right one is the handover.
Read this before planning anything.</figcaption>
</figure>
