#!/usr/bin/env python3
"""Offline audit of the Berlin hash-survey inventory, with optional URL check."""
import argparse
import csv
import hashlib
import html
import json
import re
import subprocess
import sys
import urllib.parse
import urllib.request
from pathlib import Path

DATA = Path("docs/research/data")
EXPECTED_SOURCES = {
    "liu-wang-2023-285-ripemd40",
    "liu-wang-2023-285-sha39-sfs",
    "liu-2023-277-ripemd36",
    "li-2024-31step-sha256",
    "zhang-2025-44step-sfs-ripemd",
    "lu-2026-1744-ripemd42",
    "baniata-2024-partial-pow",
    "heilman-2024-colliderscript",
}
REQUIRED_SOURCE_FIELDS = [
    "source_id", "meeting_numbers", "meeting_dates", "discussion_urls",
    "paper_title", "authors", "venue", "paper_url", "source_type",
    "attack_goal", "algorithm", "rounds", "output_bits", "iv",
    "classical_time", "classical_memory", "quantum", "demonstrated",
    "improvement", "bitcoin_relevance", "quote", "quote_url", "access_note",
]


def norm_url(s):
    return urllib.parse.urldefrag(norm(s))[0].rstrip("/")


def norm(s):
    s = html.unescape(s)
    for a, b in [("“", '"'), ("”", '"'), ("’", "'"), ("—", "-"), ("–", "-")]:
        s = s.replace(a, b)
    return re.sub(r"\s+", " ", s).strip()


def check(cond, msg, errors):
    if not cond:
        errors.append(msg)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--source-dir", default=str(Path.home() / "repos/bitdevsberlin"))
    ap.add_argument("--online", action="store_true")
    ap.add_argument("--skip-git", action="store_true")
    args = ap.parse_args()
    errors = []
    warnings = []

    coverage = json.loads((DATA / "coverage.json").read_text())
    agendas = list(csv.DictReader((DATA / "agendas.csv").open()))
    sources = json.loads((DATA / "sources.json").read_text())
    review = json.loads((DATA / "review.json").read_text())
    excerpts = norm((DATA / "source_excerpts.md").read_text())
    links = list(csv.DictReader((DATA / "hash_adjacent_links.csv").open()))

    # 1. Coverage / per-page inventory.
    check(len(agendas) == 87, f"agendas.csv has {len(agendas)} rows, expected 87", errors)
    nums = [int(r["seminar"]) for r in agendas]
    check(nums == list(range(87)), "seminar numbers are not exactly 0..86", errors)
    check(coverage["source_posts"] == 87, "coverage source_posts != 87", errors)
    check(coverage["seminar_range"] == [0, 86], "coverage seminar range != 0..86", errors)
    check(coverage["date_range"] == ["2019-10-16", "2026-12-09"], "date range mismatch", errors)
    check(coverage["homepage_links"] == 87, "homepage link count != 87", errors)
    check(coverage["feed_entries"] == 10, "feed entry count != 10", errors)
    check(coverage["latest"]["seminar"] == 86, "latest seminar != 86", errors)
    check(coverage["latest"]["date"] == "2026-12-09", "latest date mismatch", errors)
    check(coverage["missing_source_numbers"] == [], "missing source numbers", errors)
    check(coverage["missing_homepage_links"] == [], "missing homepage links", errors)
    check(coverage["extra_homepage_links"] == [], "extra homepage links", errors)
    check(coverage["http_status_counts"].get("200") == 87, "not all agendas returned 200", errors)
    check(coverage["probes"] == {"/page/2/": 404, "/sitemap.xml": 404, "/robots.txt": 404},
          "pagination/sitemap/robots probe changed", errors)
    for r in agendas:
        check(r["http_status"] == "200", f"agenda #{r['seminar']} status != 200", errors)
        check(r["homepage_linked"] == "True", f"agenda #{r['seminar']} not homepage linked", errors)
        check(len(r["source_sha256"]) == 64, f"agenda #{r['seminar']} bad source hash", errors)
        check(int(r["source_bytes"]) > 0, f"agenda #{r['seminar']} empty source", errors)
        check(r["review_category"] != "", f"agenda #{r['seminar']} has no review category", errors)
    dates = [r["date"] for r in agendas]
    check(dates == sorted(dates), "agenda dates are not sorted", errors)
    check(sum(1 for r in agendas if r["feed_entry"] == "True") == 10,
          "feed-linked agendas != 10", errors)
    check(sum(1 for r in agendas if int(r["keyword_count"]) > 0) == 62,
          "agendas with keyword hits != 62", errors)
    hits = list(csv.DictReader((DATA / "keyword_hits.csv").open()))
    check(len(hits) == 166, f"keyword context lines != 166 ({len(hits)})", errors)
    check(len(links) == 160, f"hash-adjacent links != 160 ({len(links)})", errors)
    check(len(review) == 87, "review.json does not cover 87 agendas", errors)
    check(sum(1 for r in agendas if r["review_category"] == "included_hash_attack") == 4,
          "included_hash_attack meetings != 4", errors)
    check(sum(1 for r in agendas if r["review_category"].startswith("included_")) == 7,
          "included meetings != 7", errors)

    # 2. Source inventory / citations.
    check(len(sources) == 8, f"sources.json has {len(sources)} rows, expected 8", errors)
    check({s["source_id"] for s in sources} == EXPECTED_SOURCES, "source_id set mismatch", errors)
    link_urls = {norm_url(r["url"]) for r in links}
    for s in sources:
        for f in REQUIRED_SOURCE_FIELDS:
            check(str(s.get(f, "")).strip() != "", f"{s.get('source_id')}: empty {f}", errors)
        check(s["paper_url"].startswith("https://"), f"{s['source_id']}: paper_url not https", errors)
        check(s["quote_url"].startswith("https://"), f"{s['source_id']}: quote_url not https", errors)
        check(norm(s["quote"]) in excerpts, f"{s['source_id']}: quote not in source excerpts", errors)
        for n in [x.strip() for x in s["meeting_numbers"].split(",")]:
            check(n.isdigit() and 0 <= int(n) <= 86, f"{s['source_id']}: bad meeting number {n}", errors)
        for d in [x.strip() for x in s["meeting_dates"].split(";") if x.strip()]:
            check(re.fullmatch(r"\d{4}-\d{2}-\d{2}", d) is not None,
                  f"{s['source_id']}: bad meeting date {d}", errors)
        # Every discussion URL must be one of the scanned hash-adjacent links.
        for u in re.split(r"\s*;\s*", s["discussion_urls"]):
            u = u.strip()
            if not u:
                continue
            check(norm_url(u) in link_urls,
                  f"{s['source_id']}: discussion URL not in hash_adjacent_links: {u}", errors)
    attack_rows = [s for s in sources if s["attack_goal"].startswith(("Collision", "Semi-free-start"))]
    check(len(attack_rows) == 6, f"attack result rows != 6 ({len(attack_rows)})", errors)
    check(len({s["paper_title"] for s in attack_rows}) == 5,
          "attack paper count != 5", errors)
    for s in sources:
        check("No quantum" in s["quantum"] or "no quantum" in s["quantum"].lower(),
              f"{s['source_id']}: quantum field lacks a clear classical-only/absence note", errors)

    # 3. Optional source snapshot existence/hash check.
    source_dir = Path(args.source_dir)
    if source_dir.exists():
        posts = sorted((source_dir / "_posts").glob("*socratic-seminar-*.md"))
        check(len(posts) == 87, f"source clone has {len(posts)} posts, expected 87", errors)
        by_name = {p.name: p for p in posts}
        for r in agendas:
            p = by_name.get(r["source_file"])
            check(p is not None, f"source file missing: {r['source_file']}", errors)
            if p is not None:
                h = hashlib.sha256(p.read_bytes()).hexdigest()
                check(h == r["source_sha256"], f"source hash changed: {r['source_file']}", errors)
    else:
        warnings.append(f"source clone not found at {source_dir}; skipped file-hash check")

    # 4. Optional live check of agenda URLs only.
    if args.online:
        for r in agendas:
            try:
                req = urllib.request.Request(
                    r["site_url"],
                    headers={"User-Agent": "bitdevs-hash-survey/1.0 (verification)"},
                )
                with urllib.request.urlopen(req, timeout=30) as resp:
                    check(resp.status == 200, f"live agenda #{r['seminar']} status {resp.status}", errors)
            except Exception as e:
                errors.append(f"live agenda #{r['seminar']} failed: {e}")

    # 5. Whitespace / git diff checks.
    if not args.skip_git:
        for cmd in (["git", "diff", "--check"], ["git", "diff", "--cached", "--check"]):
            cp = subprocess.run(cmd, capture_output=True, text=True)
            check(cp.returncode == 0, f"{' '.join(cmd)} failed: {cp.stdout}{cp.stderr}", errors)

    for w in warnings:
        print("WARN:", w)
    if errors:
        print("FAIL:")
        for e in errors:
            print(" -", e)
        sys.exit(1)
    print(
        "OK: 87 agendas (#0-#86, 2019-10-16..2026-12-09), all 87 HTTP 200; "
        f"{len(sources)} source rows / {len(attack_rows)} attack results from 5 papers; "
        f"{len(links)} hash-adjacent links; quotes/citations and review coverage verified."
    )


if __name__ == "__main__":
    main()
