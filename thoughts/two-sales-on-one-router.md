---
title: "Two sales on one router: reading the fips-exit proposal"
description: "What fr34aky built, what he is proposing, and where the two are different. With the three questions that keep coming up: selling an exit or selling Wi-Fi, why a phone can buy but not sell, and whether any of this needs the internet."
status: "Note · 2026-12-01"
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

## Nothing here needs the internet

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
with. TollGate stops selling while the uplink is not carrying, caps its speeds
to what the path carries, and pays from its own wallet.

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
upstream buyer. The reviewed path did not establish a fips upstream provider. That
half — the router as a *buyer* — is exactly the half nobody has written, which
is why the proposal is a proposal.

So the honest ledger is:

| | built | where |
|---|---|---|
| exit sells packages, advertises, is found | ✅ | fr34aky/fips-exit 0.7.0 |
| a network is carried through a paid exit | ✅ | fips-exit-client, 0.5.0/0.6.0 |
| a phone buys from such an exit | ✅ | fips2go 0.16.0 |
| FIPS purchase handler and bench server | 🟡 | #1266; production settlement not established |
| **TollGate orchestrates a fips exit purchase** | 🟡 | upstream buyer CLI exists; TollGate integration not established |
| TollGate stops selling when the uplink is down | ⬜ | nothing, though `upstream-error-not-connected` exists in the protocol and is never sent |

That row is the whole of Stage 1's remaining work, and it is smaller than the
document implies — but it is not zero, and it is the row that makes the reseller
a reseller.

## What I would build, and what I would refuse

*A recommendation, with its confidence marked. Three independent adversarial
reviews were run: one argued the case **for** absorbing the client into Go, one
argued **for** keeping it behind a process boundary, and one checked the Cashu
mechanics of the bearer-instrument bootstrap. The first two split — and they split
on exactly one question, which is worth reading carefully rather than averaging.
The third changed one of my claims, and that correction is below.*

### What the two opposing reviews actually agreed on

They disagreed about where the client lives, and agreed about nearly everything
that matters:

- **Both** say the dataplane must have one owner, and that two processes
  installing nftables rules and consuming packet marks is the #782 class of bug.
- **Both** say the captive-portal-shaped `upstream_session_manager` seam does not
  fit and must not be bent to fit.
- **Both** say the "stop selling when the uplink is not carrying" switch is the
  highest-value thing to build, and that a subprocess seam gives it nothing to
  hang an error on.
- **Both** treat the buy path as separable from the dataplane.

The one point they split on: **does buying belong in Go too, or is it fine to
shell out to `fips-exit-pay`?**

**The case for absorbing** is atomicity and error space. `buy` as a subprocess is
a second spender against a wallet that has a single-writer lock; if the process
dies mid-flight, TollGate sees a nonzero exit code and a possibly-burned proof
with no compensating path. And an exit code plus stderr prose cannot distinguish
"exit unreachable" from "terms rotated" from "package exhausted" from "token
spent" — which is precisely why `upstream-error-not-connected` has never been
emit-able.

**The case for the boundary** is that absorbing does not merge the kernel objects,
only the processes: the TUN, table 5171 and `inet fips_exit_client` stay separate
and order-sensitive, while `fw4 reload` — the real arbiter — runs outside your
binary either way. It also keeps attacker-influenced input (tunnel traffic, a
status file, config) out of the address space that holds the wallet's flock, and
turns "port every dataplane change from a repo that shipped six releases in a day"
into a pinned `.ipk` version.

**What I take from the split.** They are both right, because they are answering
different questions. The **implementation** should stay with him: a native Go
client today would be a bug-compatible fork of a moving target, and it would put
the wallet in the same address space as parsing the exit operator's network
input. The **interface** should be ours, and it should be shaped now, not later:

> Define the Go `PurchaseClient` interface, implement it over `fips-exit-pay`
> today, and swap the implementation to native the day a versioned wire spec
> exists. Absorb the seam now; absorb the code when it is specified.

That is the one thing both reviews point at from opposite sides, and it costs
almost nothing to do while the protocol is still argv.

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

## The open questions worth answering

The document ends with ten. These are the three that decide whether it ships:

1. **Do both projects agree that TollGate prices the link and fips-exit prices
   the exit?** Everything in Stage 1 rests on that one sentence.
2. **Who owns the uplink contract's format?** fips-exit's status output, or a
   short shared note both TollGate implementations follow.
3. **Do the mints overlap?** The exit's mints and the router's accepted mints
   must share at least one, or nothing can be paid upstream — and a router with
   no internet of its own cannot reach a mint on the internet at all.

That third one is sharper than it looks. It is the same problem as finding an
exit without internet, one layer up, and it has the same shape of answer.

## The chicken-and-egg, and why it is already solved

Bearer transfer solves the router-side mint-connectivity problem. The existing
TollGate-to-TollGate bootstrap is a precedent, not evidence that the fips adapter
has already been implemented or tested.

A router with no internet of its own cannot reach a mint. Its uplink *is* the
exit. So the obvious objection writes itself: how does it pay for the thing that
would let it pay?

**Bearer instruments carry the value across the gap.** Cashu tokens are bearer
proofs, not account credits. A token is a string of bytes: it can be written on a
piece of paper, sent over a link that has no route to any mint, and handed
straight to somebody who *does* have internet. No account, no session, no
reachable server is needed to *hold* or *transfer* one — only to redeem it.

TollGate already does this deliberately. `src/upstream_session_manager/bootstrap.go`
implements issue **#239, "Reseller Bootstrap: Zero-Float Mesh Formation"**, and
its own comment states the problem exactly:

> A freshly configured reseller has no internet, no upstream session and no
> ecash balance. When its first customer pays, the reseller cannot swap the proof
> at the mint (that needs the internet it does not have yet), so the wallet-funded
> payment in `HandleRenewal` can never succeed.

The answer there is not a cleverer wallet. It is to **forward the customer's whole
first proof upstream, unspent** — no swap, no split, no margin on the first
transaction. The upstream redeems it at the mint, because the upstream *can*
reach the mint. The reseller's STA is then authorised, and the remainder of that
session becomes prepaid float for later customers.

![The chicken and egg, and the bearer instrument that cuts it](assets/bearer-bootstrap.svg)

Two consequences for the fips case, and they are the useful part:

- **A router can pay a fips exit with a token it already holds.** It does not
  need a mint reachable from its own uplink. `fips-exit-pay buy … --token-file -`
  takes a token on stdin, which is precisely the shape of "here is a bearer
  instrument I was carrying".
- **The token has to come from somewhere reachable.** Either an operator loads
  it by hand, or a customer's payment supplies it — which is the #239 pattern.
  What must not happen is pretending the router can mint credit it cannot
  redeem.

This also settles what "the router's wallet" means in Stage 2. It is not a
balance it can top up at will; it is a stock of bearer instruments, and how much
of it exists is a fact about what was handed over, not a number a server will
tell you on demand.

### The mechanics, checked against NUT-00 to NUT-07

The claim above is a protocol fact, not a hope, but the split matters and I had
it slightly wrong.

**A proof is verified offline.** A Cashu proof is `(amount, id, secret, C)`, and
validity is `k·hash_to_curve(secret) == C` against the mint's public key for that
keyset. That check needs **cached keys, not the mint.** The payer needs no
connectivity at all. So does a receiver who only wants to know "is this a real
signature" — which is necessary and *not sufficient*.

**Redemption needs the mint, and only the exit can do it.** A NUT-03 swap spends
the router's proofs and returns fresh ones. That is the only operation that
moves value. The exit has internet by definition — an exit without one is a
relay, not an exit — so this is fine. But it means the exit must **refuse to sell
when its own mint is unreachable**, rather than grant on an offline validity
check. A verifier that answers "the signature is good" is not the same as one
that answers "I was paid".

**Double-spend is the receiver's race to lose, and the fix is ordering.** The
mint marks a secret spent on first redemption; a second attempt fails. So
*checkstate-then-grant* is a TOCTOU window in which two receivers can both see
`UNSPENT` and only one swap wins. The rule is **redeem-then-grant**: one atomic
swap consumes the proofs and produces the exit's own outputs, and the grant
happens only after that returns. The loser accepts the loss — bounded per token,
and bounded in aggregate only by the exit declining to sell to a repeat
defaulter, which is reputation, not protocol. The exit must also persist the swap
*intent* before submitting it, or a crash mid-swap leaves it unable to tell
"spent and unredeemed" from "never spent" and it double-grants on retry.

**Keyset rotation is milder than it looks.** NUT-02 says proofs from retired
keysets are still accepted as *inputs*; only outputs must be active. Tokens
survive rotation and swap forward on first use, and there is no protocol TTL. The
real risks are a mint that *deletes* a retired keyset (retention is mint policy,
not protocol), mint insolvency, and a unit mismatch. The honest operational rule
is "treat ecash as expiring": swap the balance forward whenever connectivity
exists, and do not let value sit idle for months.

**Exact amounts are possible.** Any sum is representable, so the common
assumption that you must overpay is wrong. Two frictions, both small: input fees
(`input_fee_ppk`) mean paying 1000 sats as six small proofs costs more than as
one large one, so hold few large proofs; and change can be returned offline by
sending pre-computed blind outputs *with* the token — at the cost of the router
being unable to check whether the exit double-spends that change.

The failure mode to name, because it is silent: **a token spent at a mint by
somebody else leaves no trace on the router.** Require mint redemption before
crediting service; do not describe accepting unverified value as an alternative.
An under-funded router may still answer on the mesh while carrying no internet
traffic, so report its depleted reserve and stop ordinary sales.

An intermediate router without mint connectivity must not independently credit
an unverified token. It may forward a proof without redeeming it, with durable
handoff and recovery semantics; that is not proof that arbitrary multi-hop
settlement already works. The mint remains the token authority. Customer-path
measurement separately establishes whether the purchased service is delivered.


## The four decisions, now that they are decided

These were open questions. Four are answered, and the answers change what to
build — so they are recorded here rather than left in a mailbox.

![Four decisions and what each one settles](assets/four-decisions.svg)

**1 · Working agreement: TollGate prices the link, fips-exit prices the exit.**
This matches fr34aky’s proposal and the operator’s stated understanding; it is
not a claim of a separately ratified cross-project standard. That is the sentence Stage 1 rests on, and it is now a decision rather
than a hope. It also means neither side should grow a second money system "just
in case" — the boundary is the agreement.

**2 · The uplink contract needs common ground, not one project's output.** The
question was whose format wins. The answer is neither: a format that only one
implementation emits is a dependency, and the router is supposed to be
self-contained. Three options exist, and they are on their own figure below
because the trade-offs are the interesting part.

**3 · The default mints must overlap, and that is a shipping constraint.**
Today: TollGate's factory set is `mint.coinos.io` and `mint.minibits.cash/Bitcoin`
(`config_manager/config_manager_config.go`). A fips exit picks its mints by
operator choice and *advertises* them — but its own documentation says a client
**never adopts a mint from an advert**. An operator can configure an accepted intersection at runtime; adverts alone
must not silently expand trust. Shared defaults are the desired interoperability
baseline, not a prerequisite for every possible trade.

Two consequences worth stating plainly:

- The default sets are a **contract between implementations**, not a local
  preference. Changing one silently breaks interop with everyone who did not
  change — the same failure mode as a pin declared in two places.
- An offline router needs locally held, unspent proofs from a mint the exit
  accepts. It does **not** need mint connectivity before buying. The receiving
  exit must reach the mint to redeem them. Pre-stock suitable denominations: an
  offline wallet cannot assume it can swap or obtain change.

**4 · Bootstrap with the first proof, the way #239 already does it — verified at
the mint, always.** Confirmed as the way the fips interaction should work too:
the customer's first proof goes upstream whole and unspent, no swap, no split, no
margin, and the upstream redeems it because the upstream can reach the mint.

With one rule attached, and it is not negotiable: **verify at the authority.**
The receiving exit redeems the proofs at their mint before crediting access.
Merely checking that a proof is currently unspent is not atomic redemption. The
offline router must not also redeem the proofs it forwards: that would spend them
before the exit can receive them. It journals the handoff, reconciles ambiguous
responses rather than paying twice, and independently tests delivered service.
The mint is authoritative for token spending, not for whether packets reached
the internet.

## Contract proposals versus health-policy options

The supplied draft proposes two format-ownership choices: extend fips-exit’s own
status output, or write a short shared contract for both TollGate implementations.
Its external-enforcer socket is a separate, optional exit-side integration—not an
already agreed uplink-status standard. The existing tunnel wire contract is also
not an uplink-health contract.

**Our proposed common ground:** a versioned local adapter contract with exit
identity, observed timestamp, freshness limit, measurement path, capabilities,
local probe results, and separately labelled provider-reported allowance and
expiry. Keep payment commands separate from status, with durable request IDs and
explicit ambiguous-outcome recovery. A fips CLI adapter and other uplink adapters
can implement it without inventing MAC identities. This is a proposal for
discussion, not an accepted specification or completed implementation.

The A/B/C diagram below compares **health evidence policies**, not three existing
protocol proposals. Consultant review is still pending.

## Health evidence options

![Three options for the uplink contract, and where each one puts the dependency](assets/uplink-contract.svg)

**Option A — read `fips-exit-client`'s status.** The client already writes
`/run/fips-exit-client/status` every few seconds: which exit, bytes each way,
names asked, what was dropped and why. Zero new code on their side, and it
answers "why" better than any probe can.

*Cost:* the router depends on another program's file format, and on that program
being installed and running. A router with no exit configured gets nothing.

**Option B — probe our own reachability.** The router fetches a known URL with a
short timeout, expects specific content, and counts the bytes that actually
moved. No dependency on anyone's report, and it works with no fips client at all.

*Cost:* it measures *whether*, not *how much is left* — and it costs traffic on
the very uplink it is testing.

**Option C — local probes plus optional provider diagnostics.** Let local
measurements govern sales eligibility. Provider status adds context but cannot
overrule failed or stale customer-path tests. This reduces reliance on upstream
claims; it does not make selective interference impossible.

The recommendation is **C**, and the ordering matters: the probe decides, the
status file explains. If the status file is the decision, then an upstream that
misreports keeps the gate selling — which is precisely the thing we said we
would not do. If the probe is the decision, a lying upstream gets caught by
measurement, and the status file is a convenience that can be missing.

Compare local and exit byte counters as a diagnostic, not proof of honesty.
Headers, direction, retransmissions, sampling windows and restart epochs must
match before a discrepancy means anything. Probe success is also bounded evidence:
a selective upstream could favour probe destinations. Use several independent
HTTPS endpoints through the **customer forwarding path**, not the router’s
management WAN; validate responses, test DNS and useful payloads, and expire stale
results. Use hysteresis, bounded probe traffic and outage accounting. Stop new
sales and paid-service advertising on failure, while retaining local status and
bootstrap access. Existing customer credit must not disappear during an outage.

*Read the proposal itself for Part 2, which is where the file:line references
live. This note is an attempt to make Part 1 legible, not a substitute for it.*

## The roadmap

Nothing below is committed to a date, and the order is by dependency rather than
by appeal. The first four items are TollGate's and are small; the fifth is
someone else's and we should not build it.

**1 · A "stop selling" switch in Go — the highest value per line in the design.**
Read `/run/fips-exit-client/status`; when the uplink is not carrying, refuse to
take money, and emit the event the protocol already defines: a kind 21023 with
`["code", "upstream-error-not-connected"]`. The Go implementation defines that
code and has never sent it. This removes the worst failure mode in the whole
design — charging a customer for an uplink that is not carrying — and it is
testable against a fake status file in a plain `go test`.

**2 · A `PurchaseClient` interface, implemented over `fips-exit-pay`.**
The seam, not the code. `Find`, `Terms`, `Buy(token)`, `Package` — four methods,
with the current implementation shelling out and parsing only documented
machine-readable output. This is what both reviews converge on: it makes the buy
path typed and testable now, and makes a native implementation a drop-in later if
a versioned wire spec ever exists. It must carry a hard deadline and a
process-group kill, because a hung CLI would otherwise block the captive portal.

**3 · Buy the package with a bearer instrument from the wallet.**
`fips-exit-pay buy <npub> <package> --token-file -` already does the work; the
token comes from TollGate's wallet, or on a cold start from the customer's own
first proof as [#239](https://github.com/OpenTollGate/tollgate-module-basic-go)
already does upstream. Do not reimplement Cashu buying in Go: that would mean a
second copy of the derivation-counter discipline, swap rules and reconciliation —
the exact body of rules this repo spent several incidents learning.

**4 · The pre-funding runbook, and the alarm that goes with it.**
An operator installs a router at a site with no uplink. Before it goes offline, it
must hold ecash from a mint the exit accepts, sized to several weeks of expected
spend, in few large proofs. Then it must *say* when that stock runs low — over
the mesh, because there is no other channel — and refuse to sell below one
package. Under-funding is not a crash: the router keeps answering and carries
nothing, which is the failure mode most likely to be mistaken for "working".

**5 · A phone as a fips exit — real, and not ours to build.**
A mesh peer arriving at a phone over fips has its own key-derived address; it
authenticates as a peer, and a phone can serve it. That needs an exit role and a
forwarding path in the app, neither of which exists today, and the platform does
not forbid it — only the *keyless tethering* variant is closed, and that is a
different problem. It is fr34aky's product decision and his codebase. We should
say the path is open, and not pretend to build it.

**What stays off the roadmap.** Absorbing `fips-exit-client`'s dataplane. Growing
a provider behind `upstream_session_manager`. A TollGate money system on the
exit. Multi-hop resale on a bearer rail — a middle router with no uplink cannot
redeem, so it cannot settle, and making the upstream redeem for it would put
settlement authority in the hands of the party that also confirms the claim.

**The measurement that would change all of it** is still undone: one router, one
exit on its LAN, one paid package, one customer whose traffic actually goes
through. Two hours of work. Every paragraph above is reading until that runs.
