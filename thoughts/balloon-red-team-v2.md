---
title: The balloon is not the problem (v2)
description: "A red team of the current balloon design — v9 routed, v10 delivered, v11 unfinished. What the mass budget actually permits, where the money and gas contradict each other, why v11 looks lost when it isn't, and the order that gets a flight record in weeks."
status: "Red team v2 · current tree 1b2c01dc · 2026-12-05"
date: 2026-12-05
---

# The balloon is not the problem (v2)

This is the corrected review. The first version of this note audited a checkout
that was **1,953 commits behind master** and is now archived — it described a
22 × 22 mm hub, an ESP32-C3 and a five-board assembly that no longer exist. This
version reads `master` at `1b2c01dc` (3,147 commits) and nothing else.

I'm writing it because I asked for a red team of my own project and the useful
answer was not a list of bugs. It was that **the engineering has run ahead of the
mission: three board generations exist, and no balloon has ever been inflated.**

## What was reviewed

`felixfelix-bot/balloon-fresh`, `master` @ `1b2c01dc` (2026-12-04): 3,147
commits, 138 open pull requests, 489 remote branches, 47 worktrees, 996
documents under `docs/`, 254 KiCad board files.

Three model families answered the brief independently (DeepSeek v4-pro, GLM-5.3,
MiniMax-m3), and the numbers were checked against the repository's own runnable
models — `docs/analysis/two_variant_mass_model.py` and
`docs/boards/GALLERY.md`, which is generated and therefore cannot drift.

## The verdict

**The architecture is sound and the mass budget closes — but only in the light
variant, and only if the next action is a flight rather than another board.**

Everything below follows from one fact: the project has a routed hub, a delivered
v10 and an unfinished v11, and it has never put anything in the sky.

## 1. Are the expectations reasonable?

| Dimension | Expectation | What the repository's own numbers say | Verdict |
|---|---|---|---|
| **Mass, full variant** | 20 g target | Variant A as-built **62.2 g**; with lighter wings **45.8 g** | **Not reasonable** — 2–3× over, and heavier than any proven community payload (max 28.7 g) |
| **Mass, light variant** | 20 g target | Variant B1 **12.9 g** — seven grams of margin | **Reasonable and already met** |
| **Budget** | ~€25/flight | €16–21 consumables ÷ 0.67 success = ~€25 — **payload excluded** | Reasonable for gas and envelope; true cost is higher because nothing is recovered |
| **Range** | 70 km hops | 868 MHz, SF12, 2 dBi whips: **+8.2 dB margin at 293 bps**, altitude buys +36.5 dB | **Reasonable** — for a beacon |
| **Throughput** | Mbps-class links | 2.6 Mbps FLRC was measured at **30 cm**; legal max **≈1300 kbps** at 1.333 MHz; at 70 km you get **293 bps** | **Not reasonable** — the number is a bench artifact |
| **Night** | Relaying after dark | 1.65 F = **13.95 J usable**, **70.9 s** at 0.197 W, **3.9 h** at 1 mW beacon duty | Already decided correctly: ADR-036 says daylight TX and deep sleep |

The honest summary: **range is fine, throughput is fiction, and mass is fine
exactly as long as you build the light variant and stop calling the full one
"the design".**

## 2. What is most likely to go wrong

Ranked by probability × cost.

**1. It never flies.** Three board generations, 3,147 commits, 996 documents,
138 open PRs — and no inflation, no launch, no flight record. The only `.gpx` in
the repository is a walking track. This is the dominant risk and it is not
technical.

**2. The gas line is still wrong.** `bom/BOM.md:61` lists *"He 99.6% (Bauhaus
Party Factory), 27.50 EUR"* — consumer helium. The project's own ADR-011 table
records party-store helium at ~80 % purity flying nine times with **zero
circumnavigations**, against two in three for He 99.999 %. Ten euros is the
cheapest expected-value change available. (Three flights is a hint, not a
guarantee.)

**3. The PCBA order cannot be quoted.** `docs/analysis/FINDING-bom-not-order-ready.md`
found the exported BOM has **no LCSC or MPN column** — 41 lines, no part numbers.
JLCPCB cannot quote an assembly from it, so the next fab cycle stalls after the
design work is already paid for.

**4. The ground side is missing.** Base station: **0 of 44 nets routed**, 70 × 50
mm, 44 footprints. Every range test needs it. This is a bigger blocker than v11
and gets less attention.

**5. A first flight would test a dozen unknowns at once.** v9 hub has 4
`unconnected` DRC items plus 2 `power_pin_not_driven` on the radio's VDD_IN and
VBAT_IO; the wing has **4 of 6 nets routed**. Flying that would produce a failure
you could not attribute to any single cause.

## 3. What is wasteful or unfinished — and what to do about v11

**v11 is not lost. It is un-finished and mis-labelled, and that is why it looks
lost.**

The board is committed (`tracker/hardware/hub_board_v11_stage1.kicad_pcb`, 865 KB),
and nine of eleven v11 branches are already merged. What it is missing is copper:
**81 unconnected items**, concentrated on the solar-string returns
(`4x W*_SOLAR_N` on each wing connector) and the radio rail decoupling
(`6x +3V3 of U6`, `6x +3V3 of U5`, `3x VSCAP of U7`, `3x F33_VCC of C_BULK`).

The project's own audit already reached the right conclusion — *"a routing
backlog, not a design defect"* — and already has the precedent: the base station
went **103 → 0 unconnected in one FreeRouting pass plus a 1.5 mm nudge**. But the
commit that landed that audit is titled `verdict is write-off` while the document
is titled *"rework, not write-off"*. **That contradiction is the real defect.**
Any reader — human or agent — who greps the log concludes v11 is dead and starts
again. Two words in a commit message cost a board generation.

Also worth recording: an earlier gate had reported five v11 pin defects by
applying an **RP2040 QFN-56 pin table to an ESP32-S3**. Those findings were
withdrawn and the gate now refuses non-RP2040 footprints. Good correction, but it
is a reminder that a tool pointed at the wrong part produces confident nonsense.

**The rest of the waste:**

- **138 open PRs, 127 of them (92 %) auto-generated `consolidation: <branch> ->
  master`.** Nothing has ever tried to merge them — GitHub has not even computed
  `mergeable` for 136. That is not a backlog, it is a queue with no consumer.
- **47 worktrees and 489 branches** for work that is mostly merged.
- **254 `.kicad_pcb` files.** Even at v9/v10/v11 there is no reason for a
  three-digit count; each one is a chance to read the wrong board.
- **996 documents**, many carrying their own *"this claim is FALSE"* headers —
  which is the repository being honest about its own drift, and also evidence
  that hand-maintained inventories do not survive.

## 4. Architecture — what to cut, what to keep

**Keep, and stop re-litigating:** ESP32-S3-WROOM-1U-N8R8 (ADR-029/069/155);
supercap + TPS7A02 with **ADR-036 daylight-only TX**; the ADS1115 rail telemetry
(ADR-148); the FEM omission (ADR-037 — good decision, do not re-add); the
schematic-first, ERC-gated board process, which is now genuinely working.

**Defer, not delete:** the four cuttable wings and nichrome jettison hardware
(ADR-146), the second LR2021 for full duplex (ADR-153), and the base station
control board (ADR-149). All are reasonable; none is needed to answer "does the
radio work from altitude".

**Cut from the first flight:** wings, jettison, F33 module. The light variant is
**12.9 g against the 62.2 g full build** — a 49 g difference, which is more than
the entire payload budget.

**The architectural statement that matters:** the full variant is **45.8–62.2 g**,
and the community's heaviest proven long-duration payload is **28.7 g** (124 days).
The full build is not "slightly over"; it is outside the proven envelope class.
That is the argument for B1, and it is arithmetic rather than taste.

## 5. Modularity — is hub plus four wings right?

**Right design, wrong first flight.**

- The wing board itself is fine: 184 × 25 mm, 15 footprints, and the interface is
  specified by ADR-046/048/049. Keep it.
- But modularity is paid for in **mass and assembly joints**, and the first flight
  needs neither. B1 has no wings and passes the target with 7 g to spare.
- Pay the modularity price on flight five, when you can say by how many dB the
  single antenna failed. Buying it before you have measured a link is buying
  insurance against a risk you have not quantified.
- The one place modularity pays immediately is the **harness**: one hub with pads
  for GPS, solar and radio, so variants are re-populations rather than re-spins.

## 6. Order of operations

Each step retires the largest unknown for the least money, and makes the next
decision obvious.

1. **Fix the gas line to He 4.6 / 99.999 %.** €10, five minutes. Everything downstream depends on float gas.
2. **Route the base station, 0/44 → 44/44.** One FreeRouting pass, same method that took the base station's earlier candidate from 103 to 0. Without it no range test is possible.
3. **Close the v9 hub's 4 unconnected and 2 radio power pins**, and finish the wing's 2 missing nets. This is hours, not a generation.
4. **Regenerate the order-ready BOM with LCSC/MPN columns.** Otherwise the PCBA quote does not exist.
5. **Run one FreeRouting pass on v11 stage 1**, then re-ERC. Do not redesign it. If it does not converge, v10 is already in your hand — ship that.
6. **Breadboard the radio path**: chip ID over SPI, then two-board loopback. Prove the thing that has never been proven.
7. **Assemble 2× B1 (12.9 g), fly, and log the outcome** — gas purity, free lift, circumference, seal method, what happened. That log is the product.
8. **Only then** reintroduce wings, jettison and the second radio, with measured numbers instead of assumed ones.

Steps 1–4 are days. Step 7 is the first information this project has ever
produced that no document could produce.

## 7. Commoditization — what makes it cheap and repeatable

The cost floor is already excellent: **~€25 per attempt in gas and envelope**.
What is missing is repeatability, and that is a different problem.

- **One variant, one number.** Right now the ladder spans 12.9 g to 62.2 g across
  two documents and a runnable model. A kit buyer needs one figure, measured on a
  scale, and a photo of it.
- **One orderable BOM with part numbers.** This is the concrete blocker today.
- **One launch procedure with a recorded outcome per flight.** Gas purity, free
  lift, circumference, seal method, duration, ending. That record is the quality
  system, and it is what turns a hobby into a product.
- **Software the buyer does not have to understand.** Ship a tracker that
  transmits. The TollGate/Cashu/FIPS layer belongs on the ground segment, where
  there is mains power and an internet uplink — and where "selling connectivity"
  actually means something, because a balloon with no backhaul is not an ISP.
- **Honest legal framing per jurisdiction.** In Germany there is no mass
  de-minimis for unmanned free balloons, so "anyone can deploy it" is void as a
  claim even where the hardware is cheap.
- **A commit-message discipline.** "verdict is write-off" on a document titled
  "rework, not write-off" is how a commodity programme loses a board generation.

## 8. The one thing

**Fly the 12.9 g light variant before you route another board.**

You have a routed hub, a delivered v10, a mass budget that closes with seven
grams of margin, and a radio whose performance at range you have never measured.
The next artefact that teaches you anything is a flight record, not a revision.

## What to focus on, in order

| Priority | Item | Why | Cost | Effort |
|---|---|---|---|---|
| **P0** | He 4.6/99.999 % instead of consumer gas | The ADR's own 0 %→67 % column | €10 | 5 min |
| **P0** | Route the base station (0/44) | Nothing can be tested at range without it | €0 | 1 day |
| **P0** | v9: 4 unconnected + 2 radio power pins | Fab-grade board already exists; this is hours | €0 | hours |
| **P1** | Order-ready BOM with LCSC/MPN | PCBA cannot quote without it | €0 | hours |
| **P1** | One FreeRouting pass on v11, re-ERC | Precedent: 103 → 0 in one pass | €0 | 1 day |
| **P1** | Radio bring-up: chip ID + two-board loopback | Never proven; invalidates everything if it fails | €0 | 1 evening |
| **P1** | Assemble and fly 2× B1 (12.9 g) | The first real data | ~€25 | 1 week |
| **P2** | One commit-message convention for verdicts | "write-off" vs "rework" cost a generation | €0 | 1 min |
| **P2** | Close or consume the 127 consolidation PRs | They have no consumer | €0 | 1 day |
| **P2** | Prune to one worktree per live branch | 47 worktrees, 489 branches | €0 | 1 day |
| **P3** | Reintroduce wings / jettison / dual radio | Only after a measured link budget | — | — |

## The checklist — in the order you can actually do it

Tick these in sequence. Each line names the file or command it touches, so it can
be verified rather than believed.

### Day 1 — money and gas

- [ ] Replace the helium line in `bom/BOM.md:61` with **He 4.6 (99.996 %) or 99.999 %**; keep the consumer canister only for ground leak tests.
- [ ] Source that cylinder and record the fill pressure and purity on the purchase line.
- [ ] Add a `gas_purity` field to the flight log template so no future flight can omit it.

### Day 1 — unblock the ground side

- [ ] Run one FreeRouting pass on the base station (`docs/boards/GALLERY.md` currently shows **0/44**).
- [ ] Confirm the gallery regenerates to **44/44** and commit the generated artefact, not a hand-written claim.

### Day 2 — make the existing hub fab-grade

- [ ] Clear the **4 `unconnected`** DRC items on the v9 hub.
- [ ] Fix the **2 `power_pin_not_driven`** on `U4` (`VDD_IN`, `VBAT_IO`) — the radio's own power pins.
- [ ] Route the wing's missing **2 of 6** nets.
- [ ] Re-run the three gates in `docs/fab/GATE-RESULTS.md` and record the numbers before and after.

### Day 2 — make the order possible

- [ ] Regenerate the BOM with an **LCSC or MPN column** for all 41 lines (per `FINDING-bom-not-order-ready.md`).
- [ ] Get one JLCPCB PCBA quote from the regenerated file; if it will not quote, the finding is not closed.

### Day 3 — decide v11 honestly

- [ ] Run one FreeRouting pass on `hub_board_v11_stage1.kicad_pcb`; expect the concentrated solar-return and `+3V3` nets to close as the base station's did.
- [ ] Re-run ERC and record the `unconnected` count (currently **81**).
- [ ] Write **one** verdict sentence and use it in both the commit message and the document title — the current `verdict is write-off` vs `rework, not write-off` split is what made a merged generation read as dead.
- [ ] If it does not converge in one pass, ship **v10** (already in hand) and record that decision.

### Week 1 — prove the radio

- [ ] Breadboard the LR2021: read the chip ID over SPI and capture the log.
- [ ] Two-board loopback: TX from one, RX on the other, PER recorded.
- [ ] Only after both pass, populate a B1 hub and measure its mass on a **non-magnetic** scale.
- [ ] Compare the measured mass against the **12.9 g** model figure and record the delta.

### Week 2 — fly and log

- [ ] Pre-stretch one envelope; record circumference at 85 % and 105 in, hold time, and the inspection result.
- [ ] Measure free lift with calibrated non-magnetic weights (target 5–7 g).
- [ ] Launch B1; log gas purity, fill, free lift, seal method, TX cadence, and how the flight ended.
- [ ] Publish that log as the first entry in a flight-record file — this is the artefact the project has never produced.

### Housekeeping, when there is a spare hour

- [ ] Close or consume the **127** `consolidation:` PRs; they have no consumer and have never had `mergeable` computed.
- [ ] Prune to one worktree per live branch (**47** currently).
- [ ] Archive superseded documents rather than leaving contradicting claims live.

**Done is a flight record with a mass number in it.** Everything above that is not
on the path to those two artefacts is optional.

## Appendix — what changed from v1, and why

v1 was written against branch `pr/v1-flight-gpio-fixes` @ `2c05171d` (2026-10-15),
**1,953 commits behind** master. The following v1 conclusions were wrong and are
withdrawn:

| v1 said | Current tree |
|---|---|
| 22 × 22 mm hub, 4 × 65 × 28 mm wings | **60 × 60 mm** hub (ADR-068); v9 hub measures 70 × 70 mm, 59 footprints, **59/59 nets routed** |
| ESP32-C3, SKY66112 FEM, SP4T | **ESP32-S3-WROOM-1U**; FEM **omitted**; two LR2021 + SX1280 |
| "The 5-PCB design has no board file" | hub v9, wing v9, v10 and v11 stage 1 all exist; v9 gerbers produced |
| "Six mass figures, none measured" | operator scale readings exist: small cell 0.440 g, large 1.382 g, envelope 46.84 g, cross-checked within 2 % |
| "Supercaps are the wrong storage class" | **ADR-036 already decided**: burst-sized storage, daylight-only TX |
| "No board ready to order" | v9 routed with gerbers; **v10 delivered by JLCPCB** |
| "338 docs, 86 % process noise" | 996 docs, including runnable mass and power models |

**What survived, and was re-verified against master:** the gas contradiction in
`bom/BOM.md:61`; no recorded flight; the open-PR pileup; and the 2.6 Mbps FLRC
figure being a 30 cm bench artifact against a 1300 kbps legal ceiling.

**New in v2, not in v1:** the mass budget actually closes in the light variant;
the full variant is outside the proven payload class; the BOM has no part-number
column; the base station is 0/44 routed; and v11's status is a labelling failure
rather than a technical dead end.
