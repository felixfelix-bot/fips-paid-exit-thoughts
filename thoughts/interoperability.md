---
title: Interoperability: who can sell to whom, and how they find each other
description: Four quadrants, two discovery problems, and the asymmetry between what a router can do and what a phone can do. Model A and B are not two products — they are what the hardware allows in each direction.
status: "Note · 2026-11-30"
date: 2026-11-30
---

A conversation went like this: routers should be able to buy from phones, sell to
phones, and sell to each other. Both models should work on routers. Model A should
work between phones.

Most of that is possible. Exactly one quadrant is not, and it is not the one people
expect. This note maps the four, then the three ways a customer can be told a gate
exists — because "discovery" turned out to be three different problems wearing one
word.

Everything here is checked against source, not against the conversation. Two claims
from the call did not survive that check; they are marked.

## The four quadrants

![The four quadrants: who sells, who buys](assets/f1-quadrants.png)

Two roles, two device classes, four cells. Read the labels: **A** means the customer
runs FIPS and is a real mesh peer; **B** means the customer is keyless and gets
carried.

**Top-left — router sells, router buys.** The easiest cell to prove, and the
narrowest: an operator sets both ends up, so nobody installs anything. `fips`
already ships OpenWrt packages — `.ipk` and `.apk` for `aarch64_cortex-a53` and
`x86_64`, v0.5.3, with musl targets and a CI workflow that builds them. `fips-exitd`
still needs a musl build, but its dependencies are `libc` and its own `net` crate —
it talks to `fips0` over raw sockets rather than linking the mesh. That is a build,
not a port.

The catch is real and nobody had named it: **a router that both sells and buys is
refused today.** In the apps' mode an exit and a client on the same node see each
other's tunnel packets on their raw sockets and drop them, counted as refused. So
"routers do both" is a design question for the exit's author, sitting directly in
the middle of the requirement.

**Top-right — router sells, phone buys. This is the product.** The customer side is
done: fips2go 0.14.0 finds paid exits on Nostr, buys access, and tunnels chosen
apps. The seller side needs `fips-exitd` on OpenWrt plus payment-to-grant wiring.
For **B**, the router is the gate and owns the forwarding, so keyless customers work
too.

**Bottom-left — phone sells, router buys.** The hardest. It needs two things that
do not exist: a phone that *is* an exit, and a router that *is* an fips client
(`client.md` phases 1–3 of 8). And B is impossible outright — a phone cannot carry a
router's traffic.

**Bottom-right — phone sells, phone buys.** The cell that decides whether
"phone as a TollGate" is a product at all. A works only if the customer installs
fips2go *and* the seller can be an exit — which it cannot, on a phone. B is
structurally impossible.

## What each link can carry

![What each link can carry, and what it costs the customer](assets/f2-links.png)

Same four pairs, read as capabilities instead of cells. Four things are worth
pointing at.

**Model B survives in exactly one place:** the router. Not because routers are
better, but because `B` requires owning the packet path, and that is a kernel
property. Wherever the seller owns its kernel, both A and B are reachable. Wherever
the seller is a phone, only A is reachable — and only once a phone can be an exit.

**The install burden inverts.** Router-to-router: nothing, because an operator
provisioned it. Phone-to-router under A: fips2go, from an APK or Zapstore, or the
App Store on iOS with no sideloading path. Phone-to-phone: fips2go on *both* ends.

**And the discovery row is not one thing.** It is three mechanisms with three
different reach limits, which is the next section.

## Discovery is three problems

![Discovery: three channels, and when the customer can be told](assets/f4-discovery.png)

The useful question is not "can we advertise" but **"how early"**. Before
association, a customer has no IP, no DNS and no HTTP. Anything that needs those is
already too late.

**1. A vendor element in the beacon.** The router writes a few bytes into its own
beacon; a phone reading scan results sees it before joining. TollGate already has
this — OUI `212121`, applied over `set_vendor_elements` — and the decoder is wired.

Two honest caveats. **The emitter has no production caller**: the mechanism ships,
the decode path is tested, and nothing ever sends it. And the element is an
*unsigned* hint — the code comment says so — so it proves "a TollGate is here" and
never "this one is genuine". Fine for discovery, never for price or trust. iOS
exposes no equivalent, so iPhones never see it at all.

**2. mDNS / DNS-SD.** Reliable, symmetric, standard — and post-association only,
because it needs an IP. TollGate deliberately excludes it for this reason:
`discovery-signaling-decision.md:128` says post-association broadcast "cannot answer
a pre-association question". FIPS uses it heavily, but for a different job: finding
*peers* once you are on the link.

So mDNS is the right channel for "two fips nodes find each other", and the wrong one
for "look at this network before you join it".

**3. Wi-Fi Aware (NAN).** André's suggestion, and it is the interesting one. Devices
publish and subscribe to named services and open a direct data path — no access
point, no association, no IP needed first. Android has it since API 26 with real
framework and HAL support.

It does not help here, for two independent reasons:

- **Routers do not have it.** Zero NAN code in OpenWrt. The kernel NAN APIs only
  landed in 2026-03, and NAN needs `null_crypto` in firmware — which router radios
  do not carry. So it is an Android-only channel.
- **It would route around the gate.** You spotted this yourself in the call: if
  phones find each other with Aware, they connect to the other phone directly,
  without the TollGate or the router. That is a different product — device-to-device
  sharing, no gate in it.

Which gives the sharper conclusion: **Wi-Fi Aware is the best discovery channel
available for a product that does not contain a TollGate.**

## What phones and routers actually share

![Overlap and gaps: what phones and routers actually share](assets/f3-overlap.png)

This is the figure to keep, because it explains every result above in one picture.

**The overlap is identity and transport.** A fips key, an `fd…` address, Noise IK,
the `.fips` name space, the paid-exit buying protocol, mDNS and Nostr. All portable.
That is *why* Model A can span phone-to-router at all: the identity layer does not
care what the kernel is.

**The gaps are everything that needs a kernel.** The router has forwarding,
nftables, beacon control, and an always-on process. The phone has Wi-Fi Aware, a
camera, a screen, a wallet, and a human. Neither can substitute for the other.

**So the glue is directional, never symmetric.** The router advertises with the
beacon and the phone reads it with information elements. The phone advertises with
mDNS and the router answers over mDNS. There is no single mechanism both speak
symmetrically — which means every "just use X for discovery" answer is only ever
half an answer.

Note also what each side *cannot* do, because these are the ones that decide
products: a phone cannot be an exit (fips2go refuses its own npub by design), and a
phone cannot beacon its own advert (Android gives no app control over its AP's
beacon, and it cannot start an AP without a system permission anyway).

## Two corrections to the call

**"B will be available in the next days."** Checked at `fips-exit` v0.3.0, released
the same evening. `client.md` says **"phases 1 to 3 of eight are implemented"** — the
daemon, the apps' mode, and finding an exit. "The whole machine" and "a network" are
design. There is no OpenWrt code in the tree, and the releases are `x86_64` and
`aarch64` **glibc** only, no musl.

That matters less than it sounds, because of the next correction.

**"B on the router waits for `client.md` phase 5."** It does not. `client.md`'s
"network" mode is a *client* mode: a router buying from a **foreign** exit. But if
the router is the seller — which is the product here — it already owns its
forwarding. B needs a userspace forwarder plus a byte counter on the box that is
already `192.168.1.1`. That is ours to build, and it does not wait for anyone.

## What is left, honestly

Three things, in dependency order.

1. **Who collects.** `fips-exit-pay` has a complete shop — packages, Lightning,
   on-chain, Cashu, Spilman channels. TollGate has its own Cashu rail. Running both
   on one gate means charging the customer twice. One side collects and the other
   grants; this is a business decision that determines the architecture, and it is
   upstream of every line of integration code.

2. **How the gate learns the customer's npub.** Under A the customer *is* a key, and
   the exit's own documentation already has the shape: "A device is put in by nobody
   but itself: it asks, from its own address." So the gate listens rather than
   guesses — but something has to ask. Whether fips2go does that today is unverified.

3. **`fips-exitd` on OpenWrt**, plus the payment-to-grant wiring, plus the gate
   client tested against a real daemon instead of a fake one. The client exists
   (it is what speaks the control socket); it has only ever run against a stub.

None of that is the interesting risk. The interesting risk is item 1: a correct
implementation of the wrong business model charges people twice and nobody notices
until the complaints.
