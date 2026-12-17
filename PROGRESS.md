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
