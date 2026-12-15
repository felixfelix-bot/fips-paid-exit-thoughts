---
title: One radio bridge, two stacks
description: "Reticulum-rs already contains the shared modem crate I was going to propose. What it offers, the FLRC extension questions, relay options, and the boundaries of authorized implementation."
status: "Analysis + authorized scope · 2026-12-15"
date: 2026-12-03
---

# One radio bridge, two stacks

I was going to propose a shared `lora-bridge-core` crate. Reading the code properly,
that proposal was late: **Aljaz already built it.** `rnode-modem-core` in
`aljazceru/Reticulum-rs` is the device half of the RNode KISS protocol, factored out
so that it is radio-agnostic and runs on a microcontroller behind a thin shim.

That is a better starting point than anything I would have written, because it is
already tested against a real host stack in CI, on the host, without hardware.

## What the bridge actually does

Before the collision claims, the scope. **A radio bridge is an adapter between
networking software and a radio.** Software hands it a packet; it transmits that
packet. A packet arrives; it hands the bytes back. It is not an internet exit, not a
payment system and not a mesh router.

It is worth separating two pieces that are easy to blur, because they fail
differently:

```text
                 HOST                                       HOST
    ┌───────────────────────────┐              ┌───────────────────────────┐
    │ applications              │              │ applications              │
    │ FIPS                      │              │ FIPS                      │
    │ link transport:           │              │ link transport:           │
    │   fragment / reassemble   │              │   fragment / reassemble   │
    │   ACK, retries, dedup     │              │   ACK, retries, dedup     │
    └─────────────┬─────────────┘              └─────────────┬─────────────┘
                  │ USB                                      │ USB
    ┌─────────────┴─────────────┐              ┌─────────────┴─────────────┐
    │ bridge firmware           │              │ bridge firmware           │
    │   configure the radio     │              │   configure the radio     │
    │   TX a packet / RX a      │              │   TX a packet / RX a      │
    │   packet, report status   │              │   packet, report status   │
    └─────────────┬─────────────┘              └─────────────┬─────────────┘
                  │ SPI                                      │ SPI
             ┌────┴────┐                                    ┌────┴────┐
             │ LR2021  │◀───────────── radio ──────────────▶│ LR2021  │
             └─────────┘                                    └─────────┘
```

**Bridge firmware** runs on the ESP32 or RP2040 next to the radio. It receives
configuration, configures frequency and modulation, transmits a packet, reports a
received packet, and reports status such as signal strength and errors. In this design
it does **not** interpret the payload as FIPS traffic, and it holds no endpoint keys.
A compromised bridge can still expose metadata, drop packets or disrupt service — it
is a smaller attack surface, not no attack surface.

**Host-side link transport** runs beside FIPS. It takes a FIPS frame, splits it into
radio-sized packets, reassembles what arrives, and runs the link's acknowledgements,
retries and duplicate suppression. Radio packet size and FIPS frame size are different
things; this layer is the adapter between them.

For the balloon project that division is the useful part. The airborne node needs the
hardware path to work — configure, transmit, receive, report — and that is what a bridge
is for. **Relay behaviour is a separate responsibility**: deciding which received
packets to forward, on which radio, when, suppressing duplicates, preventing loops and
scheduling half-duplex airtime. A bridge alone does not make a balloon a relay, and a
relay alone does not make a balloon an exit.

| Piece | Question it answers |
|---|---|
| Radio bridge | "Transmit or receive these bytes." |
| Relay | "Forward these bytes toward another station." |
| FIPS | "Which peers are authenticated, and where does a packet go next?" |
| Internet exit | "Forward a customer's traffic onto the public internet." |
| TollGate | "Authorise, meter and settle the service being sold." |

Mesh-only traffic needs the first three and neither of the last two. That is why
payment and exit questions are in
[Balloon transport and recursive payments](balloon-payments.html), not here.

## What is in it

The device crate is no_std + alloc. The earlier 4,297-line total incorrectly included the 3,322-line host client; the four device-module counts below total 925 and need rechecking against a pinned revision:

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

A KISS extension is one candidate, not a complete interoperability design. Verify
opcode allocation, negotiation, host behavior and modulation-specific configuration
before claiming compatibility; RNodeMulti already occupies commands in `0x70+`.

A second correction, because I got it wrong in conversation first: I claimed classic
KISS caps payload at 255 bytes and 511-byte FLRC would need an extension. It does
not. `frame.rs` already sets `MAX_PAYLOAD = 512`, and RNode's own data frames are
escaped and carry the hardware MTU. A 511-byte FLRC frame fits today. **The payload
length alone is not the blocker. End-to-end payload limits still need verification.**

## Airtime accounting for a future FLRC extension

`radio.rs::airtime_ms()` is LoRa symbol maths:

```rust
let symbol_ms = (1u32 << (sf as u32)) as f32 * 1000.0 / bw_hz;
```

This LoRa calculation is not evidence of a current FLRC bug: FLRC support is not
established here. A future extension must model FLRC airtime and test its locks
against measured airtime. Band rules, occupied bandwidth and deployment legality
need independent verification; the ledger alone cannot prove compliance.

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
  is a pipe, which separates radio handling from endpoint keys; a compromised bridge can still
  expose metadata, drop packets or disrupt service.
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
- `balloon-fresh` has MIT licenses at the [root](https://github.com/felixfelix-bot/balloon-fresh/blob/839129f0dcb65d49e2554894580f00cb7ac037be/LICENSE)
  and in [`libraries/bridge-core`](https://github.com/felixfelix-bot/balloon-fresh/blob/839129f0dcb65d49e2554894580f00cb7ac037be/libraries/bridge-core/LICENSE),
  verified on the remote default branch on 2026-12-15. The earlier absence claim
  was wrong. Third-party file provenance still needs checking before reuse.

## Deployment and payments are separate

See [Balloon transport and recursive payments](balloon-payments.html) for topology,
Linux versus standalone ESP32 deployment and inclusive quotes.
[ADR-157](https://github.com/felixfelix-bot/balloon-fresh/blob/839129f0dcb65d49e2554894580f00cb7ac037be/docs/adr/157-byte-metered-billing.md)
chooses bytes via TIP-01 `metric`/`step_size` and bills retransmissions per crossing.
P3 credit bounds, P4 ACK payer policy and failed-delivery remedies remain open.
An existing direct radio link can be evaluated without a new shared crate.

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

Implementation was authorized on 2026-12-04, but A1/A2 board-port work and crate
publication remain explicitly deferred; existing C++ firmware stays. The candidate
roadmap below is not authorization to expand that scope. Host experiments do not
prove real payments or radio hardware compatibility; the latter needs real-board evidence.


#### Candidate shared-library work

- [ ] **A0. Verify reuse terms and scope.** Root and bridge-core MIT licenses verified; check third-party
      provenance and agree with Aljaz on dependency/publication and host/no_std boundaries.


- [ ] **A1. Deferred — proposed extraction/publication, not a board-port authorization.** `lora-bridge-core` at `reference/fips-lr2021/lora-bridge-core/`, modelled
      on `rnode-modem-core`: `frame` (our `A5 5A | type | len | payload | CRC16-CCITT`),
      `modem` (multi-session, same `Fed` shape), `profiles`, `stats`. **Wire protocol
      stays byte-identical** — this is a refactor of codec and routing, not a protocol
      change, so current firmware keeps working.
- [ ] **A2. Deferred — port the boards onto it**, one at a time: `esp32-bridge/main/main.cpp`
      (473 lines), then `rp2040-bridge/src/main.cpp` (535 lines). Gate each on the
      hardware acceptance scripts, not on compilation.
- [ ] **A3. Host tests green before and after**: `tests/host/run_mock_e2e.sh` (20/20)
      and the frame codec's loss / reorder / duplicate / timeout cases.
- [ ] **A4. Design compatibility before opcodes.** Inventory RNode and RNodeMulti
      allocations; `0x70+` is not a safe unused range. Specify negotiation and unknown-
      command behavior. Balloon `HELLO_ACK` is a different protocol, not RNode negotiation.
      Done when old LoRa hosts and boards pass unchanged and extension cases are tested.
- [ ] **A5. Specify future FLRC airtime accounting.** Not a current FLRC bug claim.
      Done when calculation and lock tests agree with measured airtime and reviewed rules.



<figure class="wide-scroll">
<img src="assets/balloon-protocol-boundaries.svg" alt="Four layers left to right: host stack, protocol and sessions (a candidate lora-bridge-core, not built), board driver, radio. Below them two separate serial wire formats side by side: balloon framing with its A5 5A header and CRC16, and RNode KISS with 0xC0 framing and a 255-byte cap. A dashed note states no shared session core or serial framing is claimed." width="920" height="540" style="width:920px;max-width:100%;height:auto">
<figcaption>Host stack → protocol + sessions (candidate lora-bridge-core, not built) → board driver → radio. Balloon serial framing and RNode KISS remain distinct until compatibility is proven; no shared session core or serial framing is claimed here.</figcaption>
</figure>



*Code: [`rnode-modem-core`](https://github.com/aljazceru/Reticulum-rs/tree/main/rnode-modem-core) ·
[`c6l-modem-idf`](https://github.com/aljazceru/Reticulum-rs/tree/main/firmware/c6l-modem-idf) ·
[`balloon-fresh/reference/fips-lr2021`](https://github.com/felixfelix-bot/balloon-fresh/tree/master/reference/fips-lr2021)*


## Approval gate and pending decisions

Implementation is authorized within the agreed scope, not as a blanket board-port
or publication approval. A1/A2 and crate publication stay deferred; C++ stays.
- [ ] Obtain separate approval before resuming A1/A2 board-port or publication work.
- [ ] Decide wire compatibility and negotiation only after opcode/allocation review.
- [ ] Approve test evidence: pinned host tests, unchanged LoRa acceptance, loss/reorder/
      duplicate/timeout cases, FLRC configuration and measured airtime.
- [ ] Embed the boundary illustration inline and verify desktop/mobile rendering later.
- [ ] Keep deployment and commercial decisions in [Balloon payments](balloon-payments.html).
