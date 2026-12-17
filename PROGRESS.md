# Hash search limits — publication amendment

DONE: extended `thoughts/pq-hash-functions.md` without removing the existing
Grover section. Added beginner definitions of the black-box/oracle model, one
marked answer among N, bounded-error query complexity, the Θ(√N) bound up to
constants (BBBV lower bound + Grover upper bound, Zalka optimality), and the
limits: query count is not runtime, and the bound is not a hash-specific
security proof. Added a structural-cryptanalysis section explaining public
design attacks, why they are outside the black-box assumptions and do not
contradict the bound, collision versus preimage, the absence of a known
Shor-style shortcut for full SHA-256/SHA3 (not an impossibility proof),
reduced-round evidence/security margins, avalanche/XOR limits, and why hidden
sponge state is not by itself a guarantee. Added a labelled comparison figure
(`pq-hash-models.svg`/`.png`) and updated the index diagram count to sixteen.

CHECKS: `site/build.py`; `check_assets.py`; `check_index_coverage.py`;
`test_model_naming.py`; `git diff --check`; rendered HTML and Chrome geometry
at 1280 and 390 px. Content commit: `956b49b`.

NEXT: fetch and integrate current `origin/main`, re-run checks, push `main`
without force, then verify the live page and figure URLs.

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
