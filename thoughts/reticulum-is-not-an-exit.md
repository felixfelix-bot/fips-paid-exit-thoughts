---
title: Reticulum is not an exit
description: "A balloon mesh needs somewhere for traffic to leave. The Reticulum repo looks like it has one. It does not — and the exit that already exists is on the other stack."
status: "Analysis · 2026-12-03"
date: 2026-12-03
---

# Reticulum is not an exit

The question was simple: the balloon carries FIPS over LR2021, base stations need to
put traffic onto the public internet, and Aljaz's Reticulum-rs repo apparently has
such an exit. Read it, compare, say what is shareable.

The first answer is the one that changes the plan. **The examined Reticulum gateway mode is not an IP exit.**
This limited review does not prove that no extension or external exit exists. It is a store-and-forward datagram
mesh; it moves packets between identities, and it has no opinion about what happens
when a packet needs to reach something that is not on the mesh.

That is not a gap in the port. It is what Reticulum is.

## What "Gateway" means in Reticulum

Searching for egress in `aljazceru/Reticulum-rs` turns up one word that looks right,
in `src/iface/control.rs`:

```rust
Gateway = 0x06,
```

That is an **interface mode**, one of `AccessPoint`, `Gateway`, `Roaming`,
`Boundary`, `Internal`. It answers a routing question: *does this interface forward
announces and serve path requests on behalf of the mesh behind it?* A gateway
interface is a transport node on one side of a link. It is not a default route, it
does not hold a TUN device, it does not NAT, and it never touches an address that
is not a Reticulum address.

Everything else that pattern-matches is the same kind of thing:

| Found | Actually is |
|---|---|
| `InterfaceMode::Gateway` | announce/path forwarding policy for one interface |
| `wants_tunnel` / `tunnel_id` | Reticulum's own `Tunnel` announce synthesisation — mesh topology, not IP |
| `forward_ip` / `forward_port` | `UDPInterface` relaying UDP packets to another UDP socket — a link, not an uplink |
| `rnx` | remote command execution *over* a Reticulum link, the Reticulum equivalent of SSH |
| `socks5` in FIPS | (different repo) FIPS's own outbound path |

No equivalent IP-exit path was identified in the reviewed gateway code;
that is not an exhaustive whole-tree absence proof. FIPS, the stack the balloon actually carries, *does* have
`src/ipv6tun/` — a real IPv6 TUN, and that is the difference that matters.

## The exit that does exist is FIPS's

`fr34aky/fips-exit` is exactly the thing described in the voice note: a fixed node
with internet, advertised on the mesh, forwarding other devices' traffic out from
its own addresses.

- devices send it IPv4 **and** IPv6, it forwards to the internet "like a VPN server,
  with the mesh as the tunnel";
- admission is per identity — `fips-exit add npub1… my-phone`, and it serves only
  the devices you list, nothing else on the host;
- it is discoverable: an advert on Nostr with a name, a note and a country;
- it can sell: packages for Cashu, Lightning or on-chain, through mints you name,
  and Cashu payment channels in a build that asks for them;
- clients are `fips2go` on Android (Overview → *Internet route*) and
  `fips-exit-client` on a Linux node.

The safety model is worth reading before writing any of our own. `net/src/lib.rs`
carries the list of sources the exit must never hand a client, and a test holds it
equal to the nftables script:

```rust
pub const BLOCKED_V4: &[&str] = &[
    "0.0.0.0/8", "10.0.0.0/8", "100.64.0.0/10", "127.0.0.0/8",
    "169.254.0.0/16", "172.16.0.0/12", "192.0.0.0/24", "192.0.2.0/24",
    "192.168.0.0/16", "198.18.0.0/15", "198.51.100.0/24", "203.0.113.0/24",
    "224.0.0.0/3",
];
```

The reason is stated in the source: a reply from the internet that claims one of
those as its source is either the exit itself or someone who has it, forging a
packet as a mesh node or a host on the client's LAN. The client refuses it. That is
a threat model we would otherwise have got wrong.

## So what is Reticulum for, in a balloon fleet?

The honest split, which fr34aky also wrote down in `reticulum-fips-bridge/docs/comparison.md`:

| | Reticulum | FIPS |
|---|---|---|
| Frame size | 500 B fixed | 1280 B default, 256 B minimum actionable |
| Best at | the edge: LoRa, serial, packet radio | the backbone: UDP/TCP/Tor/Nym, NAT traversal |
| Routing | announce flooding + path tables, "transport nodes" forward | spanning tree, bloom-filter lookups, every node forwards |
| Control-plane load | announce-driven | 10 s heartbeats, 30 s link-dead, 2 min rekey |
| Exit to internet | **not established by this review** | `fips-exit` |

Reticulum is a candidate for constrained links; FIPS offers an IP-oriented path.
Comparative control-plane cost on the intended radio workload remains unmeasured.

That inverts the assumption in the plan. The balloon chain is not "a FIPS mesh with
Reticulum somewhere"; Reticulum is not in the balloon at all right now. What the
balloon carries is FIPS frames over a raw LR2021 pipe. Reticulum is the thing Aljaz
brought on a different board, for a different reach — and the interesting overlap is
**the radio bridge underneath both**, not the network layer above it.

## The one thing in his repo that IS an exit-shaped idea

`archit3ckt/reticulum-gateway` — found while looking, not in his tree — is a generic
TCP tunnel that bridges Reticulum to the internet and routes any protocol through
it. Three commits, February 2026, Python. It is application-level: you ask it for a
TCP stream to a host and it proxies it over a Reticulum link. That is a reasonable
product for browsing and SSH, and it is not what a base station needs, which is IP
for arbitrary clients that are not running our software.

Worth knowing it exists, because it is the shape people reach for first.

## What this means for the plan

Three things change:

1. **Recommendation: evaluate `fips-exit` before writing an exit.** It is shipped, it has a
   payment model, a discovery model, a client on a phone and a client on Linux, and
   a threat model that took someone real work. Writing a fourth one is the
   reinvention the question was trying to avoid.
2. **The base station is an ordinary FIPS node with an exit on it.** Base station
   runs Linux, FIPS and `fips-exit`, with an ESP32 radio companion if needed.
   A standalone ESP32 exit is a separate port. Direct-link integration and radio
   relaying remain to be tested; tethering is physical deployment, not topology.
3. **Collaboration with Aljaz is a radio-bridge question, not an exit question.**
   See [One radio bridge, two stacks](shared-radio-bridge.html), which is where the
   actual shared code is and where the actual gap is.

See [Balloon transport and recursive payments](balloon-payments.html) for the approved
inclusive-quote model and undecided commercial rules. No prototype is approved.

## What is still open

- **Does a balloon relay *FIPS frames* or *FIPS IPv6 packets*?** The bridge is a raw
  packet pipe today, so the FIPS node is on the ground at both ends and the balloon
  is a link. That makes a balloon a very long cable. Whether a balloon can hold a
  FIPS *node* (spanning tree, heartbeats, rekey on a 650 kbps half-duplex radio) is
  a separate and much harder question — FIPS's own design docs list radio as a
  future direction.
- **Exit capacity per base station.** `fips-exit` meters bytes; a balloon pass is
  minutes long. What a client can usefully buy in that window is not measured.
- **Whether Reticulum belongs in the balloon at all.** Aljaz's C6L does
  a WiFi-to-radio modem path; verify where the Reticulum stack itself runs.
  A modem is not automatically an autonomous network node.
  It is not obviously a balloon node, and nobody has said what it would carry.

*Code: [`Reticulum-rs`](https://github.com/aljazceru/Reticulum-rs) ·
[`fips-exit`](https://github.com/fr34aky/fips-exit) ·
[`reticulum-fips-bridge`](https://github.com/fr34aky/reticulum-fips-bridge) ·
[`balloon-fresh`](https://github.com/felixfelix-bot/balloon-fresh)*


## Approval gate and pending decisions

- [ ] Approve evaluation scope before prototype execution; recommendations are not decisions.
- [ ] Verify direct and relayed transport, MTU behavior and standalone ESP32 feasibility separately.
- [ ] Resolve the four open commercial questions in [Balloon payments](balloon-payments.html).
