---
title: Trust on a ring, and a restaurant that takes sats
description: What we built around anonymous membership proofs, discoverable paid services and one real food order — what works today, what broke, and what is left.
status: "Project status — prototype, not shipped"
date: 2026-12-09
---

Two problems that look unrelated, and are the same problem twice.

The first: a counterparty needs to know that you belong to a set they already
trust, without learning *which* member you are. The second: a service that
sells something small — a meal, a charge, an SMS code — needs to be findable
and payable without an account, a directory, or a server in the middle.

Both are answered by the same shape: **a proof about a set, checked by the
person at risk, with no authority consulted at the moment of use.** The rest of
this note is what actually exists, what did not survive contact with reality,
and where a stranger could pick it up.

## The short version

A ring signature over Nostr keys works, is small enough to read, and has one
soundness rule that everything depends on. A discovery-and-payment stack for
ContextVM services works: services announce themselves in indexed tags, a
dashboard renders from cache, and an order service prices from a committed
catalog and takes sats before it spends fiat. And one real order was placed at
a real Berlin restaurant, paid for with real sats — with a human solving the
venue's captcha, because that part is not ours to automate.

What is not done: nothing is upstream, most repositories carry no licence,
the ring gate that was declared *mandatory* in the service spec is not yet
implemented in the kit, the facilitator console is currently unreachable, and
the last mile of the restaurant flow still needs a person.

## Part 1 — Proving membership without naming the member

BitBlik pairs a maker (someone withdrawing cash at an ATM) with a taker (the
person supplying a BLIK code). The maker's risk is that the code was funded by
a stolen card, which puts the person at the ATM in the fraud story. So the maker
wants assurance that the taker is someone trusted — and the taker does not want
to reveal which trusted person they are.

A signature answers *who*, and exposes them. A handle or a coordinator-issued
token answers *trusted*, and puts a server in the middle. A ring signature
answers the narrower question: **one key in the set I already trust signed this
message.**

The construction used here is **LSAG** — Linkable Spontaneous Anonymous Group
signatures — on secp256k1. That choice is not cosmetic: Nostr keys are already
secp256k1 points, so the taker's existing npub *is* the credential. There is no
issuance ceremony, no key conversion and no second curve.

A **key image** `I = x·H(P)` gives replay protection: the same key on two
messages produces the same image, so a second proof can be refused. Scoping the
image per counterparty — rather than globally — means the same taker can prove
to two different makers without being linked across them. That is a trade:
global linking catches more replay and leaks more.

Two corrections to get right, and one of them cost us a defect.

First, **`H(P)` alone is the wrong reading of that trade.** If the hash input is
the public key and nothing else, the image is stable across *every* message the
same signer ever signs, so "per counterparty" is not achievable at all — the
image is per signer, full stop. The scoping has to live inside the hash:
`I = x·H(m, P)`, where `m` is the order (or counterparty) binding. Then the image
is per-scope by construction, and replay is still caught because a second proof
over the *same* binding yields the same image.

Second, this is not theory. Our production Python gate shipped the first form. The
dropshop engine ported the second. Measured on our code at `main`: one key signing
`order-A:1000sats` and `order-B:9999sats` produces an identical 33-byte key image,
which means anyone watching the public announcement feed can count orders per
member and link them into a pseudonym. Amperstrand's engine — `I = x_s·H(m, P_s)`,
their `mcp-cashu-exchange` issue #24 — does not have this problem, and their
`docs/PROVENANCE.md` names cross-order linkability as the reason for the refresh.
So the honest sentence for this section is: **their construction is ahead of ours,
and the comment in their source is what made us look.** We are porting it.

The general lesson is the one that survives the specific bug: a green suite signed
the same message over and over cannot detect a linkability defect, because
linkability is only observable *between two different messages*. Whatever the
construction, the test set needs two orders by one signer and an assertion that
the images differ.

### The one rule that makes it sound

The signer chooses the ring, and that is where the design is easy to get wrong.

If a verifier only checks *"one key in this ring signed"*, an attacker builds a
ring of `{their own key, one scraped trusted key}`, signs with their own key and
passes. **The ring is not evidence of trust by itself.**

So the verifier must:

1. pin the list by author, event id and content hash;
2. require the ring to be a **subset of that pinned set**, not merely overlapping it;
3. bind the proof to the trade details;
4. refuse a key image it has already seen for that scope.

That list is also the honest limit: the anonymity set is the size of the
verifier's trusted set. A maker who trusts ten providers gives a 1-of-10 proof.
Padding with decoys is **rejected** — a decoy the verifier does not accept
breaks soundness, and a decoy it does accept is just another trusted member. A
1:1 relationship is legitimate, but it must be *labelled*: it is a plain
signature with zero anonymity, not an anonymous proof that happens to have one
member.

### What exists

| Piece | State |
|---|---|
| LSAG over secp256k1, TypeScript, `@noble/curves` | Works; demo with real relay transport, attack beats asserted |
| Pinned-set policy (subset + size floor + no duplicates + expiry + one-use image) | Implemented in both the TypeScript and the Python ports |
| Verifier policy extracted from the demo so it can be *called* | Done in the Python port; the TS demo still narrates its checks |
| Live kind-30000 trust-set fetch from relays | Implemented and demonstrated (8 members fetched back and parsed) |
| Money-path gate | Implemented in the Python/Electrum port on the pre-send hooks |
| Independent cryptographic review | **None** |
| Dart/Flutter port for the phone app | **Not started** |
| Persistent key-image registry | **Not built** |
| Any upstream agreement | **None** — every ADR decision is still the maintainer's to make |

The same policy was ported three times, which is the cheapest form of review
available to a project with no cryptographer: TypeScript, Python, and a
payment-rail wrapper.

## Part 2 — Services that announce themselves

ContextVM already defines how a service publishes itself on Nostr. What we
added is the part between the announcement and a paid outcome: **what a client
must refuse, what a provider must declare, and how an order becomes money.**

The design decisions that survived review:

- **Discover by indexed tags only.** Class, location and required-input fields
  ride the single-letter `t` tag; several values of one tag are OR, never AND,
  so the relay filter is a *prefilter* and the field-level AND is computed
  locally on the cache.
- **The dashboard is a cache, not a proxy.** Rendering must not make a
  per-service call, and stale data must visibly disable rather than silently
  look live.
- **Declare what the service will ask of you**, as a machine-readable register,
  with a derived maximum tier so that "no personal data" is one relay filter.
  Absent is not "none" — it is *unclassified*. Unknown field names must fail
  loud rather than be counted as harmless.
- **Curators are pinned, not queried.** A registry is a kind-30000 list with one
  curator, pinned by content hash. A client that asks a curator at order time
  has built a tracking service with extra steps.
- **Prices are never taken from the client.** The order service recomputes every
  line from the committed catalog; a basket that cannot be priced is a 400 that
  creates no order.
- **Sats are final before any fiat is spent.** The gate is structural: `paid` is
  reachable only through a verified settlement claim, taken exactly once, in one
  transaction, across restarts.

### The restaurant order, measured

A customer PWA lists venues whose menus were captured from each venue's own
ContextVM over a real relay — currently **17 Berlin venues and 1,974 items** in
the served catalog. A basket is priced server-side, an invoice is minted once
per order, and a settlement sweep means a paid invoice settles even if the
customer closes the tab.

Then a human places the order at the venue's own checkout. That is the part the
design does *not* pretend to automate: the venue's payment page is the venue's,
its captcha is there on purpose, and card material never enters our service.

What was proven live: an order was paid in sats, the facilitator queue moved it
through `paid → placing → placed`, the venue's own reference reached the
customer screen, and a real charge landed on a real card at a real restaurant.

What that run also exposed: the completion signal did not exist yet, the
facilitator console has since been retired and its replacement currently
answers 502, and one attempt aborted because the venue *skipped* the phone
modal — a success that looked like a failure to the launcher. All three are
written down in the runbook rather than smoothed over.

## What did not work

Named plainly, because these are the parts a successor will otherwise redo:

- **Prefilling a venue's basket** through its storefront API. Two platforms
  were probed; neither accepts a basket parameter. Closed as a dead end.
- **Automating the captcha.** Two attempts failed. It is a human step, and the
  honest UI says so.
- **A hand-rolled NWC payer.** Kept in the tree as a **negative result**; the
  operator-configurable LNURL-pay rail replaced it.
- **Scraping a venue page to decide supportability.** Rate limits produced
  false negatives that labelled a working venue as unsupported. Scraping is not
  evidence; the platform's own store-config endpoint is.
- **Padding a ring to widen anonymity.** Unsound, as above.
- **Treating a relay as an authority.** The client must pin; the relay may
  withhold, reorder and observe.

## What is left

Ordered by what actually blocks a stranger:

1. **The facilitator console is down.** `/console/` 502s, and the retired-console
   redirect points at a queue that also 502s. Order intake, invoicing and auth
   still answer, so the customer half is alive and the operator half is not.
2. **Licensing.** Most repositories in the org report *no detected licence*.
   Publishing code without one is publishing something nobody may legally use.
3. **The ring gate is declared but not implemented** in the service kit. The
   spec says mandatory, with an anonymity-set size that both sides must see;
   the library still lists it as "to come".
4. **One unbroken end-to-end run**, from PWA to food in hand, with the completion
   signal present — the money path is proven, the last mile is not.
5. **A key-image registry** with durability, and an independent review of the
   closure and the image scope.
6. **The demo ring is a fixture.** It must become a live follow list, pinned by
   content hash, before any of this means anything in production.

## Repository map

Everything below is public. The two blog indexes are the durable surface; the
repositories are the source of truth.

**Ring signatures and trust**

- [`felixfelix-bot/bitblik`](https://github.com/felixfelix-bot/bitblik) — fork; branches `feat/trust-proof-{demo,hardening,blocklist,vectors,adr,adr-0002}`. Demo in `demo/trust-proof/`, ADR and analysis in `docs/`.
- [Analysis and roadmap](https://github.com/felixfelix-bot/bitblik/blob/feat/trust-proof-adr-0002/docs/trust-proof-analysis.md)
- [`bitblik-trust-proof` on ngit](https://gitworkshop.dev/npub1nng5mxkdh2mu593twukfr7j3fk5wxfy0v8ujf0e5g8nwwtzlphhqksqpew/relay.ngit.dev/bitblik-trust-proof) — lean snapshot; readable without GitHub.
- [`felixfelix-bot/mcp-cashu-exchange`](https://github.com/felixfelix-bot/mcp-cashu-exchange) — `feat/trust-ring`; `packages/plugin-trust-ring/`, plus buyer and facilitator pizza pages with a real Cashu-paid leg.
- [Integration guide](https://github.com/felixfelix-bot/mcp-cashu-exchange/blob/feat/trust-ring/packages/plugin-trust-ring/INTEGRATION.md)
- [`felixfelix-bot/electrum`](https://github.com/felixfelix-bot/electrum) — `pr/trust-vendor-plugin`; in-wallet vendor vetting.
- [Plugin README](https://github.com/felixfelix-bot/electrum/blob/pr/trust-vendor-plugin/electrum/plugins/trust_vendor/README.md)

**Paid services and the restaurant flow**

- [`cvm-services/contextvm-services`](https://github.com/cvm-services/contextvm-services) — ADRs, provider and client specs, venue records, the restaurant CVM.
- [Provider spec](https://github.com/cvm-services/contextvm-services/blob/main/docs/spec/cep-draft-0001-provider.md) · [Client spec](https://github.com/cvm-services/contextvm-services/blob/main/docs/spec/cep-draft-0002-client.md) · [Discovery and trust](https://github.com/cvm-services/contextvm-services/blob/main/docs/adr/0001-discovery-and-trust.md)
- [`cvm-services/cvm-orders`](https://github.com/cvm-services/cvm-orders) — order lifecycle, pricing, invoice, exactly-once settlement, NIP-98 auth. [README](https://github.com/cvm-services/cvm-orders/blob/main/README.md)
- [`cvm-services/cvm-registry`](https://github.com/cvm-services/cvm-registry) — collector, cached dashboard, customer PWA. [README](https://github.com/cvm-services/cvm-registry/blob/main/README.md)
- [`cvm-services/cvm-service-kit`](https://github.com/cvm-services/cvm-service-kit) — announcement emitter, tier contract. [README](https://github.com/cvm-services/cvm-service-kit/blob/main/README.md)
- [`cvm-services/nosms`](https://github.com/cvm-services/nosms) — Cashu-paid SMS/OTP rail.

**Live surfaces**

- [Discovery dashboard](https://cvm.orangesync.tech/) — renders from cache
- [Customer PWA](https://cvm-pwa.orangesync.tech/order/) — venues, basket, invoice
- [ngit CI](https://ci.orangesync.tech) — build of record for the mirrored repos

**Background notes**

- [Trusted without being identified](https://c03rad0r.github.io/tollgate-thoughts/ring-signature-trust.html) — the ring signature note, with the same honesty about what is unsolved
- [Notes index](https://c03rad0r.github.io/tollgate-thoughts/) · [Companion notes](https://felixfelix-bot.github.io/fips-paid-exit-thoughts/)

## If you want to build on this

Start with the **client spec**. It is the half that is mostly about refusing
things, and it is the half that catches people out: pinning the registry,
verifying the invoice amount and payee, treating a refusal as the feature
working, and never letting a directory answer the question "who is trusted".

Then read the **order service**. `paid` is not a state you can post into; it is
a claim about money, taken once, atomically, with a settlement proof that
survives a restart. If you are building anything that spends fiat after taking
sats, that is the invariant to copy.

Only then look at the ring. It is the smallest part of the code and the largest
part of the thinking, and it is worth nothing until the list it draws from is
one a verifier actually trusts.

## Limits of this note

Every status above was measured against the live repositories, the live
dashboard and the live PWA on 9 December 2026, and the measurements are
reproducible from the links. Two claims are *historical* and labelled as such:
the completed restaurant order, and the earlier ring demos. Nothing here is
audited, nothing is upstream, and no claim about cryptography should be read as
a security guarantee — it is a design with its failure modes written down,
which is a different and smaller thing.
