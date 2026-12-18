---
title: Notes
description: Notes on selling a network connection between phones, routers and microcontrollers — and on selling a burger — with what is possible, what is not, what is left to build, and who should build it.
status: ""
date: 2026-11-30
---

TollGate lets a network connection be sold for small frequent payments: no
account, no subscription, no identity check. Normally the seller is a router that
runs a captive portal and a firewall. These notes ask what happens when the seller
is a phone, a microcontroller, or a laptop — and what that changes about who can
sell to whom.

The short version: **paying needs nothing installed, and routing does.** Those are
two different products, and most of the confusion in this design comes from
treating them as one.

## Post-quantum cryptography: a visual learning path

Seven beginner lessons plus companions on hashes and signature lifting, twenty diagrams, and experiments tied to the systems we build:

**Research companion: [Signature lifting: can a seed outlive a broken signing key?](pq-signature-lifting.html)** — surviving secrets, recovery limits and open migration research.

**Archive survey: [What the BitDevs Berlin archive actually records about hash attacks](pq-berlin-hash-survey.html)** — all 87 agendas, what improved, and why none of it threatens Bitcoin mining.

**Cashu track:** lessons 5–7 below: the notation decoder, the blind post-quantum signature families, and the two live Cashu drafts kept deliberately separate — **NUT-501** (hybrid blind issuance, Keyset V4) and **PR #504** (a SHRINCS hash-based fallback on the coin's spending condition, not issuance).

**Companion: [Inside a cryptographic hash function](pq-hash-functions.html)** — SHA-256 and SHA-3 internals, security properties, quantum attacks and common traps. Read alongside lesson one.

1. [What are we trying to keep secret?](pq-one-foundations.html) — hashes, MACs, encryption, elliptic curves and quantum attacks.
2. [Signatures from hashes, keys from noisy equations](pq-two-signatures.html) — Lamport, Merkle trees, SLH-DSA, ML-KEM and ML-DSA.
3. [How can a mint sign something it cannot recognize?](pq-three-blind-coins.html) — versioned Cashu constructions, blindness and PQ options.
4. [A learning lab for balloons, TollGate and ESP32](pq-four-projects.html) — proposed experiments, budgets and acceptance criteria.
5. [Cashu cryptography from zero: decoding the notation](pq-cashu-cryptography.html) — groups, scalars, generators, blinding, pairings and field names in reading order.
6. [Blind post-quantum signatures: no subtraction trick](pq-blind-signatures.html) — the commit/sign/prove pattern, concurrency, QROM caveats and four published families.
7. [How blind PQ fits in Cashu: two live drafts](pq-blind-cashu.html) — NUT-501 hybrid issuance versus NUT-504 SHRINCS fallback, code status and what to build.
8. [Measuring NUT-501: proof sizes, desktop timings, and the ESP32-S3](pq-nut501-measurements.html) — what the reference code costs on a laptop and a board, and where it fails to build.

## The notes

### [Getting an NR7101 onto the internet](nr7101-field-guide.html)

A Zyxel NR7101 outdoor CPE, a 9eSIM and an activation code. The measured path from
a bare box to working internet, the four **free** gates that stop you burning a
code, and the traps that cost me real money — including a verification that read
as green on a device carrying no traffic at all.

### [A one-byte bug in rnode-modem-core](reticulum-modem-finding.html)

Addressed to Aljaz. Reports a real defect in `Reticulum-rs` — `CMD_STAT_PHYPRM` is
`0x2C` in the modem core and `0x26` upstream — explains why the existing parity test
could not catch it, describes the shared LoRa/FLRC bridge codec we built alongside it,
and ends with four questions about upstreaming.

### [Trust on a ring, and a restaurant that takes sats](ring-signatures-and-paid-services.html)

The project status note for the ring-signature and ContextVM work: proving you
belong to a trusted set without naming yourself, services that announce
themselves in indexed tags and price from a committed catalog, one real order
paid in sats at a real Berlin restaurant. Says plainly what is a prototype, what
is currently broken, and which six things block a stranger — including four
repositories with no licence and a facilitator console that answers 502.

*No figures. Read this first if you are picking the work up.*

### [Ordering a burger with a ring proof](ordering-with-a-ring-proof.html)

A sats-paid restaurant order end to end: a customer pays a Lightning invoice, the
sats become a card payment at the venue's own checkout, and a linkable ring
signature is meant to prove *one of this pinned set of vendors* asked for it
without saying which. What runs, what the proof actually proves, what did not
work, and the five repositories to build on.

*Four figures. The project overview; read it before the handover.*

### [Handover: sats-paid venue ordering](handover-cvm-orders.html)

The same work written for whoever picks it up next: verified heads and the command
that produced each number, the two invariants that must not be broken, the traps
that cost us days, and the next steps in execution order. Says plainly that the
ring gate is tested but unwired and the refund has no HTTP route.

*No figures. The one to hand to a new maintainer.*


### [Existing ecash first — the architecture for approval](architecture-for-approval.html)

Three diagrams separating first-token payment, optional eHash funding, and collaboration boundaries. What is recommended, what needs agreement, and which earlier claims were wrong.

*Three figures. Review before approving implementation.*

### [The balloon is not the problem (v2)](balloon-red-team-v2.html)

The corrected red team, against `master` at `1b2c01dc`. The mass budget **closes** —
12.9 g light variant with seven grams of margin — while the full 62.2 g build sits
outside the class of anything the community has ever floated. Covers why the gas
line is still the cheapest win, why the PCBA order cannot even be quoted (no
part-number column), why the base station at 0/44 routed blocks every range test,
and why v11 looks lost when nine of its eleven branches are already merged and its
board only needs one FreeRouting pass.

*Three tables. Read this one; the archived note below describes a design that no
longer exists.*

### [The balloon is not the problem — ARCHIVED](balloon-red-team.html)

> **Archived.** This audit was written against a checkout 1,953 commits behind
> `master` and describes a superseded design generation. It is kept public as a
> record of the error, not as advice. The gas finding still stands.

A red team of the pico-balloon programme, asked for by the person building it and
answered honestly. The vehicle is already cheap and the mass is already adequate —
and four months of work has produced excellent documentation and zero flights.
Covers which of the expectations on budget, range, throughput and mass survive
contact with arithmetic (one does), the BOM line that contradicts the ADR that
chose the gas, the supercapacitors that hold 71 seconds of night relay rather than
73 hours, the backhaul that does not exist and therefore the revenue model that
does not either, and a five-step plan that costs about fifty euros and settles
more than the previous four months.

*No figures. Read it before the next board revision, not after.*

### [A one-byte bug in rnode-modem-core](reticulum-modem-finding.html)

Addressed to Aljaz. Reports a real defect in `Reticulum-rs` — `CMD_STAT_PHYPRM` is
`0x2C` in the modem core and `0x26` upstream — explains why the existing parity test
could not catch it, describes the shared LoRa/FLRC bridge codec we built alongside it,
and ends with four questions about upstreaming.


*No figures. Read it if you maintain `Reticulum-rs` or want the codec handover.*

### [Roadmap](roadmap.html)

Everything live, in the order it can actually be done, split into three tracks:
the reseller (ours to ship), the phone as an exit (ours to start, not ours to
finish), and the protocol questions that need both projects. Each row names what
it depends on and what would falsify it — including the four forms a phone exit
could take and why three of them are not shippable.

*One figure. The shortest entry; read it when you want the plan rather than the
argument.*

### [Two sales on one router](two-sales-on-one-router.html)

fr34aky's proposal, read carefully and separated into what shipped and what is
still a design. The router sells the link to its customers and buys the exit over
the mesh; the exit never learns who the customers are. Covers the three
questions that keep coming up — selling an exit versus selling Wi-Fi, why a
phone can buy but not sell, and whether any of it needs the internet — including
where my own earlier notes got those wrong and how 0.7.0 and 0.16.0 overtook them.
It ends with the roadmap: the four small things that are TollGate's, the
phone-as-exit item that is fr34aky's to build, and the one measurement that would
settle all of it.

*Four figures. Start here for the proposal.*

### [Selling Wi-Fi from a phone](selling-wifi-from-a-phone.html)

A phone can't run a captive portal — no nftables, no ARP table, no control over its
own access point. So if a phone is going to sell internet, something else has to be
the valve. This one follows that idea down into the code: the exit daemon admits a
packet only from a source it authenticated, so a customer without a key cannot be
routed through it, and no change to the daemon helps because it has no concept of a
MAC. Android then closes the other route for a different reason entirely. Ends with
eight open questions for the author of the exit daemon.

*Eight figures. The longest note.*

### [The alphabet, settled](alphabet.html)

**A / B / C**, written down once so the notes stop re-defining it. Indexed on how
much the arriving client knows: **A** the client runs fips and finds exits itself,
**B** a phone *is* the exit and another finds it by mDNS, **C** the client knows only
IP and a TollGate carries it. Also says what the letters do *not* distinguish — most
usefully that C splits into a metered product and an open one, which share a
transport and nothing else.

*A reference page rather than an argument. Start here if a letter confuses you.*

### [Same letters, different questions](three-letters.html)

Two people spent a conversation disagreeing while both being entirely consistent.
The reason: the same three letters were indexed on different things — one on whether
the **customer** holds a key, the other on how much the **client** knows about fips.
This note maps the collision, explains why the second framing wins (it stacks into a
build order instead of splitting into a choice), and then covers the change that
actually matters technically: exit adverts now live on a relay that exists **only on
the mesh**, so a customer can find a seller before they have internet.

*Three figures.*

### [Interoperability: who can sell to whom](interoperability.html)

Every pairing of ESP32, phone, router, Ubuntu and a fips exit, with which models
each can speak and what each costs the customer. Wherever the seller owns a kernel,
both A and C are reachable; wherever the seller is a phone, only A is. Includes the
finding that reframed the whole question — **the ESP32 has no fips node at all**, so
every fips-shaped pairing with it is dead, and a fips-only design silently excludes
the cheapest gate being shipped.

*Eight figures: quadrants, capability grids, the device-overlap map, three discovery
channels, and the full pairing matrix.*

### [What still needs to be built](checklist.html)

The whole programme reduced to statuses: what exists and is released, what is design
only, what nobody has started, and which three decisions block everything else.
Includes **TollGate service discovery over Nostr relays as an opt-in feature**, with
the register of what turning it on costs and an acceptance test that proves it works.

*Start here if you are wondering what to do next.*

### [Is fips-exit-pay already a TollGate implementation?](pay-vs-spec.html)

A layer-by-layer comparison against TIP-01 and TIP-02, in both directions. The answer
splits: **yes as a product** — metered network access sold for ecash, published on
Nostr, enforced by dropping packets — and **no as a protocol**, because the two use
different event shapes, different units of sale, and different notions of who the
customer is. It is ahead of TollGate on one thing (continuous payment by Cashu
channel) and behind on another (it cannot serve a keyless customer). Ends with the
four additive spec changes that would make one advert readable by both, and the
finding that the long-standing identity question **does not arise between fips nodes
at all**.

*One figure. The most useful note for deciding what to build.*

### [What we should claim, and what we should leave alone](contributing.html)

The build list sorted by *who can finish each item* rather than by size. Most of it is
not ours: the exit daemon moved three releases in a day, the OpenWrt client is days
away, and rebuilding either would produce a second half-working copy. What is ours is
the part only we can do — a real `fips-exitd` on a bench router to test our own client
against, a measured hardware matrix, and an advert publisher in a repo we can merge.
Ends with four things to do this week that need nobody's permission.

*A short note, and the only one that is mostly a plan.*

### [The balloon is not the problem](balloon-payments.html)

The approved economics — recursive inclusive quotes with optional exits — stated
as a proposal rather than a prototype, with the deployment constraints and the four
commercial questions that remain undecided. Topology is separated from tethering on
purpose: a tether proves nothing about routing.

*One figure. Read it when you want the balloon economics rather than the mesh.*

### [A phone as a mesh exit, explained](phone-exit-demo.html)

Four figures on the experimental app that shares a phone's uplink with an
**authenticated mesh peer** — not a keyless hotspot. States the version confusion
between the two draft PRs, what the forwarder actually does, and that it charges
nobody and has not been verified with remote traffic.

*Four figures. Experimental; read the limits before repeating them.*

### [Reticulum is not an exit](reticulum-is-not-an-exit.html)

A balloon mesh needs somewhere for traffic to leave, and the Reticulum repo looks
like it has one. It does not, and saying so early changed a plan: a store-and-forward
datagram mesh has no opinion about packets that need to reach the public internet.

*No figures. The negative result that saved a rebuild.*

### [One radio bridge, two stacks](shared-radio-bridge.html)

Reticulum-rs already contains the shared modem crate I was about to propose. What it
offers, the FLRC extension questions, relay options, and an approval-gated exit
evaluation.

*Analysis plus plan.*

### [Three things called ehash](three-things-called-ehash.html)

Making both TollGate implementations support "ehash" turned out to mean inventing a
token type twice, because the word names a live mint, a LoRa packet format nobody
calls that, and nothing at all in the Go module.

*Plan. Read this before assuming the word means one thing.*

### [Review for Maxime: settlement reliability and validator trust](review-for-maxime.html)

An independent review of a settlement security programme: where we agree, four
reconciliation questions, and the evidence still missing before deployment. A
response to a document, not a new audit.

*The one review note on the site.*

### [What an HTLC can and cannot buy you](htlc-what-it-buys.html)

NUT-14 gives you a conditional claim on ecash, and it is a good primitive. It does not
give you delivery, and no tag combination makes it do so — because the mint only ever
verifies signatures over `Proof.secret`, never over a receipt you invented. Works
through which half of "atomic payment on delivery" is a payment problem, which half is
not, and why the two-party case cannot be fully fixed: Even–Goldreich–Lempel and
Pagnia–Gärtner, applied to a link that might be LoRa.

*One table. Read this before designing an escrow.*

### [Who holds the key? The three-party case](who-holds-the-key.html)

The two-party version of atomic pay-on-delivery is genuinely impossible, and three
independent reviews said so with the spec open. The three-party version is not — because
the party who funds and the party who spends can be different people. Works the
construction end to end, states the one hole the tags cannot close (the transporter holds
the key before delivery), and locates the real impossibility: FIPS mesh is *"best-effort
delivery. No acknowledgment, no retransmission"* — there is no delivery fact to bind to.

*The follow-up to the HTLC note. Read with it.*

### [Who carries the auction payment?](auction-settlement.html)

The Plebeian Arena auction chain, compared on one question: after the bids are in,
who signs the committed outcome and who carries that signature to the mint? The
elected coordinator validator signs and an external executor submits; main keeps no
settlement record, the first validator-execution PR made the signer replaceable but
also recorded the move, and the record-free branch that replaced it kept the ladder
and dropped the record. Argues for seller-first collection with a bounded fallback,
and treats a replicated recovery package as recovery *data* rather than a mirrored
balance — the mint alone says whether a proof is still unspent. Ends with a
status/owner/evidence checklist rewritten after the branch changed under it.

*Three figures. Read with the HTLC note; the two answer different halves.*

## What is settled, and what is not

| Question | State |
|---|---|
| Can a customer pay with no app? | **Yes** — but not through a phone-hosted portal. A portal is an interception, and a phone cannot be one. A QR on the seller's screen works. |
| Can a phone serve a captive portal? | **No.** Redirecting the first HTTP/DNS request needs the phone to be the default gateway — the path Android forbids. |
| **Can a phone sell at all?** | **Yes, under A** — to customers who also run fips. It cannot host a portal, which is a narrower limit than "cannot sell". |
| Can a phone-owning app meter hotspot customers? | **No**, for any app — Google closed the request as **Infeasible**. Root or a router only. |
| Can `fips2go` be the exit its customers need? | **Not today** — it has no exit role and no forwarding path. But nothing refuses it: `shim/src/exit.rs:329` only stops a client picking its **own** npub as its exit. Missing feature, not a platform wall. |
| Can a keyless customer be routed through a paid exit? | Not through `fips-exitd`. Member addresses are `0xfd‖SHA-256(pubkey)`, so possessing the address *is* possessing the key. |
| Does fips have a relay for keyless clients? | **Yes** — `fips-gateway`, masquerading LAN clients under its own identity. Needs `CAP_NET_ADMIN`, so router only. |
| Can an ESP32 sell? | **Yes** — it is a complete portal gate: AP, captive portal, Cashu, NAPT. It just can never be a fips peer. |
| Is a MAC a usable account key? | **No.** Android 10+ and iOS randomise it per SSID, so a customer arrives with a new identity on every reconnect. |
| Is mining-for-access viable? | **No.** A phone yields ~0.0015 sat/hour; a 1,000-sat pass is ~76 years of hashing. |
| Can a secret be derived from the MAC? | **No.** It is broadcast in cleartext, has 2^24 bits of real entropy, and the gate could spend it. |

## Where to start

- **Want the architecture in one sitting?** *Interoperability*, then *The alphabet*.
- **Want to know why the obvious plan failed?** *Selling Wi-Fi from a phone*.
- **Want to build something?** *What still needs to be built*, and pick a 🟡.
- **Want the argument that took longest?** *Same letters, different questions*.