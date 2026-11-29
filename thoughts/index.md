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

### [Selling Wi-Fi from a phone](selling-wifi-from-a-phone.html)

Two models for a phone-as-gate. The exit daemon admits a packet only from a
source it authenticated, so a customer without a key cannot be routed through it —
no tweak to the daemon changes that, because the daemon has no concept of a MAC.
Android then closes the alternative: an app cannot own forwarded hotspot traffic,
and the one API that names tethered clients is one the framework itself says not
to use for security decisions.

*Code: [`fips-exit`](https://github.com/fr34aky/fips-exit) · [`fips`](https://github.com/fr34aky/fips) · [`fips2go`](https://github.com/fr34aky/fips2go) · [`tollgate-module-basic-go`](https://github.com/OpenTollGate/tollgate-module-basic-go)*

## What is settled, and what is not

| Question | State |
|---|---|
| Can a customer pay with no app? | **Yes, today.** A Cashu token as `text/plain` to `POST :2121/`. |
| Can a PWA hold the wallet? | Yes, but not from a captive-portal page — plain HTTP is not a secure context. |
| Can a phone-owning app meter hotspot customers? | **No**, for any app, including Myco and fips2go. No UID, no policy match. |
| Can a keyless customer be routed through a paid exit? | Not through `fips-exitd`. It admits only an authenticated source. |
| Does FIPS have a relay for keyless clients? | **Yes** — `fips-gateway`, masquerading LAN clients under its own identity. It needs `CAP_NET_ADMIN` and nftables, so it cannot live in an app. |
| Can a phone sell to keyless customers at all? | Only if it owns its forwarding path — root, Shizuku, or a router-class box. |
| Is mining-for-access viable? | **No.** A phone yields ~0.0015 sat/hour; a 1,000-sat pass is ~76 years of hashing. |
| Can a secret be derived from the MAC? | **No.** It is broadcast in cleartext; 2^24 of real entropy; and the gate could spend it. |

The open questions are addressed to the author of the exit daemon and the phone
app, at the end of the note.
