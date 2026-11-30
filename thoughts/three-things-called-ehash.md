---
title: Three things called ehash
description: Making both TollGate implementations support ehash turned out to mean inventing a token type twice — because the word names a live mint, a LoRa packet format nobody calls, and nothing at all in the Go module.
status: "Plan · 2026-11-30"
date: 2026-11-30
---

I was asked to make two TollGate implementations support **ehash**, revive the
interop tests that check whether they actually talk to each other, and teach the
installer to flash Bitaxes and ESP32 boards.

I read the three sources first. What I found changed the job.

![The audit: three things called ehash, and only one of them is written down](assets/ehash-audit.png)

## Three things, one name

The word turns up three times in this project, and they are not the same thing.

**Hashpool's ehash is live and earning.** That is what the post that prompted this
work announced: a Cashu mint at `mint.hashpool.dev` denominated in hashes,
converting to sats. It is real, it is running, and it exists in **none of our
repositories.**

**The ESP32's `ehash_relay` is a LoRa packet protocol.** Not Hashpool's token — a
wire format for a balloon relaying mining traffic to ground-based ASICs. A 9-byte
header, a CRC16-CCITT trailer, three message types: `TEMPLATE` down, `NONCE` up,
`PAYMENT` for ecash. It is 237 lines and **78 tests, all passing** — I built it and
ran it to be sure.

And nothing calls it. `main/CMakeLists.txt` has no `REQUIRES ehash_relay`, and there
is not one `ehash_` call site anywhere in `main/`. A tested component that builds and
is never linked is not support. It is a library on a shelf.

**`tollgate-module-basic-go` has no ehash at all.** I grepped every `.go` file and
every markdown file. Seven hits, and every one is a false positive — `deriveHash`, a
key-derivation helper, and `TestTokenFingerprintIsNotABareHash`, a test name that
happens to contain the letters.

So "make both support ehash" is not a port. It is **inventing an ehash token type
twice**, against a protocol that on our side is a plan document and a packet format
with no caller. `unit="hash"` appears nowhere in either repository.

## The gap that is actually there

There is a real interop gap, and it is narrower than the request implied:

```
  esp32 serves   /mining/job   +  /mining/share     (tollgate_api.c:781)
  esp32 calls    /mining/job   +  /mining/share     (remote_miner.c:107)
  Go module      — nothing. 404.
```

An ESP32 can mine through another ESP32. It **cannot** mine through a router
running our own Go gateway, because that gateway has no such routes. That is the
cross-implementation claim, and today it fails at the first hop.

The installer cannot flash either new device, for two different reasons:

| Device | Transport | What makes it work | Today |
|---|---|---|---|
| OpenWrt router | SSH | `sysupgrade`, `.apk` | **works** |
| ESP32 | USB serial | `esptool` | nothing |
| Bitaxe | *none* | a stratum URL | nothing |

A Bitaxe is an ESP32-S3 with a BM1366 ASIC. It does **not** run OpenWrt, so
`sysupgrade` cannot touch it — flashing is the wrong verb. What makes a Bitaxe a
TollGate client is pointing it at a pool and a worker name, and the installer
writing that config is the entire feature.

## The plan stacks

All three readings of ehash stack rather than compete:

- **W1** makes `ehash_relay` reachable, and proves one real relay hop on hardware.
- **W2** implements the two mining routes in the Go module against **one** contract
  file, so neither side can drift.
- **W3** defines the ehash token type in both, gated on a token buying access and a
  spent one being refused.

![The phase ladder: each phase is useful, none is sufficient](assets/ehash-phases.png)

Seven phases, each ending in a tested pull request to its own repository. Box
height is work, not importance. The marker sits on **P5** because that is the only
phase that answers the question actually asked — whether the two implementations
talk to each other. Everything before it is necessary and none of it is sufficient.

## Interop moves in with the hardware

`physical-router-test-automation` already owns router-visible evidence; its
engineering policy says so. The interop suite lands there rather than becoming a
second, divergent copy.

Six scenarios, each with a failure signal that is not just "it didn't work":

| # | Scenario | Failure signal |
|---|---|---|
| 1 | Laptop → ESP32 | no `kind:1022`; no internet after payment |
| 2 | Laptop → router | same |
| 3 | ESP32 → router (reseller) | auto-payment never fires |
| 4 | Router → ESP32 (reseller) | wallet balance unchanged |
| 5 | ESP32 ↔ ESP32 | no ehash token accepted |
| 6 | **Spent token, both sides** | acceptance instead of `21023` |

Scenario 6 is the one I most want to exist. Replay refusal is the check neither
implementation has ever run against the other, and it decides whether a token is
money or a suggestion.

The boards are already addressed in `esp32/boards.env` — three MACs, three SSIDs —
and leased through `lib/bench_lock.py`, so contention is settled before it starts.

## What would make this plan wrong

A plan with no failure condition is a wish:

- If Hashpool's `unit="hash"` tokens are **not** redeemable for sats at a rate an
  operator can price, then W3 is a dead end and ehash is only a mining accounting
  unit — useful, but not a payment rail.
- If cross-implementation payment works **only** because the Go module's mining API
  is unauthenticated, then the free-mining bootstrap is a hole a real deployment has
  to close, and the scenarios will say so out loud.
- If the Bitaxe cannot be configured without flashing, P7 changes shape. The
  evidence says a stratum URL is enough, which is exactly why it is scoped that way.

## Where this stands

The plan is open as a pull request against `physical-router-test-automation`. No
code yet, deliberately — the audit *is* the deliverable at this stage, because
implementing the original framing would have built an ehash token type on top of a
protocol nobody calls.

The next commit is W1: link the component, call it, and prove a hop.
