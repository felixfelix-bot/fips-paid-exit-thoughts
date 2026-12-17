# Hash-attack worked examples — publication report

Status: reviewed, checks passing, pushed to `origin/main` without force, and
verified live on GitHub Pages.

## What changed

`thoughts/pq-hash-functions.md` now has **“Worked examples: what reduced-round
attacks actually achieve”** as an `###` subsection inside **How structural
attacks work**, before *Which hashes resist these attacks?*. It is written for
the same beginner audience as the rest of the series.

The section lists each surveyed result with hash and step count, collision /
semi-free-start / preimage type, fixed-IV versus free starting value,
demonstrated versus theoretical status, reported cost, and the advance that made
it work:

- RIPEMD-160 36/80, fixed-IV collision, theoretical 2^64.5 (2023/277).
- RIPEMD-160 40/80, fixed-IV collision, concrete pair in 16 h / 115 threads
  (2023/285).
- SHA-256 39/64, semi-free-start collision, concrete pair in ~3 h / 120 threads
  (2023/285).
- SHA-256 31/64, fixed-IV collision, 1.2 h / 64 threads, memory 2^19.8, using a
  sparse signed differential characteristic and memory-efficient
  meet-in-the-middle matching (ASIACRYPT 2024).
- RIPEMD-160 41/80 and 42/80 semi-free-start practical, and 44/80 first valid
  semi-free-start at 2^76.9, via differential clustering and message
  modification (ASIACRYPT 2025).
- RIPEMD-160 42/80 fixed-IV collision, three concrete pairs, theoretical
  2^47.4, via a continuous differential-characteristic structure and parallel
  SAT search (2026/1744).

It states plainly that **more steps is not more bits**: the survey's
RIPEMD-160 semi-free-start line moves from 43-step 2^62.3 to 44-step 2^76.9,
about 14.6 bits for one step. It notes that small bit gains at the same step
count are often memory/complexity tweaks, such as the 31-step SHA-256 memory drop
from 2^48 to 2^19.8. The companion [Berlin archive survey](thoughts/pq-berlin-hash-survey.md)
is linked as relative Markdown, including its “a couple more bits” anchor.

Bitcoin implications are separated by role:

- **Proof of work:** needs preimage and second-preimage hardness of full-round
  double-SHA-256, not collision resistance; none of these results speeds mining.
- **Addresses:** `RIPEMD-160(SHA-256(public key))` makes RIPEMD-160 collision
  resistance the theoretical-relevance case, but records reach 42/80 fixed-IV
  practically and 44/80 only as a semi-free-start theory; full 80 steps remain
  far off.
- **Commitments and Merkle trees:** collision resistance and construction
  discipline matter; no full-round SHA-256 collision exists.
- **Not full-round:** the 31-step authors explicitly state SHA-256 is not
  threatened.

The section also records that the surveyed archive contains **no hardware-only
record, no concrete quantum shortcut, and no AI-discovered hash attack**. The AI
claim is explicitly scoped as absence of evidence in this survey, not proof that
AI cannot help.

## Concurrent integration and a repaired source list

Concurrent `origin/main` commit `a01d126` had already added a top-level
“Real attack records” section. It was consolidated into the new subsection
instead of duplicated. All useful facts were preserved: the 31-step second-block
construction, RIPEMD-160's dual-branch context, semi-free-start explanation,
hash-based-signature caveat and absence of AI/hardware/quantum results. The
unsupported “560 cores” detail in that concurrent draft was dropped; the
survey records three concrete pairs but no core count. The generic-vs-structural,
Grover and four-traps sections were compared before and after and are unchanged.

`a01d126` had also overwritten sources `[11]` and `[12]` with unrelated BIP39 and
arXiv links, while the Grover section still cited BBBV and Zalka. This report's
commit restores those two citations and adds `[17]` for ePrint 2023/277. This is
a repair of a concurrent regression, not a change to the Grover prose.

## Figure

One figure was added only because it clarifies step count versus bit cost:
`thoughts/assets/pq-steps-bits.svg`, a 2× PNG, and the committed deterministic
generator `site/make_pq_steps_bits_figure.py`. It shows 43 steps at 2^62.3 and
44 steps at 2^76.9, annotated “+1 step = +14.6 bits”, with the caveat that these
are reduced-step estimates, not wall-clock time. SVG is 2,281 bytes; PNG is
89,537 bytes, well under 1 MiB. The index diagram count went from sixteen to
seventeen.

## Checks

```text
python3 site/build.py            built 34 pages
python3 site/check_assets.py     checked 34 pages: 0 defect(s)
python3 site/check_index_coverage.py  checked 30 posts: 0 unlisted
python3 site/test_model_naming.py     Ran 2 tests: OK
git diff --check                 no output
```

The figure was rasterised with `rsvg-convert` to a 1440×720 PNG, and the live
SVG/PNG were fetched successfully. Headless Chrome rendered the built page at
1280×900 and 390×844.

## Integration and live publication

- Content commit: `695834e9439b045779fac9691f885b8977a81569`.
- Feature branch pushed as `origin/pr/hash-cryptanalysis-examples`.
- Re-fetched `origin/main`; `a01d126` was already an ancestor, so the merge was
  a no-op. Checks were rerun after the merge.
- `origin/main` fast-forwarded `a01d126..695834e` without force.
- Live URL: <https://felixfelix-bot.github.io/fips-paid-exit-thoughts/pq-hash-functions.html>
- The new section appeared after about 65 seconds, inside the 180-second bound.
  Live HTML SHA-256:
  `f155299d264d1f693b72706b5185505da8d37d24bd13c3ba2f8bdd21f6a1d51c`.
- `assets/pq-steps-bits.svg` and `assets/pq-steps-bits.png` returned HTTP 200.
  `pq-berlin-hash-survey.html` returned HTTP 200.

## Honest gaps

- `docs/research/` is absent from `main`. Its survey data is on
  `origin/pr/berlin-hash-survey`; facts here come from the published sibling
  article plus that branch's `docs/research` files. No new research was done.
- The 43-step 2^62.3 and 44-step 2^76.9 figures are from the survey page. The
  2025 abstract itself states no numeric time/memory; the article does not
  invent one.
- The 2026/1744 42-step result and the 2025 42-step semi-free-start result are
  different attack models and are labelled as such; they are not one series.
- The live-page hash is a snapshot at verification time; GitHub Pages may serve
  byte-different HTML from the same commit.

# Grover limits and structural hash cryptanalysis — publication report

Status: reviewed, integrated with concurrent `origin/main` work, pushed to
`origin/main` without force, and verified live on GitHub Pages.

## What changed

`thoughts/pq-hash-functions.md` preserves all prior and concurrent material.
Concurrent `origin/main` commit `6a0476a` had already added the beginner sections
**“Could a future attack beat Grover?”** and **“How structural attacks work”**,
plus the mixing and practical-confidence material. This change merges that work
rather than replacing it, then adds the missing precise query-model statement
and a labelled comparison figure.

- **Generic Grover optimality:** Case 1 now states that, for one marked answer
  among N and fixed bounded error, bounded-error quantum query complexity is
  **Θ(√N)** up to constants. It cites the Ω(√N) lower bound of Bennett,
  Bernstein, Brassard and Vazirani, Grover's matching upper bound, and Zalka's
  optimality, with about (π/4)√N queries for near-certain success. It separates
  oracle-query count from runtime, memory, error correction, circuit depth and
  parallelism, and notes that k marked answers change the scaling.
- **Structural cryptanalysis:** the concurrent section explains public-design
  attacks—differential, meet-in-the-middle, constraint solving and length
  extension—and why they sit outside the black-box assumptions without
  contradicting Grover. It keeps collision and preimage distinct, describes
  MD5/SHA-1 collision breaks, and says no comparable Shor-style inversion
  shortcut is known for full SHA-256 or SHA-3 while explicitly denying that
  this is an impossibility proof.
- **Trust and sponge wording:** the concurrent mixing and confidence sections
  already say avalanche/XOR is not proof and that scrutiny, reduced rounds and
  margins carry the confidence. The SHA-3 paragraph adds that a hidden internal
  state alone is not a security guarantee; capacity, permutation analysis and
  construction matter.
- **Figure:** added a 680×470 labelled comparison of generic black-box search
  and structural cryptanalysis (`pq-hash-models.svg`, with a 2× PNG for the
  full-size link), and changed the index from fifteen to sixteen diagrams.

## Sources checked by fetch (17 December 2026)

- BBBV, “Strengths and Weaknesses of Quantum Computing,”
  [arXiv:quant-ph/9701001](https://arxiv.org/abs/quant-ph/9701001): HTTP 200.
  Landing page confirms the four authors and the abstract's random-oracle lower
  bound, described there as tight by Grover.
- Zalka, “Grover's quantum searching algorithm is optimal,”
  [arXiv:quant-ph/9711070](https://arxiv.org/abs/quant-ph/9711070): HTTP 200.
  Abstract confirms the matching optimality bound and the π/4√N near-certain
  query count.
- NIST FIPS 180-4 and FIPS 202: the `csrc.nist.gov` landing pages returned 503
  during this run, so the source entries use the official NIST DOI links
  [10.6028/NIST.FIPS.180-4](https://doi.org/10.6028/NIST.FIPS.180-4) and
  [10.6028/NIST.FIPS.202](https://doi.org/10.6028/NIST.FIPS.202); both returned
  HTTP 200 `application/pdf` and the PDFs identify the expected standards.

No citation was invented; the article reports these sources' scope, not an
independent proof verification.

## Rendered checks

```text
python3 site/build.py            built 33 pages
python3 site/check_assets.py     checked 33 pages: 0 defect(s)
python3 site/check_index_coverage.py  checked 29 posts: 0 unlisted
python3 site/test_model_naming.py     Ran 2 tests: OK
git diff --check                 no output
```

- Built `pq-hash-functions.html` contains both explanations: “Could a future
  attack beat Grover?” with the Θ(√N)/BBBV/Zalka paragraph, and “How structural
  attacks work”, plus the new figure and all prior/concurrent sections.
- Headless Chrome at 1280×900: page width 1265/1265, no horizontal overflow;
  new SVG loaded at 1203×832 from 680×470 natural size, no aspect distortion.
- Headless Chrome at 390×844: page width 390/390; the new figure uses the
  existing `wide-scroll` pattern, box 354 px wide, image 720×498, scrollable and
  at about 106% of natural size instead of being squeezed.
- OCR of the rendered desktop and mobile sections confirmed the new prose and
  figure labels; the mobile figure is intentionally horizontally scrollable.

## Integration and live publication

- Content commit: `956b49b778fd4111f89b00127253e91541e2d0b6`.
- Concurrent `origin/main` commit `6a0476a` was merged into the feature branch.
  Its full 137-line addition was preserved; the resolution inserted only the
  precise query paragraph, the figure and the source additions, and kept its
  structural/mixing/confidence sections. Merge commit:
  `e8e4b129d4d2a400f5776e79f757d8191f26764e`.
- Re-ran the build/asset/index/model tests and `git diff --check` on the merged
  tree, then fast-forwarded `origin/main` from `6a0476a` to `e8e4b12`; no force
  push. The feature branch was pushed before the main integration.
- GitHub Pages showed the new page after about 41 seconds. Live URL:
  <https://felixfelix-bot.github.io/fips-paid-exit-thoughts/pq-hash-functions.html>
  returned HTTP 200 and contained both “Could a future attack beat Grover?” and
  “How structural attacks work”, the Θ(√N) paragraph and the
  `assets/pq-hash-models.svg` figure.
- Live SHA-256 of the fetched HTML: `6ea2ba3c4f12d48a235f1c21c31c514d56df41a434f98202a53ee5d7a4c7f96c`.
- Live `assets/pq-hash-models.svg` (2619 bytes) and `.png` (190845 bytes)
  returned HTTP 200. Live `index.html` returned HTTP 200 and says “sixteen
  diagrams”.

## Earlier report: PQ signature-lifting

# PQ signature-lifting review and publication

Status: reviewed, integrated with the concurrent `main` change, pushed to
`origin/main`, and verified on GitHub Pages.

## Corrections made in review

- **Non-hardened child-key claim (around line 145):** now says parent and
  sibling recovery requires the parent xpub **plus** a leaked non-hardened
  child private key. It explicitly says the child key alone does not expose
  the parent; the xpub is the extra ingredient.
- **Checksum claim:** the mnemonic-checksum statement is now scoped to
  BIP39 instead of being generic. The vocabulary entry also says BIP39
  appends the checksum. Added BIP39 as source `[15]`.
- **Source links:** replaced bare long URLs with descriptive Markdown links.
  This removes a 36 px mobile page overflow caused by the BIP32 URL.
- **Figure clipping:** the rules figure's last line overflowed its card by
  12.8 px with DejaVu Sans metrics. Shortened it to “Same address ≠ unchanged
  consensus rules.” and regenerated the PNG. The search figure now says
  “BIP39 checksums add no secret entropy.” and its PNG was regenerated.
- **Mobile legibility:** the two 640 px figures use the repository's existing
  `wide-scroll` figure pattern, so a 390 px viewport keeps them at 113% of
  natural size in a contained horizontal scroller (body text ≈25 px) rather
  than shrinking to 55% (≈12 px). The 460 px search figure fits at 77%.

## Primary-source checks (17 December 2026)

- **ePrint 2023/362**, Sattath and Wyborski: landing page confirms the
  23 July 2024 revision. The arXiv v2 PDF was read; Definition 3 outputs
  `(σ, msk, P)` and verification checks `PK_EC(Der(msk, P)) = pk` plus the
  Picnic proof. This supports the article's description of an openly checked
  master value and path alongside an earlier-preimage proof.
- **ePrint 2026/1508**, Botta, Pospieszalski, Ragnoli and Ranvier: landing
  page confirms the 7 December 2026 revision. Its abstract supports the
  reported 0.50–0.55 MB derivation proofs, 0.35 MB signing proof, QBIP32,
  separate derivation/signing proofs, and hierarchical unforgeability under
  stated proof-system and key-exposure assumptions. The PDF endpoint returned
  HTTP 403, so no full-text claim is made for this paper.
- **BIP32:** the specification states that a parent extended public key plus
  any non-hardened descendant private key is equivalent to the parent
  extended private key. This directly supports the corrected line.
- **BIP39:** the specification defines the appended SHA-256-derived checksum;
  it is an error check, not extra secret entropy.
- All five cited URLs returned HTTP 200 during review: both ePrint papers,
  the arXiv record, and the BIP32/BIP39 specifications.

## Figure and link checks

- DejaVu Sans width audit: zero text overflow or out-of-bounds text in all
  three `pq-lift-*.svg` files after the fixes.
- PNG headers match SVG dimensions: secret/rules 640×650, search 460×620.
- Built article contains exactly three figures and three images; all local
  links and fragment anchors resolve.
- Headless Chrome geometry at 1280×900: page width 1265/1265, all images
  loaded, no distortion or clipping.
- Headless Chrome geometry at 390×844: page width 390/390; secret and rules
  figures scroll inside their own 354 px figure boxes at 113% scale; search
  figure fits at 77%.
- `thoughts/assets/pq-*.svg | wc -l` = 15, matching the index's “fifteen
  diagrams” and the existing index link.

## Executed checks on merged tree

```text
python3 site/build.py
built 33 pages into .../site/public

python3 site/check_assets.py
checked 33 pages: 0 defect(s)

python3 site/check_index_coverage.py
checked 29 posts against index.md: 0 unlisted

python3 site/test_model_naming.py
Ran 2 tests ... OK

git diff --check
(no output)
```

## Integration and live publication

- Focused correction commit: `e5954e9`.
- `origin/main` (`e8a432c`, the concurrent Grover/hash-preimage section) was
  merged into the feature branch, preserving those 19 lines. Merge commit:
  `969084b`.
- `origin/main` was fast-forwarded `e8a432c..969084b`; no force push.
- Live article:
  <https://felixfelix-bot.github.io/fips-paid-exit-thoughts/pq-signature-lifting.html>
  returned HTTP 200 and contained the corrected child-key and BIP39 wording.
  Observed article SHA-256 prefix: `de56e92c8e4e`.
- Live index returned HTTP 200 and contains `href="pq-signature-lifting.html"`.
- All six live diagram URLs (SVG and PNG for secret, search, rules) returned
  HTTP 200; SVG text includes the corrected figure wording.
- This report and `PROGRESS.md` are committed as a documentation-only final
  commit. They do not change the built site content; the article content
  verified above is from `969084b`.

## Limitations

- No independent cryptographic audit, proof verification or implementation
  measurement was performed. The article reports the authors' claims.
- The 2026 paper was checked from its landing-page abstract, not its full PDF.
- Figure legibility was checked by font metrics and headless-browser geometry,
  not a human visual or assistive-technology review.
- No wallet or Bitcoin output recovery, deployed recovery rule, or universal
  wallet coverage is claimed.
