---
title: Notes
description: Fifteen notes on selling a network connection between phones, routers and microcontrollers — what is possible, what is not, what is left to build, and who should build it.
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

## The notes

### [Reticulum is not an exit](reticulum-is-not-an-exit.html)

A balloon relay needs somewhere for traffic to leave the mesh. The Reticulum repo
looks like it has one; it does not, and that is a property of Reticulum rather than a
gap in the port. What the whole tree calls a *gateway* is an announce-forwarding mode,
not a default route. The exit that already exists on the stack the balloon actually
carries is `fips-exit` — with a per-identity allow-list, a Nostr advert, a Cashu
payment model and a threat model that refuses forged LAN-source replies. Ends with
what a base station is, and what is still unmeasured about a balloon pass.

*Read this before writing any exit code.*

### [One radio bridge, two stacks](shared-radio-bridge.html)

The shared library I was about to propose already exists: `rnode-modem-core` in
Aljaz's tree is the RNode KISS device half, radio-agnostic and tested against a real
host stack in CI without hardware. The whole interop problem is one struct — its
`RadioParams` has no bitrate field, so FLRC is unrepresentable — and the fix is a
vendor opcode range in the same framing. Also one real bug worth a standalone PR: the
airtime ledger is LoRa symbol maths, so an FLRC transmitter using it believes it is
duty-cycle compliant.

Also answers what it takes to put fr34aky's `fips-exit` on a base station: the exit
itself needs nothing new, the blocker is that a raw packet pipe cannot be a relay
because the ACK model is point-to-point, and the duty-cycle arithmetic — 810 B/s on
EU 868.1, 8.1 kB/s on 869.525 — decides whether it is a link or a text channel.

The money question has an answer that is better than "pick one owner": each hop bills the
next. The exit sells gateway access, the balloon sells transport to the exit, and the
client pays each hop it uses. Includes the Part A / Part B roadmap and the transit
contract it has to settle.

### [Review for Maxime: settlement reliability and validator trust](review-for-maxime.html)

A review of the Settlement Security Programme: agreement on execution, four
reconciliation questions, and the evidence still needed before deployment.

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