# BitDevs Berlin: hash cryptanalysis and preimage survey

**Scope.** Every Socratic Seminar agenda linked from <https://bitdevs.berlin>
and every linked discussion that looked like hash cryptanalysis, preimage,
collision, Merkle/commitment, or post-quantum work. The archive source is
<https://github.com/fjahr/bitdevsberlin>. This is a survey of what the Berlin
agendas actually linked, not a claim about all hash research worldwide.

**One-paragraph answer.** The archive contains **six genuine reduced-round
hash-attack results from five papers** across four meetings: RIPEMD-160
collisions at 36, 40 and 42 of 80 steps, a SHA-256 39-step semi-free-start
collision, a SHA-256 31-step practical collision, and RIPEMD-160
semi-free-start collisions up to 44 steps. There is **no linked full-round
SHA-256 or RIPEMD-160 collision/preimage break**, and no linked full SHA-256
preimage breakthrough. The partial-preimage item in #53 is a PoW mining
economics analysis, and ColliderScript in #61 is a covenant construction that
uses generic 160-bit collisions; neither is a new compression-function attack.

## Novice overview

- A **hash function** maps an arbitrary message to a fixed-size digest.
  SHA-256 outputs 256 bits; RIPEMD-160 outputs 160 bits.
- A **preimage attack** finds *any* message with a given digest. A
  **second-preimage attack** finds a different message with the same digest as
  a *given* message. A **collision attack** finds any two different messages
  with the same digest.
- A hash is built from repeated **steps/rounds** (SHA-256: 64; RIPEMD-160:
  80). Attacks usually cover only a reduced number of steps. “36/80” does not
  mean full RIPEMD-160 is broken.
- **Fixed IV** means the standard initial chaining value is used (an ordinary
  collision). **Free-start** lets the attacker choose the initial chaining
  value. **Semi-free-start (SFS)** lets the two messages share a chosen,
  non-standard initial value. SFS results are weaker than fixed-IV collisions.
- Costs such as `2^64.5` are expected work factors, not seconds. “Practical”
  means a concrete message pair was found with stated hardware; “theoretical”
  means the paper reports a complexity/characteristic without a concrete pair.
- Classical and quantum costs are separate. None of the linked genuine attack
  papers states a quantum attack or quantum speed-up. “Post-quantum” papers
  about signatures are not hash-collision attacks.
- Bitcoin uses SHA-256 in proof-of-work (double SHA-256) and in address
  hashing; RIPEMD-160 appears in `HASH160 = RIPEMD-160(SHA-256(pubkey))`.
  Merkle trees and Taproot use hash-based commitments. Hash-based signature
  schemes are a separate cryptographic use.

## Coverage and method

The public homepage currently lists **87** seminar pages, #0 through #86,
dated **2019-10-16 through 2026-12-09**. The source snapshot used was commit
`9bc6cf5fe3e02dbaf7d1e2daa55718d7354d32be` (2026-12-09). All 87 source files
are present in `_posts`, all 87 are linked from the homepage, and all 87 page
URLs returned **HTTP 200** when checked on 2026-12-17.

The RSS feed is **not** a complete archive: it contains 10 entries (the
latest ten, #77–#86). There is no `/page/2/`, `/sitemap.xml`, or `/robots.txt`
(`404`). The archive stops at **#86, 2026-12-09**; no #87 was present in the
source or feed on the check date. The parent’s earlier “#0–#62 through Dec
2024” description is stale; the site has 24 newer meetings. This report does
not claim the archive is current after the 2026-12-17 snapshot.

Mechanical pass over all 87 agendas: **62** contain at least one broad
hash-related term (hash/hashrate, SHA, RIPEMD, collision, preimage, Merkle,
quantum, etc.); every one was semantically reviewed, not keyword-only
rejected. The pass recorded **166 term-context lines** and **160
hash-adjacent links**. The 25 agendas with no such term were also checked for
coverage, but have no hash item to classify. Full per-page status and the
review reason are in:

- `docs/research/data/agendas.csv` and `agendas.json` — one row per agenda,
  status, source hash, link status, keyword terms, review category.
- `docs/research/data/coverage.json` — homepage/feed/page count checks.
- `docs/research/data/keyword_hits.csv` — every matched line with context.
- `docs/research/data/hash_adjacent_links.csv` — 160 linked items.
- `docs/research/data/review.csv` — semantic category/reason for all 87.
- `docs/research/data/sources.json`/`sources.csv` — curated source inventory.
- `docs/research/data/source_excerpts.md` — short quotations and access notes.

## Genuine hash-function cryptanalysis

These are the only linked items that report a new attack on a hash function’s
compression/collision/preimage security. All are reduced-step results.

| Meeting | Agenda link | Linked result / paper | Rounds | IV model | Status |
|---|---|---|---|---|---|
| #41, 2023-03-14 | <https://bitdevs.berlin/2023/03/14/socratic-seminar-41.html> | [2023/277](https://eprint.iacr.org/2023/277.pdf), “Analysis of RIPEMD-160” | RIPEMD-160 36/80 | fixed-IV collision | theoretical `2^64.5`; no concrete pair in abstract |
| #41, 2023-03-14 | same | [2023/285](https://eprint.iacr.org/2023/285.pdf), “New Records…” | RIPEMD-160 40/80 | fixed-IV collision | practical: 16 h / 115 threads; concrete pair |
| #41, 2023-03-14 | same | same 2023/285 | SHA-256 39/64 | semi-free-start | practical: ~3 h / 120 threads; concrete pair |
| #54 tweet, 2024-04-10; #63, 2025-01-08 | [#54](https://bitdevs.berlin/2024/04/10/socratic-seminar-54.html), [#63](https://bitdevs.berlin/2025/01/08/socratic-seminar-63.html) | [31-step SHA-256 paper](https://link.springer.com/chapter/10.1007/978-981-96-0941-3_8) | SHA-256 31/64 | fixed-IV collision | practical: 1.2 h / 64 threads, memory `2^19.8`; concrete pair |
| #75, 2026-01-14 | <https://bitdevs.berlin/2026/01/14/socratic-seminar-75.html> | [SFS RIPEMD-160](https://link.springer.com/chapter/10.1007/978-981-95-5018-0_8) | RIPEMD-160 44/80 SFS; 41/42 practical | semi-free-start | first valid 44-step SFS; 41/42 concrete; no numbers in abstract |
| #83, 2026-09-09 | <https://bitdevs.berlin/2026/09/09/socratic-seminar-83.html> | [2026/1744](https://eprint.iacr.org/2026/1744), “Improved Collision Attack…” | RIPEMD-160 42/80 | fixed-IV collision | three concrete pairs; theoretical `2^47.4` |

### 1. RIPEMD-160 36-step collision (2023/277)

Linked from **#41, 2023-03-14**. Primary: <https://eprint.iacr.org/2023/277.pdf>;
published version: <https://link.springer.com/chapter/10.1007/978-3-031-30634-1_7>
(DOI `10.1007/978-3-031-30634-1_7`).

The paper reports a collision attack on **36 of 80 RIPEMD-160 rounds** with
time complexity **`2^64.5`** for the 160-bit output. It is a fixed-IV
collision, not SFS. The fetched abstract does not report a concrete colliding
pair, so the table labels it theoretical. The improvement is a new
message-difference strategy and MILP-based signed-difference search, not
hardware. No quantum cost is stated.

> “we propose a new collision attack on RIPEMD-160 that can reach up to 36
> rounds with time complexity 2^64.5.” — Springer abstract

Access note: the ePrint abstract omitted the exponent; the Springer abstract
supplied it. Full text was not read.

### 2. RIPEMD-160 40-step practical collision (2023/285)

Linked from **#41, 2023-03-14**. Primary:
<https://eprint.iacr.org/2023/285.pdf>. The RIPEMD-160 part was published as
“Automating Collision Attacks on RIPEMD-160”, ToSC 2023, DOI
`10.46586/tosc.v2023.i4.112-142`.

The paper reports a **40/80-step fixed-IV collision**, with a concrete
colliding pair found in **16 hours on 115 threads**. Output is 160 bits. The
improvement is cryptanalytic software: different message differences plus
SAT/SMT-assisted MILP search. It is not a hardware result and states no
quantum complexity. The abstract distinguishes this collision from its SHA-256
SFS result, so the fixed-IV label follows the paper’s own terminology.

> “We have practically found a colliding message pair for 40-step RIPEMD-160
> in 16 hours with 115 threads.” — ePrint abstract

Access note: abstract read; full PDF blocked by Cloudflare (HTTP 403).

### 3. SHA-256 39-step semi-free-start collision (2023/285)

Same paper and meeting. It reports an **SFS** collision for **39 of 64
SHA-256 steps**, with a concrete pair in **about 3 hours on 120 threads**.
Output is 256 bits. Because it is SFS, the initial chaining value is free, not
the standard IV. Time is practical for that reduced-step target; memory is not
stated in the fetched abstract. The improvement is the differential/SAT-SMT
search, not hardware; no quantum cost is stated.

> “we also report the first semi-free-start (SFS) colliding message pair for
> 39-step SHA-256, which can be found in about 3 hours with 120 threads.” —
> ePrint abstract

### 4. SHA-256 31-step practical collision (tweet #54, paper #63)

The **#54** agenda tweets “First practical SHA-256 collision for 31 steps” with
the FSE 2024 hashtag. The tweet itself contains no paper link. The **#63**
agenda links the citable paper, *The First Practical Collision for 31-Step
SHA-256* (ASIACRYPT 2024), DOI `10.1007/978-981-96-0941-3_8`. Matching the
tweet’s claim to this paper is a **labelled inference**; the archive does not
prove they are the same announcement.

The paper attacks **31 of 64 steps**, outputs 256 bits, and uses a fixed
chaining value (ordinary collision, not SFS). It reports a concrete colliding
pair found in **1.2 hours on 64 threads**, with actual memory **`2^19.8`**.
For comparison, the paper says the previous 31-step collision had `2^49.8`
time and `2^48` memory. The improvement is a memory-efficient meet-in-the-
middle conversion plus a sparse signed differential characteristic—software
cryptanalysis, not hardware. No quantum complexity is stated.

> “we find a practical colliding message pair for 31-step SHA-256 in only 1.2 h
> with 64 threads and negligible memory.” — paper abstract

The paper is explicit that 33 steps remain and SHA-256 is not threatened.
Bitcoin PoW uses double SHA-256, so this is not a Bitcoin PoW break.

Access note: paper full text read via the Springer PDF reader proxy. The tweet
has no paper link; the tweet-to-paper identity is inferred, not verified.

### 5. RIPEMD-160 semi-free-start collisions up to 44 steps (2025 paper, #75)

Linked from **#75, 2026-01-14**. Primary:
<https://link.springer.com/chapter/10.1007/978-981-95-5018-0_8> (ASIACRYPT
2025, DOI `10.1007/978-981-95-5018-0_8`).

This paper reports the **first valid SFS collision attack on 44 of 80
RIPEMD-160 steps**. It also says colliding pairs for **41- and 42-step**
versions become practical for the first time and reduces the time complexity
of 41-, 42- and 43-step attacks. Because these are SFS, the initial chaining
value is free. Output is 160 bits. The improvement is differential clustering
plus a dedicated message-modification strategy, not hardware. The fetched
abstract gives **no numeric time/memory**, so none is invented here; the
44-step result is labelled mixed (valid attack, but the abstract only
explicitly calls 41/42 practical). No quantum cost is stated.

> “we present the first valid SFS collision attack on 44-step RIPEMD-160.
> Additionally, we significantly reduce the time complexities of existing
> attacks on 41-, 42-, and 43-step variants, making it feasible to find
> colliding message pairs for 41- and 42-step versions within practical time
> for the first time.” — abstract

Access note: abstract read via Springer; full text is paywalled/preview only.

### 6. RIPEMD-160 42-step collision (2026/1744, #83)

Linked from **#83, 2026-09-09**. Primary:
<https://eprint.iacr.org/2026/1744>.

The paper reports **three concrete colliding message pairs for 42 of 80
RIPEMD-160 steps**, with theoretical time complexity about **`2^47.4`**. It
is a fixed-IV collision, not SFS, and improves the best practical collision
by two steps. Output is 160 bits. The improvement is a new continuous
differential-characteristic structure plus a parallel SAT (PRS) search—an
algorithm/software advance, not hardware. Memory is not stated in the fetched
abstract, and no quantum cost is stated.

> “we identify three colliding message pairs for 42-step RIPEMD-160 with
> theoretical time complexity of approximately 2^47.4, thereby improving the
> best practical collision attack by 2 steps on this hash function.” —
> ePrint abstract

Access note: ePrint abstract read; full PDF blocked by Cloudflare (HTTP 403).

## Adjacent items that are not hash-function attacks

### Partial-preimage attack on PoW (#53, 2024-03-13)

Agenda: <https://bitdevs.berlin/2024/03/13/socratic-seminar-53.html>. Paper:
*Partial pre-image attack on Proof-of-Work based blockchains*, Blockchain:
Research and Applications 5 (2024) 100194, DOI
`10.1016/j.bcra.2024.100194`.

This models **partial preimage search against PoW mining** using a birthday-
paradox model. It argues the strategy can be profitable once difficulty
reaches **56 leading zeros** for a compromised portion `q < 0.5`. It is not a
new inversion of the SHA-256 compression function; the paper itself notes no
efficient SHA-256 preimage algorithm. It is classical, with no quantum cost,
and reports no new SHA-256 preimage pair. Improvement type: economics/analysis,
not algorithm or hardware.

> “for any compromised portion of the network (q<0.5; honest majority
> assumption still holds), the attack was formally proven profitable, once the
> PoW mining puzzle difficulty reaches 56 leading zeros.” — abstract

Access: full open-access PDF read from the University of Szeged repository;
the journal page returned HTTP 403 to direct fetching.

### ColliderScript (#61, 2024-11-13)

Agenda: <https://bitdevs.berlin/2024/11/13/socratic-seminar-61.html>. Thread:
<https://mailing-list.bitcoindevs.xyz/bitcoindev/CAEM=y+W2jyFoJAq9XrE9whQ7EZG4HRST01TucWHJtBhQiRTSNQ@mail.gmail.com/T/>.
Draft paper: <https://colliderscript.co/colliderscript.pdf>.

ColliderScript is a **covenant construction**, not a collision attack. It
uses generic **160-bit** SHA-1/RIPEMD-160 collisions and a birthday-bound
search; spending a covenant is quoted at **~`2^86` hash calls**, versus
~`2^78.3` SHA256x2 calls for a block at then-current mining difficulty. It is
classical, states no quantum cost, and is a proposed construction; the thread
says spending likely needs dedicated ASICs. It is relevant to Bitcoin
commitments, but it does not demonstrate a new hash cryptanalysis technique.

> “Spending such a covenant requires ~2^86 hash calls to SHA-1 and RIPEMD-160.
> In comparison, mining a Bitcoin block at current difficulty requires ~2^78.3
> hash calls to SHA256x2.” — mailing-list post

Access: thread read; linked PDF fetch timed out, so paper internals were not
verified. No claim here relies on the PDF beyond the thread quote.

## Bitcoin significance, separated by role

- **Mining / PoW.** Bitcoin uses double SHA-256. The linked SHA-256 attacks are
  reduced-step single-hash results: 31/64 collision and 39/64 SFS. They do not
  break full SHA-256 or Bitcoin PoW. `#53` is about mining economics, not a
  compression-function break. Hashrate/ASIC/Stratum items are mining
  engineering, not cryptanalysis.
- **Preimage.** No linked paper reports a full SHA-256 preimage attack. The
  only preimage-labelled paper is `#53` (partial preimage, PoW economics).
  Lightning “preimage” items (`#13`, `#16`, `#27`, `#38`, `#45`, `#48`, `#72`,
  `#85`) concern payment hashes/HTLCs, not SHA-256 inversion.
- **Collision.** RIPEMD-160 is used in Bitcoin address hashing, but the
  linked attacks are reduced-step (36, 40, 42/80) fixed-IV collisions or
  44/80 SFS. SHA-256 collisions are reduced-step (31/64). A collision in an
  address hash is not by itself a theft primitive for a fixed victim address;
  preimage/second-preimage resistance and full-round security still matter.
- **Commitments.** Merkle/Taproot/ColliderScript use collision resistance.
  `#61` is a construction that *consumes* 160-bit collisions; it is not an
  attack. `#70` analyses Taproot as a post-quantum commitment scheme and is a
  positive security result, not a break.
- **Post-quantum.** Hash-based signatures (Lamport/Winternitz/SHRINCS/SPHINCS
  variants), PQ migration proposals, and PQ signature aggregation are
  cryptographic uses of hashes, not hash cryptanalysis. They are excluded from
  the attack count. `#86`’s “Quantum Threat but make it AI” section is
  PQ policy/claims, not a reported hash preimage or collision breakthrough.

## Exclusions and ambiguous matches

The broad scan reviewed 62 agendas. Full per-meeting reasons are in
`review.csv`; grouped summary:

| Category | Meetings (examples) | Why excluded |
|---|---|---|
| Mining/hashrate/ASIC | 1, 8, 10, 11, 15, 17, 20, 21, 29, 39, 49, 52, 60, 70, 73, 74, 82, 86 | Hashrate, ASIC, Stratum, pool/energy economics; no compression-function attack. |
| Hash-based signatures / PQ | 5, 30, 52, 55, 57, 63, 66, 68, 70, 73, 74, 76–80, 82–86 | Signature schemes, migration, PQ commitments; hashes used as components, not attacked. |
| Merkle / commitments / consensus | 4, 6, 36, 57–59, 61, 70, 71, 73, 77, 79, 80, 84, 85 | Merkle trees, Taproot, covenants, ambiguous Merkle roots; no new hash break. |
| Lightning preimage engineering | 13, 16, 27, 38, 45, 48, 72, 84, 85 | Payment hashes, HTLC preimage handling, invoice/preimage bugs; not SHA-256 inversion. |
| Hash implementation/education | 2, 6, 7, 9, 15, 17, 27, 28, 33, 49, 50, 64, 69, 71, 78 | SHA animation, RIPEMD port, SHA-2 intrinsics, MuHash, TXHASH/SIGHASH, Blake3 demo. |
| False positives | 3, 4, 6, 35, 36, 65 | “Birthday” statistics, Merkle quiz, “differential” power analysis, oracles, MD5 hashquine. |

Specific ambiguities checked:

- **“hash”** is usually `hashrate`, `SIGHASH`, `TXHASH`, `hash_type`, or a
  commitment, not a hash-function attack.
- **“differential”** in `#6` is differential power analysis (side channel),
  not differential cryptanalysis of SHA/RIPEMD.
- **“birthday”** in `#3` is Bitcoin’s birthday statistics, not a birthday
  attack.
- **“preimage”** in Lightning/wallet items is a payment preimage or descriptor
  field, not a preimage break.
- **“MD5 hashquine”** in `#36` is a hash-art demo, not a new MD5 attack.
- **“Merkle”** in `#57–#59`, `#71`, `#80`, `#84`, `#85` is a commitment or
  consensus engineering topic, not a Merkle hash break.
- **“hash-based”** in `#74`, `#77`, `#84`, `#86` is signature design; exclude
  from collision/preimage attack counts.

## Which entries likely match the recollection

Without asserting certainty, the strongest candidates are:

1. **The 31-step SHA-256 practical collision** — the `#54` tweet is memorable,
   and `#63` links the primary paper. This is the most likely “hash
   breakthrough” memory.
2. **The 2023 RIPEMD-160/SHA-256 record paper** linked at `#41` — 40-step
   RIPEMD-160 and 39-step SHA-256 SFS, with concrete pairs.
3. **The later RIPEMD-160 papers** at `#75` (44-step SFS) and `#83` (42-step
   collision) if the memory is about repeated RIPEMD records.

If the recalled item was a **preimage** “breakthrough”, the archive’s only
preimage-labelled paper is `#53`; it is a partial-preimage/PoW economics
analysis, not a full SHA-256 preimage attack. If the recalled item was a
**collision-based Bitcoin trick**, that is likely `#61` ColliderScript, which
is a construction rather than an attack.

## AI risk

No agenda link in this archive reports AI finding a hash collision or
preimage. The only AI-labelled material is the `#86` “Quantum Threat but make
it AI” special, which links PQ policy/industry statements and an Anthropic
lattice-cryptography response; it does not report a SHA-256/RIPEMD-160
cryptanalysis result. **Labelled inference:** AI could reduce the engineering
cost of search, code generation, or hardware/ASIC work, but no source here
quantifies that effect for hash cryptanalysis, and this report gives no
timeline. Do not extrapolate an “AI breaks Bitcoin hashing” conclusion from
these agendas.

## Limitations and honesty notes

- Full text was read for the 31-step SHA-256 paper and the partial-preimage
  paper. For 2023/285, 2023/277, 2025 SFS RIPEMD, and 2026/1744, only the
  abstract/metadata was read (Cloudflare or paywall). No missing number was
  guessed.
- `#54`’s tweet does not cite a paper; linking it to `#63` is an inference from
  the identical 31-step practical claim and timing.
- ColliderScript’s PDF was not fetched; only the mailing-list text is quoted.
- The term pass is broad and deliberately over-inclusive; “no match” is not a
  claim that a page has no cryptographic content, only that the reviewed text
  contained no hash/preimage/collision item.
- The archive snapshot is 2026-12-17. It stops at #86, 2026-12-09. Later
  meetings or edits after that date are outside this survey.
