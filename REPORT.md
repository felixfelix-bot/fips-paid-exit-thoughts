# Blind PQ Cashu learning pages — report

Status: three new pages on branch `pr/pq-blind-cashu-pages`, each committed and
pushed; **not merged to main** (parent reviews first). All required checks pass.

## Pages and figures

| Page | Slug | Figure |
|---|---|---|
| 5. Cashu cryptography from zero: decoding the notation | `pq-cashu-cryptography.md` | `thoughts/assets/pq-cashu-notation.svg` (+ 1280 px `.png`) |
| 6. Blind post-quantum signatures: no subtraction trick | `pq-blind-signatures.md` | `thoughts/assets/pq-blind-signature-flow.svg` (+ `.png`) |
| 7. How blind PQ fits in Cashu: two live drafts | `pq-blind-cashu.md` | `thoughts/assets/pq-nut501-nut504.svg` (+ `.png`) |

All three are linked from `thoughts/index.md` and cross-linked from
`thoughts/pq-three-blind-coins.md` and `thoughts/pq-four-projects.md`; edits to
those existing pages only add links. The deterministic generator is
`site/make_pq_blind_cashu_figures.py`. Figures are 640 px wide with 18–24 px
labels (+20 px body labels), colour-coded green for wallet/secret, amber for
mint/public, blue for verify/proof, and pink for warnings.

## Content coverage

- **Page 5** is glossary-first and defines every symbol before use: group/point,
  scalar, generator `G`/`g2`, `Y`, `r`, `K`, `k`/`a`, `B`/`B_`, `C′`/`C_`, `C`,
  scalar multiplication `rY`, point addition `Y+rG`, inverse `r⁻¹`, pairing
  `e(C,g2)=e(Y,K)`, `hash_to_curve`, random scalar, blinding factor and DLEQ at
  first use. It distinguishes key, secret, token, proof, blind signature,
  denomination and keyset id; walks historical BDHKE words first then symbols
  (`C′=kB`; `C=C′−rK=kY`); then current BLS12-381 v3 multiplicative blinding
  (`B=rY`, `C′=aB`, `C=r⁻¹C′=aY`) and the pairing check. It states that
  `Proof.secret` is a compressed secp256k1 public key whose spending requires a
  Schnorr signature, and explains why redemption reveals a spend identifier for
  the spent set.
- **Page 6** explains why there is no general subtraction trick for PQ
  signatures, gives the generic Fischlin-style commitment/ordinary
  signature/NIZK pattern in words plus the flow figure, defines one-more
  unforgeability and concurrency, explains ROM versus QROM without upgrading
  any result to QROM, and covers the four published families with fetched
  numbers and trust assumptions: ePrint 2025/2097, ePrint 2025/895 (UOV
  3.8–11 KB), PoMFRIT USENIX Security 2026 / ePrint 2026/109 (0.45 KB issuance,
  6.7 KB blind signature, <76 ms showing) and the NUT-501 variant pairing UOV
  Round 3 `ov-Ip-pkc` with FAEST-EM-128s v3, and BRaccoon ePrint 2026/1084
  (approximately 862 KB total communication for up to 2^32 signing queries). It
  says plainly that nothing is audited or deployed.
- **Page 7** separates the two live drafts. NUT-501: PR `cashubtc/nuts#501`,
  open, authored `a1denvalu3`, opened 4 Dec 2026, 11 commits, 23 files,
  254-line spec, Keyset V4 version byte `03`, required suite
  `HYBRID_BLS12_381_POMFRIT_UOV_128S`, both classical BLS and PQ halves MUST
  verify; PQ key 46,591 B, raw `C_pq_` 119 B, proof `2,696 + 6,413·k` B for
  `k=1..16`, 9,109 B single, 15,522 B two-note, 12-sat token 21,226 B versus
  522 B V3 (marked author-reported benchmark); three-step commit/sign/prove
  flow. PR #504: open draft opened 12 Dec 2026, leaf version `0x01`, SHRINCS
  hash-based spend fallback on the proof secret, explicitly not blind issuance.
  It contrasts the sidecar/secondary fallback with true PQ blind issuance,
  explains why a PQ receipt/voucher is not PQ ecash, lists existing reference
  code (`a1denvalu3/vole-mole` branch `cashu-nut-501`, C++23 + C ABI, BSD-3;
  draft `cashubtc/cdk#3150`, opened 14 Dec 2026, 5 commits, 123 files on the
  Nutroot stack), and gives the ordered build list: (1) PQ-signed non-blind
  voucher baseline, (2) verifier-side NUT-501 proof check, (3) replay/
  measurement harness around `vole-mole`, (4) do not attempt a new blind scheme.
  It states drafts/open PRs, no audited deployment, NUT-501 NOT merged.

## Commits and checks

- `065bd3f` — Cashu notation decoder lesson + figure A + index/cross-links.
- `d8c9cc3` — blind post-quantum signatures lesson + figure B + index/cross-links.
- `b46849e` — Cashu integration lesson + figure C + index/cross-links.
- Final docs commit adds `PROGRESS.md` / `REPORT.md`.
- Pushed after each commit to `origin/pr/pq-blind-cashu-pages`; no merge to `main`.

Final checks:

```text
python3 site/build.py                 built 37 pages
python3 site/check_assets.py          checked 37 pages: 0 defect(s)
python3 site/check_index_coverage.py  checked 33 posts against index.md: 0 unlisted
python3 site/test_model_naming.py     Ran 2 tests ... OK
git diff --check                      clean
```

SVG label widths were checked programmatically against the 616 px text bound,
and headless Chrome captured each new page at 390x844. `site/check_layout_browser.mjs`
was not run because the environment has no Playwright module.

## Sources fetched (2026-12-17)

**Cashu specifications and drafts**

- `https://github.com/cashubtc/nuts/blob/14cda7b1b5af4ad9d9c6e5dc029b7debb59572d3/00.md`
  (raw fetched; v3 BLS12-381, hash-to-curve, secret bytes, Schnorr signing rule,
  pairing check).
- `https://github.com/cashubtc/nuts/blob/14cda7b1b5af4ad9d9c6e5dc029b7debb59572d3/legacy/00.md`
  and `.../02.md` (raw fetched; historical BDHKE and V3 keyset id `02`).
- `https://api.github.com/repos/cashubtc/nuts/pulls/501` and
  `https://github.com/cashubtc/nuts/pull/501` (metadata + body);
  `https://raw.githubusercontent.com/cashubtc/nuts/refs/pull/501/head/501.md`
  (254 lines), `.../tests/501-tests.md`, `.../00.md`, `.../02.md`, `.../13.md`;
  comment `https://github.com/cashubtc/nuts/pull/501#issuecomment-7769588784`
  (21,226 B / 522 B benchmark).
- `https://api.github.com/repos/cashubtc/nuts/pulls/504` and
  `https://github.com/cashubtc/nuts/pull/504`;
  `https://raw.githubusercontent.com/cashubtc/nuts/refs/pull/504/head/XX.md`.
- `https://raw.githubusercontent.com/SHRINCS/shrincs-bip/ab78e53e09736576adc53a76a0e6aa0efbc8b6b7/SHRINCS.md`
  (draft BIP, SHA-256 alone, security proof TODO).

**Research papers and venue**

- `https://eprint.iacr.org/2025/2097` (abstract/HTML; PDF fetch returned 403).
- `https://eprint.iacr.org/2025/895` (abstract/HTML; PDF returned 403).
- `https://eprint.iacr.org/2026/109` (abstract/HTML; PDF returned 403).
- `https://www.usenix.org/conference/usenixsecurity26/presentation/baum` and
  `https://www.usenix.org/system/files/usenixsecurity26-baum.pdf` (USENIX
  Security 26 metadata/abstract; PDF text checked for RO/QROM wording).
- `https://eprint.iacr.org/2026/1084` (abstract/HTML; PDF returned 403).

**Reference implementations**

- `https://github.com/a1denvalu3/vole-mole` (API metadata: BSD-3-Clause),
  `https://github.com/a1denvalu3/vole-mole/tree/cashu-nut-501` and branch API
  (head `b2671e7586972c5ff1b36f8dd0a65107c24f80d3`).
- `https://api.github.com/repos/cashubtc/cdk/pulls/3150` and
  `https://github.com/cashubtc/cdk/pull/3150` (draft metadata, 14 Dec 2026,
  5 commits, 123 files, Nutroot stack, limitations).

## Gaps and caveats

- NUT-501 and PR #504 are open drafts (GitHub API reports `draft: true` for
  both); NUT-501 is not merged, and no audited deployment exists.
- The 21,226 B V4 / 522 B V3 token comparison and 96.0 ms / 21.4 ms timings are
  author-reported in a PR comment on one machine with an in-process mint and
  SQLite; they were not independently reproduced here.
- ePrint PDF endpoints returned HTTP 403 on 2026-12-17. Papers 2025/2097,
  2025/895 and 2026/1084 were read from fetched abstract/HTML pages only; full
  proofs and security models beyond those abstracts were not audited. PoMFRIT
  also had the fetched USENIX PDF. No fetched source was upgraded to a QROM
  claim.
- No code audit was performed of `vole-mole` or CDK PR #3150; test counts and
  status come from PR text/metadata, not execution of those repositories.
- PR #504's spec is titled `NUT-XX: SHRINCS leaves`; "NUT-504" is shorthand
  from the PR number. The SHRINCS BIP is still a draft with security proof TODO.
- No ESP32 measurements were made; the ordered build list is a proposal.
- The repo's Playwright geometry check was unavailable because Playwright is
  not installed; figure text bounds and headless Chrome screenshots at 390 px
  were checked instead.
