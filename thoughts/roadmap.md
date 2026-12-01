---
title: "Roadmap: what to build, in what order, and what would stop it"
description: "Every live item in one place — the TollGate side we own, the fips-exit side we consume, and the phone-as-exit work that is ours to start but nobody has designed. Each entry says what it depends on and what would falsify it."
status: "Roadmap · 2026-12-01"
date: 2026-12-01
---

# Roadmap

Three tracks, and they are deliberately not ordered into one list: two of them
are ours to ship, and the third is ours to *start* and somebody else's to
finish. Mixing them produces a plan that looks parallel and is not.

![Three tracks, and where each one is blocked](assets/roadmap.svg)

## Track 1 — the reseller (ours, and the shortest path to a working product)

The router buys a fips exit's access and sells it to its own customers. This is
the track with a shipped uplink underneath it and nothing on top.

| # | Item | Depends on | Falsified by |
|---|---|---|---|
| 1.1 | Read `/run/fips-exit-client/status` as an uplink-health input | nothing — the file exists and is written every few seconds | the file's format is not stable across releases; check at 0.8 |
| 1.2 | Emit the TIP-01 kind-21023 notice with `code: upstream-error-not-connected` | 1.1 | the notice is not what clients actually read (`merchant.go` builds the advertisement; check what a client subscribes to) |
| 1.3 | **Stop selling while the uplink is not carrying** | 1.1, 1.2 | a paying customer is left holding time they cannot use — this is the row that must not fail |
| 1.4 | Buy a package by hand: `fips-exit-pay buy … --token-file -` with a token from the wallet | a bearer instrument to spend | the token path needs a mint the router can reach |
| 1.5 | Cold start: forward a customer's first proof upstream, `#239`-style | 1.4 | the exit does not accept a proof it did not issue |
| 1.6 | Bench: real exit on the LAN, real router, mDNS → purchase → carrying → cutoff | 1.4 | anything in 1.1–1.4 turns out to be wrong on hardware, which is the usual outcome |
| 1.7 | Automate the top-up | 1.3, 1.6, and a decision about mid-session uplink death | — |

**The one rule that governs this track:** no customer is ever charged for an
uplink that is not carrying. Everything above is in service of that sentence.

## Track 2 — the phone as an exit (ours to start, not ours to finish)

This is the item worth being precise about, because "a phone can sell" and "a
phone cannot sell" have both been said and only one of them is true.

**What is true:** a mesh peer connecting to a phone-exit arrives over fips with
its own key-derived address. It authenticates as a real peer. Nothing in the
exit's admission model excludes it. A phone *can* serve that peer.

**What is also true, and is the reason this is not shipped:** the exit that
exists is a Docker container, and the phone selects it as a route rather than
running it. Porting it means carrying, per `exit-node/README.md`:

- a network namespace of its own — explicitly not `network_mode: host`;
- **one `ip6tnl` tunnel per admitted client**, and the `ip6_tunnel` module;
- a forward firewall admitting only each tunnel's own client's inner address;
- a mesh-side default-deny on `fips0`;
- five capabilities and `no-new-privileges`.

An app can do some of that and not the rest. `VpnService` can own a tunnel for
*its own* traffic; it is not a routing table, and an unprivileged app has no
per-client firewall. So the realistic forms are:

| Form | Viable? | Note |
|---|---|---|
| Port the netns exit into the app | ❌ on stock Android | needs namespace + iptables control an app does not have |
| Run the exit in Termux / rooted environment | ✅ but not shippable | same reason the rooted tethering hacks are not a product |
| One tunnel per client inside `VpnService`, firewall emulated in userspace | 🟡 unknown | the interesting design; nobody has costed it |
| Phone sells to exactly **one** mesh peer (its own tether) | 🟡 likely easiest | avoids the N-tunnel problem entirely; still needs a forward path |

| # | Item | Depends on | Falsified by |
|---|---|---|---|
| 2.1 | Ask whether he wants it, with the four forms above and the tunnel count named | nothing | he says the phone is a buyer by design, which would end the track honestly |
| 2.2 | Cost the single-peer form: one client, one tunnel, one allowance | 2.1 | `VpnService` cannot forward to a peer at all, which would make it ❌ |
| 2.3 | Prototype on a rooted device or Termux as a feasibility probe, explicitly not a product | 2.2 | the probe works but cannot be un-rooted |
| 2.4 | Only if 2.2 and 2.3 are green: propose a design to fips2go | 2.3 | — |

**Do not start at 2.3.** A prototype that works on a rooted phone and cannot be
shipped is the most expensive kind of progress, because it looks like a product.

## Track 3 — the protocol questions (not code, and not ours alone)

| # | Question | Who answers |
|---|---|---|
| 3.1 | Does TollGate price the link and fips-exit the exit? | both projects |
| 3.2 | Who owns the uplink-contract format — his status output, or a shared note? | both |
| 3.3 | Mints: the exit's and the router's must overlap. What is the common set? | both |
| 3.4 | Does an exit permit resale, and who answers for the customer's traffic? | his call |
| 3.5 | Two revisions of the Cashu Spilman channel draft — converge? | both |
| 3.6 | IPv6 end to end through the exit | measurement |

## What is not on this roadmap

- **Absorbing `fips-exit-client` into Go.** Two owners of one dataplane on a
  firmware that wipes runtime rules is a bug class, not a refactor.
- **A second money system at the exit.** His own document argues it down.
- **TollGate buying from a fips exit through the portal-shaped
  `upstream_session_manager` seam.** No MAC, no BSSID, no gateway IP.
- **Keyless tethering customers on Android.** Google closed it as Infeasible;
  it is not a scheduling question.

## The order, if only three things happen

1. **1.3** — stop selling when the uplink is down. It is the safety property and
   it is ours alone.
2. **1.6** — the bench run. Nothing else converts an argument into evidence.
3. **2.1** — one question, asked once, with the tunnel count attached. It costs
   a message and it decides whether Track 2 is real.

Everything else waits on one of those three.
