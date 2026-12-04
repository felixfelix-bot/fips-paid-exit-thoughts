---
title: "A phone that sells its connection: the first running demo"
description: "What the phone-exit demo actually does, why it needs no root, and what it deliberately refuses to do. The point is not that it is good — it is that it runs, so the argument about where this belongs can stop being hypothetical."
status: "Demo · 2026-12-04"
date: 2026-12-04
---

# A phone that sells its connection: the first running demo

For months the question in this project has been *where should the exit role live*. In the FIPS app? In a separate app that embeds the node? Upstream, as a seam? Every side of that argument has been made in prose, and prose is cheap.

So we built one. Not a product, not a proposal — a demo that carries real packets, so the argument can be about something that runs.

**Code:** [felixfelix-bot/fips2go, branch `pr/phone-exit-demo`](https://github.com/felixfelix-bot/fips2go/pull/1)

## What it does

A phone with this build becomes an exit for **one** device. That device sends its internet traffic over the FIPS mesh to the phone; the phone sends it out through its own connection and returns the replies.

<figure class="wide-scroll"><a class="fig-open" href="assets/phone-exit-path.png"><img src="assets/phone-exit-path.svg" alt="Authenticated peer through encrypted FIPS mesh, phone exit admission and a protected userspace socket to one allowed destination; replies return in reverse."></a><figcaption><span class="hint">Scroll or tap for full size.</span> The intended path in fips2go PR #1, not a payment flow. Admission pins the authenticated peer and destination; the protected socket uses the phone’s connection outside its VPN tunnel. Replies are wrapped back into the mesh. This is the architecture, not evidence that the remote-peer end-to-end test has passed.</figcaption></figure>

Everything is pinned:

- **one peer**, identified by its mesh identity
- **one destination**, an IPv4 address and port
- **one flow** per run
- a **cap of 1–16 MiB**, counted over admitted bytes

Anything else is refused. A packet claiming to come from a different source is refused. A packet aimed at a different destination is refused. Fragments, IP options, unsupported inner protocols, malformed lengths and oversized packets are refused.

It is off unless a configuration file exists, and only in a debug build.

## Why it needs no root, which is the interesting part

The existing Linux exit daemon binds **raw sockets** for IP-in-IPv6 next-header 4 and 41. It has to: on a normal Linux machine, the kernel will not hand those packets to a userspace program any other way. That is why the shipped exit wants `CAP_NET_RAW`, `CAP_NET_ADMIN` and `/dev/net/tun` — privileges an ordinary Android app cannot have.

But on the phone the FIPS node delivers mesh packets to an app-owned receive channel. The bridge checks demo-exit admission there, before delivery to the local apps’ tunnel. This is separate from the Android `VpnService` TUN file descriptor: relayed peer packets are not read from that fd. The same IP-in-IPv6 bytes arrive through a seam the app already has. See the [mesh receive bridge in PR #1](https://github.com/felixfelix-bot/fips2go/blob/3b3369e3bbccb3f44d87aae74137459f95c1d60c/shim/src/pump.rs).

So the demo does not port the daemon, and does not need root. It reuses the app's existing forwarder, which already opens sockets in a way that keeps them out of the tunnel.

<figure class="wide-scroll"><a class="fig-open" href="assets/phone-exit-no-root.png"><img src="assets/phone-exit-no-root.svg" alt="Linux receives encapsulated packets through a privileged raw socket. Android receives them from the FIPS node’s app-owned mesh channel, then uses demo admission, a userspace forwarder and a protected socket. The local apps’ VpnService TUN fd is a separate path."></a><figcaption><span class="hint">Scroll or tap for full size.</span> Two packet-delivery seams, not a port of the Linux daemon. Raw-socket receive needs CAP_NET_RAW on Linux; the Android demo handles the node’s mesh receive channel in userspace. The separate local-app TUN path is not the source of the relayed peer packets.</figcaption></figure>

That is the whole feasibility answer, and it is the reason the demo was worth building rather than reasoning about further.

## Where the trust actually sits

The allow-list is an identity, not a claim written in the packet.

FIPS reconstructs a packet's outer source from the **authenticated session** that carried it. The demo checks the peer there, so a device cannot pretend to be the one device you allowed. This is the same property the Linux exit relies on, reached through a different door.

## What it deliberately will not do

- **No payments.** Nothing here charges anyone. The paid path is a separate piece of work with its own evidence.
- **No open exit.** One peer, one destination. It cannot be turned into a general-purpose relay by configuration drift.
- **No general internet for the peer.** One address and port, not a default route.
- **No battery or lifecycle claims.** Background execution, Doze and handover are real problems here and none of them are measured yet.
- **No billing claim.** The byte cap counts admitted traffic inside the tunnel. That is not the same number as what a carrier charges.

## What is verified, and what is not

Verified: four Rust tests around the demo role, including real loopback forwarding, the socket-protection hook being called, and a reply being wrapped for the mesh. The full host suite is 143 passed with one pre-existing failure unrelated to this work. The native library builds for x86_64, the APK builds, and it installs on an Android 14 emulator.

**Not verified: a real authenticated mesh peer sending traffic to the phone.** That test — the only one that would make this a demo rather than code that compiles — is the next step. Until it passes, read the above as "this is the shape of the thing", not "this works".

## Why publish a half-finished demo

Because the alternative was another document arguing about architecture with nothing to point at. A demo that forwards one peer's packets to one address, with a cap and a refusal list, is enough to make the real questions concrete: what does a phone-as-exit cost in battery, what happens when the uplink changes, who pays for the bytes, and — the one that is not ours to answer — where does this belong.

Those are better questions with a running binary in the room.
