---
title: One radio bridge, two stacks
description: "Reticulum-rs already contains the shared modem crate I was going to propose. What it is, the one field that makes FLRC unrepresentable, why a raw packet pipe cannot be a relay, what a fips-exit on a base station actually needs, and the roadmap for both."
status: "Analysis + plan · 2026-12-03"
date: 2026-12-03
---

# One radio bridge, two stacks

I was going to propose a shared `lora-bridge-core` crate. Reading the code properly,
that proposal was late: **Aljaz already built it.** `rnode-modem-core` in
`aljazceru/Reticulum-rs` is the device half of the RNode KISS protocol, factored out
so that it is radio-agnostic and runs on a microcontroller behind a thin shim.

That is a better starting point than anything I would have written, because it is
already tested against a real host stack in CI, on the host, without hardware.

## What is in it

4,297 lines, four modules, no_std + alloc:

| File | Lines | What |
|---|---:|---|
| `protocol.rs` | 408 | the RNode KISS device half: command set, echo validation, detect burst, `CMD_READY` flow control, telemetry |
| `modem.rs` | 177 | multi-session routing — one radio, N links (USB-CDC, TCP sockets) |
| `radio.rs` | 206 | radio config model, frequency quantisation, airtime accounting, airtime locks |
| `frame.rs` | 134 | KISS framing, `MAX_PAYLOAD = 512` |

The session model is the piece I most wanted to write and am glad not to have:

```rust
pub struct Fed {
    pub to_sender: Vec<Vec<u8>>,   // control replies
    pub to_others: Vec<Vec<u8>>,   // data, fanned out
    pub ops: Vec<RadioOp>,         // Configure / Transmit / RadioOn / RadioOff
}
```

`modem.feed(session_id, bytes) -> Fed`. Data frames go to the radio *and* to every
other session; control replies go only to the sender; self-echo is off by default,
matching a half-duplex radio. That is the correct shape, and it is exactly what a
bridge needs to serve a laptop on USB and a phone on TCP at the same time.

Around it, two board shims:

- `firmware/c6l-modem` — ESP32-C6, bare-metal Rust (esp-hal 1.1 / esp-radio 0.18 /
  esp-rtos 0.3), USB-Serial-JTAG only;
- `firmware/c6l-modem-idf` — same board on ESP-IDF, WiFi STA + TCP on 7633, plus a
  dual-link acceptance test (13 checks: detect on USB and two TCP clients, a third
  rejected, byte-exact fan-out both ways).

And on the host side, `src/iface/rnode.rs` — 3,322 lines implementing the same
protocol as a client. That is why the device crate can be tested without a board.

## The gap is one struct, not a protocol

Here is the device-side radio model:

```rust
pub struct RadioParams {
    pub frequency: u32,
    pub bandwidth: u32,
    pub txpower: u8,
    pub sf: u8,        // spreading factor
    pub cr: u8,        // coding rate
    pub implicit: bool,
    pub radio_on: bool,
}
```

That is a **LoRa** radio, completely. FLRC has no spreading factor, no coding rate in
that sense, and a bitrate instead — 650 kbps, 1300 kbps, 2600 kbps. The bridge on the
balloon side carries it:

```c
/* reference/fips-lr2021/docs/BRIDGE-PROTOCOL.md, CFG, 15 bytes */
0   band u8           /* 0 eu868 … 4 eu2400, 5 us2400, 6 custom */
1   frequency_hz u32
5   bitrate_kbps u16  /* ← RNode KISS has no field for this */
7   tx_power_dbm i8
8   sync_word[4]
12  radio_payload u16
14  flags
```

So the mismatch is not architectural. It is that RNode's command set was written for
one modulation family. `CMD_FREQUENCY`, `CMD_BANDWIDTH`, `CMD_TXPOWER`, `CMD_SF`,
`CMD_CR` — five fields, and FLRC needs a sixth. No amount of care makes FLRC
expressible in `sf` and `cr`.

**This is the whole interoperability problem in one line**, and it is small: a vendor
opcode range in the same KISS framing. Not a new protocol — the same `0xC0`-framed
commands, one more command ID, so `rnsd` and sideband keep working unmodified and
only the drivers that want FLRC have to know about it.

A second correction, because I got it wrong in conversation first: I claimed classic
KISS caps payload at 255 bytes and 511-byte FLRC would need an extension. It does
not. `frame.rs` already sets `MAX_PAYLOAD = 512`, and RNode's own data frames are
escaped and carry the hardware MTU. A 511-byte FLRC frame fits today. **The payload
length is not a blocker. Only the modulation fields are.**

## One real bug on the FLRC path

`radio.rs::airtime_ms()` is LoRa symbol maths:

```rust
let symbol_ms = (1u32 << (sf as u32)) as f32 * 1000.0 / bw_hz;
```

On FLRC there is no `sf`, and `RadioParams::default()` would clamp it to 7 and
produce a number that has nothing to do with the time the packet spends on air. That
matters because `AirtimeLocks` is what enforces the EU duty cycle — 10% at 869.525
MHz, 1% at 868.1. An FLRC transmitter using this ledger would believe it is compliant
while transmitting at a rate the maths never modelled.

This is a correctness issue, not a missing feature, and it is the strongest single
argument for the two projects sharing the code: it is a duty-cycle regulator that is
silently wrong for every FLRC profile.

## What the balloon side has that his does not

Not nothing:

- **A validated FLRC baseline.** EU868 at 650 kbps, 50/50 ping each direction before
  and after a rekey, three 128 KiB and three 1 MiB HTTP transfers, and an SSH command
  over the radio, all measured. The 2.4 GHz 511-byte experiment is partial: 20/20
  reciprocal delivery, but the strict 100-packet zero-error gate did not pass, so it
  is not a throughput claim.
- **A 16-bit length path.** Extended-FIFO mode on the LR2021 needs the length field
  handled properly and bounded SPI reads, or frames over 255 bytes come back with
  garbage lengths. That is written down in `docs/LEARNINGS.md` rather than
  rediscovered.
- **Hardware findings that cost real days**: `0x0736 |= 0x04` after *every*
  `SetPacketParams` because the command resets the register; sync word `[0x14,0x24]`
  written raw, not RadioLib-encoded; `SetTx(0x000000)` single-shot, because a timeout
  parameter leaves the chip in STBY_RC; `SetBufferBaseAddress(0,0)` after each
  continuous-RX read.
- **A raw packet pipe design.** The bridge does not parse FIPS and holds no keys — it
  is a pipe, which is why it is testable and why a compromised bridge leaks nothing.
  His bridge is the same shape, which is a good sign that both arrived at it
  independently.

And things from his side worth taking, all in `firmware/c6l-modem-idf/TECHNICAL_NOTES.md`:
`usb.read()` must never sit inside a `select` that a ticker can cancel, because
cancellation drops the bytes it consumed; `logq` backing store must be `static mut` or
it lands in flash-mapped `.rodata` and the store faults; the esp-rtos thread-mode
executor never wakes tasks on this board, the interrupt executor does.

## Licensing, before anyone gets enthusiastic

- `Reticulum-rs` is **MIT**, © Beechat Network Systems Ltd. Sharing code with it is
  uncomplicated.
- Upstream Python `RNS` is the **Reticulum License** — MIT-like plus no-harm and
  no-AI-training clauses — and the maintainer has said plainly that machine-generated
  reimplementations are unwelcome. The protocol is public domain; the code is not
  freely copyable. fr34aky's bridge documents this and consumes `rns` as a dependency
  rather than forking it. We would do the same.
- `balloon-fresh` **has no LICENSE file at root**, although its GitHub sidebar says
  MIT. That is a blocker for accepting outside contributions into anything shared
  from our side, and it is a ten-minute fix that has to happen first.

## Getting `fips-exit` onto a base station

The question that follows from [Reticulum is not an exit](reticulum-is-not-an-exit.html):
what would it actually take to put fr34aky's exit on a balloon base station, so the
balloon mesh is a path to the public internet.

The answer splits cleanly in two, and only one of them is about the exit at all.

### What the exit needs — it is all ordinary

From `fips-exit/docs/how-it-works.md`, an exit is a Linux host with:

- **a fips node with its TUN**, and **an uplink to the internet**;
- **`fips-exitd`** — raw sockets for next-header 4 and 41 on the mesh side, one TUN
  (`fipsexit0`) on the other. It admits a packet only from a listed client **and**
  only when the inner source is that client's own address, then routes the reply back
  to whoever the destination belongs to. No entry in the list, no traffic.
- **`fips-exit`** — the script: client list, routes to the TUN, NAT masquerade for
  both families, and an nftables table that lets clients reach the internet only —
  not the host, not its other networks, not each other — plus a TCP MSS clamp;
- Python 3, iproute2, nftables.

None of that cares what the mesh is made of. FIPS has a transport abstraction; whether
the far side arrives over UDP, Tor, or an LR2021 bridge is invisible to the daemon.
**So putting an exit on a base station is not an exit problem.**

Two constraints from the exit's own documentation that do bite:

- **The base station's uplink must not be behind carrier-grade NAT.** A client's inner
  IPv4 comes from `100.64.0.0/10` — carrier-grade NAT space, chosen so a client
  address cannot land inside a LAN. An exit whose own uplink *is* CGNAT can collide
  with its own clients, and the docs say plainly it should not be used as an exit.
  A 4G/5G base station uplink usually is CGNAT. That is a deployment constraint, not
  a code change, and it will surprise people.
- **The exit operator takes the abuse reports.** It is a public egress; the ISP
  letter arrives at the base station. fips-exit meters and sells packages, but it
  does not make anyone responsible for what a client sends.

### What the mesh needs — and the thing that actually blocks it

Our LR2021 transport already presents `mtu: 1400` to FIPS and fragments internally to
`radio_payload: 255`. The exit's tunnel packets are at most 1280 bytes, so they fit in
one FIPS frame and **never need the RFC 2473 outer fragmentation** the daemon exists
to handle. The MTUs line up. This part is fine.

The blocker is elsewhere, and it is not in either repo:

> **A raw packet pipe cannot be a relay.**

The `lr2021` transport is a *link*. It fragments a FIPS frame into radio packets, and
its ACK/NACK, dedup window and reassembly are between **two endpoints with link IDs**.
Read the config comments: `local_id must differ per node`, "peers must use opposite
parity (normally 1 and 2)". It is point-to-point by construction.

So a balloon in the middle cannot forward radio packets. If it did, the far end's ACK
would still be addressed to the *original* sender, which the balloon cannot deliver —
and the sender would retransmit forever. Making a balloon a relay means **terminating
one link and starting another**, and that protocol logic lives in the *host* crate
(`fips-lr2021`), not in the bridge firmware. The bridge is deliberately dumb: it does
not parse FIPS and holds no keys.

Three ways to resolve it, and only one is cheap:

| | What the balloon runs | Cost |
|---|---|---|
| **R1** | two `lr2021` link instances, forwarding FIPS frames between them | the host link logic ported to the S3 (no_std Rust); bridge stays dumb |
| **R2** | a full FIPS node — spanning tree, TreeAnnounce, 10 s heartbeats, 2 min rekey | heavy; FIPS's control plane is sized for IP links and lists radio as a *future* direction |
| **R3** | transparent radio repeater | does not work — the ACK model breaks, which is R1 by another name |

**R1 is the answer**, and it explains the ordering below: the bridge crate has to exist
and be trusted before a balloon can be anything but a very long cable.

### And then the number that decides whether it is usable

Duty cycle sets throughput, not modulation. Arithmetic from our own band table:

| Profile | Rate | Duty | Sustained average | In bytes/s |
|---|---:|---:|---:|---:|
| `eu868` 868.1 | 650 kbps | 1% | 6.5 kbps | **~810 B/s** |
| `eu868-high` 869.525 | 650 kbps | 10% | 65 kbps | **~8.1 kB/s** |
| `us915` 915.0 | 1300 kbps | none (DTS) | practical ~50% | **~80 kB/s** |

Before fragmentation overhead, ACK/NACK and CSMA backoff. So: on EU 868.1 a base
station exit is a **messaging and telemetry link** — 810 bytes a second, a single
1200-byte TCP segment costs 1.5 s of the time budget. On 869.525 it is marginal
browsing. In the US, where the limit is power and bandwidth rather than time, it is
a real albeit slow internet link.

This is the honest answer to "can the balloon mesh be used to reach the internet": yes,
and in Europe it is a text link unless you are on the 10% sub-band. Nobody should build
a product on the 2600 kbps number without doing this multiplication first.

## Each hop bills the next

The design that resolves the money question, and it is cleaner than either "TollGate
sells the exit" or "the exit sells everything": **every owner of a transport bills the
next.** The exit bills for gateway access. The balloon bills for transport to the exit.
Nothing tries to be one payment for a two-hop product.

```
client  ──pays──▶  balloon  ──pays──▶  exit  ──pays──▶  upstream ISP
        ◀─transport─        ◀─gateway──
```

That is a **transit chain**, and each hop is a real business: the balloon's cost is
launch and recovery, the exit's cost is bandwidth and abuse liability. Neither can price
the other's hop, which is exactly why collapsing them into one bill was wrong.

It also means TollGate is not displaced by `fips-exit-payd`. `fips-exit` is the *last*
hop, selling gateway access. The balloon is a *middle* hop selling transport. Different
products, same shape, and ADR-001 already decided the balloon runs the TollGate business
logic over the radio rather than a captive portal.

### What each end actually needs

Two roles that must not be confused, because they have different hardware constraints:

| | The exit (base station) | The balloon |
|---|---|---|
| Role | wallet + access control | seller of transport |
| Software | `fips-exit-payd` (mint self-test, wallet, HTTP 5170) | protocol-level payment over the radio |
| Why | it holds the money and settles | it cannot run a wallet, a mint test, or a web server |
| Hardware | any Linux box | flight payload: mass and power budgeted |

`fips-exit-payd`'s own docs say the mint self-test "opens two channels of a few sat with
itself" and "takes two to three minutes", and the wallet seed lives in
`/var/lib/fips-exit-payd/seed`. A balloon that reboots loses anything not in flash — so
the balloon must be a *seller* that accepts ecash and commits before granting access,
not a node running a wallet. ADR-001 already scopes exactly this: "Cashu payment logic —
token receive, validate, swap via `nucula` wallet", "no captive portal HTML", "no HTTP
server". Reuse that; do not ship the exit daemon to altitude.

### The hard parts, stated plainly

- **The unit of sale does not exist yet.** An exit sells gigabytes. A balloon pass is
  minutes. Transport to an exit that is only reachable for four minutes is not a
  quantity anyone can price with `PRICE_MSAT_PER_GB` — it needs its own unit, and the
  buyer needs to be told what happens when the pass ends mid-transfer.
- **Someone holds a float or the ecash is spent twice.** Client→balloon→exit is two
  payments. Either the client pays each hop separately (two wallets, two proofs, and the
  client must know both) or the balloon collects once and settles with the exit — which
  makes the balloon a float-holder, and puts the settlement risk on a thing that might
  not come back down.
- **Acceptance has to survive a power cycle.** Paid-for access must be committed to flash
  before it is granted, and "paid, then the balloon died" needs an answer that is not
  "pay again".
- **Channels are a draft and the two ends must agree on the revision.** A balloon and an
  exit that computed channels by different revisions open nothing, and the client is told
  which revision this exit has. That is tolerable for one exit; it is a support problem
  across a fleet.
- **A balloon must not look like an exit.** With `ACCESS=paid` the exit advertises price,
  packages and mints on the relays clients ask. If a balloon advertises the same way, a
  buyer will believe one payment bought both hops.

## What I would not do

- **Not fork `rnode-modem-core`.** Depend on it, or get it published, or send patches
  — but two copies of a protocol implementation is the failure mode this whole
  exercise is meant to avoid.
- **Not invent a bridge protocol.** Both projects independently arrived at a raw
  packet pipe that does not parse the layer above. That convergence is evidence; a
  third design would not be.
- **Not claim the 2.4 GHz numbers.** 20/20 reciprocal delivery with the zero-error
  gate red is an experiment with a boundary, not a result.


## The roadmap

Part A is the radio bridge, unchanged and first, because everything else depends on it.
Part B is the exit, and it is mostly assembly of things that already exist.

Every item is done when something specific is true, not when the code exists:

| Item | Done when |
|---|---|
| A1, A2, A3 | `run_mock_e2e.sh` reports 20/20 and the hardware acceptance scripts pass on the real board |
| A4 | the C6L runs its full 16-check acceptance unchanged, and the LR2021 runs FLRC under the same firmware |
| A5 | the FLRC airtime test passes and the 10% lock at 869.525 refuses a burst the LoRa ledger allowed |
| B1 | `fips-exit-client check` passes and an HTTP object larger than one mesh packet arrives byte-exact |
| B2 | measured goodput per band is recorded next to the arithmetic, and any gap is explained |
| B3 | a frame originates at node 1, crosses the balloon, and is answered by node 3 |
| B6 | a written transit contract names the counterparty and unit of sale per hop, and a balloon has accepted ecash, committed it to flash, and granted access across a reboot |

#### Part A — the radio bridge (Felix approved this prototype)

- [ ] **A0. Unblock.** Add a root `LICENSE` to `balloon-fresh` matching what GitHub
      already claims, plus a note where third-party code lives. Confirm with Aljaz in
      one message: MIT crate, welcome to depend on it and send patches, would he
      publish it standalone so it has a version and an issue tracker. Ask whether it is
      scoped host-agnostic from day one — `modem.feed()` already is, and the answer
      decides the `no_std` feature split.
- [ ] **A1. `lora-bridge-core`** at `reference/fips-lr2021/lora-bridge-core/`, modelled
      on `rnode-modem-core`: `frame` (our `A5 5A | type | len | payload | CRC16-CCITT`),
      `modem` (multi-session, same `Fed` shape), `profiles`, `stats`. **Wire protocol
      stays byte-identical** — this is a refactor of codec and routing, not a protocol
      change, so current firmware keeps working.
- [ ] **A2. Port the boards onto it**, one at a time: `esp32-bridge/main/main.cpp`
      (473 lines), then `rp2040-bridge/src/main.cpp` (535 lines). Gate each on the
      hardware acceptance scripts, not on compilation.
- [ ] **A3. Host tests green before and after**: `tests/host/run_mock_e2e.sh` (20/20)
      and the frame codec's loss / reorder / duplicate / timeout cases.
- [ ] **A4. The FLRC opcode**, in `docs/BRIDGE-OPCODES.md`: vendor range `0x70+` inside
      RNode KISS framing carrying `{modulation, bitrate_kbps, radio_payload_len, band}`.
      Existing command IDs untouched. Capability bit 4 in `HELLO_ACK` (bit 3 is
      `variable packet length`). Prove the C6L still works unchanged — if the LoRa-only
      path breaks, the design is wrong.
- [ ] **A5. Fix `airtime_ms()`.** It is LoRa symbol maths; an FLRC transmitter under
      `AirtimeLocks` believes it is duty-cycle compliant while it is not. Make it
      modulation-aware, test 511 B at 650 kbps, assert the 10% lock at 869.525 refuses
      a burst the LoRa-shaped ledger would have allowed. **Standalone PR to
      `Reticulum-rs`** — small, correct regardless of everything else, and the cheapest
      way to learn how he reviews.

#### Part B — the exit on a base station

- [ ] **B0. Decide the topology before touching code.** Two different products:
      *tethered* — balloon is a long cable from one ground station that also runs the
      exit (works today once A lands, no relay needed); and *relayed* — client near
      base station A exits at base station B through one or more balloons (needs R1).
      B1 is worth doing first and B3 is the one that needs R1.
- [ ] **B1. Lab-prove the tethered case.** One Linux host: fips + an LR2021 bridge +
      `fips-exit`. One client node across the radio, admitted by npub. Acceptance is
      the exit's own `fips-exit-client check` — it pings the exit over the mesh, pings
      a public address through it (small and large), and resolves a name — plus an
      HTTP fetch that is bigger than one mesh packet, so the MSS clamp and the
      fragment path are actually exercised.
- [ ] **B2. Record the real throughput**, per band, against the table above. Measure
      goodput for 1240-byte packets at `radio_payload: 255`, and count radio packets
      per FIPS frame. If 868.1 lands near 810 B/s the arithmetic is confirmed; if it
      does not, the fragmentation or ACK path is costing more than modelled and that
      is the finding.
- [ ] **B3. Port the `lr2021` link logic to the S3 (R1)** so a balloon can terminate
      two links and forward FIPS frames. Keep the bridge dumb — the relay lives above
      it, exactly as it does on a host. Prove it with three nodes and a frame that
      crosses both hops.
- [ ] **B4. Decide whether the balloon needs a FIPS *node* (R2).** Nothing above
      assumes it does. This is the expensive question and it stays deferred until B3
      shows where it actually hurts.
- [ ] **B5. Deployment reality for a base station**, as a written runbook, not code:
      uplink must not be CGNAT; who holds the abuse liability; what the operator's
      upstream terms say about resale; and a power/thermal note, since a base station
      is the one node that is not power-limited.
- [ ] **B6. Compose the transit chain; do not collapse it.** Each owner of a transport
      bills the next: the exit bills for gateway access, the balloon bills for transport
      to the exit. That is one product per hop, not two billing systems for one product,
      and it changes the earlier plan — TollGate is not replaced by `fips-exit-payd`, it
      becomes the second hop. See *Each hop bills the next* below, then:
      - [ ] **B6a. Write the transit contract** as a doc, not code: who is the
            counterparty per hop, what a balloon's unit of sale is (bytes? a time window?
            a bundle for a pass?), and what a buyer is told when the balloon's pass ends
            mid-transfer. A balloon pass is minutes; a package that outlives it is a
            promise the chain cannot keep.
      - [ ] **B6b. Decide who does the paying and who does the collecting.** The client
            pays the balloon; the balloon pays the exit. Either the client's ecash is
            spent twice (once per hop) or the balloon holds a float and settles. Write
            down which, because the float is capital and the risk is on the balloon.
      - [ ] **B6c. Do not put the exit's wallet on the balloon.** `fips-exit-payd` is a
            wallet, a mint self-test that opens two channels of itself and takes two to
            three minutes, and an HTTP service on 5170. That is not a flight payload.
            The balloon needs a *seller* — the protocol-level payment handling ADR-001
            already specifies with the `nucula` Cashu library, no browser and no HTTP —
            while the exit keeps the *wallet*. Two roles, two machines.
      - [ ] **B6d. Make the balloon's acceptance durable.** A balloon that reboots or
            dies mid-pass loses any state it did not commit. Whatever buys access has to
            be accepted exactly once across a power cycle, so payment state must be in
            flash before access is granted, and the loss case (paid, balloon died before
            delivery) needs an answer that is not "ask again".
      - [ ] **B6e. Reconcile with the exit's own advert.** With `ACCESS=paid` the exit
            already advertises price, packages and mints on the relays clients ask. A
            balloon selling transport must not present itself as the exit, or a buyer
            will think one payment bought both hops.

*Code: [`rnode-modem-core`](https://github.com/aljazceru/Reticulum-rs/tree/main/rnode-modem-core) ·
[`c6l-modem-idf`](https://github.com/aljazceru/Reticulum-rs/tree/main/firmware/c6l-modem-idf) ·
[`balloon-fresh/reference/fips-lr2021`](https://github.com/felixfelix-bot/balloon-fresh/tree/master/reference/fips-lr2021)*
