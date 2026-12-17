---
title: "7. How blind PQ fits in Cashu: two live drafts"
description: "Separating NUT-501 hybrid blind issuance from NUT-504 SHRINCS spend fallback — sizes, flows, code, and what is worth building."
status: "Educational series · live drafts, not audited, NUT-501 not merged"
date: 2026-12-17
---

# How blind PQ fits in Cashu: two live drafts

[Previous: blind post-quantum signatures](pq-blind-signatures.md). Two Cashu pull requests are often mentioned together, but they solve different problems. **NUT-501** changes blind issuance itself and uses Keyset V4. **PR #504** adds a hash-based spending fallback on the proof's secret and is not blind issuance. Both are drafts and open PRs; **NUT-501 is not merged**; nothing here is audited or deployed.

![Two live Cashu drafts: NUT-501 hybrid blind issuance versus NUT-504 hash-based spend fallback; a PQ receipt or voucher is not ecash.](assets/pq-nut501-nut504.svg)

## Glossary first

- **NUT-501** — The draft specification in [PR `cashubtc/nuts#501`](https://github.com/cashubtc/nuts/pull/501), proposing Keyset V4 hybrid post-quantum blind signatures. Open, not merged.[1]
- **Keyset V4** — A keyset version identified by version byte `03`, combining the classical BLS12-381 half with a post-quantum blind-signature half. V3 keysets use version byte `02`.[2]
- **Cipher suite `HYBRID_BLS12_381_POMFRIT_UOV_128S`** — The required NUT-501 suite: BLS12-381 on the classical side; UOV `ov-Ip-pkc` plus FAEST-EM-128s v3 VOLE-in-the-Head on the post-quantum side.[2]
- **Post-quantum commitment `B_pq`** — A 32-byte value the wallet sends alongside the classical blinded point. It commits to the coin secret using a random 32-byte value `r_pq` and the `Keccak-p[800, 12]` permutation; `Keccak-p[800, 12]` is a 12-round permutation over a 100-byte state.[2]
- **Random value `r_pq`** — An independent 32-byte blinding value for the PQ commitment. The wallet keeps it secret and never reuses it; NUT-13 draft derivation type `0x05` derives it from a seed when used.[2]
- **Signing target `t`** — A 45-byte value the mint hashes from `B_pq`, the keyset id and the amount. Binding the keyset and amount into `t` stops one PQ key from signing the same commitment for another denomination.[2]
- **Raw PQ signature `C_pq_` and preimage `s`** — The mint derives a deterministic 119-byte UOV preimage `s` for `t` and returns it as `C_pq_`; the wallet keeps `s`/`C_pq_`, `B_pq` and `r_pq` secret. The 119 bytes are the raw, unencoded blind signature.[2]
- **Coin secret `x`** — The 33-byte decoded Nutroot secret. It is also the spend identifier the proof exposes when spending, so the mint can check its spent set. NUT-501 hides the issuance commitment, not the spend identifier.[2]
- **VOLE-in-the-Head proof** — A zero-knowledge proof that the hidden commitment, target and signature satisfy the required relations without revealing `B_pq`, `r_pq` or `C_pq_`. NUT-501 uses FAEST-EM-128s v3 proofs, one per note or aggregated for up to 16 notes.[2]
- **NUT-504 / NUT-XX SHRINCS leaf** — The draft in [PR `cashubtc/nuts#504`](https://github.com/cashubtc/nuts/pull/504); its spec is titled “NUT-XX: SHRINCS leaves” with leaf version `0x01`. SHRINCS is a hash-based signature scheme built from SHA-256 alone; the leaf adds a post-quantum spending fallback to a proof's secret. It is not blind issuance.[5][6][7]
- **Sidecar / secondary hybrid** — Using a post-quantum fallback on the secret or spend path while leaving the mint's blind issuance and keyset construction unchanged. It protects a different layer from NUT-501's true PQ blind issuance.
- **PQ receipt or PQ-signed voucher** — An ordinary post-quantum signature on a statement, receipt or serial. It authenticates a statement; it does not make issuance blind or hide the spend link.

## NUT-501: hybrid blind signatures, Keyset V4

- **Status and metadata:** PR `cashubtc/nuts#501` is open, authored by `a1denvalu3`, opened **4 Dec 2026**, with **11 commits**, **23 files**, and a **254-line** `501.md` spec. It is not merged; GitHub's API also marks the PR as a draft.[1][2]
- **Suite and requirement:** Keyset V4 uses version byte `03` and suffix `HYBRID_BLS12_381_POMFRIT_UOV_128S`. Both the classical BLS half and the post-quantum half **MUST** verify on issuance, receive and spend.[2]
- **PQ sizes:** one keyset-level UOV key of **46,591 B**, a raw `C_pq_` of **119 B**, and a proof of **2,696 + 6,413·k bytes** for `k = 1..16` notes: **9,109 B** for one note and **15,522 B** for two. The draft's own test vectors record the 9,109 B and 15,522 B proofs.[2][3]
- **Token-size example:** an author-reported PR-comment benchmark for a 12-sat payment split into 8- and 4-sat notes gives a 15,522 B aggregate PQ proof, a complete `cashuB` token of **21,226 B** with V4 versus **522 B** with V3, and sender-swap plus recipient-receive time of 96.0 ms V4 versus 21.4 ms V3. It reports one Rust binary on four Intel Core Ultra 9 185H performance cores, in-process mint with SQLite, one request at a time, no network or Lightning time. Treat it as an author-reported measurement, not an independent benchmark.[4]

### The three-step flow in words

1. **Wallet commits.** The wallet computes `B_pq` from its coin secret `x` and a fresh 32-byte `r_pq` under `Keccak-p[800, 12]`, then sends `B_pq` (32 raw bytes, 64 hex characters) alongside the classical blinded point `B_`. The commitment does not need the amount or the PQ public key to be computed.[2]
2. **Mint signs.** The mint hashes `B_pq`, the keyset id and the amount into the 45-byte target `t`, derives the deterministic UOV preimage `s` for `t`, and returns `C_pq_ = s` together with the classical `C_`. It stores the mapping for restore responses and must not reuse `B_pq`. The wallet verifies both halves immediately.[2]
3. **Wallet proves at spend.** The wallet never reveals `r_pq`, `B_pq` or `C_pq_` when sending or spending. Instead it keeps them secret and builds a VOLE-in-the-Head proof that the mint's UOV signature exists on the committed secret for the claimed keyset id and amount. That proof is what stops the mint linking the issuance transcript to the spend. The public inputs still include `x`, so the spend identifier is revealed to check the spent set; what stays hidden is the issuance link.[2]

For the exact hash inputs and wire fields, the spec writes the commitment and target equations in `501.md`; the classical half remains the BLS12-381 flow decoded in [lesson 5](pq-cashu-cryptography.md).[2]

## NUT-504: SHRINCS leaves are a different idea

- **Status and metadata:** PR `cashubtc/nuts#504` is an open draft opened **12 Dec 2026** by `robwoodgate`, with leaf version **`0x01`**. The draft's added spec file is titled “NUT-XX: SHRINCS leaves”; people often refer to it as NUT-504.[5][6]
- **What it does:** Leaf version `0x01` reuses version `0x00` leaf types that carry keys, but the keys are 48-byte SHRINCS public keys. SHRINCS is a hash-based signature scheme built from SHA-256 alone. A witness verifies with `shrincs_verify` under the `Cashu_NutrootScript` context.[6][7]
- **What problem it solves:** A proof keeps its normal secp256k1 key path and adds a SHRINCS leaf as a post-quantum fallback. The fallback protects the proof only once the mint stops accepting secp256k1 spends, because the secret itself exposes its secp256k1 key. It is a fallback on **spending conditions**, not a new blind issuance scheme.[5][6]
- **Warnings in the draft:** A SHRINCS key listed in several proofs is linkable by a mint, and reusing a stateful counter value lets anyone holding two signatures forge a third. The SHRINCS BIP is still a draft and its security proof is marked TODO.[6][7]

**Keep the two drafts separate:** NUT-501 makes the mint's blind signature and issuance proof hybrid. PR #504 adds a hash-based option to the secret's spend path and leaves the keyset's blind issuance unchanged. A post-quantum fallback on the secret is not evidence that mint issuance is post-quantum; a hybrid keyset is not automatically a fallback for every old secret.

## Sidecar fallback versus true PQ blind issuance

- **Sidecar/secondary option (PR #504 on `secret`):** improves spend-path survivability if secp256k1 is refused or broken. It does not replace the mint's blind-signature verification or provenance, and it does not hide the issuance transcript.
- **True PQ blind issuance (NUT-501):** changes the keyset version, adds a post-quantum blind signature that must verify alongside BLS, and uses a zero-knowledge proof at spend so the issuance commitment remains hidden. This is the property lesson 3 asked for.
- **PQ receipt or PQ-signed voucher is not PQ ecash:** an ordinary PQ signature on a serial or receipt authenticates a statement, but the mint can record the serial and link issuance to redemption. A receipt may be evidence or authorization; it does not thereby become a bearer coin with blind issuance, a spend identifier and an atomic spent-set check. Lesson 3's four paths still apply: signed voucher is a baseline, not a private Cashu replacement.

## Code that exists

- **`a1denvalu3/vole-mole`, branch `cashu-nut-501`:** C++23 plus a C ABI (`cashu_c.h`) fork of Cloudflare Research's `vole-mole`, licensed BSD-3-Clause. The branch head fetched on 2026-12-17 is `b2671e7586972c5ff1b36f8dd0a65107c24f80d3`. The PR checklist reports 22/22 tests, strict C11/C23/C++23 warnings and `clang-format`; those are author-reported, not an independent audit.[1][8]
- **Draft CDK PR `cashubtc/cdk#3150`:** opened **14 Dec 2026**, **5 commits**, **123 files**, draft, implementing NUT-501 mint and wallet flow on top of the Nutroot wallet stack (`#3062`) using the `vole-mole` Rust binding at `b2671e7`. The PR body lists draft limitations: request-bound `authB` tokens are pending, the wallet keeps standalone public proofs for stored coins, and the native backend requires a C++23 compiler, Meson, Ninja and libclang on Linux/macOS x86_64 or arm64.[9]

**Draft and open PRs; no audited deployment; NUT-501 NOT merged.** Do not use real value or reduce security parameters to make a demo fit.

## What is worth implementing now, in order

1. **PQ-signed non-blind voucher baseline — measure on-device.** Use an ordinary post-quantum signature over an explicit serial, amount, keyset or gateway statement. Honest role: a linkable authenticity baseline for timing, flash, stack, heap, energy and token-size measurements. It is **not** private ecash and proves nothing about blind issuance.
2. **Verifier-side check of a NUT-501 proof on desktop/ESP32 once a phone-prepared proof exists.** Honest role: measure whether a given proof size and verification routine fit the device. It is not an independent private wallet, and offloading proof generation to a phone or helper can disclose the coin's witness or spending capability — a trust change, not just acceleration.
3. **Replay and measurement harness around the `vole-mole` branch.** Pin the branch commit, record exact parameters, build flags, proof bytes, round trips, concurrency/interleaving behavior, failures and peak memory on a desktop first. Honest role: reproducibility and cost data for a known implementation; not a security audit and not a device port.
4. **Do not attempt to write a new blind scheme.** The published constructions already combine careful proof systems, distribution analysis and one-more-unforgeability arguments. Honest role: integrate and measure studied work; require independent review before real value.

**Exercise:** label every box in the figure “issuance”, “spend path”, or “neither”. A proposal that changes the spend path but leaves blind issuance classical belongs in a different column from NUT-501. Previous: [blind post-quantum signatures](pq-blind-signatures.md); background: [Cashu notation decoder](pq-cashu-cryptography.md).

## Sources

[1] https://github.com/cashubtc/nuts/pull/501 — fetched 2026-12-17 via HTML and GitHub API; open/draft PR metadata, author, dates, 11 commits, 23 files, reference implementation link and checklist.
[2] https://raw.githubusercontent.com/cashubtc/nuts/refs/pull/501/head/501.md — fetched 2026-12-17; 254-line NUT-501 draft, suite, sizes, flow equations.
[3] https://raw.githubusercontent.com/cashubtc/nuts/refs/pull/501/head/tests/501-tests.md — fetched 2026-12-17; proof sizes 9,109 B and 15,522 B.
[4] https://github.com/cashubtc/nuts/pull/501#issuecomment-7769588784 — fetched 2026-12-17; author-reported benchmark comment with 21,226 B V4 / 522 B V3 tokens, timings and machine details.
[5] https://github.com/cashubtc/nuts/pull/504 — fetched 2026-12-17 via HTML and GitHub API; open draft PR metadata, 12 Dec 2026, leaf version `0x01`, SHRINCS fallback description.
[6] https://raw.githubusercontent.com/cashubtc/nuts/refs/pull/504/head/XX.md — fetched 2026-12-17; NUT-XX SHRINCS leaves draft text, 48-byte keys, context string and linkability warning.
[7] https://raw.githubusercontent.com/SHRINCS/shrincs-bip/ab78e53e09736576adc53a76a0e6aa0efbc8b6b7/SHRINCS.md — fetched 2026-12-17; SHRINCS draft BIP (SHA-256 alone, status Draft, security proof TODO).
[8] https://github.com/a1denvalu3/vole-mole/tree/cashu-nut-501 and https://api.github.com/repos/a1denvalu3/vole-mole — fetched 2026-12-17; branch head `b2671e7`, BSD-3-Clause license metadata.
[9] https://github.com/cashubtc/cdk/pull/3150 — fetched 2026-12-17 via HTML and GitHub API; draft PR metadata, 14 Dec 2026, 5 commits, 123 files, Nutroot stack and draft limitations.
