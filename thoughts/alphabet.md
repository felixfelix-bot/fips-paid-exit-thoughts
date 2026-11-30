---
title: The alphabet, settled
description: freaky's A / B / C, indexed on how much the arriving client knows — written down once so the notes stop re-defining it, and what the letters do not distinguish.
status: "Reference · 2026-11-30"
date: 2026-11-30
---

# The alphabet, settled

Written down once so the notes stop re-defining it. Every post links here.

## freaky's A / B / C — the vocabulary we use

Indexed on **how much the arriving client knows**. These stack: each level adds a
capability and subsumes the one below.

| | Name | The client | Who meters |
|---|---|---|---|
| **A** | client knows FIPS | runs a fips node; finds exits itself, globally by Nostr or locally by mDNS | the exit, per key-derived address |
| **B** | a phone IS the exit | one Android is the exit, another finds it by mDNS over the shared Wi-Fi and connects directly | the phone-exit, per peer identity |
| **C** | client knows only IP | a laptop, a TV, an ESP32 — nothing installed | TollGate itself, or nobody if it is open |

All three can run **at the same time on one router**, because they are three levels
of client awareness arriving at one gate, not three competing designs.

## What this replaces

An earlier set of notes used a different pair of letters, indexed on **whether the
customer holds a key**:

- old "Model A" = the customer runs FIPS and is a peer → **this is A**
- old "Model B" = the customer is keyless and gets carried → **this is C**
- "A′" (a phone selling) → **this is B**

The collision is worth remembering rather than erasing, because it is exactly how
two consistent people spent a conversation disagreeing: see
[Same letters, different questions](three-letters.html).

## Two distinctions that the letters do not carry

**C splits in two, and only one of them is work.** C-metered needs TollGate to
become a billing system — who bought which package, and how much they used. C-open
is a sponsored hotspot with a fips uplink: everybody on the LAN gets out, nobody is
billed. Same transport, no shared implementation beyond it.

**The transport underneath is separate from the lettering.** Whether a device holds
a key at all is a hardware fact: an ESP32 has no fips node and no Rust toolchain for
xtensa, so it can only ever be an A/B customer if something carries it — which is
the definition of C.
