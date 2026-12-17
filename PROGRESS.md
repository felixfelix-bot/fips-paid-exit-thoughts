# PROGRESS — BitDevs Berlin hash survey

DONE (2026-12-17): verified current coverage against <https://bitdevs.berlin>
and source `fjahr/bitdevsberlin` commit `9bc6cf5`. Archive has 87 agendas,
#0–#86, 2019-10-16..2026-12-09; all 87 homepage-linked and HTTP 200. Feed has
only 10 entries; pagination/sitemap are 404; no #87. Parent’s #0–#62 cutoff is
stale. Did not claim currency after the snapshot.

DONE: mechanically scanned all 87 agenda texts; 62 contained broad hash-related
terms. Reviewed all 62 semantically and recorded context, links and exclusions.
Saved 166 keyword-context lines, 160 hash-adjacent links, per-page status/review
CSV/JSON, and coverage metadata under `docs/research/data/`.

DONE: followed the genuine hash-attack links to primary papers/abstracts and
separated them from hash-based signatures, mining engineering, Merkle/Taproot
commitments and Lightning preimage handling. Inventory: 6 reduced-round attack
results from 5 papers, 2 adjacent analyses (PoW partial preimage, ColliderScript),
plus the #54 tweet as a secondary 31-step claim. No full-round SHA-256/RIPEMD-160
break or full SHA-256 preimage break found.

DONE: wrote `docs/research/berlin-hash-survey.md` and `REPORT.md`; added
collector/auditor scripts. Offline + online audit passed; quotes, citations,
source hashes, agenda counts and `git diff --check` checked.

DONE: committed content as `cd8aa10` and pushed `origin/pr/berlin-hash-survey`.
Final audit passed (offline + live pages + `git diff --check`).

NEXT: none. Do not merge `main`, publish a blog post, or post externally.
