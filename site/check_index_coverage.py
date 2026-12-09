#!/usr/bin/env python3
"""Every post in thoughts/ must be linked from thoughts/index.md.

A file in thoughts/ is published whether or not the index mentions it, so an
unlinked post is live and reachable but invisible to anyone browsing the site.
This check exists because that had already happened six times (measured
2026-12-04, 19 posts, 6 unlisted) and nothing caught it.

Also verifies the count stated in the index description, because a stale
"Twelve notes" over nineteen posts is the same defect in prose form.

Exit 1 on any unlisted post. Run from the repo root:

    python3 site/check_index_coverage.py
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
THOUGHTS = ROOT / "thoughts"
INDEX = THOUGHTS / "index.md"

# Deliberately exempt: files that are part of the site's furniture rather than
# posts, and are reachable through their own nav.
EXEMPT: set[str] = {
    "index",
    "alphabet",     # referenced from the posts that need it, not a post itself
    "checklist",
    "contributing",
}


def main() -> int:
    if not INDEX.is_file():
        print(f"FAIL: {INDEX} is missing")
        return 1

    index_text = INDEX.read_text()
    posts = sorted(p.stem for p in THOUGHTS.glob("*.md"))
    posts = [p for p in posts if p not in EXEMPT]

    unlisted = [p for p in posts if f"({p}.html)" not in index_text]

    print(f"checked {len(posts)} posts against index.md: {len(unlisted)} unlisted")
    for p in unlisted:
        print(f"  NOT-INDEXED {p}")

    # The index description claims a count. Keep it honest.
    m = re.search(r"\b(\w+) notes\b", index_text)
    if m:
        WORDS = {
            "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6,
            "seven": 7, "eight": 8, "nine": 9, "ten": 10, "eleven": 11,
            "twelve": 12, "thirteen": 13, "fourteen": 14, "fifteen": 15,
            "sixteen": 16, "seventeen": 17, "eighteen": 18, "nineteen": 19,
            "twenty": 20,
        }
        claimed = WORDS.get(m.group(1).lower())
        if claimed is not None and claimed != len(posts):
            print(
                f"  STALE-COUNT index says '{m.group(1)} notes' but {len(posts)} posts exist"
            )
            unlisted.append("(count)")

    return 1 if unlisted else 0


if __name__ == "__main__":
    sys.exit(main())
