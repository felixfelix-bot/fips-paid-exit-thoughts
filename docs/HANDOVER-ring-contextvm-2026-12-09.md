# Handover — ring-signature trust proofs and paid ContextVM services

**Written:** 9 December 2026
**For:** a builder taking this over (a person, or their agent)
**Public companion:** https://felixfelix-bot.github.io/fips-paid-exit-thoughts/ring-signatures-and-paid-services.html

This is the cold-reader document. The blog post is the explanation; this is the
operating manual. Every status below was measured on 9 December 2026 against the
live repositories and the live endpoints, and the commands that produced each
number are given so you can re-measure rather than trust me.

---

## 0. Read me first — five constraints

1. **Most of this is not shipped.** It is a prototype with tests, a live demo,
   and one real end-to-end run. Nothing is upstream, nothing is audited. Do not
   describe it to anyone as a product.
2. **The ring construction is only as sound as the verifier's pin.** If you
   change the verification policy, the rule you must not break is: *pin the list
   by id + content hash, and require the ring to be a SUBSET of the pinned set.*
   "A trusted key is somewhere in the ring" is exploitable and is the single
   most likely regression a new contributor introduces.
3. **Several repos have no licence file.** `cvm-service-kit`, `cvm-registry`,
   `contextvm-services`, `cvm-orders` (NOASSERTION) all report no detected
   SPDX licence. If you plan to redistribute or build on them, that is a
   question for the operator before it is a question for a lawyer.
4. **Nothing here is a secret-handling example.** Keys, tokens and phone numbers
   live in `0600` files or a vault on the operator's hosts and are deliberately
   absent from every repository. Do not "helpfully" commit a working config.
5. **The order service is a money path.** Its invariant — `paid` is reachable
   only through a verified settlement claim taken exactly once — is load-bearing.
   Do not add an endpoint that writes `paid` directly, and do not trust a client
   header for an amount.

## 1. What this is, in one paragraph

Two coupled pieces. **Ring signatures** prove "one key in the set you trust
signed this message" without revealing which member — used to let one side of a
peer-to-peer trade be vouched for without being identified. **Paid ContextVM
services** make a small service (a restaurant, a phone number, a charge point)
discoverable on Nostr by indexed tags, declare what it will ask of you, price
from a committed catalog, and take sats before any fiat is spent. The join
between them is the customer-side ring case: a service may require proof that
the customer belongs to a membership set without learning which member.

## 2. Repository map

| Repo | Role | Default branch | Licence |
|---|---|---|---|
| [`cvm-services/contextvm-services`](https://github.com/cvm-services/contextvm-services) | ADRs, provider + client specs, venue records, restaurant CVM | `main` | none detected |
| [`cvm-services/cvm-orders`](https://github.com/cvm-services/cvm-orders) | Order lifecycle, pricing, invoice, exactly-once settlement, NIP-98 | `main` | NOASSERTION |
| [`cvm-services/cvm-registry`](https://github.com/cvm-services/cvm-registry) | Collector, cached dashboard, customer PWA, facilitator console | `main` | none detected |
| [`cvm-services/cvm-service-kit`](https://github.com/cvm-services/cvm-service-kit) | Library: announcement emitter, tier contract, payment wiring | `main` | none detected |
| [`cvm-services/nosms`](https://github.com/cvm-services/nosms) | Cashu-paid SMS/OTP rail | `master` | none detected |
| [`felixfelix-bot/bitblik`](https://github.com/felixfelix-bot/bitblik) | Fork carrying the ring-signature demo, ADRs, analysis, roadmap | `main` (work on `feat/trust-proof-*`) | inherited from upstream |
| [`felixfelix-bot/mcp-cashu-exchange`](https://github.com/felixfelix-bot/mcp-cashu-exchange) | Fork with `packages/plugin-trust-ring` and the two-actor pizza demo | `main` (work on `feat/trust-ring`) | MIT |
| [`felixfelix-bot/electrum`](https://github.com/felixfelix-bot/electrum) | Fork with `electrum/plugins/trust_vendor` (in-wallet vetting) | `master` (work on `pr/trust-vendor-plugin`) | MIT |
| [`felixfelix-bot/fips-paid-exit-thoughts`](https://github.com/felixfelix-bot/fips-paid-exit-thoughts) | The published notes site (this handover's blog lives here) | `main` | — |

Mirrors: every `cvm-services` repo above is also on **ngit** (Nostr git), e.g.
`nostr://npub1nng5mxkdh2mu593twukfr7j3fk5wxfy0v8ujf0e5g8nwwtzlphhqksqpew/relay.ngit.dev/cvm-orders`.
`bitblik` has a lean ngit snapshot at
[`bitblik-trust-proof`](https://gitworkshop.dev/npub1nng5mxkdh2mu593twukfr7j3fk5wxfy0v8ujf0e5g8nwwtzlphhqksqpew/relay.ngit.dev/bitblik-trust-proof).

## 3. Live surfaces (measured 2026-12-09)

| URL | Code | Meaning |
|---|---|---|
| https://cvm.orangesync.tech/ | 200 | Discovery dashboard, renders from cache |
| https://cvm-pwa.orangesync.tech/order/ | 200 | Customer PWA (installable) |
| https://cvm-pwa.orangesync.tech/api/health | 200 `{"ok":true}` | Order service alive |
| https://cvm-pwa.orangesync.tech/api/auth/challenge | 200 | NIP-98 challenge endpoint alive |
| https://cvm-pwa.orangesync.tech/menu.json | 200 | 17 venues, 1,974 items |
| https://cvm-pwa.orangesync.tech/console/ | **502** | Facilitator console — down |
| https://cvm-pwa.orangesync.tech/lnurlp/facilitator | **502** | Replacement queue — also down |
| https://ci.orangesync.tech | 200 | ngit CI |

The customer half answers; the **operator half does not**. Before anything else,
that is the first thing to fix.

## 4. What worked, with evidence

### 4.1 The ring-signature policy

Three independent ports of the same policy exist, which is the cheapest review
available when no cryptographer is on the team:

- TypeScript: `bitblik` `demo/trust-proof/` — LSAG over secp256k1, key image,
  real relay transport, attack beats asserted in `demo.test.ts`.
- TypeScript in a payment rail: `mcp-cashu-exchange` `packages/plugin-trust-ring/`
  — `withTrustGate()` wrapper over a `PaymentRail`, so the proof gates *money*,
  not a screen. Buyer and facilitator pages drive it; the Cashu invoice is
  requested only after the proof passes.
- Python: `electrum` `electrum/plugins/trust_vendor/` — 52 tests, live
  kind-30000 fetch from relays (8 members parsed back), gate on the pre-send
  hooks because `run_hook` swallows exceptions on `make_unsigned_transaction`.

The negative-control beat is the important one: a verifier that only checks
"a trusted key is in the ring" is shown accepting an attacker's ring, while the
real policy rejects it. If you port this again, port that test first.

**Not verified:** there has been no independent cryptographic review. The
closure and the key-image scope are the two things worth a reviewer's time.

### 4.2 Discovery and ordering

- Services announce with single-letter tags: `t=cvm:service:<class>`,
  `t=cvm:req:<field>` / `t=cvm:opt:<field>`, one derived `t=cvm:tier:<max>`, and
  a geohash at two or more precisions. The provider spec
  (`docs/spec/cep-draft-0001-provider.md`) and client spec
  (`cep-draft-0002-client.md`) are the normative documents.
- The dashboard renders **from cache only** and disables itself when stale. It
  must never call a service to paint a list.
- The collector is allowlist-gated by curator npub and **fails closed**: an
  unknown signer is dropped, an empty list renders nothing.
- The ordered catalog is server-side priced from a committed `config/venues.json`.
  A client cannot set the amount.

### 4.3 The money path

`cvm-orders` is the piece worth reading first if you are building anything that
takes sats and then spends fiat. What is actually implemented and tested:

- Prices recomputed server-side per line, from the committed catalog.
- One BOLT11 minted per order, compare-and-set so a restart cannot re-quote a
  second invoice for an order whose first invoice was already paid.
- `awaiting_payment → paid` is a claim: one conditional UPDATE plus a
  single-use `settlement_proofs` row inside one `BEGIN IMMEDIATE` transaction.
  Four independent OS processes race it in the tests; exactly one wins.
- One payment request may settle **at most one order, forever**. A second order
  presenting the same quote is refused with `settlement_proof_reused`.
- A settlement sweep settles a paid invoice even if the customer closed the tab.
- NIP-98 auth: real schnorr verification of a challenge-bound event signed by
  `FACILITATOR_NPUB`; anything else is a 401 before the body is read.
- Card material never enters the service: `assertNoCardMaterial` refuses card
  field names and PAN-shaped values with 422.

### 4.4 One real order

A real order was placed at a real Berlin restaurant, paid in real sats, with the
venue's own reference reaching the customer screen and a real card charge at the
venue. That run is **historical** (it is in the runbook with order and session
ids), and it is the claim a successor should be most careful with: the money
path was proven, the completion signal was missing, and one attempt aborted on a
venue that *skipped* the phone modal — a success misread as a failure.

## 5. What did not work

| Attempt | Outcome | Where it is recorded |
|---|---|---|
| Prefilling a venue's basket via its storefront API | Dead end on two platforms — no basket parameter | `docs/PLAN-0005-orderable-venues.md` |
| Automating the venue captcha | Two attempts failed; it is a human step by design | `docs/adr/0017-facilitator-captcha-handoff-vnc.md` |
| Hand-rolled NWC payer | Kept deliberately as a **negative result** | `cvm-orders` history, 2026-10-19 |
| Scraping a venue page to decide supportability | Rate limits produced false negatives labelling a working venue unsupported | `docs/venue-supportability.md` |
| Decoy padding to widen the ring's anonymity | Unsound — a rejected decoy breaks the proof | `bitblik` ADR 0002 |
| Treating a relay or curator as an authority at order time | Rejected in the client spec; pin, don't query | `cep-draft-0002` C1–C2 |
| A "paid" state writable by the public API | Refused by design; settlement claim only | `cvm-orders` README |

## 6. What still needs doing, in order

1. **Restore the facilitator half.** `/console/` and `/lnurlp/facilitator` both
   502. Nothing can complete an order until one of them answers.
2. **Decide the licence for each repo.** Four of the five `cvm-services` repos
   report no licence. That blocks anyone reusing them, and it is an operator
   decision, not a coding one.
3. **Implement the ring gate in `cvm-service-kit`.** The provider spec declares
   it mandatory in v1, with the anonymity-set size tracked and shown to both
   sides; the kit README still lists "opt-in ring-proof gate (provider side)" and
   "payments (CEP-8) and the ring gate are still to come". Declared-but-absent is
   the gap most likely to be mistaken for done.
4. **One unbroken end-to-end run** — PWA → sats → facilitator → venue reference →
   customer screen — with the completion signal present and evidence captured.
5. **Make the demo ring a live list.** Today the ring is a fixture. It must be a
   pinned, content-hashed follow list before any of this is meaningful.
6. **A durable key-image registry**, with the scope decision written down
   (per-counterparty vs global).
7. **Independent review** of the LSAG closure and the key-image scope.

## 7. Decisions you must not take alone

- **Licence choice** for every repo that has none.
- **Key-image scope.** Per-counterparty trades anonymity against cross-counterparty
  linkability; it is a product decision.
- **Whether the ring is mandatory or opt-in** in v1. The spec currently says
  mandatory with a warning below two keys; the kit says to come. Pick one and
  write it in both places.
- **Who receives the customer's sats** (venue directly, facilitator as merchant
  of record, or fleet wallet then card-pay the venue). This is the merchant-of-record
  question and it decides who eats a failed fiat leg.
- **Refund authority.** Automatic after a timeout vs human-approved. Bounded loss
  vs a person in the loop.

## 8. First ten minutes (verified — every line was run on 2026-12-09)

```bash
# 1. Are the public surfaces alive? (expect 200 200 200 200 502)
for u in https://cvm.orangesync.tech/ \
         https://cvm-pwa.orangesync.tech/order/ \
         https://cvm-pwa.orangesync.tech/api/health \
         https://cvm-pwa.orangesync.tech/menu.json \
         https://cvm-pwa.orangesync.tech/console/ ; do
  printf '%s ' "$(curl -s -o /dev/null -w '%{http_code}' -L --max-time 20 "$u")"; echo "$u"
done

# 2. Is the catalog real? (expect 17 venues, 1974 items)
curl -s -L --max-time 30 https://cvm-pwa.orangesync.tech/menu.json \
  | python3 -c 'import json,sys; d=json.load(sys.stdin); v=d["venues"]; print(len(v),"venues",sum(x.get("item_count",0) for x in v),"items")'

# 3. Clone the two repos that matter and run their suites
git clone https://github.com/cvm-services/cvm-orders && cd cvm-orders && deno task test && cd ..
git clone https://github.com/cvm-services/cvm-registry && cd cvm-registry \
  && deno test --allow-read --allow-net=127.0.0.1 && cd ..

# 4. Read the two specs before writing any code
#    contextvm-services/docs/spec/cep-draft-0001-provider.md  (provider duties)
#    contextvm-services/docs/spec/cep-draft-0002-client.md    (client refusals)
```

If line 1 prints four `200`s and a `502`, you have measured the same state this
document describes. If the `502` is gone, someone fixed the facilitator half —
re-read §6 before doing anything else.

## 9. Where the thinking is written down

- [Trusted without being identified](https://c03rad0r.github.io/tollgate-thoughts/ring-signature-trust.html) — the ring note, including what is explicitly unsolved.
- [Published status note](https://felixfelix-bot.github.io/fips-paid-exit-thoughts/ring-signatures-and-paid-services.html) — this document's public companion.
- `contextvm-services/docs/INDEX.md` — "where does X live" for the whole org.
- `contextvm-services/docs/RUNBOOK-live-smoke.md` — the operator procedure for a real order, including the failure modes and the reference run.
- `contextvm-services/docs/adr/` — 0001 discovery and trust, 0004 settlement, 0007 venue adapters, 0008 the sats gate, 0012 failure escalation over Nostr DM, 0013 card custody, 0017 captcha handoff.
- `bitblik/docs/trust-proof-analysis.md` and `docs/trust-proof-upstream-roadmap.md` — the analysis and the open maintainer questions.
- `mcp-cashu-exchange/packages/plugin-trust-ring/INTEGRATION.md` — three-step wiring, plus the soundness rule and a two-minute demo script.
- `electrum/electrum/plugins/trust_vendor/README.md` — the Python port, and the honest table of what is and is not verified.

## 10. What was deliberately not published

- Credentials of any kind: venue keys, facilitator nsec, mint tokens, the
  operator's phone number, the 2fiat card token.
- Host access details and internal addresses.
- Raw screenshots from the live run (only redacted crops exist).
- Anything from the private operational archive.

If you publish follow-ups, keep that list intact.
