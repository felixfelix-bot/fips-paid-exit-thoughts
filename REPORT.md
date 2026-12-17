# REPORT — BitDevs Berlin hash cryptanalysis survey

Date: 2026-12-17
Branch: `pr/berlin-hash-survey`
Status: research inventory complete; feature branch only (not merged, not published)
Content commit: `cd8aa103265f35160d674760f22e2f02696609ec` (pushed to `origin/pr/berlin-hash-survey`)

## Deliverable

`docs/research/berlin-hash-survey.md`

Supporting data and reproducibility:

- `docs/research/data/agendas.csv` / `agendas.json` — 87 agendas, #0–#86, per-page HTTP/source-hash/keyword/review status.
- `docs/research/data/coverage.json` — homepage, feed, pagination, date range, latest-post checks.
- `docs/research/data/keyword_hits.csv` — 166 matched lines with context.
- `docs/research/data/hash_adjacent_links.csv` — 160 hash-adjacent linked items.
- `docs/research/data/review.csv` / `review.json` — semantic category and reason for all 87 agendas.
- `docs/research/data/sources.json` / `sources.csv` — 8 source rows / 6 attack results / 5 attack papers, plus 2 adjacent analyses.
- `docs/research/data/source_excerpts.md` — short quotations and access notes.
- `scripts/collect_bitdevs_hash_survey.py` — coverage/keyword/link collector.
- `scripts/verify_berlin_hash_survey.py` — inventory, citation, quote, source-hash and optional live-link audit.

## Coverage

- Source: <https://github.com/fjahr/bitdevsberlin>, commit `9bc6cf5fe3e02dbaf7d1e2daa55718d7354d32be` (2026-12-09).
- Archive: **87** seminars, #0–#86, **2019-10-16 through 2026-12-09**.
- All 87 source posts present; all 87 homepage-linked; all 87 page URLs HTTP **200**.
- Homepage lists all 87. Feed has only **10** entries (#77–#86). `/page/2/`, `/sitemap.xml`, `/robots.txt` are 404.
- No #87 in source/feed on 2026-12-17. The parent’s #0–#62/Dec-2024 cutoff is stale.
- Not claimed current or globally exhaustive after the snapshot.

## Main findings

- **6 genuine reduced-round hash-attack results from 5 papers**, across #41, #63, #75 and #83:
  - RIPEMD-160 36/80 fixed-IV collision, theoretical `2^64.5` (2023/277).
  - RIPEMD-160 40/80 fixed-IV collision, practical 16 h/115 threads, concrete pair (2023/285).
  - SHA-256 39/64 SFS collision, practical ~3 h/120 threads, free-start (2023/285).
  - SHA-256 31/64 fixed-IV practical collision, 1.2 h/64 threads, memory `2^19.8`, concrete pair (#54 tweet + #63 paper).
  - RIPEMD-160 44/80 SFS (first valid), 41/42 practical; abstract gives no numeric time/memory (#75).
  - RIPEMD-160 42/80 fixed-IV collision, three concrete pairs, theoretical `2^47.4` (#83).
- **No linked full-round SHA-256 or RIPEMD-160 collision/preimage break.** All genuine attacks are reduced-step. The 31-step SHA-256 paper explicitly says 33 steps remain.
- **No linked full SHA-256 preimage breakthrough.** #53 is a partial-preimage/PoW mining-economics paper (56-leading-zero threshold), not a compression-function inversion.
- **#61 ColliderScript is not a hash attack.** It is a covenant construction using generic 160-bit collisions (~`2^86` hash calls in the thread), not a new collision technique.
- All genuine attack improvements are **algorithm/software** (MILP/SAT/SMT, differential characteristics, memory-efficient MitM), not hardware. No linked attack paper states a quantum attack/complexity.
- Bitcoin roles separated: mining/PoW (double SHA-256), preimage (addresses/HTLCs), collision (RIPEMD-160 address hash), commitments (Merkle/Taproot/ColliderScript), PQ (signatures/migration). Reduced-step results do not directly break Bitcoin PoW or spending.
- **AI risk:** no linked source reports AI finding a hash collision/preimage. The #86 AI/PQ material is policy/industry, not hash cryptanalysis. Any AI-cost effect is labelled inference only; no timeline is asserted.

## Verification

Run:

```sh
python3 scripts/verify_berlin_hash_survey.py --online
git diff --check && git diff --cached --check
```

Last run: **PASS**. It checks 87 agendas/#0–#86, all HTTP 200, date range, homepage/feed counts, source hashes against the local clone, 8 source rows/6 attack results/5 papers, 160 links, quote-to-excerpt matching, discussion-URL presence, review coverage, and optional live agenda URLs.

## Gaps / honesty notes

- Full text read for the 31-step SHA-256 paper and the partial-preimage paper. For 2023/285, 2023/277, 2025 SFS RIPEMD and 2026/1744, only abstract/metadata was read due Cloudflare/paywall. Missing numbers were not guessed.
- #54’s tweet has no paper link; its link to the #63 paper is an inference from the identical 31-step practical claim and timing.
- ColliderScript PDF was not fetched (timeout); only thread claims are cited.
- No PDFs or large copyrighted files committed. No external posting, no secrets, no merge to `main`, no blog publication.
