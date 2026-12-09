Publishes two documents about the ring-signature trust work and the paid
ContextVM service stack:

- `thoughts/ring-signatures-and-paid-services.md` — the public status note, linked
  from the index.
- `docs/HANDOVER-ring-contextvm-2026-12-09.md` — cold-reader handover: repo map,
  live surfaces, the invariants that must not regress, and the ordered list of
  what blocks a stranger.

Both are written against live state measured 2026-12-09, not against session notes:

- served catalog: **17 venues / 1,974 items** (`/menu.json`), API `{"ok":true}`;
- `/console/` and its replacement `/lnurlp/facilitator` both answer **502** — the
  operator half is down while the customer half is alive;
- four of five `cvm-services` repos report **no detected licence**;
- the ring gate is **mandatory in the provider spec** but still absent from
  `cvm-service-kit`, which is the declared-but-absent gap most likely to be
  mistaken for done.

Negative results are kept rather than dropped: venue basket prefill, captcha
automation, the hand-rolled NWC payer, scraping to decide supportability, and
decoy padding. Each carries where it is recorded.

Verification in this branch:

- `python3 site/build.py` → **24 pages**
- `python3 site/check_assets.py` → **0 defects**
- every external link in the new page returned **HTTP 200** at commit time
  (the only 404 was the page's own not-yet-deployed URL)

Docs-only. No source, no config, no deployment change.
