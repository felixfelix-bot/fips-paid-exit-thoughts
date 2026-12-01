---
title: What still needs to be built
description: Every component in dependency order, then who owns it and why — with what exists today, what is design-only, what nobody has started, and which items are ours to claim because we have merge rights and a hardware bench.
status: "Checklist · 2026-12-01"
date: 2026-12-01
---

Everything the notes have argued for, reduced to things that either exist, are
design-only, or do not exist at all. Letters follow
[the settled alphabet](alphabet.html).

**Reflects fips-exit 0.7.0 and fips2go 0.16.0** (2026-11-30). Three rows moved
from 🟡 to ✅ since the first version, and the notes beside them now say when and
why — see [Two sales on one router](two-sales-on-one-router.html) for the
proposal these releases sit beside, and for which parts are still a design.

**Status key:** ✅ exists and is released · 🟡 design or partial, not released ·
⬜ nobody has started · ❌ refused by design · ❓ an open question that blocks the
item above it.

**Owner key** (§6): **us** · **fr34aky** · **joint** — who should do it, not who
wrote it.

---

## 0 · Decisions that block everything below

These are not tasks. They are answers that determine what the tasks are, and doing
the tasks first is how you build the wrong thing twice.

- ✅ **Who collects the money — the exit collects, and the router resells.** Decided.
  The router is a reseller: it buys access from an exit as an ordinary paying customer
  and sells connectivity onward. Two consequences, and they are not symmetric:
  - **Upstream needs no new accounting.** The exit already meters the router, because
    it sees the router's traffic and bills the router's address. The router's supply is
    a package bought through the ordinary fips-exit-pay client path.
  - **Downstream is entirely TollGate's**, because the exit never sees the router's
    customers. This is the largest item in §3.
  - **One fork remains open, see §0.5** — a *keyless* customer cannot be billed by an
    exit that cannot see them, so the router either becomes a payment system itself or
    serves them sponsored. Only the client-knows-only-IP case is affected.

  **What the decision buys, checked in the code.** TollGate already has the shape:
  `src/upstream_session_manager/` holds `UpstreamTollgate`, `UpstreamSessionManagerInterface`,
  `ProofForwarderTarget.ForwardFirstProof(token)`, `UsageTrackerInterface` and a
  `TollGateProber` — an upstream that is probed, negotiated with, paid, metered and
  renewed. A reseller buys from upstream and sells downstream already; **only the
  upstream *kind* is missing**, so this is a second provider behind an existing seam,
  not a new subsystem.

  Two things that seam does **not** give us, and they must not be assumed:

  - **The existing "reseller mode" is a different feature.** `ResellerMode` in
    `wireless_gateway_manager` buys upstream **Wi-Fi** from another TollGate's captive
    portal (`HandleGatewayConnected(interface, mac, gatewayIP)`, portal login, saved
    backup). An exit is not a portal on a scanned SSID: it has no BSSID, no portal page
    and no MAC to key on. It is a new upstream provider, not a config flag.
  - **A router buying metered access still has to bill its own customers.** Whether the
    upstream is a portal or a fips exit, the router must know who bought what — so §3's
    client accounting is required under *both* answers to the §0.1 question, and is the
    one item this decision does not shrink.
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
- ❓ **Is `fips-exit-pay` a TollGate, or a TollGate-shaped thing?** Answered as a
  four-layer comparison in [Pay service vs protocol](pay-vs-spec.html): yes as a
  product, no as a protocol. It is ahead of TollGate on continuous payment (Cashu
  channels) and behind on serving a keyless customer. The follow-on work is an
  interoperability task list, not a merge — tracked in §4.2.

- ❓ **§0.5 — can a reseller bill a customer the exit cannot see?** The decision above
  makes the router a reseller, which works cleanly for a fips customer: they pay the
  router, the router pays the exit, and the router's upstream package is the thing that
  runs out. It does **not** answer the keyless case. A customer with no key and nothing
  installed is invisible to the exit, so the exit cannot bill them, so the router must
  either bill them itself — its own rail, its own portal, its own settlement, no longer
  a pure reseller — or serve them sponsored with nobody billed. Which of those is the
  product decides whether the downstream ledger is a payment system or a metering
  system, and that is the difference between two quite different implementations.

---

## 1 · A — client knows FIPS

The mode with the most shipped parts, and the only one tested end to end on a phone.

| Item | Status | Notes |
|---|---|---|
| fips node on Android | ✅ | fips2go 0.14.0, pinned `fr34aky/fips@android-hooks` |
| find paid exits on Nostr | ✅ | kind 30078, `d=fips-exit`, `access=paid` with price/packages/mints/port |
| buy access + tunnel chosen apps | ✅ | in-app wallet, per-app split tunnel |
| fips node on OpenWrt | ✅ | `fips` v0.5.3 `.ipk`/`.apk`, aarch64 + x86_64, musl |
| `fips-exitd` on OpenWrt | ✅ | **built and run.** A static aarch64 musl build, 544 KB, no `INTERP`; started on a GL-MT3000 and its control socket answered (`stat` → `ok epoch=… accounts=0 resolver=0 counts=0`) |
| gate client ⇄ real `fips-exitd` | ✅ | Six tests drive the real binary (serial `-p 1`, root socket via `sudo`), asserting every reply in the protocol table. Two host limits found by running it: one daemon per host, and a root-owned socket |
| TollGate → payment → access wiring | 🟡 | **Exit-side half only.** `77339d5c` makes the purchase listener require a token and refuse an unverified one with `402`; measured: the request that returned `200` with a 1 MiB allotment before now returns `402` and writes no clients file. The *outbound* half — a Go client that buys — does not exist: `origin/main` has zero files mentioning fips, and all four fips branches have zero fips files under `upstream_session_manager` |
| publish TollGate's own advert | ⬜ | kind 10021 is built and signed but **never sent to a relay** |
| end-to-end on hardware | ⬜ | router + phone + real money on testnet, never done |
| **reseller path: router buys, customers pay the router** | ⬜ | the model just chosen (§0.1). Upstream half needs no new billing code |

## 2 · B — a phone IS the exit

Blocked upstream, and the block is a considered product decision rather than a
missing branch.

| Item | Status | Notes |
|---|---|---|
| fips2go has no exit role | ⬜ | not a refusal. `shim/src/exit.rs` only stops a client selecting **its own** npub as its exit (loop prevention). No exit implementation and no forwarding path exist in the app — **but an exit does exist and works: as a Docker container beside the phone** (`exit-node/`), which the phone selects as its route |
| `fips-exitd` on Android | ⬜ | see "what a phone exit actually needs" below — the blocker is not Android, it is that the design assumes a Linux netns |
| phone finds another phone's exit by mDNS | ✅ | shipped: the phone finds exits announced on the network it is on (fips2go 0.16.0, fips-exit 0.7.0). Verified in the release notes; **not tested on our bench** |
| phase plan for phone-as-exit | ⬜ | ask him; there is no design doc |

### What a phone exit actually needs (from `exit-node/README.md`)

Worth writing down, because "the phone can serve mesh peers" is true but the
shape of the work is not obvious. The shipped exit is a Docker container that
needs, per its own locks: a `network_namespace` of its own (explicitly *not*
`network_mode: host`), **one `ip6tnl` tunnel per admitted client**, the
`ip6_tunnel` kernel module, a forward firewall that admits only each tunnel's
own client's inner address, a mesh-side default-deny on `fips0`, five
capabilities and `no-new-privileges`.

Ported to an app, that becomes: N tunnels for N clients, `TUN`/`ip6tnl` control
inside a `VpnService` (which is allowed to *serve local traffic* but is not a
routing table), and a per-client firewall that Android does not offer to
unprivileged apps. None of it is impossible. All of it is a different program
from fips2go today, which is why "the phone cannot sell" was the wrong summary
and "the phone cannot be a transparent gateway for tethering clients" was the
right one.

**Depends on §0 item 2** — even if the phone were an exit, the buyer still has to be
seated, and that path is unverified.

**Note:** the exit role itself is not blocked by Android. A phone's own traffic passes
through the VPN interface normally, so a phone serving a *fips* customer is an app that
terminates and forwards. What is missing is the implementation.

## 3 · C — client knows only IP

The most work, and the only mode that reaches a device which speaks nothing but IP.

| Item | Status | Notes |
|---|---|---|
| `fips-exit-client` for OpenWrt | ✅ | **shipped in 0.6.0.** `.ipk` (24.10) and `.apk` (25.12) for `x86_64` and `aarch64_cortex-a53`, a procd service, and `daemon --up` for a service manager without `ExecStartPost=` |
| `fips-gateway` (DNAT/SNAT to the mesh) | ✅ | exists in fips, needs `CAP_NET_ADMIN` + nftables — router-only by construction |
| **downstream accounting** (who bought what, used how much) | ⬜ | **the real work.** The exit collects upstream, but it cannot see a C client, so the router's own ledger lands entirely in TollGate |
| upstream supply: router buys a package at the exit | ⬜ | no new accounting — the ordinary fips-exit-pay client path. Proves the reseller model |
| **a fips-exit provider behind `upstream_session_manager`** | ⬜ | the code change the decision implies. The seam exists (`UpstreamSessionManagerInterface`, `ProofForwarderTarget`, `UsageTrackerInterface`, `TollGateProber`); what is missing is an upstream *kind* that speaks to an exit instead of to a portal. **Not** a `ResellerMode` flag — that path scans SSIDs and logs into a portal page, and an exit has neither |
| billing keyless customers at a reseller | ❓ | §0.5. Either the router becomes a payment system, or they are served sponsored |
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
| local discovery by mDNS | ✅ | **built in 0.7.0.** An exit with `ADVERT_MDNS=on` announces its signed advert via Avahi (`_fips-exit._udp`); `fips-exit-pay find` listens three seconds on the network it is on, and marks those exits *announced on this network*. No relay, no internet. An hourly timer keeps the advert fresh |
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
| **Reseller integration: router buys from a fips exit** | ⬜ | **Now the chosen model** (§0.1). Needs no spec change and no new billing code, because the exit sees one customer: the router |
| **Interop test: one wallet, two gates** | ⬜ | Buy at a fips exit and at a TollGate with the same Cashu wallet and mint. If the tokens are not interchangeable the divergence is deeper than the advert |

**What the reseller decision changes here.** With the exit collecting, the router's
relationship to the exit is the ordinary client one, so §4.2's whole comparison is
about *discovery and vocabulary*, not about payment plumbing. The translator matters
more than ever; the rails do not need to agree.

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
- **`fips-exit-client` for OpenWrt.** *Shipped 2026-11-30 in 0.6.0*, one day after
  this was written — which is the point rather than an embarrassment. Doing it
  ourselves would have meant building it twice, and not doing it meant waiting a
  day.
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

- **gate client ⇄ a real `fips-exitd`** (✅ done): six tests drive the real binary,
  serial because one daemon owns the host's DNS port and TUN, reading the root-owned
  socket through `sudo`. What remains untested is the *other* direction — a Go client
  that buys from an exit, which does not exist yet.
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

1. ✅ **§0.1 — who collects.** Settled: the exit collects, the router resells. Nothing
   downstream is blocked on it any more; §0.5 is the one fork it left open.
2. **gate client against a real daemon** — the biggest test gap, and we own the
   bench. Evidence before code.
3. **§4.1 opt-in discovery** — small, useful, merges in our repo, needs none of the
   above.
3b. **§4.2 advert translator** — makes a TollGate and a fips exit mutually
   discoverable, and is the evidence for the `access` tag proposal. Do it after step 2,
   because it is a test against the real advert, not a document.
4. **A end-to-end on hardware**, with testnet money. This is the claim that counts.
5. **§3 downstream accounting** — largest piece. No longer blocked by step 1, but see §0.5 for the keyless fork.
6. **§2 phone-as-exit** — wait for his answer; do not build toward it blind.

Steps 2, 3 and 4 are independent and can run in parallel. Step 5's shape depends on
§0.5, not on §0.1, which is now settled.

**What not to do:** open a large integration PR against `tollgate-module-basic-go`
before steps 1 and 2 stand. We would be merging code tested only against a stub, and
covering the test gap with authority.
