# Blog correction and split

Base: fresh origin/main d861c39. Dedicated pr/balloon-blog-correction worktree; blog-reticulum-fips untouched.

Corrected unsupported radio, licensing, ESP32, CGNAT, MTU and regulatory assertions. Split payment/deployment material into thoughts/balloon-payments.md; preserved shared-radio-bridge.md for collaboration and reticulum-is-not-an-exit.md as corrected background. Both focused articles are index-linked and cross-linked.

Recursive inclusive economics are approved; prototype execution and answers to four commercial questions are not. Added pinned source-comparison findings, explicitly inspection-only and not implemented recursive pricing.

Verification: python3 site/build.py built 18 pages; git diff --check passed. No firmware, hardware test or upstream write. Root LICENSE existence checked at balloon-fresh origin/master. Broader claims retained from prior text are not freshly audited.

Missing (prior balloon task): illustrations are NOT delivered. Exact inline insertion headings/captions are present; next stage must embed and check HTML/mobile. No live Pages deployment claimed. Separate spec-duplication audit and any authorized missing-provision PRs remain outside this correction.

---

# Phone-exit visualization verification

Scope: fips2go PR #1 (head 3b3369e3bbccb3f44d87aae74137459f95c1d60c), not fips-phone-exit PR #2.

## Changes
- Two house-palette diagrams: bounded packet path/replies and Linux vs Android receive seams.
- SVG embeds with wide-scroll/tap-to-PNG, precise captions and alt text.
- Corrected the post's ambiguous tunnel-fd paragraph using the pinned `shim/src/pump.rs`: `inbound_rx.recv()` → `demo.claim()` precedes local-app TUN delivery. Readiness section unchanged.
- Replaced approximate text checks with Chrome `getBBox()` text/text, text/shape, container and viewport checks; added content/asset regression tests.

## Executed checks
- `python3 site/figures/phone_exit_diagrams.py`: Chrome geometry clean (16 and 19 text elements); rsvg-convert produced both SVG/PNG pairs.
- `python3 site/figures/phone_exit_diagrams.py --check`: repeated, zero collisions.
- `python3 site/build.py`: 19 pages built.
- `python3 -m unittest discover -s site -p "test_*.py"`: 4 passed.
- `git diff --check`: clean.
- Headless Chrome narrow-page probe: actual viewport 500px (Chrome clamps requested 390px); both figures 449px wide, 720px scroll/image width, both SVGs loaded, both links target full PNG. Existing responsive CSS unchanged. No claim of a 390px device-emulation test.
- Fresh PNG visual review via vision_analyze: both returned VERDICT: CLEAN. Tool did not expose served model ID; not invented.

## Reviewed PNG hashes (SHA-256)
- phone-exit-path.png: 4d67375d7494ae6ab0a8ad69188da79d59fcb976d5c796f30eaa9d3c60538423
- phone-exit-no-root.png: 19956afc85b9b270a478ae132ce15210ff66f32ad6ef893ff04739142d8f041a

## Boundaries
No app code or app-readiness claim changed. No authenticated remote-peer traffic test performed. No payments, 64-flow claim, intermediary-privacy claim or end-to-end success claim added. No merge or live Pages publication claimed. Primary clone and its unrelated auction edits untouched.

