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
