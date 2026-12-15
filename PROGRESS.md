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

# D2 / D4 / D5 continuation — status

Recovered worktree pr/balloon-figures-2 (base fa607b2); prior work preserved.

DONE this milestone: D4 quote arrows corrected to point DOWN and payment
arrows UP (were wrongly reversed), captions/aria-label updated; D2 "8 KB
stack" restriction and wallet-on-flight assumption removed (standalone port
stays unverified); D5 serial framing separated from on-air protocol and the
established-shared-session-core presentation dropped. Direction/claim test
written first and observed RED (2/5) against the pre-fix generator, then
GREEN (5/5) after short patches; assets regenerated via rsvg-convert at 2x.
REPORT.md updated with executed checks and limits.

NOT claimed: clean layout (check_layout.py is broken and is not evidence),
article embedding, desktop/mobile HTML verification, vision verdict, any
standalone-port verification, merge.

NEXT: embed the three figures in balloon-payments.md / shared-radio-bridge.md,
run browser-measured SVG geometry guards plus desktop/mobile checks, fresh
rendered-image vision verdict, then move the draft PR out of WIP.

Draft PR open (no merge). See REPORT.md for the full evidence and limits.

Embedded D2/D4/D5; corrected caption and mobile inline-code overflow; verified build/assets/browser -> ready for authorized blog merge.
