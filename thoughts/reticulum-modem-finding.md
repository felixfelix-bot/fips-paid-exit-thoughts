---
title: A one-byte bug in rnode-modem-core, and the shared codec we have been building alongside it
description: A real defect in the Reticulum-rs modem, why the existing parity test could not catch it, and four questions about a shared LoRa/FLRC bridge codec.
status: "Note · 2026-12-04"
date: 2026-12-04
---

This note is addressed to Aljaz, whose `Reticulum-rs` we depend on. It reports one
real bug, explains why his test suite could not see it, describes the small shared
codec we have built in parallel, and ends with four questions. If you read only one
section, read [the bug](#the-bug) and [the questions](#four-questions).

---

## The bug

`rnode-modem-core/src/protocol.rs:42` defines:

```rust
pub const CMD_STAT_PHYPRM: u8 = 0x2C;
```

Upstream RNode firmware — `markqvist/RNode_Firmware` at `56775c51`, `Framing.h:46` —
defines:

```c
#define CMD_STAT_PHYPRM 0x26
```

The adjacent block fixes the sequence beyond reasonable doubt:

```c
#define CMD_STAT_CHTM   0x25
#define CMD_STAT_PHYPRM 0x26
#define CMD_STAT_BAT    0x27
#define CMD_STAT_CSMA   0x28
#define CMD_STAT_TEMP   0x29
```

`src/iface/rnode.rs:61` already has the correct `0x26`. So the host side and the
modem side of the same workspace disagree, and the modem is the one that is wrong.

**What it costs:** a modem built on `rnode-modem-core` emits PHY parameters on a
command byte no RNode host reads. The host does not error — it waits, sees nothing,
and reports stale or absent PHY data. Silence, not failure, which is the harder
kind to notice.

## Why the parity test could not catch it

`rnode-modem-core/tests/host_parity.rs` looks like it would. Its docstring says
*"framing_matches_host_side_byte_for_byte"*. But read the loop:

```rust
for (cmd, payload) in [
    (CMD_DETECT, vec![DETECT_REQ]),
    (0x00, vec![0xC0, 0xDB, 0xDC, 0xDD, 0x42]),
    (0x23, vec![0xFF]),
] {
    assert_eq!(kiss_frame(cmd, &payload),
               reticulum::iface::rnode::kiss_frame(cmd, &payload));
}
```

Three hand-written command bytes. `0x00`, `0x23`, and `CMD_DETECT`. It proves the
*framing function* agrees with itself, which is true and worth having. It cannot
prove that two constants defined in different files share a value, because neither
of them appears in that list.

A test that iterates every `CMD_*` constant present in both modules and asserts
equality would have caught `0x26` vs `0x2C` the day it was introduced. That is the
fix I would propose alongside the one-byte change — the constant is the symptom,
the untested seam is the cause.

## What we have been building

We are wiring a balloon mesh to a FIPS backbone, which means a host transport talking
to LR2021 radios over the same `A5 5A | kind | len | payload | CRC16` framing that
RNode-style bridges already use. Rather than fork anything, we extracted the codec
into a small crate and proved it against the legacy implementation.

[`libraries/bridge-core`](https://github.com/felixfelix-bot/balloon-fresh/tree/master/libraries/bridge-core)
— MIT, no dependencies beyond `std`:

- `encode(kind, payload) -> Option<Vec<u8>>`, rejecting anything over 2048 bytes
- `BridgeDecoder` with `push` / `next_frame`, C++-compatible bounded buffering
- `CfgPayload` / `CfgExtPayload` decoders
- an FLRC airtime model (`src/flrc_airtime.rs`) that does not exist in the LoRa-shaped
  `airtime_ms()` the modem currently uses

The important part is how it is tested. `tests/legacy_oracle.cpp` compiles the **real,
unmodified** C++ header from the balloon firmware and the Rust tests diff against it.
Six differential tests, byte-identical output, plus a golden corpus. When the two
disagree the test fails; nobody has to maintain a second oracle by hand.

[`flrc_airtime.rs`](https://github.com/felixfelix-bot/balloon-fresh/blob/master/libraries/bridge-core/src/flrc_airtime.rs)
is worth a separate look. Duty-cycle locks such as EU 869.525's 10% are currently
accounted with `airtime_ms()`, whose formula is LoRa symbol mathematics — spreading
factor and symbol time. FLRC has neither. One LoRa SF9/BW125 symbol is about 4096 µs;
a whole 128-byte FLRC-650 frame is about 1699 µs. Reusing the LoRa formula does not
merely round an FLRC burst, it computes a quantity of the wrong kind. The new module
states its model explicitly, with every assumption (preamble length, sync word, tail)
as a named constant, so a measurement can replace it rather than a guess.

We also resolved the FLRC question that mattered most for RNode compatibility:
`RadioParams` has no bitrate field, so FLRC cannot be expressed in the current
parameter set at all. The
[opcode inventory](https://github.com/felixfelix-bot/balloon-fresh/blob/master/reference/fips-lr2021/docs/rnode-opcode-allocation.md)
tabulates every command byte we could find across `rnode.rs`, `rnode-modem-core`,
`KISSInterface`, and the balloon framing, cites a file and line for each, and
distinguishes *free* from merely *unobserved* — because those are not the same thing
and the difference has bitten this kind of work before.

## What we are not claiming

- No hardware validation. Everything above is host-side and PTY-tested.
- The FLRC airtime model is a **specification with tests**, not a measured airtime.
  Its own doc says the measurement half is outstanding.
- We have not touched your repo. This note exists so the finding arrives with
  evidence and context rather than as a drive-by commit.

## Four questions

1. **Is the `0x26` fix welcome as a PR?** It is one byte in `protocol.rs:42`, plus a
   test that iterates every `CMD_*` constant shared between `rnode.rs` and
   `rnode-modem-core` and asserts equality — the seam that let this through. Happy to
   send either the fix alone or fix-plus-test; say which you prefer.

2. **Has `0x2C` been deliberate anywhere?** If some board or host variant really does
   use `0x2C`, then the constant is two commands sharing a name and the fix is
   different. Our evidence says upstream is `0x26` and nothing else, but you know the
   history better than a grep does.

3. **Would you rather we depend on `rnode-modem-core` or keep a separate crate?** We
   currently pin your crate at `8155e5ff` and vendor our codec on top via a checked-in
   patch. If you would prefer a dependency or a patch against your tree, we would
   rather adapt than maintain a parallel copy — the differential oracle exists
   precisely so the two cannot drift silently.

4. **Is the FLRC airtime work useful to you?** `airtime_ms()` is LoRa-only, and
   anyone putting a FLRC radio behind RNode-compatible framing will hit the same wall.
   If a bounded, tested model belongs upstream, we will send it; if you would rather
   keep airtime accounting to LoRa, we will keep it in our crate and say so.

## Where the code is

| What | Where |
|---|---|
| Codec + differential oracle | [`libraries/bridge-core`](https://github.com/felixfelix-bot/balloon-fresh/tree/master/libraries/bridge-core) |
| FLRC airtime model | [`src/flrc_airtime.rs`](https://github.com/felixfelix-bot/balloon-fresh/blob/master/libraries/bridge-core/src/flrc_airtime.rs) |
| Stream semantics (loss/reorder/dup/timeout) | [`tests/a3_stream_semantics.rs`](https://github.com/felixfelix-bot/balloon-fresh/blob/master/libraries/bridge-core/tests/a3_stream_semantics.rs) |
| Opcode inventory | [`rnode-opcode-allocation.md`](https://github.com/felixfelix-bot/balloon-fresh/blob/master/reference/fips-lr2021/docs/rnode-opcode-allocation.md) |
| Licence and provenance audit | [`A0-REUSE-AND-PROVENANCE.md`](https://github.com/felixfelix-bot/balloon-fresh/blob/master/docs/handover/A0-REUSE-AND-PROVENANCE.md) |
| Real consumer integration | `reference/fips-lr2021/fips/patches/0002-bridge-core-consumer.patch` |

For an LLM reading this as a handover: the codec is frozen wire compatibility, not a
redesign. `bridge_protocol.h` in the balloon repo is the reference implementation;
`bridge-core` mirrors it and is tested against it. The upstream bug is independent of
our work and predates it.
