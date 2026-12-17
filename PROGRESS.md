# Hash search limits — publication amendment

DONE: extended `thoughts/pq-hash-functions.md` without removing the existing
Grover section or concurrent work. Added beginner definitions of the
black-box/oracle model, one marked answer among N, bounded-error query
complexity, the Θ(√N) bound up to constants (BBBV lower bound + Grover upper
bound, Zalka optimality), and the limits: query count is not runtime, and the
bound is not a hash-specific security proof. The concurrent page already had
sections on structural attacks, mixing/confidence, collision versus preimage,
the absence of a known Shor-style shortcut for full SHA-256/SHA3 (not an
impossibility proof), reduced-round evidence/security margins, avalanche/XOR
limits, and algorithm-specific resistance; those were preserved. Added the
explicit statement that hidden sponge state is not by itself a guarantee, a
labelled comparison figure (`pq-hash-models.svg`/`.png`), and updated the index
diagram count to sixteen.

CHECKS: `site/build.py`; `check_assets.py`; `check_index_coverage.py`;
`test_model_naming.py`; `git diff --check`; rendered HTML and Chrome geometry
at 1280 and 390 px. Content commit: `956b49b`.

DONE: fetched concurrent `origin/main` commit `6a0476a`, which had already added
structural/confidence sections to this page. Merged it in `e8e4b12` without
losing its 137 added lines; consolidated our precise Θ(√N)/BBBV/Zalka paragraph
and figure into its sections instead of duplicating them. Re-ran checks and
fast-forwarded `origin/main` 6a0476a..e8e4b12 without force.

LIVE: GitHub Pages updated in about 41 seconds. The page contains both required
explanations and the new figure; live HTML SHA-256 begins `6ea2ba3c4f12`.
Both figure assets and the sixteen-diagram index returned HTTP 200.

NEXT: none for this publication amendment.

## Earlier task: PQ signature-lifting

# PQ signature-lifting — published

DONE: reviewed the article against `origin/main`, corrected the non-hardened
xpub/child-key claim, scoped the mnemonic-checksum claim to BIP39, added the
BIP39 source, fixed source-link mobile overflow, and fixed the rules-figure
text overflow. Regenerated affected PNGs and used the existing wide-scroll
figure pattern for mobile legibility. Verified citations, internal links,
figure geometry, build/assets/index tests, and `git diff --check`.

DONE: merged concurrent `origin/main` commit `e8a432c` into the feature branch,
preserving its 19-line Grover/hash-preimage section. Fast-forwarded
`origin/main` to merge commit `969084b` without force push. Verified the live
article, index link, and all six SVG/PNG diagram URLs on GitHub Pages.

The final documentation-only commit adds this status file and `REPORT.md`;
it does not change site content.

NEXT: none for publication. Any future change should start from the live
`main` and rerun build, assets, index-coverage, model-naming and browser
geometry checks.
