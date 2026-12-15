---
title: Balloon transport and recursive payments
description: "Inclusive neighbor quotes, optional exits, deployment constraints, byte-metered billing and remaining commercial questions."
status: "Implementation authorized; billing policy partly decided · 2026-12-15"
date: 2026-12-04
---

# Balloon transport and recursive payments

Implementation was authorized on 2026-12-04; the approved economics are recursive inclusive quotes.
Authorization is not evidence of live payments or radio readiness.
Radio collaboration is covered separately in [One radio bridge, two stacks](shared-radio-bridge.html).

## Topology is not tethering

Tethering is a physical deployment choice, separate from logical topology:
**direct radio** joins endpoints; **radio-relayed** adds forwarding hops;
**mesh-only** reaches mesh peers without an internet exit. Either direct or relayed
paths may optionally reach an exit. A tether does not prove any routing capability.

<figure>
<img src="assets/balloon-topologies.svg" alt="Direct: ground endpoint to ground exit to internet. Relayed: ground endpoint through balloons to ground exit to internet. Mesh-only: endpoint through balloons to endpoint, without an exit." width="360" height="1050" style="width:360px;max-width:100%;height:auto">
<figcaption>Direct and radio-relayed internet paths are shown with a ground exit; mesh-only traffic ends at a mesh peer and has no exit fee. Arrows describe logical paths, not radio feasibility. Tethering is an independent physical choice.</figcaption>
</figure>

<figure class="wide-scroll">
<img src="assets/balloon-companion-vs-standalone.svg" alt="Left: Linux host runs fips-exit, wallet, seed, nftables and routing while the ESP32 is bridge firmware with no keys and the LR2021 moves packets. Right: a standalone ESP32-only exit, drawn as a dashed unverified port, would need the daemon, wallet, firewall and acceptance all inside the payload." width="920" height="500" style="width:920px;max-width:100%;height:auto">
<figcaption>Moving the exit onto a balloon is not a firmware port; the bridge moves frames, it does not terminate, route or settle. The standalone ESP32 exit on the right is an unverified port, not a supported configuration.</figcaption>
</figure>

## Getting `fips-exit` onto a base station

The question that follows from [Reticulum is not an exit](reticulum-is-not-an-exit.html):
what would it actually take to put fr34aky's exit on a balloon base station, so the
balloon mesh is a path to the public internet.

The answer splits cleanly in two, and only one of them is about the exit at all.

### What the exit needs — it is all ordinary

From `fips-exit/docs/how-it-works.md`, an exit is a Linux host with:

- **a fips node with its TUN**, and **an uplink to the internet**;
- **`fips-exitd`** — raw sockets for next-header 4 and 41 on the mesh side, one TUN
  (`fipsexit0`) on the other. It admits a packet only from a listed client **and**
  only when the inner source is that client's own address, then routes the reply back
  to whoever the destination belongs to. No entry in the list, no traffic.
- **`fips-exit`** — the script: client list, routes to the TUN, NAT masquerade for
  both families, and an nftables table that lets clients reach the internet only —
  not the host, not its other networks, not each other — plus a TCP MSS clamp;
- Python 3, iproute2, nftables.

None of that cares what the mesh is made of. FIPS has a transport abstraction; whether
the far side arrives over UDP, Tor, or an LR2021 bridge is invisible to the daemon.
Integration still requires end-to-end testing; transport abstraction is not proof.

Two constraints from the exit's own documentation that do bite:

- **Check uplink address overlap and routing.** Use of `100.64.0.0/10` for client
  addresses can conflict with some CGNAT uplinks. CGNAT is not a blanket prohibition:
  verify actual routes, NAT behavior and return traffic for the chosen deployment.

- **The exit operator takes the abuse reports.** It is a public egress; the ISP
  letter arrives at the base station. fips-exit meters and sells packages, but it
  does not make anyone responsible for what a client sends.

### What the mesh needs — verify the transport independently

Two layers are involved and they are not the same thing. The **radio bridge** (the
ESP32/RP2040 next to the LR2021) configures the radio and moves individual packets:
transmit, receive, report status. It does not parse FIPS and holds no keys. The
**host-side link transport** does the rest — fragmenting a FIPS frame into radio-sized
packets, reassembling, acknowledging, retrying and suppressing duplicates. Radio packet
size and FIPS frame size are different things, and that layer is the adapter between
them.

That split matters for cost accounting: the bridge's work is radio airtime, the link
layer's work is retransmission, and neither is "gateway access". See
[One radio bridge, two stacks](shared-radio-bridge.html) for what the bridge does and
does not do.

A Linux host running FIPS and the exit, with an ESP32 radio companion, is not a
standalone ESP32 exit. The latter requires a separate port of networking, payment,
persistence and resource management; this note establishes neither feasibility nor impossibility.

The advertised `mtu: 1400`, `radio_payload: 255` and exit's 1280-byte inner packets
do not prove absence of fragmentation. Check encapsulation overhead, negotiated
MTUs, IPv4/IPv6 paths, MSS behavior and reassembly under loss end to end.

The LR2021 link has endpoint IDs and ACK/reassembly state. A transparent repeater
is not inherently impossible: bidirectional forwarding may carry ACKs unchanged.
Timing, duplicate suppression, loops, half-duplex scheduling and link budgets need
testing. Terminating two links is another design, not a proven prerequisite.



Three candidates; costs and feasibility remain unverified:

| | What the balloon runs | Cost |
|---|---|---|
| **R1** | two `lr2021` link instances, forwarding FIPS frames between them | the host link logic ported to the S3 (no_std Rust); bridge stays dumb |
| **R2** | a full FIPS node — spanning tree, TreeAnnounce, 10 s heartbeats, 2 min rekey | heavy; FIPS's control plane is sized for IP links and lists radio as a *future* direction |
| **R3** | transparent radio repeater | unverified; test bidirectional data/ACK timing, duplicates and loop prevention |

R1 is a candidate, not an approved choice. A new shared bridge crate is not a
prerequisite for evaluating an exit over an existing direct radio link.



### And then the number that decides whether it is usable

Illustrative rate-times-duty arithmetic is not measured goodput or legal advice:
650 kbps × 1% / 8 = 812.5 B/s; × 10% / 8 = 8,125 B/s, before all overhead.
These assumed duty fractions do not establish that a specific FLRC waveform is
permitted on either band. No US DTS eligibility or 50% utilization is established.
Verify jurisdiction, occupied bandwidth, power, channel access and airtime rules,
then measure bidirectional application goodput including ACKs and retransmissions.



## Recursive inclusive quotes

<figure>
<img src="assets/balloon-inclusive-costs.svg" alt="Illustrative own costs A 2, B 3, C 1 give inclusive quotes C 1, B 4, A 6. User pays A 6; A pays B 4; B pays C 1. User total is 6, not 11." width="360" height="850" style="width:360px;max-width:100%;height:auto">
<figcaption>Illustrative transport-only units: own costs A=2, B=3, C=1 compose into quotes C=1, B=4, A=6. Neighbor payments redistribute the user's 6; they are not an 11-unit user bill. A terminal gateway charge applies only if that gateway is used and is not priced in this example. Mesh-only paths have no exit fee.</figcaption>
</figure>

<figure class="wide-scroll">
<img src="assets/balloon-quote-payment-flow.svg" alt="C, B, A and the client stacked top to bottom. Quote arrows point down from C to the client, growing 1, 4, 6; payment arrows point up from the client to A to B to C. A side panel shows frozen quote, explicit acceptance and fresh consent for changed terms, with still-open items listed below." width="1020" height="560" style="width:1020px;max-width:100%;height:auto">
<figcaption>Quotes flow down the drawing and grow on the way: C quotes 1, B quotes 4, A quotes 6. The client then pays A 6 once, and payments flow back up — A pays B 4, B pays C 1. Consent for the exact frozen quote precedes any debit. Expiry, repricing, delivery accounting and risk limits remain open.</figcaption>
</figure>


The user-approved economic model is **recursive inclusive quotes**. Each seller
quotes its own cost plus the downstream quote; settlement is between neighbors.
With own costs A=2, B=3, C=1, C quotes 1, B quotes 4, A quotes 6: the user pays
A 6, A pays B 4, and B pays C 1. This is one inclusive retail quote, not a demand
that the user separately discover and pay every hop. Legitimate separate payments
use separate funds/proofs; they are not double-spending the same ecash proof.

An exit fee applies only when an exit is used. **Mesh-only paths have no exit fee**;
transport may still be priced. Advertisements must distinguish transport from egress.



It also means TollGate is not displaced by `fips-exit-payd`. `fips-exit` is the *last*
hop, selling gateway access. The balloon is a *middle* hop selling transport. Different
products, same shape, and ADR-001 already decided the balloon runs the TollGate business
logic over the radio rather than a captive portal.

### What each end actually needs

Two roles that must not be confused, because they have different hardware constraints:

| | The exit (base station) | The balloon |
|---|---|---|
| Role | wallet + access control | seller of transport |
| Software | `fips-exit-payd` (mint self-test, wallet, HTTP 5170) | protocol-level payment over the radio |
| Constraint | current daemon targets Linux | ESP32 resources and persistence need measurement, not blanket exclusions |
| Hardware | Linux host plus optional ESP32 radio companion | standalone ESP32 service is a separate port |

ESP32 can run wallet logic and web servers; feasibility depends on implementation,
RAM, flash, networking and power budgets. ADR-001's `nucula` wallet and no-HTTP scope
are design choices, not hardware impossibilities. Do not equate accepting ecash
with avoiding wallet responsibilities. Persistence and recovery need tests.



### The hard parts, stated plainly

- **The unit of sale is bytes.** [ADR-157](https://github.com/felixfelix-bot/balloon-fresh/blob/839129f0dcb65d49e2554894580f00cb7ac037be/docs/adr/157-byte-metered-billing.md)
  adopts TIP-01 `metric = "bytes"` and `step_size`; retransmissions are billed per
  crossing, without content deduplication. Prices, failed-delivery remedies and
  pass-end behavior still need policy.
- **Settlement risk is undecided.** Recursive quotes do not specify credit windows,
  prefunding, atomicity or loss limits. Neighbor payments are legitimate separate
  payments; reusing the same proof at multiple recipients would be double-spending.

- **Recovery needs an explicit policy.** Durable-before-grant is a recommendation,
  not an approved mechanism. Specify bounded losses and refunds across power failure.
- **Channels are a draft and the two ends must agree on the revision.** A balloon and an
  exit that computed channels by different revisions open nothing, and the client is told
  which revision this exit has. That is tolerable for one exit; it is a support problem
  across a fleet.
- **Advertisements must expose scope.** Inclusive transport-plus-exit quotes are
  valid, but mesh-only transport must not be presented as internet egress.

### Commercial decisions and remaining questions

1. **Billable unit — decided:** bytes with TIP-01 `metric`/`step_size`; each
   crossing is billed, including retransmissions. Failed-delivery remedies remain open.
2. **Quote scope/expiry:** ADR-157 records offline quote identity bound to destination,
   direction, total and expiry, explicit acceptance before debit, and fresh consent
   for changed terms. This is host-side mechanism evidence, not live settlement.
3. **Payment risk:** who extends credit, for what windows and loss limits, versus
   what atomicity guarantees?
4. **Reverse-direction traffic/ACK pricing:** who pays, what is included and what
   allowance or separate meter applies?

ADR-157 settles the byte unit and per-crossing retransmission billing. P3 credit
windows/loss limits and P4 reverse-direction/ACK payer policy remain undecided,
as do failed-delivery remedies. A crossed-but-dropped frame is billed under D3;
whether it needs a refund path remains open.

## Source evidence: historical comparison and current billing decision

The historical read-only source comparison dated 2026-12-04 found no automatic recursive
`own cost + downstream quote` implementation. Its reproducible pins and paths are:

- `tollgate-rs` at `5b5e045c09a6d7e710b6412c9a34581834db5dd0`:
  `crates/tollgate-net/src/pricing.rs:29–46,105–140` is a local tariff;
  `merchant.rs:407–423` and `wallet.rs:703–718` still fund shortfalls with free
  upstream vouchers. A separate purchase primitive is not recursive acquisition policy.
- `tollgate-fleet` at `4cbd41953bec8216f0e07bb3d3ca0af7c7339cab`:
  `nixos/network.nix:126–136` permits client forwarding to/from WAN, not arbitrary mesh targets.
- `tollgate-suite-wrt` at `9ac89549fa7f4f365bc8be43be1b2f8999b2049c`:
  the comparison identifies Internet-exit policy, not mesh-destination service.

These are inspection findings, not executed radio or payment tests. Source repositories
are [Rust](https://gitworkshop.dev/npub1hw6amg8p24ne08c9gdq8hhpqx0t0pwanpae9z25crn7m9uy7yarse465gr/relay.ngit.dev/tollgate-rs),
[fleet](https://gitworkshop.dev/npub1hw6amg8p24ne08c9gdq8hhpqx0t0pwanpae9z25crn7m9uy7yarse465gr/relay.ngit.dev/tollgate-fleet)
and [suite](https://gitworkshop.dev/npub1hw6amg8p24ne08c9gdq8hhpqx0t0pwanpae9z25crn7m9uy7yarse465gr/relay.ngit.dev/tollgate-suite-wrt).

## Authorized implementation and pending payment/spec roadmap

Implementation was **authorized on 2026-12-04**. ADR-157 is accepted on the
remote default branch (verified 2026-12-15). Its offline experiment record does
not prove real payments, radio hardware integration or deployment readiness.
A1/A2 board-port work and crate publication remain deferred; C++ firmware stays.

- [x] **Choose bytes and per-crossing retransmission billing** using TIP-01
      `metric`/`step_size` (ADR-157). Prices and failed-delivery remedies remain open.
- [ ] **Verify quote scope, expiry and repricing consent in integration**; ADR-157
      records offline acceptance and fresh-consent mechanisms, not live payment proof.
- [ ] **Decide payment risk, credit windows and loss limits versus atomicity**;
      done when interrupted-hop examples state who can lose how much. **Undecided.**
- [ ] **Decide reverse-direction traffic and ACK pricing**; done when request/reply
      examples identify every payer without accidental duplicate charges. **Undecided.**
- [ ] Audit existing OpenTollGate/tollgate specs and open PRs for these provisions;
      only missing coverage should become focused spec PRs. This separate authorized
      research/spec work is not performed by this blog correction; implementation approval
      does not settle the remaining policy questions.
- [ ] Choose direct, radio-relayed or mesh-only topology independently of tethering;
      verify routing, CGNAT overlap, MTU/fragmentation, uplink terms and abuse responsibility.
- [ ] Within the authorized scope, test Linux plus ESP32 companion separately
      from any standalone ESP32 port; prove delivery, reboot recovery and bounded loss.
- [ ] Verify band legality separately from measured goodput; no arithmetic is a legal result.
- [ ] Embed all four planned illustrations inline and verify rendered HTML/mobile.
      All four are now embedded and the built HTML references each asset (checked by
      `site/check_assets.py`); desktop/mobile visual verification is still outstanding.




