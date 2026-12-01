---
title: "Two sales on one router: reading the fips-exit proposal"
description: "What fr34aky built, what he is proposing, and where the two are different. With the three questions that keep coming up: selling an exit or selling Wi-Fi, why a phone can buy but not sell, and whether any of this needs the internet."
status: "Note · updated 2026-12-02"
date: 2026-12-01
---

# Two sales on one router

The proposal arrived as a document, not as a release. That distinction is the
first thing to hold on to, because *"he built it"* and *"he proposes it"* are
both true here about different parts.

**Built, shipped, today:** the exits found themselves on a local network
(fips-exit 0.7.0), the client became an OpenWrt package (0.6.0), a router can
carry a whole network behind it (0.5.0), and the phone app finds and buys from
those exits (fips2go 0.16.0).

**Proposed, not built:** the part where a TollGate router resells a fips exit's
access to its own customers. The document says so in its second paragraph —
*"Nothing here is built yet"* — and that sentence deserves to be quoted rather
than paraphrased, because the rest of the document is detailed enough to read
like a shipping plan.

![Two sales on one router](assets/two-sales.svg)

## The idea in one paragraph

A TollGate router sells internet to the devices around it. A fips exit sells
internet to nodes on the mesh. Put them together and the router buys its own
internet *from the exit*, over the mesh, and resells it to its customers by
TollGate's existing rules. The exit never learns who the customers are: to the
exit, all of them are the router.

That is the whole concept. Everything else in the document is what it costs to
make it true.

## Selling an exit, or selling Wi-Fi?

Both, and they are two different sales at two different layers. This is the
question worth getting exactly right, because the two are easy to swap.

**TollGate sells the link.** Access to the next node: the Wi-Fi in front of a
customer. It prices, meters and cuts off a device near the router. That is what
a captive portal is for, and it is why a customer with nothing installed can
still be served.

**fips-exit sells the exit.** A service at the far end of the mesh path: carry
my packets to the internet. It prices in bytes per GB, it is paid in Cashu, and
the node that uses it pays the exit.

The proposal's own framing is that **each project prices what it is good at**,
and the two meet on one router that does both. That is a clean division and it
is the reason no new protocol is needed for the first stage.

![Each layer prices what it is good at](assets/two-layers.svg)

Where the document is careful, and worth copying: it does not claim the customer
gains anything from the fips part. From the customer's seat nothing changed. They
joined a Wi-Fi, saw a portal, paid, and got internet. What changed is *where the
router's own internet comes from* — and that is an operator-side fact.

## Why a phone can buy but not sell

This one I got wrong in an earlier note, so both the wrong version and the
correction belong here.

**The wrong version.** I read `shim/src/exit.rs` in fips2go, found a refusal —
*"exit node npub: that is this phone's own npub"* — and concluded a phone cannot
be an exit. That is a misreading. The refusal is a guard against **selecting
yourself as your own upstream**, which would be a routing loop. It says nothing
about whether a phone could sell to somebody else.

**The correction.** A phone *can* be an exit for other mesh nodes. What it
cannot do — on a stock, unrooted Android — is the specific thing I was actually
testing: be a **transparent gateway for a keyless device on its hotspot**.

That distinction matters, and it is narrow:

- A **mesh peer** connecting to a phone-exit arrives over fips, with its own
  key-derived address. It is a real peer, it authenticates, and the phone can
  serve it. This is engineering someone would have to do, and it is not in the
  shipped app — but nothing about it is impossible. **It is on the roadmap, as
  its own item** — see *The roadmap* below.
- A **keyless tethering client** arrives on `ap0` with a MAC and no uid. To
  meter it, an app must see forwarded traffic. Android routes that traffic
  straight to the uplink (rule 21000 matches `iif=ap0` before any VPN rule is
  reached), tells apps `upstream` only for networks with
  `NET_CAPABILITY_NOT_VPN`, and exposes the client list as a `@SystemApi` whose
  own javadoc says it is unfit for security decisions. Google closed that
  request as **Infeasible**.

So the honest sentence is: **the phone can sell to mesh peers; the phone cannot
be a free-of-charge transparent gateway for keyless devices.** Those were
collapsed into one claim before, and they should not have been.

What shipping it would actually cost is on the [roadmap](roadmap.html#track-2-the-phone-as-an-exit-ours-to-start-not-ours-to-finish):
the exit that exists needs a network namespace of its own, one `ip6tnl` tunnel
per admitted client, the `ip6_tunnel` module, a per-client forward firewall, five
capabilities and `no-new-privileges`. An unprivileged app has none of that, which
is why the tractable form is probably *one* peer rather than N.

## Local discovery needs no internet

A claim of mine that the shipped 0.7.0 has since overtaken. I had argued that
two fips nodes could not find each other, and that the blocker was topology —
no public endpoint, and public relay rendezvous deliberately disabled on this
fleet.

Both of those observations were true and neither was the whole story, because
**they only apply to nodes on different networks**. On one network, mDNS finds
an exit with no relay and no internet at all. The release notes for 0.7.0 say
it plainly, and `find` listens for three seconds to the network it is already
on.

That reframes the deployment story rather than patching it: a router with a
hotel Wi-Fi, or a mobile link behind carrier NAT, or no uplink of its own at
all, can still reach an exit — if the exit is beside it.

## What is built, and what is proposed

Four releases shipped between 12:09 and 21:45 UTC on one day. The temptation is
to read the proposal as the completion of those releases. It is not: the
releases are the exit side getting *findable and installable*, and the proposal
is about the router side, which has not been written.

![Built and proposed, side by side](assets/built-vs-proposed.svg)

The document splits the router side into two stages, and the split is the useful
part.

### Stage 1 — the two protocols meet on the router

The router runs `fips-exit-client` in network mode for the customer network. It
finds an exit, buys a package with a Cashu token, and sends what its customers
send into the tunnel. TollGate does what it already does: portal, price, meter,
cut off.

The proposal is specific about what already works here, and the specificity is
what makes it credible — unpaid customers stay blocked because `proxyd` rejects
anything forwarded from `br-lan` not in `@allowed`; metering covers the tunnel
because `tollgated`'s chain names no interface; the two do not collide because
firewall tables, marks and routing tables are all distinct.

And it names four things that do **not** work:

1. Paid customers cannot resolve `tollgate.lan`, because the exit's DNS relay
   answers every name and the portal answers its own name only to devices it
   redirects.
2. Unpaid customers' DNS goes out the router's own uplink — which a router with
   no uplink does not have.
3. TollGate can offer speeds the mesh path cannot carry.
4. **The package is topped up by hand, and TollGate keeps selling when the exit
   does not carry.**

The fourth is the one that matters, and Stage 2 exists because of it.

### Stage 2 — the router runs its uplink by itself

One narrow interface, called the uplink contract: `fips-exit-client` reports
whether the uplink carries, why not, and what is left, and takes a token to buy
with. TollGate would stop selling while the uplink is not carrying, cap its speeds
to measured capacity, and pay from its wallet or a whole first-customer token.
These are proposed integration behaviors, not an already implemented contract.

The reason this is not optional is TollGate's own rule: **never charge for
something you cannot deliver.** A Rust TollGate customer who bought a speed pays
every second, even when nothing moves. A Go TollGate customer pays and gets
nothing. Stage 1 leaves both of those live.

### Later, and explicitly not the proposal

The exit could speak TollGate as well, becoming one more way to pay it. The
document argues against its own idea persuasively: a second money system on
every exit — a mint, a market, `tollgated` and an adapter — for a benefit that
is mostly already covered, since anyone buying from a fips exit needs the
tunnel on their side anyway, and that already includes a buyer.

## What this means for the plan I had

Three corrections to my own earlier writing, all of which the document or the
releases forced:

- **"fips-exit-client for OpenWrt, hopefully in a few days"** — shipped, 0.6.0,
  `.ipk` for 24.10 and `.apk` for 25.12 on two architectures.
- **"mDNS, not built"** — built, 0.7.0, and `find` uses it.
- **"fips-exitd on OpenWrt needs a musl build"** — still true and now done, and
  I have run one on a router.

And one correction in the other direction, which is the more useful kind: I had
written that a phone selling would need a *phone exit*, and that a Docker
container on a machine beside it was the answer for a phone *buying*. The
proposal does not need either, because it puts the exit on the far side of the
mesh and lets the router be the thing that is local to the customer. That is a
simpler shape than the one I was circling.

## What PR #1266 already does, and what it does not

Because "nothing is built" is true of his document and *not* of our repo, and the
difference decides how much work this actually is.

`tollgate-module-basic-go#1266` adds `src/fips_exit/`. Its own README is careful
about what that is:

> pure address derivation, configuration validation and an argv operation
> planner, fw4 guard renderer and read-only link/route collector, **not an
> operational exit consumer**.

In plain terms, that package can:

- derive a node's outer `fd…` address and inner `100.64.x.y` from a public key,
  against fips2go's own vectors;
- validate a static config for a FIPS exit selection, refusing defaults and
  reserved routing tables;
- plan the argv it *would* run, and render an fw4 guard, without running
  anything;
- expose a purchase handler and bench server with claim verification and a
  payment-verifier seam. This is not evidence of production Cashu settlement.

That last one is the one people misread. `cmd/exitserver` is a **purchase
server** — its header says it exists "so the Android app can buy against it".
So the direction is **inbound**: it lets others buy from *you*.

**What it does not do:** buy from a fips exit. The bench `cmd/exitserver` imports it; that does not make it an operational
upstream buyer. The reviewed path did not establish a fips upstream provider.
The upstream buyer CLI is already **shipped**. What remains is TollGate
orchestration, independent measurement/gating, and wallet bootstrap integration;
“buyer not built” was the wrong description.

So the honest ledger is:

| | built | where |
|---|---|---|
| exit sells packages, advertises, is found | ✅ | [fips-exit 0.7.0](https://github.com/fr34aky/fips-exit) |
| a network is carried through a paid exit | ✅ | [fips-exit-client 0.5.0/0.6.0](https://github.com/fr34aky/fips-exit/blob/v0.7.0/docs/using-an-exit.md#on-openwrt); the shipped OpenWrt `.ipk`/`.apk` is the buyer and transport |
| a phone buys from such an exit | ✅ | [fips2go 0.16.0](https://github.com/fr34aky/fips2go) |
| FIPS purchase handler and bench server | 🟡 | #1266; production settlement and physical acceptance are not established |
| **TollGate orchestrates the shipped fips exit buyer** | 🟡 | buyer already exists; planned integration is [UPLINK-01 / PR #58](https://github.com/OpenTollGate/tollgate/pull/58), independent probes and durable purchase recovery |
| TollGate stops selling when the uplink is down | ⬜ | planned probe-and-gate integration; TIP-01 notice exists but no runtime enforcement yet |

That row is the whole of Stage 1's remaining work, and it is smaller than the
document implies — but it is not zero, and it is the row that makes the reseller
a reseller.


## Four operator positions, and what remains proposed

**Correction · 2026-12-02.** The previous review summary confused local
client diagnostics with a remote upstream's self-report, and overstated Cashu
verification and bootstrap guarantees. This section replaces those claims.
Consultant recommendations are not implementation evidence or project consensus.

1. **TollGate prices the link; fips-exit prices the exit.** The operator agrees
   with this division. That records our position, not independently verified
   agreement by every project or stakeholder.
2. **Make the uplink contract explicit.** Compare native status adapters with a
   neutral, versioned local schema. Our recommendation is the neutral schema,
   implementation-specific adapters, our own path-bound delivery probes, and
   native diagnostics alongside them. This is a proposal, not a shipped contract.
3. **Seek substantial default mint overlap across stakeholders.** This is a
   coordination goal, not an accomplished or audited inventory. Compare the
   customer's tokens, router acceptance and exit acceptance, including units,
   keysets, fees and package bounds; a matching mint URL alone is insufficient.
4. **Support a zero-float first purchase in the fips integration.** Forward the
   first customer's token whole and unspent: no router-side swap, split or
   retained margin at bootstrap. Always verify at the mint authority before
   access. This integration is planned, not tested or shipped.

## The recommendation, drawn end to end

![Proposed shared uplink contract: adapters and independent customer-path probes feed separate evidence into TollGate policy; enforcement and customer notices are distinct outputs](assets/shared-uplink-contract.svg)

[Full-size diagram](assets/shared-uplink-contract.svg) · [PNG](assets/shared-uplink-contract.png)

**A common vocabulary, not a common executable.** Go, Rust and fips-exit retain
 their own implementations. Small adapters translate native facts into one
versioned **local** description. This does not replace the FIPS tunnel protocol,
Cashu payment protocol or TIP-01. It does not require another network service.

### Follow one decision through the diagram

1. The fips adapter reports which exit and tunnel are configured. Go/Rust uplink
   adapters can report equivalent facts for their implementations. Native client
   status is local diagnostic evidence; remote package allowance is separately
   labelled provider-reported information.
2. TollGate measures delivery through the path used by its customers. A healthy
   management WAN cannot compensate for a broken customer tunnel. Probes check
   DNS and bounded HTTPS payloads using independent destinations, with freshness
   limits and separately identified address families.
3. The common snapshot preserves both sources without conflating them. Suggested
   fields are `schema_version`, `path_id`, `boot_id`, `config_generation`,
   `observed_at`, `valid_for`, `measurements`, `diagnostics` and
   `reported_entitlement`. These are **proposed field names**, not an existing API.
4. TollGate's policy decides whether the particular service is sellable. Fresh
   successful measurements are necessary, not sufficient: paid-path configuration,
   budget and other local safety checks still apply. Failed or stale probes cannot
   be overridden by a provider saying everything is fine.
5. The payment endpoint refuses ordinary new sales and paid offers stop being
   published while service is unavailable. Existing credit is preserved. The
   portal and TIP-01 notice explain the decision; **sending a notice alone does
   not stop a sale**. Controlled first-token bootstrap is a separate transaction,
   not a claim that internet already works before the upstream purchase.

### What happens if a component is missing?

A missing optional provider-status adapter does not by itself make a measured,
healthy non-FIPS uplink fail. Missing required customer-path evidence does: it
means **unknown**, not healthy. A newer unsupported schema version is also
unknown until its adapter is understood. Versioning and golden fixtures should
make those cases explicit across implementations.

### The small shared document to agree on

Agree on field meanings, units, freshness and generation rules; distinguish
measured facts from reported claims; define unsupported/unknown values and
atomic local updates. Keep purchase commands and wallet recovery outside this
read-only status schema. Each implementation then owns its adapter, while
TollGate owns its probe policy and customer protection.

This is the recommended design after review, **not a shipped interface or a
claim that every maintainer has accepted it**. Local measurement reduces reliance
on upstream statements; it cannot prove universal connectivity or prevent an
upstream selectively favouring known probe destinations.

### A minimal TollGate-compatible payment face at the exit

An exit does **not** need to run `tollgated`, `mintd`, `merchantd`, or a voucher
market in order to accept a TollGate-compatible payment. It can remain the
existing `fips-exitd` plus its existing payment service:

1. accept a compatible bearer token from a client;
2. redeem it at the accepted mint, with durable intent/reconciliation on an
   ambiguous result;
3. only then add the buyer's authenticated fips address to the exit account and
   grant the package.

That is a small payment face, not a second TollGate deployment. It does not
require the exit to issue vouchers or operate a market. It does require explicit
agreement on the accepted mint, unit, package/price bounds, token identity and
recovery behaviour. Ordinary access must remain **redeem then grant**. The
recipient-locked offline-credit mode below is a separately bounded opt-in, not a
silent substitute after a mint timeout.

### An additive spec document, and an invitation

The protocol repository at
[`OpenTollGate/tollgate`](https://github.com/OpenTollGate/tollgate) is meant to
be malleable. The proposed local uplink-status schema is a good candidate for an
**additive** document there: it defines field meanings, units, freshness,
generation and unknown values; it does not prescribe a client binary, a wallet,
or a settlement rail. Implementations retain their adapters.

This is a proposal, not a claim that its maintainers have accepted it. **Pull
requests proposing improvements to the TollGate specification are explicitly
welcome** — especially for bearer-payment acceptance, authenticated exit package
evidence, a production-safe bootstrap, and the boundary between delivery status
and settlement. Changes should be additive and ignorable by clients that do not
understand them.

### The production gate: PRTA before "done"

No prose, bench server, or unit test establishes production settlement. Before
this integration is called done,
[`physical-router-test-automation`](https://github.com/OpenTollGate/physical-router-test-automation)
must demonstrate, on a physical router and test mint/testnet only:

- a compatible token, mint, unit and package reach the exit; the exit redeems it
  at the mint **before** the router admits customer traffic;
- a duplicate token, wrong mint/unit, too-small token, unreachable mint and
  ambiguous timeout never create a second grant or a blind retry; recovery
  reconciles the durable payment intent;
- the first whole customer proof can be forwarded unspent for bootstrap without
  being split, locally redeemed twice, or credited twice;
- a paid customer can fetch through the *customer forwarding path*; a successful
  router management-WAN fetch does not count as proof;
- an exit/tunnel/DNS failure stops new sales and paid advertising before money is
  taken, while the local portal remains available to explain recovery;
- package exhaustion, expiry, `fw4 reload`, restart and mint/keyset changes have
  explicit, observed outcomes.

Until that matrix has real artifact and source-SHA evidence, the integration is
planned, not production settlement.

### The one case where the mint is not needed — and why it fits a mesh

A correction to the simpler rule stated above, because "always check at the mint"
is right for ordinary proofs and wrong for one narrower case.

**Ordinary proofs: the mint is the only authority.** Offline verification says the
token decodes, the keyset is known, the amounts are well formed. It does not say
the proofs are unspent. DLEQ proofs do not help either — they show a signature
corresponds to a proof the sender blinded, which is a claim about *issuance*, not
*spending*. And a NUT-07 `UNSPENT` answer is a snapshot a second spender can race.

**Proofs locked to the receiver's own key: you can answer it yourself.** Under
NUT-11 P2PK, the mint requires a signature from the private key named in the
proof's `Secret.data`. If the receiver is the sole holder of that key and keeps
a durable spent-stack, then a proof absent from it cannot have been spent by
anyone else. A proof merely locked to the *payer* does not give the receiver this
property: the receiver cannot redeem it or use it for this optimisation.

That is worth having on a mesh when the **receiver** has prepared proofs locked
to itself while the mint was reachable, then needs to make a local admission
choice while it is not. It is not a generic payer-to-receiver offline-payment
shortcut: a payer cannot simply lock an ordinary proof to the receiver after it
was issued. Suitable recipient-locked proofs must be created or received in that
form beforehand.

![Two ways to know a proof is unspent](assets/spent-stack.svg)

It is a **reduced-interaction** mode, not a zero-trust one, and it depends on four
things being true. An implementation should say which it can actually assert:

1. the mint enforces the lock — a lock the mint ignores is decoration;
2. the spent record is durable and written **before** service is granted, because
   a crash that loses it turns a paid proof into a free one;
3. no copy was ever released — a released copy can be spent elsewhere and the
   receiver would never learn of it;
4. redemption still happens when the mint is reachable.

Point 4 is the one easy to lose, so it is stated plainly: **a local record proves
not-spent-here, never redeemed.** A receiver that never reaches the mint is holding
an unredeemed claim, not money. The lock removes the *check*; it does not perform
the *settlement*.

This is now written into [FIPS-01](https://github.com/OpenTollGate/tollgate/pull/58)
rather than only into this note.

## Which uplink contract?

![Uplink contract options: proposed neutral schema, independent delivery probes, native diagnostics, and separate customer outputs](assets/uplink-contract-options.svg)

[Full-size SVG](assets/uplink-contract-options.svg) · [PNG](assets/uplink-contract-options.png)

### The recommended composition

TollGate owns independent delivery measurements and the sales policy. The native
client owns tunnel diagnostics; the accepted mint remains settlement authority
and the authenticated exit describes package entitlement. Adapters put these
**separate evidence records** into proposed common semantics; the schema does
not perform or substitute for settlement. Go and Rust consume those semantics
through their own adapters, then enforce policy and produce their own customer
outputs. Rust is not assumed to speak TIP-01.

Illustrative **PROPOSED schema — not implemented** (unknown evidence never grants):

```yaml
schema_version: 1
observed_at: "timestamp of observation"
freshness: {max_age_ms: "policy-defined", state: "fresh|stale|missing"}
path_id: "selected exit + customer forwarding route"
delivery:
  state: "unknown|up|degraded|down"
  measurement_source: "TollGate independent customer-path probes"
  units: {goodput: "bytes/s", duration: "ms", delivered: "bytes"}
diagnostic: {source: "local fips-exit-client adapter", reason: "typed reason"}
budget_evidence:
  package: "authenticated exit entitlement reference"
  settlement: "separate reconciled mint settlement reference"
```

This selects a composition, not a contest between probes and formats: native-only
status is the simpler format alternative; a neutral versioned schema is the
recommended boundary. Our probes complement either. Freshness must be tracked
per evidence source; stale/missing delivery closes sales, while bootstrap control
forwarding remains available under the separate no-admission rule below.

### Option 1 — adapt the native client's status

A router-local adapter can consume the native client's status and diagnostics.
That is **local daemon status**, not a remote upstream reporting on itself. It
can explain tunnel setup, selected exit and local failures, but cannot alone
prove customer delivery. Pin the supported client version and test its actual
output; the source proposal describes new machine-readable status output, not
an already agreed cross-project schema.

### Option 2 — a neutral versioned local schema, with adapters

This is the recommended common contract. Define a small local representation
with explicit version, exit/path identity, observation time, freshness deadline,
units, reason codes and unknown/stale states. Separate diagnostic observations,
authenticated exit package state and locally measured delivery instead of
flattening them into one optimistic `carrying` boolean. Go, Rust and the native
client need their own adapters and conformance fixtures; none follows merely
from writing the schema. Purchase intents and results need their own typed,
durable state, not just an exit code and stderr.

### Independent probes complement either schema

Use **our own path-bound egress measurements**: DNS, a connection and a bounded
byte transfer through the selected exit and the route customers actually use.
Bind probes to that path and reject fallback through another WAN; otherwise a
healthy router management uplink can conceal a broken customer tunnel. Compare
local counters and observed delivery, with explicit freshness and failure
thresholds. A successful sample is evidence for that path at that time, not a
guarantee of sustained capacity. An unknown or stale result must not silently
become permission to sell.

Probes are not an alternative to the schema: they supply evidence it transports.
Native diagnostics remain useful for explaining failure. Use several independent
probe destinations and bounded traffic; a selective upstream could favor probes.
Match counter direction, overhead, sampling windows and restart epochs before
interpreting local/exit discrepancies. Stop new sales and paid-service advertising
on failure, but retain local status and bootstrap access. Existing customer
credit must not disappear during an outage. Authenticated exit
package state establishes the exit's entitlement claim, not delivered bytes;
mint settlement evidence establishes payment, not a working tunnel. Preserve
all three as separate facts.

### Probe-and-gate design — approved planning, not implementation

Fetch real content from multiple independent targets, validate expected content,
apply a bounded timeout, and count successfully delivered bytes. Avoid making
one external endpoint the sole dependency. **Force the probes through the
customer forwarding/FIPS exit path:** in `MODE=network`, router-originated
traffic can bypass the tunnel through WAN. A router-local fetch without that
binding is not evidence about customer delivery.

Fail closed on stale or missing evidence. Define failure/recovery hysteresis
and freshness limits so flapping does not reopen sales on one lucky response.
Suspend new sales **before money moves**, stop or withdraw availability
advertising, and account for remote cached adverts surviving until their TTL.
Keep the local portal available to explain the outage and support recovery.

Keep readiness and bootstrap separate: allow the unpaid control-plane forwarding
of the whole first token needed to acquire upstream service. That exception is
not customer data admission. Admit customer traffic only after mint settlement,
authenticated entitlement and fresh path proof. Reconcile ambiguous purchases
rather than creating a second charge. Outages must preserve existing credit.

**Measured versus claimed health has two different comparisons.** A throughput
ratio compares measured goodput with offered capacity in the same units and
measurement window, recording load and sampling limits. Byte-accounting
reconciliation compares counters with matched scope/window, direction, overhead
and probe-byte treatment. Raw fetch bytes divided by the exit package counter
is neither an honest health ratio nor evidence of fraud. A bounded sample cannot
guarantee all Internet destinations or sustainable capacity. Local daemon status
remains a diagnostic, not remote authority and not a substitute for these tests.

### Customer notices and discovery are separate outputs

TIP-01's Go-facing kind 21023 notice and `upstream-error-not-connected` code are
customer-facing error vocabulary, **not an agreed shared health contract**.
Rust does not automatically implement it. A Go adapter may map a local failure
to that notice; a Rust adapter must use its own supported controls. Neither
notification is itself the stop-selling enforcement action.

Periodic state notices would require a defined heartbeat/cadence, freshness and
subscription or delivery semantics. Silence without those is not a health
protocol. Discovery adverts and mDNS locate candidates and advertise terms;
they do not prove delivery or settlement. The proposal's kind 10021 is a
**possible later Go TollGate face**, not the existing fips mDNS advert.

## Bearer instruments bridge connectivity, not verification

A router without an uplink may be unable to contact an internet-hosted mint.
It can still hold and transfer token bytes to a receiver that can reach that
mint. The existing Go bootstrap pattern described in
`src/upstream_session_manager/bootstrap.go` (#239) is the precedent, not proof
that the fips integration already works.

![Forward a whole unspent token; the receiver settles at the mint before access](assets/bearer-bootstrap.svg)

For fips, the requirement is to forward the customer's **whole first token,
unspent**, without a swap, split or retained margin. Do not book the same token
as both spendable router revenue and upstream payment. The downstream grant
must be tied to the resulting purchase exactly once, not credited again on a
retry; the router must never redeem the forwarded token a second time.

Before submission, durably preserve the token identity (a stable reference to
the exact proof set), customer intent, selected exit and package, accepted mint
and unit, fees, price bounds and expected entitlement. Protect token secrets;
do not put bearer tokens in logs. Reject an incompatible token/package before
forwarding. Persist the transition to pending and the eventual authenticated
purchase result. Keep the receiver's mint settlement record distinct from the
router's exit package acknowledgement; the latter is not direct mint evidence.

**The default rule is settle at the mint before granting access.** One optional,
qualified future mode is described below; it is an explicit acceptance decision,
never a timeout fallback. The receiving exit must reach the accepted mint and successfully
redeem the proofs. A failed redemption grants nothing. A timeout is ambiguous,
not permission to grant and not a reason to blindly retry: reconcile durably
against the original intent and recoverable transaction outputs. A spent-state
response alone does not establish who received value or whether this purchase
was fulfilled. This is a required recovery design, not a claim that today's CLI
already supplies every needed facility.

### Cashu mechanics, checked against the specifications

- **Basic proofs are not publicly verifiable from cached mint keys alone.**
  In [NUT-00](https://github.com/cashubtc/nuts/blob/main/00.md), checking
  `C = k · hash_to_curve(secret)` uses the mint's **private** key `k`, not
  its public key. The earlier article's offline verification claim was wrong.
- **Optional DLEQ is different.**
  [NUT-12](https://github.com/cashubtc/nuts/blob/main/12.md) permits offline
  cryptographic signature validation with the required DLEQ data and public
  keys. It does **not** prove a token is unspent and never substitutes for
  mint-authoritative settlement before access.
- **Successful swap settles receipt.**
  [NUT-03](https://github.com/cashubtc/nuts/blob/main/03.md) invalidates inputs
  and returns new signatures to the receiver. Only after successful settlement
  should the corresponding grant be committed. A losing double-spend attempt
  is refused; it is not an accepted loss of delivered service.
- **A state check is not a reservation.**
  [NUT-07](https://github.com/cashubtc/nuts/blob/main/07.md) reports pending,
  spent or unspent state. Check-then-grant leaves a TOCTOU race; it does not
  consume the token or prove payment to this receiver.
- **Denominations and fees constrain offline purchases.**
  [NUT-02](https://github.com/cashubtc/nuts/blob/main/02.md) defines keysets,
  units and input fees. NUT-03 explicitly gives an example where holdings
  cannot compose the target amount without a mint swap. Arbitrary offline
  holdings therefore do not guarantee an exact package price. Validate the
  actual package's under/overpayment bounds and fees; do not assume support
  for blind-change outputs in the exit purchase interface.
- **Rotation is not the whole lifetime policy.** NUT-02 accepts inactive
  keysets as inputs and requires active output keysets, but also defines an
  optional final expiry. Check supported keysets and expiry, mint availability
  and solvency rather than promising tokens last indefinitely. Size any
  pre-funded reserve from measured demand and risk policy, not an invented
  number of weeks or a universal preference for large proofs.

These authoritative NUT documents were checked on 2026-12-02. They specify
Cashu mechanics; they do not prove that a particular exit release implements
our full recovery and access policy.

### More than one hop is not ruled out

A middle router without mint connectivity cannot independently settle at that
moment. That does not make multi-hop bootstrap impossible: forwarding can
continue to a mint-connected receiver, or a separately designed control path
can reach the mint. The mint remains settlement authority. Each hop still needs
explicit entitlement, accounting and recovery rules; forwarding the same bearer
instrument cannot settle multiple independent sales. Multi-hop behavior remains
an unverified design problem, not a protocol impossibility or a tested feature.

## Reviewed implementation recommendation

### Updated recommendation after the reviews

**Correction:** the buyer already exists in the shipped OpenWrt package. The
missing integration is TollGate orchestrating that buyer, measuring service and
protecting customer value. My earlier “nobody built the buyer” wording confused
upstream capability with integration into TollGate.

1. **Keep the packaged transport.** fips-exit-client owns tunnel I/O. Assign one
   writer per firewall and routing resource; compose persistent OpenWrt policy
   rather than racing repair loops. Ordinary fw4 reload and firewall stop/flush
   are different operations and need separate tests.
2. **Add a neutral uplink adapter, not invented MAC identities.** The current
   portal-oriented upstream manager is not the fips protocol. Share a versioned
   vocabulary for service evidence, entitlement and purchase state without
   copying the transport into Go.
3. **TollGate probes; measurement governs sales.** Fetch bounded payloads from
   several independent HTTPS endpoints through the actual customer forwarding
   path, check expected content and DNS, and record latency, bytes and freshness.
   Never let management-WAN success certify a broken customer tunnel. Apply
   hysteresis and deadlines: failed, stale or unknown evidence stops new sales.
4. **Stop paid advertising as well as sales.** Stop renewal/publication of paid
   offers and expose unavailability where supported. The payment endpoint must
   refuse independently because cached adverts survive. Keep local portal,
   diagnostics and controlled bootstrap available.
5. **Protect existing purchases.** Persist unused entitlements, pause service-time
   debits during confirmed outages, and resume without another payment. Journal
   payment-success/service-failure races and compensate unprovided service under
   explicit terms. Periodic tests bound detection delay; they cannot eliminate it.
6. **Expose comparable counters, not a magical honesty ratio.** A discrepancy
   ratio needs matched accounting layer, direction, time window and boot epoch.
   A small probe cannot be divided by total tunnel usage. Surface mismatches as
   diagnostics; calibrated thresholds may suspend sales, but do not prove fraud.
7. **Provider status explains; it does not certify.** Read fips client status and
   package information as optional context. They cannot overrule failed local
   probes, and their absence alone must not disable a healthy non-FIPS uplink.

Buying remains behind a recoverable interface. The CLI is useful for the bench;
a production adapter must preserve pending outcomes and order identity across
crashes. A subprocess timeout is not permission to issue another token. The
reviews disagree on CLI versus native purchase adapters; neither choice makes
wallet and network operations atomic.

The bearer bootstrap is required, with a compatibility gate: at the inspected
0.7.0 revision the exit accepts net token value from the package price through
price plus 10%, after mint fees. Forward a compatible whole first token or use
pre-stocked suitable proofs; do not assume any customer payment fits any package.
The exit redeems at the mint before crediting access. The router must not also
redeem the same forwarded proof.

**Review caveats:** one reviewer’s claim that network mode was absent was stale;
0.7.0 implements it. We also reject the suggestion that a preliminary NUT-07
check replaces redemption. The optional TollGate payment face at the exit remains
an option, not a requirement for this integration.

### Implementation and evidence order

1. Implement customer-path probes and freshness/state transitions with failure tests.
2. Wire payment refusal and paid-advert suppression; preserve paid customer value.
3. Add normalized counter diagnostics and optional provider-status explanations.
4. Exercise existing buyer + locally held proofs, then automate recoverable top-ups.
5. Prove boot, restart, WAN-up/tunnel-down, DNS, IPv6, exhaustion, fw4 reload/flush,
   endpoint failure, cached offers and recovery on the router bench.

These are **planned changes**, not a claim that the Go probe-and-gate runtime is
implemented. The [roadmap](roadmap.html) carries the acceptance criteria. Probes
reduce trust in upstream statements but cannot rule out selective treatment of
known probe destinations.



### Optional future mode — recipient-locked proofs, intermittent mint

A receiver that must accept during a mesh mint outage can use
[NUT-11](https://github.com/cashubtc/nuts/blob/main/11.md) P2PK proofs locked to
its own public key, plus its **own durable spent ledger**. This is a designed
extension, **not built**, and it weakens the default evidence position rather
than replacing it with certainty.

The conditions have to be checked, not assumed:

- **The lock must admit only the recipient key.** Inspect `Secret.data` and
  every `tags` entry. Reject any `pubkeys` (alternate signers), `refund` keys,
  an expired `locktime` (unlocked, spendable by anyone), or `n_sigs`/`sigflag`
  values that widen the signing set. A malformed secret is unspendable anyway;
  the point is that only `SIG_INPUTS`/`SIG_ALL` with the recipient as the sole
  signer supports the dedupe argument below.
- **[NUT-12](https://github.com/cashubtc/nuts/blob/main/12.md) DLEQ must verify,
  and the mint must support NUT-11 and NUT-12** (check its NUT-06 info). DLEQ
  establishes offline authenticity of the mint's signature; it says nothing
  about whether the secret was already spent. Without DLEQ, or against a mint
  that silently treats P2PK as anyone-can-spend, there is no offline evidence
  at all.
- **The recipient key must be uncompromised**, and the ledger must be complete.
  Dedupe is by the key's own record of `Y = hash_to_curve(secret)`; value spent
  elsewhere, by a stolen key, or before the ledger existed is invisible.
- **One atomic ledger across every device and process holding that key** — swap
  the proof into the ledger as spent *before* granting, survive crashes, and
  replay recovery. Concurrent processes, a restored backup, a reflashed router
  or a second phone with the same key can each re-grant a proof the other already
  consumed. A lost ledger loses the history that made the proof single-use.
- **Credit must be bounded per proof and per period**, because deferred
  redemption concentrates risk: the mint may be insolvent, may reject the later
  swap (keyset final expiry, policy, fee changes), or may never be reached.
  Offline acceptance is therefore a credit decision under stated assumptions,
  not settlement. The mint remains the authority; reconciliation after
  connectivity returns is mandatory, and unresolved proofs must not silently
  become spendable budget for a further hop.

The useful scenario is a mesh whose exits can reach the mint only intermittently
— a censored or flaky WAN — while customers need service now. A customer can buy
proofs pre-locked to the router's key while online, then pay offline; the router
dedupes and grants bounded service, and redeems in batch when the path returns.
That is materially better than refusing all sales, but it is not the same claim
as mint settlement and must be labelled as such in any status or accounting.

**A recipient-locked proof is not portable upstream payment.** The same proof,
already locked to the router's key, cannot simply be forwarded to an exit
locked to a *different* key: the exit cannot sign the witness, and the router's
signature would prove the router's authority rather than the exit's. Cold-start
upstream payment needs proofs pre-locked to the exit's key, or an online swap
into a token the exit can spend, or an explicit protocol for that transfer.
"Only the recipient can spend it, therefore it is certainly unspent" is not a
guarantee under NUT-11 alone; the guarantee exists only inside the assumptions
above, and never at the mint's expense.

## The roadmap

This is **our roadmap**, with collaboration where another project is involved.
No feature implementation or upstream changes are part of this article update.

1. **Specify and test the uplink contract.** Keep the native client as dataplane
   owner; define the neutral local schema and Go/Rust adapters with freshness,
   failure and restart semantics. Add our own path-bound probes and retain
   native diagnostics. Stop-selling enforcement must fail closed on unknown
   delivery; customer notices are an output, not the enforcement mechanism.
2. **Define the purchase seam and recovery.** Wrap the existing buy tool only
   after checking its machine-readable responses and reconciliation support.
   Persist token identity and intent before invoking it. A hard timeout must
   lead to reconciliation, never an assumed failure followed by another spend.
3. **Prototype first-token bootstrap on fips.** Whole/unspent forwarding, no
   swap, split or margin; accepted mint/unit/fees/package bounds; successful
   mint settlement before access; one downstream credit. Test failure,
   double-spend, timeout, crash and replay cases. This is not yet a tested path.
4. **Coordinate default mint overlap and reserve policy.** Inventory the actual
   stakeholders' defaults and acceptance rules, then agree substantial overlap.
   Support optional pre-funding and low-budget alarms without making a funded
   wallet a prerequisite for the intended zero-float bootstrap.
5. **Phone-as-exit feasibility and prototype, with fr34aky.** Investigate serving
   authenticated mesh peers from a phone, including the forwarding model,
   Android privileges, battery and lifecycle limits. Scope a minimal prototype
   collaboratively before promising delivery. This is ours to initiate, not
   something dismissed as “not ours to build”; upstream changes require their
   own agreement. It is separate from transparent keyless hotspot tethering.

The integration gate remains a bench test: router, exit, compatible mint,
first-token purchase, customer traffic through the selected path, and cutoff
when delivery or entitlement fails. No end-to-end result is claimed here.
