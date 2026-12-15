# Authorization / billing status recovery — 2026-12-15

Isolated branch: `docs/balloon-billing-status-recovery`.
Blog base: `9d437f1b39d3e331fd7c2e429674cf92a9046772`.
Balloon remote default verified via GitHub API at
`839129f0dcb65d49e2554894580f00cb7ac037be`: ADR-157 selects bytes,
TIP-01 metric/step_size and per-crossing retransmission billing; root and
libraries/bridge-core LICENSE texts are MIT.

Corrected only authorization/billing/license status in the two articles.
P3/P4 and failed-delivery remedies remain open; A1/A2 board-port work and
crate publication deferred, C++ stays. No hardware or payment claims added.
Existing figure blocks unchanged; unrelated articles/assets untouched.

Checks: site/build.py built 27 pages; site/check_assets.py checked 27 pages,
0 defects; git diff --check passed; rendered stale statements absent.
No hardware, real payment or browser layout tests performed.
Delivery: article commit `0f32e9b` pushed; draft PR:
https://github.com/felixfelix-bot/fips-paid-exit-thoughts/pull/22
No merge or site publication. Patch-tool callback timeouts were retried;
all intended edits verified.

---

# D2 / D4 / D5 figure corrections (recovered continuation)

Recovered existing worktree pr/balloon-figures-2 (base fa607b2) — no restart.
Scope: factual/direction corrections to the three balloon figures, a
direction/claim test observed RED before the fix, regenerated assets, this
report. No merge; WIP draft PR only. Supersedes the earlier untracked report
from the merged blog-correction milestone.

## Corrections (all traced to repo records)

- D4 quote-payment flow: C, B, A, Client run top to bottom. Quote arrows now
  point DOWN (hop -> client) and payment arrows point UP (client -> hops);
  previously quotes wrongly pointed up. Captions and aria-label updated to
  "quotes flow down / payments flow up". Quote values C=1, B=4, A=6 unchanged,
  per thoughts/balloon-payments.md "Recursive inclusive quotes".
- D2 companion-vs-standalone: removed the unsupported "8 KB stack" restriction
  and the wallet-on-flight assumption. Standalone exit now shown as a separate,
  unverified port (networking/payment/persistence porting, persistence and
  recovery need tests), per thoughts/balloon-payments.md lines 28, 82, 159-164.
- D5 protocol boundaries: serial framing (host to board) is now labeled and
  separated from the on-air protocol; the layer diagram no longer presents an
  established shared session core (shows "candidate lora-bridge-core, not
  built"); disclaimer changed to "No shared session core or serial framing is
  claimed here" + "On-air protocol is a separate layer, not shown as settled",
  per thoughts/shared-radio-bridge.md A1/A4 and its pending-illustration note.

## Executed checks (RED first, then GREEN)

- New test thoughts/diagrams/test_balloon_figure_directions.py, run against
  the PRE-FIX generator first: 2/5 passed, observed failures exactly on the
  three defects (quote arrow up; "8 kb" claim; "Protocol + session core").
- After short patches to make_balloon_figures.py and regeneration
  (rsvg-convert, PNG at 2x viewBox): 5/5 passed, exit 0.
- Committed SVGs byte-identical to fresh generator output (drift guard).
- PNG endpoints verified non-empty, IHDR 2x SVG viewBox dimensions.
- python3 thoughts/diagrams/make_balloon_figures.py rerun: 3 assets emitted.

## Limits — NOT claimed by this milestone

- check_layout.py is broken (skips shape checks entirely; wrong per-class font
  metrics for this generator's classes) and was NOT run as evidence. No clean
  layout is claimed for any figure.
- Figures are NOT embedded in thoughts/*.md articles; the "Pending
  illustration" placeholders remain, as planned.
- No desktop/mobile HTML verification, no browser getBBox geometry run, no
  vision render verdict for this milestone — all remain NEXT, after embedding.
- Standalone ESP32 exit port remains unverified; nothing here measures it.
- No merge; single WIP draft PR from pr/balloon-figures-2 to main.
- D1/D3 (topologies, inclusive-costs, phone-exit) untouched.

## Final embedding verification
Parent reran standalone guard: 5/5 PASS; site build:19 pages; asset check:0 defects; Chromium desktop1280/mobile390:0 defects, all five images load, wide figures contained-scroll. D5 clipping repaired and D4 border collision moved. Browser squeeze check applies regardless of figure equality. Worker reports fresh D5 visual PASS; no hardware readiness implied.
