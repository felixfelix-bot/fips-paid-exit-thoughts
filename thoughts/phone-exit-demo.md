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

Everything is pinned:

- **one peer**, identified by its mesh identity
- **one destination**, an IPv4 address and port
- **one flow** per run
- a **cap of 1–16 MiB**, counted over admitted bytes

Anything else is refused. A packet claiming to come from a different source is refused. A packet aimed at a different destination is refused. Fragments, IP options, unsupported inner protocols, malformed lengths and oversized packets are refused.

It is off unless a configuration file exists, and only in a debug build.

## Why it needs no root, which is the interesting part

The existing Linux exit daemon binds **raw sockets** for IP-in-IPv6 next-header 4 and 41. It has to: on a normal Linux machine, the kernel will not hand those packets to a userspace program any other way. That is why the shipped exit wants `CAP_NET_RAW`, `CAP_NET_ADMIN` and `/dev/net/tun` — privileges an ordinary Android app cannot have.

But on the phone the mesh does not end at the kernel. It ends in a tunnel file descriptor the app itself owns, and the app already reads mesh packets from it and sorts them. The same IP-in-IPv6 bytes arrive through a seam the app already has.

So the demo does not port the daemon, and does not need root. It reuses the app's existing forwarder, which already opens sockets in a way that keeps them out of the tunnel.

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
