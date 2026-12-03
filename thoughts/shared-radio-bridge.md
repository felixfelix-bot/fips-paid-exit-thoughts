---
title: One radio bridge, two stacks
description: "Reticulum-rs already contains the shared modem crate I was going to propose. Here is what it is, the one field that makes FLRC unrepresentable on it, and a checklist for making it ours."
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

## The checklist

Ordered so that each step is independently useful and nothing depends on an upstream
decision that may not come.

### 0. Unblock (before any code)

- [ ] Add a root `LICENSE` to `balloon-fresh` matching what GitHub already claims, and
      a per-directory note where third-party code lives.
- [ ] Confirm `rnode-modem-core`'s licence boundary with Aljaz in one message: MIT
      crate, are we welcome to depend on it and send patches, and would he publish it
      as a standalone crate so it has a version and an issue tracker.
- [ ] Ask him the scoping question directly: host-agnostic from day one, or
      Reticulum-shaped? His `modem.feed()` is already agnostic; the answer decides
      whether the crate gets a `no_std` feature split or stays as it is.

### 1. `lora-bridge-core` in `balloon-fresh` (the prototype Felix approved)

- [ ] Add `reference/fips-lr2021/lora-bridge-core/` as a library crate, modelled on
      `rnode-modem-core`: `frame` (our `A5 5A | type | len | payload | CRC16-CCITT`),
      `modem` (multi-session, same `Fed` shape), `profiles` (the band table),
      `stats`.
- [ ] Keep the existing wire protocol byte-identical. The current `esp32-bridge` and
      `rp2040-bridge` firmware must keep working against the current host; the crate
      is a refactor of the codec and routing, not a protocol change.
- [ ] Port `esp32-bridge/main/main.cpp` (473 lines) and `rp2040-bridge/src/main.cpp`
      (535 lines) onto the crate, one board at a time, with the hardware acceptance
      scripts as the gate.
- [ ] Host tests: the mock end-to-end (`tests/host/run_mock_e2e.sh`, 20/20) and the
      frame codec's loss/reorder/duplicate/timeout cases must pass before and after.

### 2. The FLRC opcode (the actual interop piece)

- [ ] Write `docs/BRIDGE-OPCODES.md`: vendor range `0x70+` inside RNode KISS framing,
      carrying `{modulation, bitrate_kbps, radio_payload_len, band}`. Keep every
      existing command ID untouched so `rnsd` and sideband do not notice.
- [ ] Implement it on both sides behind a capability bit in the existing
      `HELLO_ACK` — 16 bits are already there, bit 3 is `variable packet length`, so
      FLRC wants bit 4.
- [ ] Prove it end-to-end: his C6L (SX1262, LoRa only) still works unchanged; the
      LR2021 runs FLRC on the same firmware generation. If the C6L path breaks,
      the opcode design is wrong.
- [ ] Only then propose it upstream to RNode / `rns` as an optional extension, with
      the two-hardware evidence attached.

### 3. Fix the airtime maths (do this early, it is a bug)

- [ ] Make `airtime_ms()` modulation-aware: LoRa symbol maths where `sf`/`cr` apply,
      `len / bitrate` plus preamble and turnaround where FLRC does.
- [ ] Test it: an FLRC 511-byte frame at 650 kbps has a computable airtime; assert the
      function lands within a tight band of it, the way the existing SF9/BW125 test
      does for LoRa.
- [ ] Assert the EU duty-cycle locks actually gate on FLRC profiles — a 10% lock at
      869.525 must refuse a burst that a LoRa-shaped ledger would have allowed.
- [ ] Send this as a standalone PR to `Reticulum-rs`. It is small, it is correct
      regardless of what happens to anything else, and it is the cheapest way to find
      out how he reviews.

### 4. Only if 1–3 land

- [ ] Decide the exit question separately — see
      [Reticulum is not an exit](reticulum-is-not-an-exit.html). The base station
      runs `fips-exit`; we do not write one.
- [ ] Revisit whether a balloon should hold a FIPS *node* rather than relay frames.
      Nothing in this checklist assumes it does, and it is the expensive question.

## What I would not do

- **Not fork `rnode-modem-core`.** Depend on it, or get it published, or send patches
  — but two copies of a protocol implementation is the failure mode this whole
  exercise is meant to avoid.
- **Not invent a bridge protocol.** Both projects independently arrived at a raw
  packet pipe that does not parse the layer above. That convergence is evidence; a
  third design would not be.
- **Not claim the 2.4 GHz numbers.** 20/20 reciprocal delivery with the zero-error
  gate red is an experiment with a boundary, not a result.

*Code: [`rnode-modem-core`](https://github.com/aljazceru/Reticulum-rs/tree/main/rnode-modem-core) ·
[`c6l-modem-idf`](https://github.com/aljazceru/Reticulum-rs/tree/main/firmware/c6l-modem-idf) ·
[`balloon-fresh/reference/fips-lr2021`](https://github.com/felixfelix-bot/balloon-fresh/tree/master/reference/fips-lr2021)*
