#!/usr/bin/env python3
"""Collect coverage and hash-related links from the BitDevs Berlin archive.

The canonical archive source is https://github.com/fjahr/bitdevsberlin.  This
script reads its `_posts` directory, checks every seminar page on the public
site, and writes small CSV/JSON inventories.  It does not download or store
the linked papers.  Curated source/exclusion annotations are read from
docs/research/data/{sources,review}.json when present.
"""
import argparse
import concurrent.futures
import csv
import hashlib
import json
import os
import re
import subprocess
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

# Word-boundary SHA avoids matching "shared", "shark" or "hardware".
TERMS = [
    "hash", "preimage", "pre-image", "collision", "ripemd",
    "cryptanalysis", "cryptanalytic", "differential", "grover", "quantum",
    "merkle", "sponge", "keccak", "blake", "birthday", "oracle",
    "reduced-round", "reduced round", "round-reduced", "length extension",
]
TERM_RE = re.compile(
    r"(?:hash[a-z0-9_-]*|pre-?image|collision|ripemd|cryptanalysis|cryptanalytic|"
    r"differential|grover|quantum|merkle|sponge|keccak|blake[a-z0-9_-]*|birthday|oracle|"
    r"reduced-round|reduced round|round-reduced|length extension)\b|"
    r"\bsha(?:-?(?:1|2(?:56)?|3|512))?\b",
    re.I,
)
LINK_RE = re.compile(r"\[([^\]]*)\]\((https?://[^)\s]+)")
POST_RE = re.compile(r"^(\d{4})-(\d{2})-(\d{2})-socratic-seminar-(\d+)\.md$")


def fetch(url, timeout=30):
    req = urllib.request.Request(
        url, headers={"User-Agent": "bitdevs-hash-survey/1.0 (research; no crawling)"}
    )
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.status, r.read(), r.headers.get("content-type", "")


def source_commit(source_dir):
    try:
        h = subprocess.check_output(
            ["git", "-C", str(source_dir), "rev-parse", "HEAD"], text=True
        ).strip()
        d = subprocess.check_output(
            ["git", "-C", str(source_dir), "log", "-1", "--format=%cI"], text=True
        ).strip()
        return h, d
    except Exception:
        return "", ""


def parse_posts(source_dir):
    rows = []
    for p in sorted(Path(source_dir, "_posts").glob("*.md")):
        m = POST_RE.match(p.name)
        if not m:
            continue
        y, mo, d, num = m.groups()
        text = p.read_bytes().decode("utf-8")
        title_m = re.search(r'^title:\s*"([^"]+)"', text, re.M)
        title = title_m.group(1) if title_m else f"Socratic Seminar #{int(num)}"
        url = f"https://bitdevs.berlin/{y}/{mo}/{d}/socratic-seminar-{int(num)}.html"
        hits = []
        for line_no, line in enumerate(text.splitlines(), 1):
            found = sorted({x.lower() for x in TERM_RE.findall(line)})
            if found:
                hits.append(
                    {
                        "seminar": int(num),
                        "date": f"{y}-{mo}-{d}",
                        "line": line_no,
                        "terms": ";".join(found),
                        "context": " ".join(line.strip().split())[:300],
                    }
                )
        links = []
        section = ""
        for line_no, line in enumerate(text.splitlines(), 1):
            if line.startswith("#"):
                section = line.lstrip("#").strip()
            for link_title, link_url in LINK_RE.findall(line):
                combined = f"{link_title} {link_url}"
                found = sorted({x.lower() for x in TERM_RE.findall(combined)})
                if found:
                    links.append(
                        {
                            "seminar": int(num),
                            "date": f"{y}-{mo}-{d}",
                            "section": section,
                            "link_title": link_title,
                            "url": link_url,
                            "line": line_no,
                            "terms": ";".join(found),
                        }
                    )
        rows.append(
            {
                "seminar": int(num),
                "date": f"{y}-{mo}-{d}",
                "source_file": p.name,
                "source_bytes": len(text.encode("utf-8")),
                "source_sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(),
                "title": title,
                "site_url": url,
                "keyword_terms": ";".join(sorted({t for h in hits for t in h["terms"].split(";")})),
                "keyword_count": len(hits),
                "hits": hits,
                "links": links,
            }
        )
    return rows


def parse_homepage(html):
    links = re.findall(r'href="(/20\d\d/\d\d/\d\d/socratic-seminar-\d+\.html)"', html)
    return [f"https://bitdevs.berlin{x}" for x in sorted(set(links))]


def parse_feed(xml):
    entries = []
    for block in re.findall(r"<entry>(.*?)</entry>", xml, re.S):
        href = re.search(r'<link[^>]+href="([^"]+)"', block)
        title = re.search(r"<title[^>]*>(.*?)</title>", block, re.S)
        pub = re.search(r"<published>([^<]+)</published>", block)
        if href:
            entries.append(
                {
                    "url": href.group(1),
                    "title": re.sub(r"<[^>]+>", "", title.group(1)) if title else "",
                    "published": pub.group(1) if pub else "",
                }
            )
    return entries


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--source-dir", default=os.path.expanduser("~/repos/bitdevsberlin"))
    ap.add_argument("--site", default="https://bitdevs.berlin")
    ap.add_argument("--out", default="docs/research/data")
    ap.add_argument("--skip-fetch", action="store_true")
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    posts = parse_posts(args.source_dir)
    if not posts:
        sys.exit(f"no _posts found in {args.source_dir}")

    statuses = {}
    home_links, feed_entries = [], []
    probes = {}
    if not args.skip_fetch:
        try:
            st, body, _ = fetch(args.site + "/")
            statuses["homepage"] = st
            home_links = parse_homepage(body.decode("utf-8", "replace"))
        except Exception as e:
            statuses["homepage"] = f"error: {e}"
        try:
            st, body, _ = fetch(args.site + "/feed.xml")
            statuses["feed"] = st
            feed_entries = parse_feed(body.decode("utf-8", "replace"))
        except Exception as e:
            statuses["feed"] = f"error: {e}"
        for path in ["/page/2/", "/sitemap.xml", "/robots.txt"]:
            try:
                st, body, _ = fetch(args.site + path)
                probes[path] = st
            except urllib.error.HTTPError as e:
                probes[path] = e.code
            except Exception as e:
                probes[path] = f"error: {e}"

        def check(row):
            try:
                st, body, _ = fetch(row["site_url"])
                return row["seminar"], st, len(body)
            except urllib.error.HTTPError as e:
                return row["seminar"], e.code, 0
            except Exception as e:
                return row["seminar"], f"error: {e}", 0

        with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
            for num, st, size in ex.map(check, posts):
                statuses[num] = (st, size)
    else:
        # Reuse committed agenda statuses; coverage.json is still rewritten.
        old = {}
        cov_path = out / "coverage.json"
        if cov_path.exists():
            old = json.loads(cov_path.read_text())
        home_links = old.get("homepage_urls", [])
        feed_entries = old.get("feed_urls", [])
        probes = old.get("probes", {})
        old_agendas = out / "agendas.json"
        if old_agendas.exists():
            for row in json.loads(old_agendas.read_text()):
                statuses[row["seminar"]] = (row.get("http_status", "not-fetched"), row.get("http_bytes", 0))

    home_set = set(home_links)
    for row in posts:
        st = statuses.get(row["seminar"], ("not-fetched", 0))
        if isinstance(st, tuple):
            row["http_status"], row["http_bytes"] = st
        else:
            row["http_status"], row["http_bytes"] = st, 0
        row["homepage_linked"] = row["site_url"] in home_set
        row["feed_entry"] = any(e["url"] == row["site_url"] for e in feed_entries)

    review = {}
    review_path = out / "review.json"
    if review_path.exists():
        review = {int(k): v for k, v in json.loads(review_path.read_text()).items()}
    for row in posts:
        r = review.get(row["seminar"], {})
        row["review_category"] = r.get("category", "no_hash_keyword")
        row["review_reason"] = r.get("reason", "No hash/preimage/collision term in the agenda text.")

    commit, commit_date = source_commit(args.source_dir)
    nums = [r["seminar"] for r in posts]
    expected = list(range(min(nums), max(nums) + 1))
    latest = max(posts, key=lambda r: r["date"])
    coverage = {
        "site": args.site,
        "source_repo": "https://github.com/fjahr/bitdevsberlin",
        "source_commit": commit,
        "source_commit_date": commit_date,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "source_posts": len(posts),
        "seminar_range": [min(nums), max(nums)],
        "date_range": [min(r["date"] for r in posts), max(r["date"] for r in posts)],
        "homepage_links": len(home_links),
        "homepage_urls": home_links,
        "homepage_latest": max(home_links) if home_links else "",
        "feed_entries": len(feed_entries),
        "feed_latest": max((e["published"] for e in feed_entries), default=""),
        "feed_urls": feed_entries,
        "probes": probes,
        "missing_source_numbers": [n for n in expected if n not in nums],
        "missing_homepage_links": sorted(set(r["site_url"] for r in posts) - home_set),
        "extra_homepage_links": sorted(home_set - set(r["site_url"] for r in posts)),
        "http_status_counts": {},
        "latest": {
            "seminar": latest["seminar"],
            "date": latest["date"],
            "url": latest["site_url"],
        },
    }
    counts = {}
    for r in posts:
        key = str(r["http_status"])
        counts[key] = counts.get(key, 0) + 1
    coverage["http_status_counts"] = counts

    (out / "coverage.json").write_text(json.dumps(coverage, indent=2) + "\n")
    (out / "agendas.json").write_text(json.dumps(posts, indent=2) + "\n")

    agenda_fields = [
        "seminar", "date", "title", "source_file", "source_bytes", "source_sha256",
        "site_url", "http_status", "http_bytes", "homepage_linked", "feed_entry",
        "keyword_terms", "keyword_count", "review_category", "review_reason",
    ]
    with (out / "agendas.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=agenda_fields, lineterminator="\n")
        w.writeheader()
        for r in posts:
            w.writerow({k: r.get(k, "") for k in agenda_fields})

    with (out / "keyword_hits.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["seminar", "date", "line", "terms", "context"], lineterminator="\n")
        w.writeheader()
        for r in posts:
            w.writerows(r["hits"])

    link_fields = ["seminar", "date", "section", "link_title", "url", "line", "terms"]
    with (out / "hash_adjacent_links.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=link_fields, lineterminator="\n")
        w.writeheader()
        for r in posts:
            w.writerows(r["links"])

    with (out / "review.csv").open("w", newline="") as f:
        w = csv.DictWriter(
            f,
            fieldnames=["seminar", "date", "site_url", "review_category", "review_reason"],
            lineterminator="\n",
        )
        w.writeheader()
        for r in posts:
            w.writerow({k: r[k] for k in w.fieldnames})

    sources_path = out / "sources.json"
    if sources_path.exists():
        sources = json.loads(sources_path.read_text())
        fields = [
            "source_id", "meeting_numbers", "meeting_dates", "discussion_urls",
            "paper_title", "authors", "venue", "paper_url", "doi", "source_type",
            "attack_goal", "algorithm", "rounds", "output_bits", "iv",
            "classical_time", "classical_memory", "quantum", "demonstrated",
            "improvement", "bitcoin_relevance", "quote", "quote_url",
            "access_note", "confidence",
        ]
        with (out / "sources.csv").open("w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
            w.writeheader()
            for s in sources:
                w.writerow({k: s.get(k, "") for k in fields})

    print(json.dumps({
        "agendas": len(posts),
        "range": coverage["seminar_range"],
        "dates": coverage["date_range"],
        "homepage_links": len(home_links),
        "feed_entries": len(feed_entries),
        "status_counts": counts,
        "out": str(out),
    }, indent=2))


if __name__ == "__main__":
    main()
