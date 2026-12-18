---
title: "8. Measuring NUT-501: proof sizes, desktop timings, and the ESP32-S3"
description: "What the Cashu NUT-501 reference code actually costs: measured proof lengths and timings on a laptop, and the full VOLE-in-the-Head prove/verify path measured on an ESP32-S3."
status: "Measurements · reference implementation, not audited, numbers from one host and one board"
date: 2026-12-18
---

# Measuring NUT-501: proof sizes, desktop timings, and the ESP32-S3

This is the measurement companion to [lesson 7](pq-blind-cashu.md). Lesson 7 said what NUT-501 *is*; this page reports what the reference implementation at `a1denvalu3/vole-mole` branch `cashu-nut-501` (`b2671e7`) actually *costs* when run.

All numbers come from the committed harness at
[`felixfelix-bot/cashu-pq-esp32`](https://github.com/felixfelix-bot/cashu-pq-esp32); the raw JSON is in its `results/` folder. One desktop host, one board, one build. Treat them as an order of magnitude, not a benchmark suite.

**Nothing here is a security claim.** The code is an unaudited draft, NUT-501 is not merged, and no parameter was changed to make a number fit.

## What was measured

The harness is `harness/bench_cashu_pq.c`. It calls only the plain C ABI (`cashu_c.h`), so the same file compiles for a laptop and can be cross-compiled. Per batch size `k` in {1, 2, 4, 8, 16}:

- **`blind`** — wallet-side commitment `B_pq` from the secret `x` and blinding value `r_pq`.
- **`sign`** — mint-side, deterministic UOV preimage `C_pq_` (119 bytes).
- **`verify_issuance`** — wallet-side check that `C_pq_` is a valid signature.
- **`prove`** — wallet-side VOLE-in-the-Head proof generation for `k` notes at once.
- **`verify`** — verifier-side proof check.

Plus one-time key work: expanding the 32-byte seed into the 46,591-byte compressed public key, and expanding keys into the heap handles the API expects.

## Desktop: proof sizes and timings

Host: Intel Core i5-8350U (2018, 4 cores / 8 threads), Ubuntu 24.04, GCC 14.2, `-O1`, single-threaded, AVX2 Keccak backend disabled. (The `-O1` build was used because the optimized default crashed; the cause is explained under the build caveat below, and an optimized build is measured there too.)

| notes `k` | proof bytes | prove (ms) | verify (ms) | sign (µs) | verify-issuance (µs) |
|---|---|---|---|---|---|
| 1 | 9,109 | 13.1 | 10.0 | 44 | 27 |
| 2 | 15,522 | 20.9 | 15.6 | 88 | 49 |
| 4 | 28,348 | 35.9 | 27.0 | 156 | 90 |
| 8 | 54,000 | 69.3 | 49.9 | 290 | 178 |
| 16 | 105,304 | 131.1 | 94.8 | 555 | 364 |

One-time costs: `pk_from_seed` 2.2 ms, `sk_new` 2.0 ms, `pk_new` 0.5 ms.

Two things to read off this table:

1. **The proof lengths match the spec exactly.** `2,696 + 6,413·k` bytes: 9,109 for one note, 15,522 for two, 105,304 for sixteen. That is the cost you pay in a token, on the wire, and in QR code area.
2. **Proving is the wallet's problem, verification the mint's.** Verifying one note is ~10 ms on this CPU; proving it is ~13 ms. Both grow linearly in `k`, and batching 16 notes costs about 10× one note rather than 16× — the shared VOLE tree.

That is *not* the only way to run it: a CPU with the AVX2 Keccak path enabled, or the original `-O3` build, should be faster. But on this machine the optimized build crashes, so `-O1` is the number I could stand behind — until the cause was found (next section) and an optimised build working.

## The build caveat you should know before trusting anyone's benchmark

The upstream default build (`-march=native`, AVX2 Keccak assembly) **compiles but segfaults inside `cashu::prove`** on this host, with the crash inside `KeccakP1600_AVX2_AddBytes`, called from the FAEST VOLE check (`kos_vole_check_both` ← `voleith_vole_gen`). The upstream `examples/cashu.cpp` built against the same library crashes at the identical frame, so it is not the harness or its calling convention.

I tried the obvious things:

- disabling the AVX2 Keccak backend and using the plain-64-bit one — still segfaults, at `-O3` and `-O2`;
- `-O1` — runs correctly (those are the numbers above);
- `-O0` debug — runs, ~40× slower (kept in `results/2026-12-17-desktop-debug-o0.json` as a sanity check);
- clang 18 — fails earlier, on `std::expected` against this host's libstdc++ 14.

So the crash is an optimization-sensitive bug in the prover path, not in the parameter choices. It would be worth reporting upstream with the stack trace. Anyone benchmarking `cashu-nut-501` on x86-64 should check whether they are on `-O3` and whether their numbers survived a correctness check.

### The cause, isolated: `[[assume]]` on a debug assertion under `NDEBUG`

Further bisecting found the mechanism, and it is not the AVX2 backend at all.
`subprojects/faest-arch-opt/util.hpp` defines the assertion macro two ways:

```c
#ifndef NDEBUG
#define FAEST_ASSERT(x) assert(x)
#else
#define FAEST_ASSERT(x) [[assume(x)]]
#endif
```

With `NDEBUG` (every release build) each `FAEST_ASSERT` becomes a `[[assume]]`
— a promise to the compiler that the condition is true. At `kos_vole_check_both`
one of those conditions does not hold at the call site, so gcc-14 optimises on a
false promise and the null pointer (`rsi = 0`) reaches
`KeccakP1600_AVX2_AddBytes`. A build matrix confirms it:

| build | `NDEBUG` | assertion is | result |
|---|---|---|---|
| debug (`-O0`) | no | `assert()` | `test_cashu` passes (53 s) |
| debugoptimized (`-O2 -g`) | no | `assert()` | `test_cashu` passes (1.6 s) |
| plain `-O2` | yes | `[[assume]]` | segfault |
| release `-O3` | yes | `[[assume]]` | segfault |
| release `-O3`, `-Db_ndebug=false` | no | `assert()` | `test_cashu` 3/3 passes (2 s) |

The fork's own `tests/test_cashu` fails this way too, so anyone trying to
reproduce the NUT-501 test vectors in an optimised build hits it. The practical
workaround is `-Dbuildtype=release -Db_ndebug=false`: optimised code with the
assertions left in. Measured that way on the same i5-8350U, from the committed
JSON (`results/desktop-x86_64-i5-8350u-release-asserts.json`):

| notes `k` | proof bytes | prove (ms) | verify (ms) | sign (µs) | verify-issuance (µs) |
|---|---|---|---|---|---|
| 1 | 9,109 | 9.8 | 7.7 | 44 | 24 |
| 2 | 15,522 | 16.4 | 12.9 | 105 | 54 |
| 4 | 28,348 | 31.7 | 24.8 | 197 | 117 |
| 8 | 54,000 | 53.0 | 43.8 | 358 | 205 |
| 16 | 105,304 | 114.3 | 85.4 | 693 | 407 |

Three further runs of the same build (raw in
`results/2026-12-18-desktop-release-asserts-run{1,2,3}.json`) gave prove
9.4–12.3 ms and verify 7.5–8.6 ms at k=1: the spread between runs on this
eight-year-old laptop is roughly 20–30 %. So the optimised `-O1` table above and
this `-O3`-with-asserts table are the same measurement within noise — both land
at ~10 ms prove / ~8–10 ms verify per note. Read these as an order of magnitude,
not a benchmark.

## ESP32-S3: UOV half measured

Board: ESP32-S3 (QFN56, rev v0.2), 8 MB octal PSRAM, 16 MB flash, **160 MHz** (the probe's `sdkconfig` sets `CONFIG_ESP_DEFAULT_CPU_FREQ_MHZ_160`; `cpu_start: cpu freq: 160000000 Hz` in the boot log), ESP-IDF 5.4.1, on `/dev/ttyACM1`. Built with `pqov`'s `ref` implementation cross-compiled `-O2 -mlongcalls` (`ref` avoids the AVX2/NEON paths). Measured on-device:

| operation | time |
|---|---|
| `generate_keypair_pkc` (keygen, once) | **3.58 s** |
| `expand_pk` (load 46,591-byte compressed key into the expanded map) | **283 ms** |
| `ov_derive_preimage` (mint-side blind sign) | **59.7 ms** |
| `ov_publicmap_ct` (issuance verification) | **62.3 ms** |

Correctness was checked on-device: `verify_matches_target: true` — the public-map evaluation at the derived preimage equals the target.

## ESP32-S3: the VOLE-in-the-Head proof path, finally measured

This is the number that did not exist anywhere before: the **full** post-quantum path — UOV blind signature **plus** the FAEST/PoMFRIT VOLE-in-the-Head proof — running on a microcontroller, with a proof the verifier accepts.

Getting there needed a **scalar FAEST backend**, because `faest-arch-opt` ships only `avx2/` and `aarch64/` SIMD backends behind `#error "unsupported architecture"`. So I wrote one (about 1,000 lines across `block`, `gfsmall`, `transpose`, `transpose_secpar`, `polynomials`, `aes`, `constants`): software AES with a computed S-box and MixColumns, carry-less multiply emulated bitwise (no CLMUL on Xtensa), Eklundh bit transposes with explicit byte copies. Four gotchas, each of which stopped a build:

- **Assert the asserts on.** `FAEST_ASSERT(x)` is `assert(x)` with asserts on and `[[assume(x)]]` under `NDEBUG`; build with `-Db_ndebug=false` or the optimizer produces a null pointer, exactly as on x86-64 above.
- **`randomness_os.c` had no embedded branch** — it ended in `#error "Unsupported OS!"`. Added an ESP32 branch calling `esp_fill_random`.
- **xkcp's plain-64bits Keccak needs `-O2`, not `-O3`.** At `-O3` the assembler says `cannot find suitable trampoline` even with `-mlongcalls`.
- **`-mtext-section-literals`**, or the linker rejects the huge Keccak function with `lz32r: literal target out of range`.

The scalar backend was validated on the host first: the fork's own `tests/test_cashu` passes (121.8 s) and a standalone check verifies proofs at k=1, 2 and 4. Then cross-compiled and run on the board:

| k | proof B | blind | sign (mint) | verify issuance | **prove (wallet)** | **verify (mint/any)** | verified |
|---|---|---|---|---|---|---|---|
| 1 | 9,109 | 223 µs | 59.98 ms | 62.62 ms | **95.84 s** | **79.93 s** | true |
| 2 | 15,522 | 382 µs | 119.43 ms | 125.21 ms | **187.41 s** | **131.10 s** | true |
| 4 | 28,348 | 717 µs | 238.38 ms | 250.38 ms | **307.13 s** | **236.01 s** | true |

One-time costs: keygen from seed **5.42 s**, `sk_new` **5.42 s**, `pk_new` (expand the 46,591-byte key into the 321 KB map) **1.82 s**.

### The device proof is byte-identical to the host proof

Timings on a shared board are noisy, so the correctness check was made stronger than a verify flag. With a fixed 16-byte prove seed the proof bytes are deterministic; a second run on the board produced, and an x86-64 run of the same scalar backend produced, the same FNV-1a hash of the proof:

| k | proof B | prove (this run) | verify | verify_ok | fnv1a device | fnv1a x86-64 |
|---|---|---|---|---|---|---|
| 1 | 9,109 | 123.79 s | 80.68 s | 1 | `a58a1b4aba5eba96` | `a58a1b4aba5eba96` |
| 2 | 15,522 | 270.87 s | 134.72 s | 1 | `35d1663ef8bdcb1b` | `35d1663ef8bdcb1b` |

So the scalar FAEST backend returns the same proof bytes on Xtensa and on x86-64, and the verifier accepts them on device. Note the run-to-run spread in prove at k=1: 95.84 s and 123.79 s on two builds/flashes of the same code — single samples, not medians.

**How to read this.** At k=1 the wallet is looking at ~96 s to prove a single note and the verifier at ~80 s to check it, on a 160 MHz MCU with everything in software. Relative to the same code on an x86-64 laptop (release + asserts at `-O3`: 9.8 ms prove, 7.7 ms verify at k=1, with three replicates at 9.4–12.3 ms prove), the ESP32-S3 scalar path is **~9,800× slower** on prove (`95.84 s ÷ 9.8 ms`). That is the cost of removing every SIMD instruction from AES, carry-less multiply and Keccak simultaneously — it is an upper bound on this class of hardware, not a floor.

The two halves behave completely differently. Even when it *is* there, UOV signing is 60 ms and issuance verification 63 ms — the UOV half is cheap on device. The VOLE-in-the-Head half is 1,600× more expensive than UOV. **For a wallet on a microcontroller, the proof is the entire cost.**

### Two hardware facts that matter more than the timings

**1. Internal RAM is not enough.** Default ESP32-S3 (no PSRAM) had ~390 KB free heap at boot. The pieces need:

- compressed public key: 46,591 bytes
- secret key `sk_t`: **278,087 bytes**
- expanded public key: **321,300 bytes**

The allocation failed outright (`alloc_ok: 0`). With `CONFIG_SPIRAM=y` (8 MB octal PSRAM) heap becomes ~8.6 MB and everything fits; the expanded key alone occupies ~3.7% of it. **PSRAM is mandatory** for any NUT-501 work on this chip.

**2. Keygen takes 3.58 s — longer than the 300 ms interrupt watchdog.** Out of the box the board reset with `TG0WDT_SYS_RST` in the middle of `generate_keypair_pkc`. The probe disables the interrupt watchdog (or keygen must move off the critical path / be chunked). This is a real design constraint for a device that also runs a WiFi stack and HTTP server.

What this means in practice for the two sides of Cashu:

- **Mint side** (verify 62 ms, sign 60 ms per note): a single ESP32-S3 as a mint is conceivable throughput-wise if requests are serialised, but the 321 KB expanded key plus `sk` eats PSRAM, and the keygen watchdog issue needs handling.
- **Wallet side** (verify issuance 62 ms; *prove* is not measurable yet): the proof path is the missing piece, and it is the bigger part of the wallet's cost.

## What is still missing

- **Reproduction on a second board, and repetitions** — one ESP32-S3, one run per k. A k=1 prove+verify cycle is ~3 minutes, so distributions are expensive to collect.
- **An Xtensa-optimised (SIMD or asm) FAEST backend** — the scalar port is a correctness milestone and an upper bound, not a speed target. There is no ESP32-S3 vector unit for these primitives; the realistic win is hand-written asm for Keccak, AES rounds and clmul, or an external AES peripheral if one exists.
- **The AVX2 desktop numbers** — blocked by the `-O3` crash on this host; a working build on newer silicon should be faster than the table above.

## Where to look

- Repo: <https://github.com/felixfelix-bot/cashu-pq-esp32>
  - `harness/bench_cashu_pq.c` — the C-ABI harness
  - `harness/check_cached.c` — deterministic desktop control (fnv1a proof hash)
  - `esp32/probe_uov.c`, `esp32/build_pqov_xt.sh`, `esp32/capture_probe.py` — the on-device UOV probe
  - `esp32/voleith/` — the ESP-IDF project for the full VOLE-in-the-Head path
  - `esp32/xtensa-cross.ini`, `esp32/build_xtensa_libs.sh` — the Xtensa cross-build
  - `docs/findings-2026-12-18-esp32s3-voleith.md` — the device numbers
  - `results/` — raw JSON from the desktop and the board
- Scalar FAEST backend (third arch, Xtensa/ESP32-S3): branch `pr/scalar-xtensa-backend` in <https://github.com/felixfelix-bot/faest-arch-opt> (`scalar/` directory, commits `db418c9`..`81709b8`)
- Draft spec: <https://github.com/cashubtc/nuts/pull/501>
- Reference code: <https://github.com/a1denvalu3/vole-mole/tree/cashu-nut-501>
- Rust mint and wallet draft: <https://github.com/cashubtc/cdk/pull/3150>

**Exercise:** take the desktop table and compute how long a 16-note token takes to prove on your phone, assuming your phone is 3× slower than this laptop, then compare with the 105 KB proof size against a 50-byte QR code payload. Does the result change what you would build — a mint, a wallet, or a verifier?
