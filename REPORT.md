# PQ signature-lifting article refresh

Scope: one beginner-facing article, its index entry, three related SVG/PNG
figures, and this evidence record. No other articles were edited; no Nostr
event was published; nothing was merged to `main`.

## Primary sources read (2026-12-17)

- Sattath and Wyborski, “Protecting Quantum Procrastinators with Signature
  Lifting: A Case Study in Cryptocurrencies,” ePrint 2023/362, revised
  2024-07-23: <https://eprint.iacr.org/2023/362>. Landing-page metadata and
  abstract read; the arXiv HTML full text (2303.06754v2) was used to check the
  seed-lifting Definition 3 wording (`msk` plus derivation path).
- Botta, Pospieszalski, Ragnoli and Ranvier, “ZKPoSP: Post-Quantum
  Zero-Knowledge Proofs for Hierarchical Deterministic Wallets,” ePrint
  2026/1508, last revised 2026-12-07:
  <https://eprint.iacr.org/2026/1508>. Landing-page abstract read. The PDF
  endpoint returned a Cloudflare challenge, so no full-text claim is made for
  this paper.
- BIP32, used only for the derivation-path and hardened/non-hardened exposure
  discussion: <https://github.com/bitcoin/bips/blob/master/bip-0032.mediawiki>.

Both ePrint items are research preprints. The article explicitly separates
their claims and prototype reporting from deployed Bitcoin consensus rules.

## Content changes

- Vocabulary comes first: seed phrase/seed, entropy, scalar, BIP32/BIP39,
  hardened derivation, xpub, Grover and ML-DSA are defined before use.
- General signature lifting is separated from seed lifting and
  hidden-public-key lifting.
- The chain seed → derivation → private scalar → public key → output is stated
  in text and shown in the first figure.
- Grover search is explained as a search that needs a checking predicate; seed
  entropy sets the search space (128-bit ≈ 2^64 quantum queries, 256-bit
  ≈ 2^128), and a checksum/passphrase is not extra secret entropy.
- The proof must bind the exact UTXO and exact transaction/destination, not
  merely a displayed address.
- A consensus rule must also disable the vulnerable old spending route;
  confirmed theft cannot be automatically reversed.
- Imported keys may lack a qualifying witness. Path restrictions, hardened
  steps, non-hardened xpub exposure and leaked child keys are covered.
- The proof is described as knowledge of a secret, not personal identity.
- Open questions cover proof soundness/assumptions, exposures, proof size and
  cost, compatibility, activation and hardware.
- The index link remains, now says “fifteen diagrams” and mentions Grover.

## Figures

- Updated labels on `pq-lift-secret.svg` and `pq-lift-rules.svg` (20 → 22 px
  body text, 17 → 19 px labels, 24 → 26 px titles); regenerated PNGs with
  `rsvg-convert`.
- Added `pq-lift-search.svg` at 460×620 with 18 px body text so it is legible
  when scaled to a phone, plus its PNG.
- Each illustration is referenced by the article and present in the built
  HTML. SVG parses as XML; PNG headers match SVG dimensions. The new diagram
  was checked for text-width overflow with DejaVu Sans metrics.
- `ls thoughts/assets/pq-*.svg | wc -l` = 15, matching the index count.

## Executed checks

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

Additional checks: all three Markdown image references resolve, all three
appear as `<img>` in the built article, the Grover heading anchor exists, and
the new/updated PNGs are non-empty with the expected dimensions.

## Limitations

- No independent cryptographic audit, proof verification or implementation
  measurement was performed. The article reports authors' claims only.
- The 2026 paper was read from its landing-page abstract, not its full PDF.
- No browser screenshot or desktop/mobile visual verdict was produced. Mobile
  readability was addressed by figure dimensions, font sizes and text-width
  measurements, not by observing a device.
- No claim is made that any wallet or Bitcoin output can be recovered, that a
  recovery rule is deployed, or that the construction is universally
  applicable.
- No Nostr/Brainstorm publication, nsite refresh, credentials use, main-branch
  merge or deployment was performed.

Parent review is required before publishing.
