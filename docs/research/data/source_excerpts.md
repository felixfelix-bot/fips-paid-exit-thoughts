# Source excerpts and access notes

Short quotations only. Full papers are not committed. Retrieved 2026-12-17.

## 2023/285 — RIPEMD-160 40-step / SHA-256 39-step SFS

- Linked from Seminar #41 (2023-03-14): <https://eprint.iacr.org/2023/285.pdf>
- Abstract: <https://eprint.iacr.org/2023/285>
- Quote: “We have practically found a colliding message pair for 40-step
  RIPEMD-160 in 16 hours with 115 threads.”
- Quote: “we also report the first semi-free-start (SFS) colliding message
  pair for 39-step SHA-256, which can be found in about 3 hours with 120
  threads.”
- Access: abstract read; direct PDF blocked by Cloudflare (HTTP 403), so the
  full paper was not read.

## 2023/277 — RIPEMD-160 36-step collision

- Linked from Seminar #41 (2023-03-14): <https://eprint.iacr.org/2023/277.pdf>
- Published page: <https://link.springer.com/chapter/10.1007/978-3-031-30634-1_7>
- Quote: “we propose a new collision attack on RIPEMD-160 that can reach up
  to 36 rounds with time complexity 2^64.5.”
- Access: Springer abstract read; full text not read. The ePrint abstract
  omitted the exponent, which the Springer abstract supplies.

## 31-step SHA-256 — tweet and paper

- Tweet linked from Seminar #54 (2024-04-10):
  <https://twitter.com/jedisct1/status/1772647350554464448>
- Tweet quote: “First practical SHA-256 collision for 31 steps. #fse2024”
- Paper linked from Seminar #63 (2025-01-08):
  <https://link.springer.com/chapter/10.1007/978-981-96-0941-3_8>
- Paper PDF: <https://link.springer.com/content/pdf/10.1007/978-981-96-0941-3_8.pdf>
- Quote: “we find a practical colliding message pair for 31-step SHA-256 in
  only 1.2 h with 64 threads and negligible memory.”
- Access: paper full text read via the Springer PDF reader proxy. The tweet
  has no paper link in the fetched text; its identity with the paper is an
  inference from the matching 31-step practical claim, not a verified link.

## 2025 SFS RIPEMD-160 — 44 steps

- Linked from Seminar #75 (2026-01-14):
  <https://link.springer.com/chapter/10.1007/978-981-95-5018-0_8>
- Quote: “we present the first valid SFS collision attack on 44-step
  RIPEMD-160. Additionally, we significantly reduce the time complexities of
  existing attacks on 41-, 42-, and 43-step variants, making it feasible to
  find colliding message pairs for 41- and 42-step versions within practical
  time for the first time.”
- Access: abstract read; full text is paywalled/preview only. No numeric
  time/memory is stated in the fetched abstract.

## 2026/1744 — RIPEMD-160 42-step collision

- Linked from Seminar #83 (2026-09-09): <https://eprint.iacr.org/2026/1744>
- Quote: “we identify three colliding message pairs for 42-step RIPEMD-160
  with theoretical time complexity of approximately 2^47.4, thereby improving
  the best practical collision attack by 2 steps on this hash function.”
- Access: ePrint abstract read; direct PDF blocked by Cloudflare (HTTP 403),
  so the full paper was not read.

## Partial preimage on PoW — adjacent, not a compression-function break

- Linked from Seminar #53 (2024-03-13):
  <https://www.sciencedirect.com/science/article/pii/S2096720924000071>
- Open-access PDF used:
  <http://publicatio.bibl.u-szeged.hu/34706/1/1-s2.0-S2096720924000071-main.pdf>
- Quote: “for any compromised portion of the network (q<0.5; honest majority
  assumption still holds), the attack was formally proven profitable, once
  the PoW mining puzzle difficulty reaches 56 leading zeros.”
- Access: full open-access PDF read from the University of Szeged repository.
  The journal page returned HTTP 403 to direct fetching.

## ColliderScript — adjacent construction, not an attack

- Linked from Seminar #61 (2024-11-13):
  <https://mailing-list.bitcoindevs.xyz/bitcoindev/CAEM=y+W2jyFoJAq9XrE9whQ7EZG4HRST01TucWHJtBhQiRTSNQ@mail.gmail.com/T/>
- Draft paper link in the thread: <https://colliderscript.co/colliderscript.pdf>
- Quote: “Spending such a covenant requires ~2^86 hash calls to SHA-1 and
  RIPEMD-160. In comparison, mining a Bitcoin block at current difficulty
  requires ~2^78.3 hash calls to SHA256x2.”
- Access: mailing-list thread read via a reader proxy. The PDF fetch timed
  out; paper metadata and full text were not verified.
