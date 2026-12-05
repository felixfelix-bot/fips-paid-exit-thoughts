---
title: "The balloon is not the problem (archived draft)"
description: "ARCHIVED — an audit of a superseded generation of the balloon repo. Kept publicly for the record; conclusions about board geometry, mass and storage do not describe the current design."
status: "ARCHIVED · superseded audit · 2026-12-04"
date: 2026-12-04
---

> ## ⚠ Archived — superseded audit, do not act on this
>
> **This note reviewed the wrong generation of the repository.** It was written
> against a working checkout parked on branch `pr/v1-flight-gpio-fixes` at
> commit `2c05171d` (2026-10-15), which is **1,953 commits behind `master`**
> (`1b2c01dc`, 2026-12-04).
>
> The design moved underneath it. Specifically, these conclusions are **void**:
>
> | This note says | Actually current |
> |---|---|
> | 22 × 22 mm hub + 4 × 65 × 28 mm wings | **60 × 60 mm 4-layer hub**, ADR-068 (hub v9). `docs/hardware-design.md` is an archived stub that says *"Do not cite as authority"* |
> | ESP32-C3 + SKY66112 FEM + SP4T | **ESP32-S3-WROOM-1U**, FEM **omitted**, ADR-029/069 + ADR-037 |
> | "The 5-PCB design has no board file" | `hub_board_v9.kicad_pcb`, `v9_routed.kicad_pcb`, `wing_board_v9.kicad_pcb`, `docs/fab/hub-v9/gerbers/` all exist |
> | "Six mass figures, none measured" | `docs/analysis/MEASURED-MASSES.md` — **operator scale readings**, 2026-10-14 |
> | "Supercaps are the wrong storage class" | Already decided: **ADR-036**, burst-sized storage + daylight-only TX |
> | "338 docs, mostly process noise" | 996 docs, including measured-mass models you can run |
> | "No board ready to order" | v9 gerbers exist; **v10 was fabricated and delivered** by JLCPCB |
>
> **What still stands:** the gas contradiction (`bom/BOM.md:61` buys consumer
> helium the ADR scores at 0/9), no recorded flight, and the open-PR pileup.
> Those were verified against `master` itself.
>
> The note is kept public as a record of the error, not as advice. A corrected
> review against the current tree is the successor to this document.

# The balloon is not the problem

I asked for a red team of my own pico-balloon project — the one that is supposed
to become a mesh node selling internet from 12 km. The useful answer was not a
list of bugs. It was that **the vehicle is already cheap and the mass is already
adequate, and four months of work has produced excellent documentation and zero
flights.**

That is worth writing down properly, because it is the failure mode that no
amount of further documentation can fix.

## What was reviewed

`felixfelix-bot/balloon-fresh`, `master` at `3431b735` (2 December 2026):
3,127 commits, 686 pull requests ever opened of which **138 are open**, 338
markdown files under `docs/`, 40 ADRs, 47 git worktrees, 65 KiCad board files,
twelve firmware trees.

Four model families reviewed the brief independently (DeepSeek, GLM, MiniMax,
Kimi). They disagreed about remedies and agreed about the diagnosis, which is the
useful shape for a review. Two of them found arithmetic errors in my own first
draft; those are fixed here and listed at the end. Where a number could not be
verified from the repository it says so rather than asserting it.

## The verdict

Every finding below is a consequence of one sentence: **the plan assumes a
network node where the physics permits a beacon.**

A 15 g payload at 12 km with a 22 dBm radio into a small PCB antenna can tell you
where it is, a few hundred bits per second at a time, while the sun is up. It
cannot carry IP traffic, it cannot relay through the night, and it cannot sell
internet, because it has no backhaul.

## 1. Are the expectations reasonable?

| Dimension | What the plan implies | Honest number | Verdict |
|---|---|---|---|
| **Budget** | ~€209 "still to acquire" | **~€25 per successful flight in consumables** — €10.60 envelope + €5–10 gas = €16–21 per attempt, divided by the ADR's 67 % success rate — **excluding the payload, which is lost on every flight because there is no cut-down** | Reasonable, and cheap — but the true per-flight figure is ~€40–70 |
| **Mass** | Minimal ~9 g / Mesh V1 ~14 g night-off, ~17 g night-active | A single 50 × 40 mm board build, all-up, is ≈16 g night-active and ≈11 g night-off, from the repository's own component estimates | **Broadly right** — the 17 g and 14 g figures survive; "Minimal 9 g" and the 3.5 g board figure do not |
| **Range** | "300 km", "600 km" hop | Those are *radio-horizon geometry*, not a link budget: 4.12·(√h_b + √h_g) = 457 km at 12 km + 2 m | Confused, not merely optimistic |
| **Throughput** | Enough for mesh, TollGate, Nostr, IP | The repository's own best honest case is **293 bps at 70 km** (SF12, +14 dBm, 2 dBi whips) | Off by 1–3 orders of magnitude |
| **Duration** | Long-duration float | 11–13.7 km proven band; community records 60–528 days at 14–22 g | Reasonable, conditional on gas and seal |
| **Night** | Mesh relaying through the night | 18.9 J ÷ 265 mW = **71 seconds** of relay; deep sleep only ≈106 h | Impossible as designed |

The budget expectation is the one that is already right, and it is the only one
written down as a number rather than an adjective. Note what it excludes: with no
recovery mechanism, every flight consumes its electronics.

Two numbers here deserve their citation, because both are the project's own. The
293 bps figure is `docs/LR2021-THROUGHPUT-OPTIMIZATION-ANALYSIS.md:131`. And the
"300 km" claim appears twice in this repository with different margins: **+43 dB**
in one place (`docs/link-budget.md:54`) and **+23 dB** in another (`:118`), for
the same case. Where a project holds two answers for one question, neither has
been measured.

## 2. What is most likely to go wrong

Ranked by probability × cost. Each item carries the mitigation that retires the
risk rather than an exhortation to be careful.

**The gas in the BOM contradicts the ADR that chose the gas.** ADR-011's own
table: party-store helium at ~80 % purity flew nine times with **zero
circumnavigations**; ultra-pure He 99.999 % achieved two in three. The BOM and
the first-flight checklist both specify a Bauhaus consumer canister at €27.50 —
the low-purity column. This is the highest-value five-minute change available.
Worth stating precisely: the sample behind 67 % is **three flights**, so treat it
as a strong hint, not a guarantee.

**The seal fails before the electronics do.** Balloon leak and burst are the
documented first cause of flight loss, and "night loss" is the most common
unexplained ending. The pre-stretch protocol is written down in full and has **no
execution record** — no circumference log for any envelope, and no pressure or
leak CSV anywhere in the repository.

**Nothing physical has happened yet.** This is the finding that reframes the
project. No envelope has been inflated. No board has been ordered. No flight has
occurred. The only GPX file in the tree is `data/phone-gps-walk-20260724.gpx` — a
walking track in Madeira at 123–157 m elevation. Every "Flight #14 / #25 / #31" in
the options analysis is a **third party's** flight, cited from KI4MCW and
theastroimager. The RF bench sweeps are real and genuinely useful; they are also
the only executed work in the repository.

**No board in the repository is ready to order.** There are 65 KiCad board files
and not one is DRC-clean with zero unconnected pads: `v1_fast_board-drc.rpt`
reports "0 DRC violations" and then **43 unconnected pads**;
`head_v1_fast-drc.rpt` reports 78 violations and 44 unconnected; `hub_board_v1-drc.rpt`
reports 435. `tracker/hardware/C3-SIGNOFF.md` says plainly *"REJECT … board does
not exist … Do not order."* Meanwhile `docs/STATUS-balloon-pre-stretching.md`
claims "Gerbers+JLCPCB ready". Both cannot be true.

**The radio was never proven on hardware.** The repository records no on-target
confirmation that the LR2021 initialises over SPI, and no TX/RX between two flight
boards. The committed `tracker/firmware/sdkconfig` still says
`CONFIG_IDF_TARGET="esp32s3"` while the built artifact is `esp32c3` — the exact
defect an internal review raised in August 2026 is still sitting in the tree.

**The night claim becomes a design premise.** "73 h night reserve" is
deep-sleep-only and has been conflated with relaying (71 s). Every feature that
assumes night availability — routing, store-and-forward, payment — inherits a
false premise.

**Process consumes the project.** 138 open pull requests, of which **127 (92 %)
are auto-generated `consolidation: <branch> -> master`**; 489 remote branches; 47
worktrees; 338 documents of which 86 % are handover, status, plan or coordination
files rather than design; two full ESP-IDF trees.

Two honest qualifications, because the picture is less lurid than the numbers
suggest. The open PRs are **5–53 days old with nothing older** — a single cohort,
not slow rot — and GitHub has never computed `mergeable` for 136 of the 138,
which means nothing has ever tried to merge them. And CI is green (39 of 40
recent runs) — but the one failure is a **documentation-only PR failing a
unit-test job**, because `pytest` collection is broken in five places. Green CI
here is not evidence of a working system.

Two secondary risks: free lift cannot be measured with magnets (they corrupt a
strain-gauge scale — the repository already documents a lift test that "flew away
with N magnets attached", producing no result), and **German law has no mass
de-minimis** for unmanned free balloons, so the "anyone can deploy it" commodity
premise is legally void inside Germany even though the hardware cost supports it.

## 3. What is wasteful or silly

- **Sixty-five board files for one seventeen-component board, with no schematic
  for any of them.** ERC never ran because there was no source of truth. The
  August review counted 33; the number has doubled since.
- **The documented mechanical design matches no board in the repository.** The
  hardware document specifies a 22 × 22 mm hub plus four 65 × 28 mm wings
  soldered into a 3D structure. Every actual board file is a **single rectangle**
  — 45×38, 50×40, 55×45, 75×55, 80×60 mm — mostly the same 50×40 outline
  re-iterated twenty times. The five-PCB architecture is a paragraph and an ASCII
  diagram; nobody has drawn it. Any mass budget derived from "hub + 4 wings"
  describes something that does not exist.
- **A four-wing PCB-Yagi "lighthouse" array on the first flight.** It solves a
  link-budget problem that has never been measured, using an antenna whose gain,
  SWR and pattern have never been measured either.
- **Night-active relaying on 1.65 F.** Physically impossible: 71 seconds.
- **Supercapacitors as the energy store.** 3 g of supercap holds ≈18.9 J; a small
  LiPo of similar mass holds roughly seventy times that. Cold charging and
  self-discharge are real caveats, which is why this is a thing to measure rather
  than swap blindly — but the caps are why the night budget is 71 seconds.
- **A 2.6 Mbps FLRC claim that is illegal where it matters.** The repository's own
  regulatory audit
  (`docs/analysis/433-2g4-flrc-link-budget-and-regulatory-audit.md`) finds that
  mode needs 2 MHz of occupied bandwidth against a German 70 cm cap of 2 MHz,
  giving a **legal maximum of ≈1300 kbps at 1.333 MHz**. The 2.6 Mbps figure also
  came from a bench test with the boards **30 cm apart**.
- **The mesh stack on the flight vehicle.** ~22 k LOC of FIPS, Nostr
  store-and-forward, Wirehair, TDMA and erasure coding for a node that relays for
  71 seconds after dark and manages a few hundred bit/s by day.
- **"DIY Starlink" as a v1 goal.** No configuration of this payload carries IP at
  a useful rate. And the revenue model is void anyway: **a balloon with no
  backhaul cannot sell internet.** Store-and-forward messaging at a few hundred
  bit/s is a different product.
- **The BOM's own arithmetic is wrong.** €149 inventory + €5 + €7 + €20 + €7 +
  €170 = **€358**, but the table prints **~€209** — a €149 discrepancy in its own
  favour. Four different PCB cost figures (€15, $2–8, ~€5, $12–16) appear across
  four documents with four different scopes.
- **Documents as a substitute for flights.** 338 documents, 60 of them plans,
  before one flight is not thoroughness. It is a way of feeling productive
  without confronting the unknown.

## 4. Architecture — what to cut, what to keep

**Cut from v1:** the four wings, the SP4T switch and the PA/LNA; night-active
storage; the mesh, FIPS, Nostr, Wirehair, TDMA and TollGate layers; the BMP280
(nice to have — position is the payload).

**Keep:** the ESP32-C3 and LR2021, the MAX-M10S, one solar string, one supercap or
a small LiPo, and the TPS7A02. Keep the **E80 range-test bench** — a genuine
instrument and the most valuable artifact in the repository. Keep the layered
firmware *as ground-segment software*, where power is not scarce. Keep the
schematic-first, ERC-gated board process.

**The one architectural correction that fixes most of this:** *balloons are links;
ground stations are nodes.* Ground stations have mains power, storage and
internet. Every piece of logic that assumes availability belongs there. What
survives on the balloon is a GPS fix, one radio, one packet every 120 seconds, and
enough energy to do it again tomorrow.

That also disposes of the backhaul problem honestly. The balloon was never going
to be an ISP. The ground segment was.

## 5. Modularity — is hub plus four wings right?

No — and the first reason is that it does not exist.

- **There is a documented five-PCB assembly and no board file that implements
  it.** Every board in the tree is a single rectangle. So the modular design has
  never been built, drawn or weighed; it exists only as prose.
- **If it were built as specified**, a 22 × 22 mm hub plus four 65 × 28 mm wings
  is **5.8 g of laminate at 0.4 mm and 8.6 g at 0.6 mm** bare, or **6.6 g and
  9.9 g** once ~15 % is added for copper, mask and silk — against a documented
  total of 3.5 g, which is not achievable in FR4 at those dimensions. At the
  thinnest practical laminate a single bare wing is already 1.35 g, before any
  copper.
- **Assembly risk:** four soldered edge tabs into slots are four joints that must
  survive −55 °C cycling and launch shock. Each is a failure site.
- **The honest modularity for v1 is at the harness, not the board.** One PCB with
  pads for GPS, solar and radio, so variants are re-populations rather than
  re-spins. That is what makes iteration cheap — not folding one board into four.
- **Reintroduce wings when a measurement demands them** — when a single dipole has
  failed a real range test and you can say by how many dB.

## 6. Order of operations

Each step retires the largest unknown for the least money, and makes the next
decision obvious.

1. **Fix the gas line to He 4.6.** Five minutes, €10. The largest expected-value
   change available.
2. **Breadboard the radio: LR2021 to a dev board, read the chip ID, two-board
   loopback.** One evening, €0. Until this passes, no board design means anything.
3. **Pre-stretch one envelope and log its circumference.** One weekend, ~€15.
   Converts a documented protocol into the first executed procedure, and retires
   the top failure mode.
4. **Fly the ~11 g night-off variant with a whip dipole.** One weekend, ~€25.
   Goal: one packet recovered at 50 km. This is the first information the project
   has ever produced that no document could produce.
5. **Measure mass with calipers and a non-magnetic scale, and replace every
   estimate with a measured number.** One hour. Then the margin arithmetic finally
   refers to a real object.
6. **One integrated board**, schematic-first and ERC-gated, with pads for variants,
   and DRC-clean with zero unconnected pads **before** it is ordered. Only after
   steps 2–5 say what the board must do.
7. **Only then** decide — with measured link and power budgets — whether the mesh
   and payment layer belongs on the vehicle at all.

Steps 1–5 cost about €50 and two weekends. They de-risk more than the last four
months of documents.

## 7. Commoditization — what makes it cheap and repeatable

Cheap is already true at the vehicle level. Repeatable is not, and that is what
the word actually requires.

- **One measured bill of materials.** Six mass figures exist across five documents
  and none is measured. A kit has one number, verified on a scale.
- **One board, variant ladder as population options** — not 65 files. A buyer must
  be able to order one thing.
- **One launch procedure with a recorded outcome per flight** — free lift, gas
  purity, seal method, circumference, and what happened. That log is the quality
  system.
- **Software that does not require the buyer to understand FIPS, Nostr or Cashu.**
  Ship a tracker that transmits; let the network be someone else's service.
- **Honest legal framing per jurisdiction.** In Germany that means a permit per
  flight and no "deploy it anywhere" claim. A commodity product with a false legal
  premise is a liability, not a product.
- **A cost model that survives arithmetic.** If the BOM total is off by €149 and
  the per-flight figure forgets that the payload is lost, the commodity story is
  being told with numbers that do not add up.

The cost floor is already excellent. What stands between this project and a
commodity is measurement discipline, not engineering ambition.

## 8. The one thing

**Stop building the network and fly the tracker.**

There is a cheap vehicle whose mass is adequate, whose firmware compiles, and
whose envelope protocol is written down — and the radio has never been confirmed
to answer on the flight MCU, no envelope has ever been recorded holding gas, and
no board has ever been ordered. Do those three things, on a breadboard and one
balloon, in the next fortnight. Everything in this note that matters resolves from
the data they produce.

## What to focus on, in order

| Priority | Item | Why | Cost | Effort |
|---|---|---|---|---|
| **P0** | He 4.6 instead of consumer gas | The ADR's own 0 %→67 % column | €10 | 5 min |
| **P0** | Radio bring-up on the bench | Invalidates the entire board plan if it fails | €0 | 1 evening |
| **P1** | Pre-stretch plus a circumference log | The number-one documented cause of flight loss | €15 | 1 weekend |
| **P1** | One night-off flight, whip dipole, 50 km goal | The first real data the project has ever had | €25 | 1 weekend |
| **P2** | Measure mass; correct every document figure | Six conflicting mass figures, none measured; the 3.5 g board figure is impossible | €0 | 1 hour |
| **P2** | Replace supercaps with a small LiPo, or accept night-off | 3 g of caps holds 71 s of relay | ~€5 | 1 hour |
| **P2** | Kill the consolidation cron; prune firmware trees; keep one planning doc | 127 auto-PRs, 47 worktrees, 338 docs, two ESP-IDF trees | €0 | 1 day |
| **P2** | Fix `pytest` collection (5 errors) so CI means something | A docs-only PR currently fails a unit-test job | €0 | 1 file |
| **P3** | One integrated ERC-gated board, DRC-clean, zero unconnected | No such board exists in 65 attempts | ~€16 + fab | 1 week |
| **P4** | Decide whether mesh and payment belong on the vehicle | Currently assumed, not decided | — | — |

## Appendix — how the numbers here were derived

- **Board mass.** FR4 1.85 g/cm³ plus ~15 % for copper, mask and silk. Hub
  2.2 × 2.2 × 0.04 cm = 0.194 cm³ → 0.36 g bare, 0.41 g corrected. Wing
  6.5 × 2.8 × 0.04 cm = 0.728 cm³ → 1.35 g bare, 1.55 g corrected. Four wings plus
  hub: **5.75 g bare, 6.61 g corrected at 0.4 mm**; **8.62 g bare, 9.91 g corrected
  at 0.6 mm**. A single 50 × 40 mm board at 0.6 mm is 5.0 × 4.0 × 0.06 cm = **1.20
  cm³** → 2.22 g bare, **2.55 g corrected**.
- **All-up mass for a single-board build.** Board 2.55 + ESP-C3-12F 1.0 + LoRa2021
  1.8 + 2× 3.3 F caps 3.0 + 12 cells 6.0 + MAX-M10S 0.6 + PA/SP4T/passives 0.5 +
  wire and solder 0.5 ≈ **16.0 g**, plus ~1 g harness. Night-off (0.5 g cap, ~7
  cells) ≈ **11 g**. Component masses are the repository's own estimates
  (`docs/power-budget.md`, `docs/component-guide.md`); none is measured.
- **Supercapacitor energy.** E = ½CV², C = 1.65 F (two 3.3 F in series), 5.4 V to
  2.5 V: ½ × 1.65 × (29.16 − 6.25) = **18.9 J**. At the repository's own 265 mW
  average that is **71 s**. The 106 h figure is 18.9 J ÷ 49.5 µW, and the 49.5 µW
  is my derivation from the stated 15 µA sleep current at 3.3 V. The repository's
  "73 h" rests on a different assumption; the two are **not** equal, and the only
  point being made is that 71 s and ~100 h are different modes quoted as if they
  were the same one.
- **Supercapacitor versus LiPo.** A 100 mAh 1S LiPo at ~2.5–3 g stores ≈0.37 Wh =
  1330 J, against 18.9 J for 3 g of caps — **70.5 ×**, before converter losses.
- **Radio horizon.** d = 4.12·(√h_b + √h_g) km with heights in metres; 12 km + 2 m
  → **457 km**.
- **Free-space path loss.** 32.45 + 20·log₁₀(f_MHz) + 20·log₁₀(d_km) = 32.45 +
  58.77 + 46.02 = **137.2 dB** at 868 MHz over 200 km.
- **Repository counts.** 138 open PRs, 127 titled `consolidation:`; 489 remote
  branches, 271 of them `pr/*`; 65 `.kicad_pcb`; 338 `docs/**/*.md`; 47 worktrees;
  `pytest --collect-only` = 262 tests with 5 collection errors.

## Review record — what the reviewers changed

Four cold cross-family reviews were run on the first draft. They found real
errors, which are fixed above and recorded here, because a review that changes
nothing was not a review.

1. The board-mass range mixed two conventions: it compared a copper-corrected
   figure at 0.4 mm against an uncorrected one at 0.6 mm. Both are now stated
   explicitly, bare and corrected.
2. "9.9 g at 0.6 mm before the copper correction" was wrong by one step — 9.9 g
   *is* the corrected figure; bare is 8.62 g.
3. "The minimum is ≈1.35 g per wing at any thickness" was false: mass scales with
   thickness, and 1.35 g is the bare-laminate figure at 0.4 mm only.
4. The draft called 106 h "consistent with" the repository's 73 h. They are not
   equal, and the 49.5 µW input is mine rather than the repository's.
5. The €25 per-flight figure omitted the payload, which is unrecoverable under the
   no-cut-down decision. Flagged, with the ~€40–70 range.
6. The "6.6–8.6 g board set / 1.8× optimism" framing was replaced with the
   measured-artifact version: one 50 × 40 mm board, ≈16 g all-up.
7. The draft's objection to the five-PCB stack was understated. The verifiable
   point is stronger: **no board file implements it at all.**

A second review round on the corrected text found one more, and it changed a
conclusion rather than a digit:

8. The single-board mass was computed as **0.60 cm³ instead of 1.20 cm³** — the
   volume of 0.3 mm laminate, not the 0.6 mm actually specified. Correct board
   mass at 0.6 mm is 2.22 g bare / 2.55 g corrected, so the all-up figure is
   **≈16 g, not 14.7 g**. That lands within a gram of the plan's own "~17 g
   night-active" estimate — which means **the mass expectation is broadly right**,
   and the failures are confined to the "Minimal 9 g" variant and the 3.5 g board
   figure. Corrected in the table, which now says so.
9. The BOM arithmetic was mis-summed in my draft as €348; the five line items are
   **€358** against a printed ~€209, a €149 discrepancy.

One consultant finding was also rejected after checking. A lane argued the
free-lift arithmetic leaves "no float margin" because a 12–15 g payload against a
5–7 g free lift fails. That conflates free lift with total lift: free lift is what
remains *after* the payload is hung, so 5–7 g is the target, not a budget the
payload must fit inside. The community record in the repository — 14 g for 60
days, 18.4 g for 528 days — settles it empirically. The mass problem is that the
estimates are wrong, not that the envelope cannot carry them.

Two independent reviewers confirmed the remaining arithmetic — 18.9 J, 71 s, ~70×
LiPo, 457 km horizon, 137.2 dB FSPL — and found no further must-fix items in
sections 2, 3, 6 or 7.
