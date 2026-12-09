---
title: Getting an NR7101 onto the internet — a field guide for the next person
description: A Zyxel NR7101 outdoor CPE, a 9eSIM, and an activation code. What actually works, the four free gates that stop you burning a code, and the traps that cost me real money.
status: "Note · 2026-12-09"
date: 2026-12-09
---

This note is for whoever has the same box on their bench. It is the document I
wished existed when I started: the measured path from a bare NR7101 to working
internet, the mistakes that cost real money, and the commands that make the whole
thing reproducible instead of a story.

It is deliberately not a success story. Two of the sections below exist because I
got the answer wrong first.

## What the hardware gives you

The Zyxel NR7101 is an outdoor PoE CPE: MediaTek MT7621, OpenWrt 25.12.4
(`ramips/mt7621`), and a Quectel **RG502Q-EA** modem on USB (`2c7c:0800`). It has
two SIM slots, a 2.4 GHz `mt7603e` radio, and about **15 MB** of usable overlay.

Those four numbers decide almost everything that follows. In particular, the
overlay size is the recurring obstacle: this is a small device, and modern
userspace packages are not small.

## The transport is the whole game, and it nearly killed me

An eSIM install is a conversation between the card, the modem, and an SM-DP+
server. Every part of it can fail in a way that looks like something else.

The single most important decision is the **APDU transport** — how lpac talks to
the eUICC. On this modem the working setting is `at_csim` over the modem's own AT
port. Getting this wrong produces failures that read like dead hardware.

Two failures I hit repeatedly, both of which cost hours:

**A killed lpac orphans the APDU channel.** If you bound an lpac call with
SIGKILL, you skip the `AT+CCHC` channel close. The logical channel stays open, and
afterwards the card returns **`SW 6985`** on the first STORE DATA — while reads
still succeed. So the card answers `chip info`, lists profiles, and looks
perfectly healthy, right up until a write fails with an error that suggests the
card is damaged. It isn't. It is a stale channel. Power-cycle the slot and it
recovers.

**`installedApplication: 0` is not the profile count.** I nearly reported a
working profile as lost because `chip info` printed that field as zero on a card
with one enabled profile. It is a stale static field. `profile list` is the
authority.

The lesson I would pass on: **never `kill -9` a process that holds a card
channel.** Use SIGTERM, wait, and only then escalate — and treat a `6985` on the
first write as a channel problem before you treat it as a card problem.

## Four gates that are free, and why they exist

An activation code is money. A failed install can spend it. So the useful thing
to build is not a faster install — it is a set of checks that cost nothing and
catch the failures that would otherwise burn a code.

These four are free. They mutate nothing and spend nothing:

1. **Read the card** — does it answer at all, in the right transport?
2. **Cold re-power** — does the card come back cleanly from a full power cycle?
   This is the single best predictor of a successful install.
3. **Reach the SM-DP+** — TLS and routing from your host. *Any* HTTP status
   passes; a TLS error does not.
4. **Run the protocol with a bogus matching ID** — the full pre-download
   exchange, deliberately aimed at a code that does not exist. It **must** end in
   `Refused`. That is the pass condition.

The fourth is the one I am most pleased with. It exercises the real code path —
authentication, the ES10b/ES9+ exchange, the HTTP relay — against a target that
cannot succeed, so success is unambiguous and failure is visible *before* money
is at stake. A test that cannot fail is not a test; a test that must fail is.

Only after all four pass is the paid step defensible. And the paid step has a
**point of no return**: a failure before `getBoundProfilePackage` leaves the code
usable, and after it you should assume it is spent. Everything upstream of that
line is what the gates are for.

## The data path: ECM, and what QMI taught me

Once the profile is installed and enabled, the modem needs to carry traffic.
There are several stacks; I used **ECM**, which is the least clever and the most
reliable for a first bring-up.

ECM presents the modem as a plain Ethernet device (`cdc_ether`, `usb0`), which
takes a DHCP lease from the modem and then behaves like any other WAN. The whole
configuration is: switch the USB composition, wait for re-enumeration, create a
DHCP interface on `usb0`, put it in the WAN firewall zone.

The alternative, QMI, is the "proper" path and it is dead on this firmware. My
QMI bearer dropped after about five seconds, every time. The reason is mundane and
worth knowing: **nothing was holding the WDS client.** A QMI data session needs a
client that owns its lifecycle. When that client goes away, so does the bearer.
ECM sidesteps the question by having the modem do the dialling itself.

### The failure that looks like a modem fault

After the ECM path worked, my client traffic stopped. The modem reported
`+CPIN: READY`, was registered (`+CEREG: 0,5`), had a valid lease, and **its own
gateway answered pings**. Everything said "connected", and nothing reached the
internet.

The cause was the data plan. The modem's own counter — `AT+QGDCNT?` — reported
**1006.9 MB consumed against a 1000 MB allowance**. The operator was dropping
forwarded traffic because the quota was spent, while the local network stayed
perfectly healthy.

That distinction is the most useful diagnostic I found:

- **Gateway answers, nothing beyond it** → the operator is blocking. Quota, or
  the plan is inactive. Not your config.
- **Gateway does not answer** → the PDP session is down. That *is* your config.

Two completely different investigations, distinguished by one ping.

## The second uplink, and the metric that silently wins

The NR7101's radio can run a station uplink and an access point *at the same
time* on one channel (`#channels <= 1`, so both on the same channel). I joined a
2.4 GHz access point as a second, independent path.

Two things I got wrong:

**Bare `wifi` is not "reload wireless".** `wifi` and `wifi up` are
`network.wireless down` → reload → up, and they tear down and rebuild *every*
virtual interface. On this unit that produced **no interface at all** — the radio
came up, and no netdev appeared. Use a targeted `ubus call network reload`
instead.

**A dead leg at a better metric keeps all the traffic.** After adding the uplink,
`ip route get 1.1.1.1` still answered `via <cellular> dev usb0` — because the spent
cellular leg had metric 10 and the working uplink had metric 20. The router was
correctly preferring the better metric on a link that could not carry a packet.
Raising the spent leg to metric 30 moved traffic immediately:

```
before:  1.1.1.1 via 192.168.225.1 dev usb0      <- spent plan
after:   1.1.1.1 via 10.2.0.1      dev phy0-sta0 <- working uplink
```

`ip route get <destination>` is the only honest answer to "which path is my
traffic taking". The routing table shows what is *possible*; that command shows
what is *chosen*.

## The trap inside the trap: checking a route

The gate I wrote for this checked whether the default route used the cellular
device. It passed on a unit with no default route at all.

Two reasons, stacked:

1. **BusyBox `ip route show default` ignores its own filter** and prints the
   entire routing table. So "does the output mention `usb0`" is really "does any
   route mention `usb0`".
2. The **subnet** route `192.168.x.0/24 dev usb0` mentions it, and exists the
   moment a DHCP lease lands — with or without a default route.

So the check passed on a device that could not route anything. The fix is to
anchor the match at the start of the line (`^default `) rather than searching the
whole output. A verification that can pass on a broken device is worse than no
verification, because it converts an unknown into false confidence.

## Reproducing this without the story

The value of all of the above is that it can be typed. The commands are grouped so
that the free ones come first and the expensive one cannot happen by accident.

```sh
# 0 - prove the tooling parses; contacts nothing
make esim-check && make ecm-check && make esim-tests

# 1 - reach the unit (factory images have no password)
ssh-copy-id root@192.168.1.1

# 2 - FREE gates, in order. No card mutation, no code spent.
make esim-gates       HOST=<unit-ip>
make esim-cold-reset  HOST=<unit-ip>
make esim-dp-reach    DP=rsp-3104.idemia.io
make esim-bogus-proof HOST=<unit-ip>     # must end in "Refused"

# 3 - the paid step. Manual, ONCE, and only after all four gates pass.
lpac profile download -s <sm-dp+> -m <matching-id> -i <imei>
make esim-relay HOST=<unit-ip> ARGS='profile list'

# 4 - the data path, and its verification
make ecm-wan    HOST=<unit-ip>
make ecm-status HOST=<unit-ip>

# rollback, if it goes wrong - does not touch the eSIM profile
make ecm-rollback HOST=<unit-ip>
```

There is deliberately **no make target for the paid download**. A target is
something people type twice, and that step spends money. The four gates in front
of it are the substitute for a one-liner.

`make ecm-wan` is the closest thing to a single command for the data path: it
switches the composition, creates the interface, zones it, and then **asserts on
the node** that an address, a default route and real traffic exist. The play's own
"ok" is not the evidence; the assertion is.

## What I would tell the next person

- **Gate before you spend.** The four free checks are the entire value of this
  setup. Everything else is a sequence of steps.
- **A `6985` on first write is a channel, not a card.** Never SIGKILL a card
  holder.
- **A gateway that answers is not an internet that works.** Ping past it.
- **`ip route get` shows the path chosen; the routing table shows the path
  possible.** They differ, and the difference is usually a metric.
- **Beware verification that cannot fail.** The subnet-route bug above is the
  cleanest example I have: a check that read as green on a device carrying no
  traffic.

## What is not done

In the interest of the next person not inheriting my optimism:

- **One unit only.** Everything here is measured on a single NR7101. Strong
  evidence, not a guarantee.
- **The LAN is silent by design** — DHCPv4 and router advertisements are off, so
  clients need static addressing unless you deliberately change that.
- **Failover is by metric only.** If the working uplink drops, nothing re-routes;
  there is no health check yet.
- **wwand** — the daemon that would own all of this properly — is the better
  long-term answer and is documented, but was not adopted on hardware here. ECM
  remains the path that is proven.

The commands above, the gates especially, are the part worth stealing.
