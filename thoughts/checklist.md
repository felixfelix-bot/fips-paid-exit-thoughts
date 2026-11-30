---
title: What still needs to be built
description: Every component in dependency order, then who owns it and why — with what exists today, what is design-only, what nobody has started, and which items are ours to claim because we have merge rights and a hardware bench.
status: "Checklist · 2026-11-30"
date: 2026-11-30
---

Everything the notes have argued for, reduced to things that either exist, are
design-only, or do not exist at all. Letters follow
[the settled alphabet](alphabet.html).

**Status key:** ✅ exists and is released · 🟡 design or partial, not released ·
⬜ nobody has started · ❌ refused by design · ❓ an open question that blocks the
item above it.

**Owner key** (§6): **us** · **fr34aky** · **joint** — who should do it, not who
wrote it.

---

## 0 · Decisions that block everything below

These are not tasks. They are answers that determine what the tasks are, and doing
the tasks first is how you build the wrong thing twice.

- ⬜ **Who collects the money — and it is an interoperability question, not a
  choice of one system.** `fips-exit-pay` has a complete shop (packages, Lightning,
  on-chain, Cashu, Spilman channels) and TollGate has its own Cashu rail. Both on one
  gate means charging the customer twice, so the answer to "which one" is very likely
  **both, at different layers**: the router collects from its own customers and buys
  from the exit as a fips client; or the exit collects and the router resells. Which
  of those two is a business decision, but *making either work* is an interoperability
  task — see [§4.2](#42-fips-exit-pay-against-the-tollgate-spec) and
  [the comparison note](pay-vs-spec.html).
- ❓ **How the gate learns the customer's identity.** Under A the customer *is* a key
  and `selling-access.md` says a device "is put in by nobody but itself: it asks,
  from its own address" — so the gate listens rather than guesses. Whether fips2go
  actually asks today is **unverified**.
- ❓ **One identity or two on a C router.** Can `fips-gateway` and `fips-exitd` share
  a node's fips identity, or must they be separate? This is the same question as the
  two-roles-on-one-node refusal, and it sits under every C deployment.
- ❓ **When a phone sells under A, what actually opens the door?** Does a selling
  phone run `fips-exitd` itself — which would make it B, not A — or does it broker to
  a separate exit? The prose in these notes says a phone sells under A; the mechanism
  is not written down anywhere.
- ❓ **Is `fips-exit-pay` a TollGate, or a TollGate-shaped thing?** See §0.1 below.
  This decides whether "reuse the shop" is a day of wiring or a rewrite.

### 0.1 · `fips-exit-pay` against the TollGate specification

The observation that prompted this: **`fips-exit-pay` already looks like a complete
TollGate** — it sells packages, takes Lightning, on-chain and Cashu, mints a Spilman
channel for pay-as-you-go, meters what each buyer uses and stops carrying when it runs
out. Functionally that is the whole product.

The TollGate spec, though, is a set of *interfaces*, not a feature list. It lives in
[`OpenTollGate/tollgate`](https://github.com/OpenTollGate/tollgate) as layers:

| Spec | Covers |
|---|---|
| **TIP-01** | Nostr events: **kind 10021** advert (metric, step_size, min_steps, tips), **kind 1022** session, **kind 21023** notice |
| **TIP-02** | per-mint pricing inside the advert |
| **HTTP-01** | `POST /` with the token in the body → a `1022` session; `GET /` → a `10021` advert, on port 2121 |
| HTTP-02 / 03, NOSTR-01, WIFI-01 | the other transport and negotiation layers |

Against that, `fips-exit-pay` today has **different event vocabulary and no HTTP
surface**: its advert is kind 30078 `d=fips-exit` with `access=paid`, its sessions are
its own objects, and its control plane is a Unix socket. A client that implements the
TollGate spec — a captive portal, a browser, an ESP32 — cannot pay it, not because the
shop is missing but because `POST :2121/` does not exist.

**So the honest framing is: same function, different protocol layers.** Which makes
this a specification question, and the spec says as much about itself — *"designed to
work across any combination of physical media and negotiation interfaces"*. The fips
mesh is a legitimate third transport the spec does not yet describe.

**The task, as two options that need a decision**

- ⬜ **Compare, don't assume.** Produce a field-by-field diff: `fips-exit-pay`'s actual
  behaviour against TIP-01, TIP-02 and HTTP-01. Every row is one of: *matches*,
  *differs but equivalent*, *missing*, or *the spec has no equivalent*. This is the
  document that settles the question — the claims below are a hypothesis from reading
  both, not the diff.
- ⬜ **Option 1 — extend the spec.** Add a fips transport/discovery profile: kind 30078
  `d=fips-exit` recognised alongside 10021, session mapping defined, and the mesh
  named as a transport layer. Bigger, but it is honest about the third transport.
- ⬜ **Option 2 — adapt `fips-exit-pay`.** Publish a 10021 advert beside its own, and
  accept `POST /` so TollGate clients can reach it. Smaller, but adds a second
  interface to a system that already works, and the mesh semantics are still outside
  the spec.

**What the comparison must not do:** call it "not a TollGate". It is one in function.
The gap is *which interfaces it speaks*, and a spec that cannot describe a working
implementation is a spec with a hole in it — not an implementation with a defect.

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
| fips2go has no exit role | ⬜ | not a refusal. `shim/src/exit.rs:329` only stops a client selecting **its own** npub as its exit (loop prevention). No exit implementation and no forwarding path exist in the app |
| `fips-exitd` on Android | ⬜ | needs raw sockets on `fips0` and a TUN by name; an app has neither |
| phone finds another phone's exit by mDNS | 🟡 | freaky: "should be working already when mDNS is enabled on the SSIDs" — **not verified** |
| phase plan for phone-as-exit | ⬜ | ask him; there is no design doc |

**Depends on §0 item 2** — even if the phone were an exit, the buyer still has to be
seated, and that path is unverified.

**Note:** the exit role itself is not blocked by Android. A phone's own traffic passes
through the VPN interface normally, so a phone serving a *fips* customer is an app that
terminates and forwards. What is missing is the implementation.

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
| ESP32 as a seller or gateway | ⬜ | firmware only: `esp_netif` NAPT + DHCP + portal are ordinary ESP-IDF. The chip is the router, so no netfilter is involved |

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

## 4.2 fips-exit-pay against the TollGate spec

The question raised was whether the payment service is already a TollGate
implementation — [answered in full here](pay-vs-spec.html): yes as a product, no as a
protocol. It is ahead of TollGate on one thing (continuous payment by Cashu channel)
and behind on another (it cannot serve a keyless customer). The tasks that follow are
the interoperability work, not a merge.

| Item | Status | Notes |
|---|---|---|
| **Layer comparison, both directions** | ✅ | four layers: advert, payment, identity, enforcement. Done in [the note](pay-vs-spec.html) |
| **Confirm the advert event shape** | 🟡 | TollGate is `kind 10021` with `metric`/`step_size`/`price_per_step`. The exit's is a parameterised replaceable event with `access`. The exit side is read from docs, **not from code or a live event** — capture a real event before relying on the mapping |
| **Decide: translator or unified format** | ⬜ | A translator process is cheap and needs nobody's permission. A unified format needs the spec owners. Do the translator first, then argue from it |
| **Advert translator (fips → `kind 10021`, and back)** | ⬜ | Makes the two worlds mutually discoverable without either side changing. Our repo, our merge rights |
| **Package ↔ step conversion rules** | ⬜ | Bytes convert cleanly. "Until 18:00" does not convert to steps without a clock, and the `until` clock already trusts the device's wall clock. Write the rules down or a translator will round silently |
| **Propose an optional `access` tag on TIP-01** | ⬜ | `paid` / `open` / `allow-list`. Additive and ignorable, so existing clients keep working. The translator is the argument for it |
| **A tag for channel / pay-as-you-go pricing** | ⬜ | Only if channels see use. TollGate cannot express continuous payment today |
| **Fronting integration: router buys from a fips exit** | ⬜ | The cheap path — **needs no spec change at all**, because the exit sees one customer: the router |
| **Interop test: one wallet, two gates** | ⬜ | Buy at a fips exit and at a TollGate with the same Cashu wallet and mint. If the tokens are not interchangeable the divergence is deeper than the advert |

**The finding that matters most.** The question "how does the gate learn the customer's
identity" — §0 item 2, unanswered for months — **does not arise between fips nodes**.
The client is admitted because its source address *is* its key. It only arises when a
TollGate bills someone who is not a fips peer, which is exactly the client-knows-only-IP
case. That narrows §0 item 2 from "a core unsolved problem" to "a problem in mode C".

## 5 · Cross-cutting, before any of this ships

| Item | Status | Notes |
|---|---|---|
| two roles on one node | ❌ | an exit and a client on one box drop each other's tunnel packets, counted as refused — blocks "routers do both" |
| two OUI conventions | ❌ | `21:21:21` vs `C0:FF:EE` |
| `MAX_MEMBERS = 32`, no batch `put` | 🟡 | 1000 customers after an exit restart is 1000 round-trips |
| `drop` then `usage` loses the last window | 🟡 | settle-then-drop, or a readable post-life |
| the `until` clock depends on the device's wall clock | 🟡 | a clock ahead voids a package at birth |
| payment rail trust model | ✅ | settlement authority must not be the issuer — settled, and why the earlier design was closed |
| no continuous-payment model in TollGate | ⬜ | fips-exit has Cashu channels (pay per byte as you go); TollGate can only sell a prepaid block. A tag and a rail would both be new |

---

## 6 · Who should do it, and why

*Expanded into its own note: [What we should claim, and what we should leave alone](contributing.html).*

The useful question is not "what is left" but "what is ours". Three things decide it:
**who owns the code**, **who can test it**, and **who can merge it**.

### What is not ours to claim

- **The exit itself** — `fips-exitd`, the mesh relay, the advert format. That is
  fr34aky's code and he moved three releases in one day. A PR from us would slow him
  down, not speed him up. We are a consumer here.
- **The Android exit (§2).** A deliberate product decision on his side. Worth asking
  about; not worth building toward blind.
- **`fips-exit-client` for OpenWrt.** "Hopefully available in a few days." Building it
  ourselves now means building it twice.
- **Packaging `fips`.** He already ships `.ipk` and `.apk`. Zero work for us.

### What we should claim, in value order

**1 · Prove it on hardware — the thing nobody else can do.**

Our unique asset is not code, it is the ability to say *"this works on a real
router"*. We have merge rights to `tollgate-module-basic-go` and
`tollgate-installer`, a labgrid bench of OpenWrt routers wired into the fleet, and
`physical-router-test-automation` to drive them.

Three venues, which matters for scheduling: a **physical router** on the bench, a
**local QEMU VM** (about two minutes to iterate), and a **cloud venue** for
fire-and-forget runs. All three support a **fakewallet mint**, so the payment path can
be proven with free tokens and the real money swapped in afterwards — the difference
between a test that runs nightly and one that runs when someone has coins.

- **gate client ⇄ a real `fips-exitd`** (🟡→): the client exists but has **only ever
  run against a fake daemon**. That is the largest untested seam in the whole design,
  and we own the router needed to close it.
- **end-to-end on hardware** (⬜): router sells, phone buys, real money on testnet,
  access opens, expires, stops.
- **a measured four-device matrix**: ESP32 (we have one), router, phone, x86 — the
  table the interoperability note draws on paper, filled in with measurements.

Reputationally this is worth more than any integration PR: "we showed it on hardware"
is a stronger claim than "we built the wiring".

**2 · Client accounting — after §0.1 is answered.**

The largest single item on this page, and it lands entirely on TollGate. But it hangs
off "who collects", and building it before that is answered means building it twice —
once for "router collects", once for "exit collects". Do not start without §0.1.

**3 · Opt-in discovery.**

Genuinely ours: `merchant.go` builds and signs the kind-10021 advert and never sends
it. The advert exists; the publisher does not. A small PR in a repo we can merge.

The honest caveat: this also carries the most *product* risk. An advert reveals
location and price, so it must be opt-in and not opt-out-with-a-note.

**4 · Make the installer an interop tool.**

The wizard already deploys to OpenWrt over SSH. Letting it also roll out `fips`,
`fips-exitd` and the gate as optional roles turns "flash a router" into "stand up a
gate that can sell". Small work, and ours to merge.

The second use is bigger: **drive the hardware matrix every night** through
installer + labgrid + PRTA. That is a test machine nobody else has.

**5 · Be the interoperability layer between the two payment systems.**

This is the item that fits our position better than any other. We can merge to
TollGate, we cannot merge to `fips-exit`, and neither side is going to rewrite its
payment rail to match the other. A **translator** — advert in, advert out — plus one
optional spec tag is small, ours to merge, needs no coordination, and makes both
systems mutually discoverable. It is also the only way the two shops coexist without
either being rebuilt:
[§4.2](#42-fips-exit-pay-against-the-tollgate-spec).

**6 · Reconcile the two OUI conventions.**

`C0:FF:EE` (ESP32) against `21:21:21` (router). A day's work, and it blocks every
cross-device discovery path. We hold both sides — the ESP32 repo and the router repo.

### The split, as a table

| Item | Who | Why |
|---|---|---|
| exit, mesh relay, advert format | fr34aky | his code, and he is fast |
| `fips` / `fips-exitd` packaging | fr34aky | already shipping |
| Android exit (§2) | fr34aky | his product decision |
| **gate client ⇄ real daemon** | **us** | we have the router |
| **end-to-end + hardware matrix** | **us** | only we can run it |
| **opt-in discovery** | **us** | our repo, our merge rights |
| **installer roles** | **us** | our merge rights |
| **OUI reconciliation** | **us**, with his agreement | his format, our two repos |
| client accounting | **us**, after §0.1 | largest TollGate-only item |
| **advert translator + `access` tag** | **us** | our repo, no coordination needed (#4.2) |
| fronting integration (router buys from the exit) | **us** | needs no spec change at all |
| the four §0 questions | **joint** | nothing gets built before these |

---

## 7 · Suggested order

1. **§0.1** — who collects. Nothing else is safe to build first.
2. **gate client against a real daemon** — the biggest test gap, and we own the
   bench. Evidence before code.
3. **§4.1 opt-in discovery** — small, useful, merges in our repo, needs none of the
   above.
3b. **§4.2 advert translator** — makes a TollGate and a fips exit mutually
   discoverable, and is the evidence for the `access` tag proposal. Do it after step 2,
   because it is a test against the real advert, not a document.
4. **A end-to-end on hardware**, with testnet money. This is the claim that counts.
5. **§3 client accounting** — largest piece, and only after step 1.
6. **§2 phone-as-exit** — wait for his answer; do not build toward it blind.

Steps 2, 3 and 5 are independent and can run in parallel. Step 5 must not start
before step 1 is answered.

**What not to do:** open a large integration PR against `tollgate-module-basic-go`
before steps 1 and 2 stand. We would be merging code tested only against a stub, and
covering the test gap with authority.
