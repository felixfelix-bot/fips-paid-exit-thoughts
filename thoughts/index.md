---
title: Notes
description: What a phone can and cannot sell, what the FIPS exit daemon will actually admit, and where the platform — not the protocol — decides the answer.
status: ""
date: 2026-11-29
---

TollGate lets a network connection be sold for small frequent payments: no
account, no subscription, no identity check. Normally the seller is a router that
runs a captive portal and a firewall. This asks what happens when the seller is a
phone, which can run neither.

The short version: **paying needs nothing installed, and routing does.** Those are
two different products, and most of the confusion in this design comes from
treating them as one.

## The notes

### [What still needs to be built](checklist.html)

A checklist in dependency order: what exists and is released, what is design-only,
and what nobody has started. Includes **TollGate service discovery over Nostr relays
as an opt-in feature**, with the acceptance test that proves it. Start here if you
are wondering what to do next.

### [The alphabet, settled](alphabet.html)

Written down once so the notes stop re-defining it: freaky's **A / B / C**, indexed on
how much the arriving client knows, and what the letters do *not* distinguish.

### [Selling Wi-Fi from a phone](selling-wifi-from-a-phone.html)

Two models for a phone-as-gate. The exit daemon admits a packet only from a
source it authenticated, so a customer without a key cannot be routed through it —
no tweak to the daemon changes that, because the daemon has no concept of a MAC.
Android then closes the alternative: an app cannot own forwarded hotspot traffic,
and the one API that names tethered clients is one the framework itself says not
to use for security decisions.

### [Same letters, different questions](three-letters.html)

freaky's A/B/C is indexed on how much the *client* knows about FIPS; mine was
indexed on whether the *customer* holds a key. Reading them as one alphabet is what
made two consistent people keep disagreeing. His framing wins because it stacks into
a build order — A, then B, then C — and his C is the only mode that reaches a device
which knows nothing but IP. **Three figures**, including the mesh-relay change.

### [Interoperability: who can sell to whom](interoperability.html)

The four quadrants — which pairs of devices can sell and buy, under which model —
plus the three discovery channels and the reason they are not interchangeable.
Where the seller owns a kernel, both A and B are reachable; where the seller is a
phone, only A is, and only once a phone can be an exit. **Four figures.**

*Code: [`fips`](https://github.com/jmcorgan/fips) · [`fips-exit`](https://github.com/fr34aky/fips-exit) · [`fips2go`](https://github.com/fr34aky/fips2go) · [`tollgate-module-basic-go`](https://github.com/OpenTollGate/tollgate-module-basic-go)*

## What is settled, and what is not

| Question | State |
|---|---|
| Can a customer pay with no app? | **Yes** — but not through a phone-hosted portal. A portal is an interception, and a phone cannot be one. QR on the seller's screen works. |
| Can a phone serve a captive portal? | **No.** Redirecting the first HTTP/DNS request needs the phone to be the default gateway — the path Android forbids. |
| Can a PWA hold the wallet? | Yes, but not from a captive-portal page — plain HTTP is not a secure context. |
| Can a phone-owning app meter hotspot customers? | **No**, for any app — Google closed the request as **Infeasible**. Root or a router only. |
| Can `fips2go` sell access from a phone? | **No.** It refuses to be its own exit (`shim/src/exit.rs:377`), ships no hotspot code, and its exit half is a Linux container. |
| Can a keyless customer be routed through a paid exit? | Not through `fips-exitd`. Member addresses are `0xfd‖SHA-256(pubkey)`, so possessing the address *is* possessing the key. |
| Does FIPS have a relay for keyless clients? | **Yes** — `fips-gateway`, masquerading LAN clients under its own identity. It needs `CAP_NET_ADMIN` and nftables, so it cannot live in an app. |
| Is a MAC a usable account key? | **No.** Android 10+ and iOS randomise it per SSID, so the same customer arrives with a new identity on every reconnect. |
| Is mining-for-access viable? | **No.** A phone yields ~0.0015 sat/hour; a 1,000-sat pass is ~76 years of hashing. |
| Can a secret be derived from the MAC? | **No.** It is broadcast in cleartext; 2^24 of real entropy; and the gate could spend it. |
| **So can a phone be the seller at all?** | **Not as a gate.** The phone can *buy* — that is what fips2go is. Selling needs a box that owns its kernel. |

The open questions are addressed to the author of the exit daemon and the phone
app, at the end of the note.
