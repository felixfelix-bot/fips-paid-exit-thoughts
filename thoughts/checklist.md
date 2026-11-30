---
title: What still needs to be built
description: A checklist of every component, in dependency order, with what exists today, what is design-only, and what nobody has written down. Includes TollGate-service discovery over Nostr relays as an opt-in feature.
status: "Checklist · 2026-11-30"
date: 2026-11-30
---

Everything the notes have argued for, reduced to things that either exist, are
design-only, or do not exist at all. Letters follow
[the settled alphabet](alphabet.html).

**Status key:** ✅ exists and is released · 🟡 design or partial, not released ·
⬜ nobody has started · ❌ refused by design · ❓ an open question that blocks the
item above it.

---

## 0 · Decisions that block everything below

These are not tasks. They are answers that determine what the tasks are, and doing
the tasks first is how you build the wrong thing twice.

- ⬜ **Who collects the money.** `fips-exit-pay` has a complete shop (packages,
  Lightning, on-chain, Cashu, Spilman channels). TollGate has its own Cashu rail.
  Both on one gate means charging the customer twice. Pick one: the router collects
  and the exit opens access, or the exit collects and the router is a reseller.
- ❓ **How the gate learns the customer's identity.** Under A the customer *is* a key
  and `selling-access.md` says a device "is put in by nobody but itself: it asks,
  from its own address" — so the gate listens rather than guesses. Whether fips2go
  actually asks today is **unverified**.
- ❓ **One identity or two on a C router.** Can `fips-gateway` and `fips-exitd` share
  a node's fips identity, or must they be separate? This is the same question as the
  two-roles-on-one-node refusal, and it sits under every C deployment.

---

## 1 · A — client knows FIPS

The mode with the most shipped parts, and the only one tested end to end on a phone.

| Item | Status | Notes |
|---|---|---|
| fips node on Android | ✅ | fips2go 0.14.0, pinned `fr34aky/fips@android-hooks` |
| find paid exits on Nostr | ✅ | kind 30078, `d=fips-exit`, `access=paid` with price/packages/mints/port |
| buy access + tunnel chosen apps | ✅ | in-app wallet, per-app split tunnel |
| fips node on OpenWrt | ✅ | `fips` v0.5.3 `.ipk`/`.apk`, aarch64 + x86_64, musl |
| `fips-exitd` on OpenWrt | 🟡 | **needs a musl build.** Deps are `libc` + its own `net` crate, so a build not a port |
| gate client ⇄ real `fips-exitd` | 🟡 | client written; **only ever tested against a fake daemon** |
| TollGate → payment → access wiring | ⬜ | the rail exists on the TollGate side; the exit side is unconnected |
| publish TollGate's own advert | ⬜ | kind 10021 is built and signed but **never sent to a relay** |
| end-to-end on hardware | ⬜ | router + phone + real money on testnet, never done |

## 2 · B — a phone IS the exit

Blocked upstream, and the block is a considered product decision rather than a
missing branch.

| Item | Status | Notes |
|---|---|---|
| phone refuses to be its own exit | ❌ | `shim/src/exit.rs:377`: "exit node npub: that is this phone's own npub" |
| `fips-exitd` on Android | ⬜ | needs raw sockets on `fips0` and a TUN by name; an app has neither |
| phone finds another phone's exit by mDNS | 🟡 | freaky: "should be working already when mDNS is enabled on the SSIDs" — **not verified** |
| phase plan for phone-as-exit | ⬜ | ask him; there is no design doc |

**Depends on §0 item 2** — even if the phone were an exit, the buyer still has to be
seated, and that path is unverified.

## 3 · C — client knows only IP

The most work, and the only mode that reaches a device which speaks nothing but IP.

| Item | Status | Notes |
|---|---|---|
| `fips-exit-client` for OpenWrt | 🟡 | freaky: "hopefully available in a few days". `client.md` is phases 1–3 of 8; **no OpenWrt code in the tree today** |
| `fips-gateway` (DNAT/SNAT to the mesh) | ✅ | exists in fips, needs `CAP_NET_ADMIN` + nftables — router-only by construction |
| **client accounting** (who bought what, used how much) | ⬜ | **the real work.** No exit can see a C client, so this lands entirely in TollGate |
| per-client sessions that survive restart | 🟡 | TollGate keeps sessions in memory; restart loses metering |
| C-open variant (sponsored hotspot) | ⬜ | no billing at all — everybody on the LAN gets out. Nearly free, and a separate product |
| ESP32 as a C client | ✅ | it is already a complete classic-portal gate on its own |

## 4 · Discovery — and the opt-in relay feature

Two tiers, complementary rather than alternatives.

| Item | Status | Notes |
|---|---|---|
| relay that exists only on the mesh | ✅ | `ws://npub1lx2m36…dpz.fips`, in the `default` list, no DNS or certificate |
| six public relays beside it | ✅ | so one network refusing an advert cannot hide an exit |
| advert TTL + republish | ✅ | valid 3h, republished hourly; a dead exit drops out on its own |
| local discovery by mDNS | 🟡 | freaky's "later" — **not built** |
| **TollGate service discovery via Nostr relays (opt-in)** | ⬜ | **new, see below** |

### 4.1 TollGate service discovery over Nostr relays — opt-in

**The feature.** A TollGate publishes what it sells — price, metric, step size, mint,
services behind the gate — as a signed Nostr event on relays it chooses. Clients can
then find gates before they are in range of one, and compare them.

**Why opt-in is the right default.** Publishing a gate's location and price is a
*disclosure*, not a convenience. A TollGate is often someone's home connection: the
advert tells the world that an address sells bandwidth, at what price, and when it is
up. The person who runs it must choose that. Default off, one line to enable, and the
advert must say only what they configured — nothing inferred.

**What has to be true for it to be honest**

- ⬜ **Reuse the kind-10021 advert that is already built and signed** rather than
  inventing a second shape — it is currently only served as the body of `GET /`.
- ⬜ **Say plainly what it exposes**: a `country` is an unchecked claim (fips-exit's
  own docs say so), but an IP-bearing relay learns the host's address. That must be
  in the config comment, not the documentation.
- ⬜ **Do not let a spoofed advert be load-bearing.** A vendor element and an advert
  are both unsigned hints about price. Identity is proven only by the fips handshake
  or the portal session — never by the advert.
- ⬜ **Reconcile the two OUI conventions first.** The router path uses `21:21:21`;
  the ESP32's price IE carries `C0:FF:EE`, marked a placeholder in its own design
  doc. A scanner cannot read both as "a TollGate" until one wins.
- ⬜ **Per-service, not per-gate.** "This gate sells exit-to-internet at X" and "this
  gate sells mesh access at Y" are different offers. One advert per offer, or a
  service list inside one — but decide, because it is hard to change later.

**Registry hygiene, learned from the exit side**

- ⬜ TTL and republish interval declared, so a dead gate drops out without anyone
  withdrawing it.
- ⬜ Relay list is a config value with a `default` that changes with releases, so a
  gate "says default" and lands where the clients of its time look.
- ⬜ Never publish to one relay only.

**Acceptance test for the whole feature**

> A fresh TollGate with discovery off publishes nothing, anywhere, and a client
> cannot find it. Turn discovery on with one setting, and a client on another network
> finds it, sees the correct price and services, and connects. Turn the gate off and
> the entry is gone within one TTL. Spoof the advert from a different key and the
> client still refuses to treat it as that gate.

## 5 · Cross-cutting, before any of this ships

| Item | Status | Notes |
|---|---|---|
| two roles on one node | ❌ | an exit and a client on one box drop each other's tunnel packets, counted as refused — blocks "routers do both" |
| two OUI conventions | ❌ | `21:21:21` vs `C0:FF:EE` |
| `MAX_MEMBERS = 32`, no batch `put` | 🟡 | 1000 customers after an exit restart is 1000 round-trips |
| `drop` then `usage` loses the last window | 🟡 | settle-then-drop, or a readable post-life |
| the `until` clock depends on the device's wall clock | 🟡 | a clock ahead voids a package at birth |
| payment rail trust model | ✅ | settlement authority must not be the issuer — settled, and why the earlier design was closed |

---

## Suggested order

1. **§0 item 1** — who collects. Nothing else is safe to build first.
2. **`fips-exitd` musl build** — smallest, fully independent, unblocks A.
3. **gate client against a real daemon** — closes the biggest test gap.
4. **§4.1 opt-in discovery** — small, useful, and it does not need any of the above.
5. **§3 client accounting** — the largest piece, and only needed for C.
6. **§2 phone-as-exit** — wait for freaky's answer; do not build toward it blind.

Items 2, 3 and 4 can run in parallel. Item 5 should not start before item 1 is
answered, or it will be built twice.
