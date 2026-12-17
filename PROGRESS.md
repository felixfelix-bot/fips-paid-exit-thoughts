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

## PQ signature-lifting article

DONE: refreshed `thoughts/pq-signature-lifting.md` and its index entry. Added
vocabulary-first definitions, the seed → derivation → scalar → public-key
chain, general lifting versus seed/hidden-key lifting, Grover seed search with
its checking predicate and entropy limits, exact-UTXO/transaction binding,
consensus-route shutdown, confirmed-theft limits, imported keys, derivation
paths/hardened steps/xpub exposure, and preprint-versus-deployed status.
Regenerated the two existing diagrams at larger labels and added a third
mobile-width Grover search diagram. Sources now point to ePrint 2023/362 and
2026/1508. Build, asset, index-coverage and model-naming checks pass.

NOT claimed: independent audit of either paper, a deployed Bitcoin recovery
feature, universal wallet recovery, browser visual verification, Nostr mirror,
or a main-branch merge.

NEXT: parent review of the branch and article before publication. Draft PR
only; push `pr/pq-signature-lifting`, do not merge to `main`.
