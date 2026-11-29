---
title: Selling Wi-Fi from a phone
description: Two models for a phone-as-gate, what the exit daemon will actually admit, and the one platform fact that rules out the keyless variant. With seven diagrams and the questions still open.
status: Note · 2026-11-29
date: 2026-11-29
---

A phone can't run a captive portal. It has no nftables, no ARP table, no AP
control. So if a phone is going to sell internet the way a TollGate router does,
the gatekeeping has to happen somewhere else.

The proposal on the table was to use a FIPS exit node on the phone as the valve:
customers connect to the phone's hotspot, pay, and the exit opens or closes their
access. Two variants were floated.

- **Model A** — the customer runs FIPS too, so they are a real mesh peer with
  their own `fd…` address.
- **Model B** — the customer has only a MAC address, and the phone derives
  something from it.

The answer turned out to be: partly out of scope, partly impossible, and the
impossible part is not where anyone expected it.

## First, the thing that already works

Before any of the models: a TollGate already accepts a raw Cashu token as the
body of `POST :2121/`, `Content-Type: text/plain`, and it derives the client's
identity from the socket — the `mac` parameter is ignored on every client-scoped
route. So "scan a QR, paste a token" needs no app at all.

![What a Wi-Fi client can actually do, by what it arrives with](assets/tollgate-client-capabilities.png)

Read row four: *reach the gate's API* is green for all four arrival classes. That
is the whole point. Everything else in that table needs software the customer
brought with them.

The caveat, which I did not know until I checked: **a captive-portal page is
plain HTTP, and plain HTTP is not a secure context.** No `crypto.subtle` (it is
`undefined`), no OPFS, no service workers. A wallet created *inside* the portal
sheet is crippled. It has to exist beforehand, or live server-side per session.

## Where the customer's identity comes from

![Three discovery planes, and what each can see](assets/tollgate-discovery-planes.png)

TollGate has no mDNS, no Zeroconf, no SSDP. Discovery is: captive portal →
gateway IP → `:2121`. The project says this is deliberate —
`docs/architecture/discovery-signaling-decision.md:128` states that
post-association broadcast "cannot answer a pre-association question."

The pricing advert is a **Nostr kind-10021 event**, built in
`src/merchant/merchant.go:2237`. One thing surprised me: it is *never published
to a relay*. It exists only as the HTTP body of `GET /`. So no client can learn a
gate's prices without already being on its LAN. That is a small, fixable gap —
the event is already signed, it is just never sent anywhere.

FIPS, by contrast, does have LAN discovery: `_fips._udp.local.` via mDNS/DNS-SD
(`docs/reference/configuration.md:457`). But the advert carries only the npub as
a *hint* — identity is proven by the Noise IK handshake, so a spoofed advert
fails.

## Model A: the customer runs FIPS

![Phone as the toll gate: what the exit daemon will actually admit](assets/phone-gate-models.png)

The exit daemon — `fips-exitd`, from `fr34aky/fips-exit` — has exactly one
entrance. `from_mesh()` at `src/main.rs:857` reads two raw sockets, protocol 4/41,
bound to the mesh. And `admits()` at `:597` does this:

```rust
fn admits(&self, proto: i32, src: &[u8; 16], inner: &[u8]) -> Verdict<()> {
    let Some(client) = self.by_v6.get(src) else {
        return Verdict::Refused;
    };
```

`by_v6` is keyed on 16-byte `fd…` addresses. Then, for IPv6, it requires
`inner[8..24] == src[..]` — the packet's *inner source* must be the *outer source*.

So admission is by address, and the address is proved by the mesh session. No
login, no token for identity. A device with no key cannot pass, and no change to
the daemon would let it: the daemon has no MAC concept at all.

**Model A works, today, on a stock phone.** Not through routing — through
discovery. A device tethered to the phone's own hotspot that *runs fips* is found
over the hotspot's LAN by mDNS and linked directly. From fips2go's own docs:

> "It also works the other way round: a device tethered to this phone's own
> hotspot that runs fips is found and linked over the hotspot LAN, with nothing
> to set up — which is how tethered devices get the mesh."

And it is device-verified: *"device-verified on 0.6.0, underlay cellular, a laptop
running fips on the hotspot was discovered and linked."*

![The one path that actually works on a stock phone](assets/tethered-mesh-path.png)

The customer's packet already arrives with its own `fd…` address as the source, so
the daemon's rule holds unchanged. No MAC anywhere.

## Model B: the customer has only a MAC

![Two ways a phone could sell access without the customer having a key](assets/valve-vs-relay.png)

Two designs were proposed.

**Option 1, a hotspot-side valve.** The phone is an ordinary NAT with a byte
budget per client. The valve reads the lease table, counts bytes per MAC, and
drops the client when the budget runs out. No FIPS at all.

**Option 2, a relay.** The relay terminates the customer's traffic and
re-originates it under *its own* mesh identity. The mesh sees the relay; the
customer is invisible. Metering happens at the relay, per customer. The cost is
that the relay becomes a trusted party — it sees plaintext if it terminates TCP,
and it holds the money and the identity.

![The only entrance fips-exitd has, and what a hotspot client cannot provide](assets/model-b-deltas.png)

What would have to change in the daemon: a second entrance (a whole new read
loop), a different identity keyed on `(peer IP, MAC)` — which *loses* the
anti-spoof guarantee, since a NATed client's inner address is never its outer one
— and a ledger that survives Android killing the process, because accounts are
memory-only.

But after changes one and two, what is left of `fips-exitd` is "read a packet,
look up a payer, count bytes, stop at the budget". That is a hotspot NAT with a
byte counter. Model B is not a patch to this daemon; it is a smaller, different
component.

## The experiment: is Model B ruled out by Android?

I said the real blocker might not be the daemon but the platform. So I tried to
measure it.

**What I could not do.** I booted an Android 14 (SDK 34) AOSP emulator with KVM.
It has `hwsim` (a virtual Wi-Fi device) and a `tethering` service. But
`cmd wifi start-softap` returned `state: 11` — SAP disabled — because there is
only one virtual radio. **I could not produce a second device on a hotspot, so I
could not test end-to-end.** That is a limitation of the emulator, not evidence
about real phones.

**What I could do, and did.** Read the AOSP source that implements tethering.
That is more definitive than a single emulator run, because it shows what any app
can and cannot reach.

### Do tethered client MACs exist in the system?

**Yes.** `Tethering/src/android/net/ip/IpServer.java:589-603` builds them:

```java
final MacAddress macAddress = MacAddress.fromBytes(lease.hwAddr);
leases.add(new TetheredClient(macAddress, Collections.singletonList(addressInfo), mInterfaceType));
```

The DHCP lease carries `hwAddr`, and it becomes a `TetheredClient` with a full
`MacAddress`.

### Can a normal app read them?

**No.** The API that delivers this list is
`TetheringEventCallback.onClientsChanged(Collection<TetheredClient>)` in
`Tethering/common/TetheringLib/src/android/net/TetheringManager.java:1755`:

```java
@SystemApi
default void onClientsChanged(@NonNull Collection<TetheredClient> clients) {}
```

`@SystemApi` means it is stripped from the public SDK. An ordinary app cannot
compile against it, and reflection is blocked by the hidden-API greylist. Even a
system-privileged app needs the `TETHERING_PRIVILEGED` permission.

And the AOSP javadoc — written by the people who own the code — says this about
the data itself:

> "This callback provides best-effort information on connected clients based on
> state known to the system, however the list cannot be completely accurate (and
> **should not be used for security purposes**). For example, clients behind a
> bridge and using static IP assignments are not visible to the tethering device;
> or even when using DHCP, such clients may still be reported by this callback
> after disconnection as the system cannot determine if they are still connected."

That is the framework's own verdict on using this list to decide who gets access.

### And the traffic itself?

fips2go's `docs/features.md` is unambiguous:

> "Android gives an app no way to route a tethered client's traffic into the
> tunnel: the kernel forwards it, no app owns it, and tethering never uses a VPN
> as its upstream."

From its `CLAUDE.md`, with the mechanism: *"tethered traffic is kernel-forwarded
with no UID, netd's VPN rule matches `iif lo uidrange` only."* No UID means no
per-app routing rule can match it. This is why VPNHotspot needed Shizuku.

### So: is Model B ruled out?

| Environment | Verdict |
|---|---|
| Stock, non-rooted phone | **Ruled out.** No metering path, no client list, no trusted identity. |
| Rooted or Shizuku-granted phone | Buildable — the traffic can be redirected, and the lease file becomes readable. |
| A device that owns its forwarding path (router-class) | Buildable — this is what `fips-exitd` was written for. |

The blocker is neither the daemon nor an API gap that better code would close. It
is that **Android does not let an app own forwarded traffic**, and the one list
that names the clients is a system API the framework itself says is unfit for
security decisions.

## The two payment ideas that came up

![Three "no software required" payment ideas, with the numbers that decide them](assets/three-payment-ideas.png)

**Mining for access.** A mid-range phone does roughly 1 MH/s on SHA-256d. Network
value per hash is about 4.2e-24 BTC, so a phone produces **~0.0015 sat per hour**
of full-tilt hashing. A 1,000-sat day pass is about **76 years** of continuous
phone mining. Verification is nearly free, which is the trap, not the fix: because
work is fungible, a reseller with rented hashpower (~€0.02/TH/day) mints your
entire inventory for fractions of a cent and undercuts you. And the literature
settled this — Hashcash is a denial-of-service counter-measure, not money, and
NIP-13 devotes a section to *Delegated Proof of Work*, i.e. a third party mining
for you. A payment rail whose payer can outsource to someone cheaper is not a
payment rail. Where PoW does belong: ~18–22 bits before issuing a session, as an
anti-abuse throttle.

**Deriving a secret from the MAC.** A Cashu proof is a bearer instrument: whoever
knows `secret` can spend it. A MAC is broadcast in cleartext in every 802.11
frame, so deriving the spend key from it publishes that key to the whole room —
and the gate knows the MAC too, so the gate can spend it. Entropy is 48 bits, 24
of which are a public vendor OUI, so 2^24 is milliseconds; NUT-13 needs 128. It
also cannot become a wallet: one secret per MAC means no change outputs, no
splits, no reissue. Not weak — unsafe.

## What I would build

1. **The QR + Cashu token path is the no-prerequisite answer, and it already
   exists.** Make it the default. It needs no app, no key, no mesh.
2. **Publish the kind-10021 advert to relays.** It is built and signed and never
   sent. That is the difference between "a gate you must already be inside" and
   "a gate you can find."
3. **For routed access, require FIPS — and make that acceptable.** Model A works
   today on a stock phone via mDNS over the hotspot. The hard part is
   distribution, not engineering: Android can sideload an APK from the portal, iOS
   cannot. A small free allowance before payment is what makes the download
   possible at all.
4. **For keyless customers, put the meter where the forwarding happens.** A
   router-class device, or a phone whose OS actually grants the app that path.

The uncomfortable finding is that the two halves of the original idea pull in
opposite directions: the valve needs to own the packets, and a phone app is
precisely the thing Android forbids from owning them. The way out is not to fight
that — it is to let the *customer* be a peer (Model A), or to put the valve on a
device that genuinely owns the network (router-class Model B).

## The one that got routed around the VPN

I was reminded, correctly, that a GrapheneOS developer has said traffic from the
phone's access point is routed *around* the VPN on Android — so it cannot be
intercepted.

That is not an Android quirk. It is how every OS kernel network stack works. A
`VpnService` tunnel is a policy applied to *locally originated* traffic (by UID,
by destination prefix). Forwarded traffic has no originating UID — it is a packet
the kernel routes from `wlan0` to the upstream interface. There is nothing for
the policy to match. "Routing around the VPN" is the normal case; the VPN is the
special case.

**So yes: a phone-side VPN cannot meter hotspot customers, and this affects every
app equally.** Not just `fips-exitd`. Not just fips2go. **Also Myco** — whatever
its own gate logic is, it cannot see forwarded packets from a locked, non-rooted
phone, for exactly the same reason.

The distinction worth keeping clear:

| Thing | Can it work on a stock phone? |
|---|---|
| A phone app metering **hotspot** customers | **No.** No UID, no policy match, for any app. |
| A phone app metering **its own** traffic | Yes — that is what `VpnService` is for. |
| A phone *discovering* peers on its hotspot's LAN | Yes — mDNS, and it needs no traffic interception at all. |

That third row is why Model A survives and Model B does not. Model A never asks
anyone to intercept a packet.

### What about `fips-gateway`? FIPS already has a relay.

This was the most useful correction. FIPS ships a gateway mode that does exactly
what the "relay" option described — official, not invented here:

> "**Outbound gateway** (LAN → mesh). Non-FIPS LAN workstations resolve
> `<npub>.fips` names against the gateway's DNS listener and receive AAAA answers
> from the gateway's virtual-IP pool. Outbound traffic to those addresses is
> DNAT'd to the real mesh address and SNAT'd (masqueraded) onto `fips0` **under
> the gateway's mesh identity**. The audience is unmodified LAN clients."
> — `docs/how-to/deploy-gateway.md`

So the mesh sees the *gateway*, and the LAN client needs nothing installed. That
is Model B's Option 2, already built and documented.

But look at what it needs:

```
docs/design/fips-gateway.md:69-70
  It needs CAP_NET_ADMIN to install nftables rules, manage proxy NDP
  entries, and add the pool route.
```

`CAP_NET_ADMIN` plus nftables plus proxy NDP. On Android that is root, full stop.
So `fips-gateway` is the right component for the job — and it cannot run inside a
normal app either.

Where it *does* fit: **the seller's box.** An OpenWrt router, a Linux host, a
small ARM board — the canonical deployment is OpenWrt, where the ipk ships the
`gateway:` block pre-populated and the init script wires dnsmasq forwarding and RA
route distribution. A device that owns its kernel can run `fips-gateway` *and*
`fips-exitd` *and* a byte meter. A phone does not.

## Questions for fr34aky

These came out of reading the code, and I would rather ask than assume.

1. **`fips-gateway` as the Model B answer.** The outbound gateway masquerades LAN
   clients onto `fips0` under the gateway's own identity, so a paid exit would see
   one peer and could be metered by an account keyed to the gateway. Is that the
   intended path for "sell access to clients that do not run FIPS"? If so, is
   there a reason not to put `fips-gateway` and `fips-exitd` on the same box and
   let the gateway's account be the seller's only mesh identity?

2. **Does the exit care that it is metering a gateway rather than a person?**
   `admits()` checks `inner source == outer source`, which holds for masqueraded
   traffic because the gateway *is* the outer source. So per-customer metering has
   to happen at the gateway, not the exit. Is that the split you intended, or did
   you have a per-member idea the exit was supposed to enforce?

3. **A phone-side exit at all.** Given `fips-exitd` binds raw sockets, opens
   `/dev/net/tun` by interface *name*, and keeps accounts only in memory — is a
   `VpnService`-fd variant something you would take a PR for, or is the phone
   meant to be a client only and the exit always a box? If the former, would
   `--tun-fd` plus a persistent ledger be acceptable, or does that break the
   daemon's "one dependency, root, no payments" rule?

4. **Hotspot discovery in fips2go.** The README says a tethered device running
   fips is found over the hotspot LAN by mDNS, and that it was device-verified.
   Does that work with the app's own hotspot *and* the OS hotspot, and does the
   mDNS advert survive when the phone's uplink is cellular only? We would be
   relying on exactly this for Model A.

5. **Distribution.** For a customer to be routed they must already run fips, and
   on iOS there is no sideloading path from a captive portal. Do you see iOS as
   app-store-only indefinitely, or is there a TestFlight/enterprise route you
   would consider for a venue deployment?

6. **The advert.** `fips-exit` publishes its kind-30078 advert with a 3-hour TTL,
   republished hourly. TollGate builds a kind-10021 advert and never publishes it
   at all. Would you want TollGate-gated exits to announce through your relay
   list, and would "behind a TollGate gate" be an `access` word distinct from
   `paid`? Your note that a TollGate-gated exit must *not* say `paid` is the thing
   I want to get right — otherwise fips2go buyers land on a shop that is not
   there.

7. **One dependency.** If the per-customer meter should live in the exit rather
   than the gateway, is there appetite for that given the daemon's rule of one
   dependency and no payment knowledge — or is "the gate decides, the exit
   applies" a line you want held even when the gate is on the same box?
