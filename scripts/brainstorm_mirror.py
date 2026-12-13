#!/usr/bin/env python3
"""Mirror this site's posts to Nostr as NIP-23 long-form articles.

The repository is the source of truth. Each post in ``thoughts/*.md`` is
published as one replaceable kind-30023 event, signed by the operator's
Nostr key, so it can be read and searched on Brainstorm
(https://brainstorm.world) and in any NIP-23 client.

Usage:
    python3 scripts/brainstorm_mirror.py --all --changed
    python3 scripts/brainstorm_mirror.py --slug fips-memory-report
    python3 scripts/brainstorm_mirror.py --all --dry-run
    python3 scripts/brainstorm_mirror.py --verify

Signing:
    Set NOSTR_BUNKER_URL (NIP-46, preferred) or NOSTR_SECRET_KEY to a
    temporary nsec/ncryptsec. Never commit a secret.

The state file ``.brainstorm-mirror.json`` records the event id, nevent,
content hash and relays for every mirrored post. Commit it with the post.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import mimetypes
import os
import re
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STATE = ROOT / ".brainstorm-mirror.json"
CONFIG = ROOT / "brainstorm.json"

DEFAULT_RELAYS = [
    "wss://relay.primal.net",
    "wss://relay.snort.social",
    "wss://nos.lol",
    "wss://tags.brainstorm.world/relay",
]

DEFAULT_HOUSE_OBSERVER = (
    "be7bf5de068c1d842ed34a7c270507ec940f5ea51671cfd062a95e9d09420d0a"
)

# Words worth a topic tag. Only the first match of each key is counted, and
# the list is capped so a post does not become a wall of tags.
DEFAULT_KEYWORD_TAGS = {
    "fips": "fips",
    "tollgate": "tollgate",
    "cashu": "cashu",
    "lightning": "lightning",
    "bitcoin": "bitcoin",
    "nostr": "nostr",
    "openwrt": "openwrt",
    "archy": "archy",
    "balloon": "balloon",
    "esp32": "esp32",
    "mptcp": "mptcp",
    "reticulum": "reticulum",
    "wireguard": "wireguard",
    "mesh": "mesh",
    "privacy": "privacy",
    "wallet": "wallet",
}


def eprint(*args: object, end: str = "\n") -> None:
    print(*args, file=sys.stderr, end=end)


def load_config() -> dict:
    if not CONFIG.exists():
        eprint(f"missing {CONFIG}")
        sys.exit(2)
    with CONFIG.open(encoding="utf-8") as fh:
        return json.load(fh)


def parse_frontmatter(text: str) -> tuple[dict[str, str], str]:
    if not text.startswith("---"):
        return {}, text.lstrip("\n")
    parts = text.split("---", 2)
    if len(parts) < 3:
        return {}, text.lstrip("\n")
    meta: dict[str, str] = {}
    for line in parts[1].strip().splitlines():
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        meta[key.strip()] = value
    return meta, parts[2].lstrip("\n")


def parse_date(value: str) -> int | None:
    value = (value or "").strip()
    if not value:
        return None
    for fmt in ("%Y-%m-%d", "%Y-%m-%dT%H:%M:%SZ", "%Y-%m-%d %H:%M"):
        try:
            dt = datetime.strptime(value, fmt).replace(tzinfo=timezone.utc)
            # Noon UTC keeps the date stable for every reader's timezone.
            return int((dt + timedelta(hours=12)).timestamp())
        except ValueError:
            continue
    return None


def strip_duplicate_title(body: str, title: str) -> str:
    lines = body.splitlines()
    if not lines:
        return body
    first = lines[0].lstrip()
    if first.startswith("# "):
        heading = first[2:].strip()
        norm = lambda s: re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()
        if norm(heading) == norm(title):
            rest = lines[1:]
            while rest and not rest[0].strip():
                rest.pop(0)
            return "\n".join(rest)
    return body


def absolute_url(url: str, cfg: dict, slug: str) -> str:
    url = url.strip()
    if url.startswith(("http://", "https://")):
        return url
    canonical_base = cfg["canonical_base"].rstrip("/") + "/"
    raw_base = cfg.get("raw_base", "").rstrip("/") + "/"
    if url.startswith("assets/"):
        return canonical_base + url
    if url.startswith("diagrams/") and raw_base:
        return raw_base + "thoughts/" + url
    if url.startswith("../"):
        # Posts occasionally point at a sibling document by relative path.
        return canonical_base + url.split("/")[-1]
    if re.match(r"^[a-z0-9-]+\.md(#.*)?$", url):
        return canonical_base + re.sub(r"\.md(#.*)?$", r".html\1", url)
    return url


def rewrite_links(body: str, cfg: dict, slug: str) -> str:
    def repl(match: re.Match[str]) -> str:
        alt, url = match.group(1), match.group(2)
        return f"![{alt}]({absolute_url(url, cfg, slug)})"

    body = re.sub(r"!\[([^\]]*)\]\(([^)]+)\)", repl, body)

    def link_repl(match: re.Match[str]) -> str:
        label, url = match.group(1), match.group(2)
        if url.startswith(("http://", "https://", "#", "mailto:")):
            return match.group(0)
        if re.match(r"^[a-z0-9-]+\.md(#.*)?$", url):
            return f"[{label}]({absolute_url(url, cfg, slug)})"
        return match.group(0)

    return re.sub(r"\[([^\]]+)\]\(([^)]+)\)", link_repl, body)


def image_tags(body: str, cfg: dict, slug: str) -> tuple[list[list[str]], list[str]]:
    imeta: list[list[str]] = []
    urls: list[str] = []
    for match in re.finditer(r"!\[([^\]]*)\]\(([^)]+)\)", body):
        alt = " ".join(match.group(1).split())
        url = absolute_url(match.group(2), cfg, slug)
        if not url.startswith(("http://", "https://")):
            continue
        mime = mimetypes.guess_type(url.split("?")[0])[0] or "image/*"
        fields = [f"url {url}", f"m {mime}"]
        if alt:
            fields.append(f"alt {alt}")
        imeta.append(["imeta", *fields])
        if url not in urls:
            urls.append(url)
    return imeta, urls


def topic_tags(meta: dict[str, str], body: str, cfg: dict) -> list[str]:
    wanted: list[str] = []

    def add(tag: str) -> None:
        tag = tag.strip().lower()
        if tag and tag not in wanted and re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,63}", tag):
            wanted.append(tag)

    for tag in cfg.get("default_tags", []):
        add(tag)
    text = " ".join([meta.get("title", ""), meta.get("description", ""), body[:4000]]).lower()
    for needle, tag in (cfg.get("keyword_tags") or DEFAULT_KEYWORD_TAGS).items():
        if re.search(rf"\b{re.escape(needle.lower())}\b", text):
            add(tag)
    return wanted[:8]


def build_event(md: Path, cfg: dict, kind: int, now: bool) -> dict:
    slug = md.stem
    meta, body = parse_frontmatter(md.read_text(encoding="utf-8"))
    title = " ".join(meta.get("title", slug).split())
    description = " ".join(meta.get("description", "").split())
    status = meta.get("status", "").strip()

    body = strip_duplicate_title(body, title)
    body = rewrite_links(body, cfg, slug)
    canonical = (
        cfg["canonical_base"].rstrip("/") + "/"
        if slug == "index"
        else cfg["canonical_base"].rstrip("/") + "/" + slug + ".html"
    )
    nsite_url = (cfg.get("nsite") or {}).get("url", "").strip()

    footer = f"\n\n---\n\nCanonical: {canonical}\n"
    if nsite_url:
        footer += f"Nostr site: {nsite_url}\n"
    if canonical not in body:
        body = body.rstrip() + footer

    imeta, image_urls = image_tags(body, cfg, slug)
    published_at = parse_date(meta.get("date", "")) or int(time.time())
    created_at = int(time.time()) if now else published_at

    if kind == 1:
        tags = [["t", tag] for tag in topic_tags(meta, body, cfg)]
    else:
        tags = [
            ["d", f"{cfg['site']}/{slug}"],
            ["title", title],
        ]
        if description:
            tags.append(["summary", description])
        tags.append(["published_at", str(published_at)])
        tags.extend(["t", tag] for tag in topic_tags(meta, body, cfg))

    tags.append(["r", canonical])
    if nsite_url:
        tags.append(["r", nsite_url])
    for url in image_urls[:4]:
        tags.append(["r", url])
    tags.extend(imeta)
    tags.append(["client", "brainstorm-mirror"])

    return {
        "kind": kind,
        "created_at": created_at,
        "tags": tags,
        "content": body,
        "slug": slug,
        "title": title,
        "status": status,
        "canonical": canonical,
    }


def is_draft(meta_status: str, cfg: dict) -> bool:
    if cfg.get("include_drafts"):
        return False
    return bool(re.match(r"^\s*draft\b", meta_status or "", re.IGNORECASE))


def nak_event(event: dict, sec: str, relays: list[str]) -> dict:
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", suffix=".md", delete=False) as fh:
        fh.write(event["content"])
        body_path = fh.name
    try:
        env = os.environ.copy()
        env["NOSTR_SECRET_KEY"] = sec
        args = [
            "nak",
            "event",
            "-k",
            str(event["kind"]),
            "-c",
            f"@{body_path}",
            "--created-at",
            str(event["created_at"]),
        ]
        for tag in event["tags"]:
            if tag[0] == "d":
                args += ["-d", tag[1]]
            elif len(tag) == 2:
                args += ["-t", f"{tag[0]}={tag[1]}"]
            else:
                args += ["-t", f"{tag[0]}=" + " ".join(tag[1:])]
        args += relays
        proc = subprocess.run(args, capture_output=True, text=True, env=env)
        eprint(proc.stderr, end="")
        signed = None
        for line in proc.stdout.splitlines():
            line = line.strip()
            if not line.startswith("{"):
                continue
            try:
                candidate = json.loads(line)
            except json.JSONDecodeError:
                continue
            if candidate.get("sig") and candidate.get("id"):
                signed = candidate
        if signed is None:
            raise RuntimeError(f"nak did not return a signed event (exit {proc.returncode})")
        return signed
    finally:
        os.unlink(body_path)


def nevent_for(event: dict, relays: list[str]) -> str:
    args = ["nak", "encode", "nevent", "--author", event["pubkey"]]
    for relay in relays[:4]:
        args += ["--relay", relay]
    args.append(event["id"])
    proc = subprocess.run(args, capture_output=True, text=True)
    return proc.stdout.strip().splitlines()[-1] if proc.stdout.strip() else ""


def load_state() -> dict:
    if not STATE.exists():
        return {"version": 1, "posts": {}, "nsites": {}}
    with STATE.open(encoding="utf-8") as fh:
        data = json.load(fh)
    data.setdefault("version", 1)
    data.setdefault("posts", {})
    data.setdefault("nsites", {})
    return data


def save_state(state: dict) -> None:
    tmp = STATE.with_suffix(".json.tmp")
    with tmp.open("w", encoding="utf-8") as fh:
        json.dump(state, fh, indent=2, sort_keys=True)
        fh.write("\n")
    tmp.replace(STATE)


def post_files(cfg: dict) -> list[Path]:
    source = ROOT / cfg.get("source_dir", "thoughts")
    return sorted(p for p in source.glob("*.md") if p.name != "index.md")


def publish_one(md: Path, cfg: dict, kind: int, now: bool, sec: str, relays: list[str], state: dict, force: bool) -> dict:
    event = build_event(md, cfg, kind, now)
    meta, _ = parse_frontmatter(md.read_text(encoding="utf-8"))
    if is_draft(meta.get("status", ""), cfg):
        eprint(f"skip {event['slug']}: draft")
        return {"skipped": True}
    digest = hashlib.sha256(
        json.dumps([event["title"], event["content"], event["tags"]], sort_keys=True).encode()
    ).hexdigest()
    previous = state["posts"].get(event["slug"], {})
    if not force and previous.get("sha256") == digest and previous.get("event_id"):
        eprint(f"unchanged {event['slug']}: {previous.get('nevent') or previous['event_id']}")
        return {"unchanged": True, **previous}

    signed = nak_event(event, sec, relays)
    nevent = nevent_for(signed, relays)
    entry = {
        "slug": event["slug"],
        "d": f"{cfg['site']}/{event['slug']}",
        "kind": event["kind"],
        "event_id": signed["id"],
        "nevent": nevent,
        "sha256": digest,
        "created_at": signed["created_at"],
        "canonical": event["canonical"],
        "relays": relays,
    }
    state["posts"][event["slug"]] = entry
    save_state(state)
    eprint(f"published {event['slug']}: {nevent or signed['id']}")
    return entry


def verify(cfg: dict, state: dict, limit: int | None) -> int:
    failures = 0
    entries = list(state["posts"].items())
    if limit:
        entries = entries[:limit]
    for slug, entry in entries:
        event_id = entry.get("event_id")
        if not event_id:
            continue
        found = 0
        for relay in entry.get("relays", []):
            proc = subprocess.run(
                ["nak", "req", "-i", event_id, relay],
                capture_output=True,
                text=True,
                timeout=30,
            )
            if event_id in proc.stdout:
                found += 1
        ok = found > 0
        failures += 0 if ok else 1
        print(f"{'ok  ' if ok else 'MISS'} {slug}: {found}/{len(entry.get('relays', []))} relays  {entry.get('nevent') or event_id}")
    return failures


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--slug", action="append", default=[], help="post slug (repeatable)")
    parser.add_argument("--all", action="store_true", help="all non-index posts")
    parser.add_argument("--changed", action="store_true", help="only new or changed posts (default with --all)")
    parser.add_argument("--force", action="store_true", help="publish even if unchanged")
    parser.add_argument("--dry-run", action="store_true", help="print the event, do not sign or publish")
    parser.add_argument("--summary", action="store_true", help="with --dry-run, print one line per post")
    parser.add_argument("--verify", action="store_true", help="check the state file against relays")
    parser.add_argument("--kind", type=int, default=None, choices=[1, 30023])
    parser.add_argument("--now", action="store_true", help="use now instead of the frontmatter date")
    parser.add_argument("--relay", action="append", default=[], help="relay (repeatable; overrides config)")
    parser.add_argument("--limit", type=int, default=None, help="stop after N posts")
    parser.add_argument("--delay", type=float, default=1.0, help="seconds between posts")
    parser.add_argument("--sec", default=os.environ.get("NOSTR_BUNKER_URL") or os.environ.get("NOSTR_SECRET_KEY"), help="NIP-46 bunker URL or nsec; defaults to NOSTR_BUNKER_URL/NOSTR_SECRET_KEY")
    args = parser.parse_args()

    cfg = load_config()
    if args.relay:
        relays = args.relay
    else:
        relays = cfg.get("relays") or DEFAULT_RELAYS
    kind = args.kind or cfg.get("kind", 30023)
    state = load_state()

    if args.verify:
        return 1 if verify(cfg, state, args.limit) else 0

    files = post_files(cfg)
    if args.slug:
        wanted = set(args.slug)
        files = [p for p in files if p.stem in wanted]
        missing = wanted - {p.stem for p in files}
        if missing:
            eprint(f"unknown slug(s): {', '.join(sorted(missing))}")
            return 2
    elif not args.all:
        eprint("choose --slug, --all or --verify")
        return 2

    if args.limit:
        files = files[: args.limit]
    if not files:
        eprint("no posts matched")
        return 2

    if args.dry_run:
        for md in files:
            event = build_event(md, cfg, kind, args.now)
            if args.summary:
                images = sum(1 for tag in event["tags"] if tag[0] == "imeta")
                print(f"{event['slug']}\t{event['kind']}\t{len(event['tags'])} tags\t{images} images\t{event['title']}")
            else:
                print(json.dumps(event, indent=2, ensure_ascii=False))
        return 0

    if not args.sec:
        eprint("no signer: set NOSTR_BUNKER_URL (NIP-46) or NOSTR_SECRET_KEY, or pass --sec")
        return 2

    published = unchanged = skipped = 0
    for index, md in enumerate(files):
        result = publish_one(md, cfg, kind, args.now, args.sec, relays, state, args.force)
        if result.get("skipped"):
            skipped += 1
        elif result.get("unchanged"):
            unchanged += 1
        else:
            published += 1
        if index + 1 < len(files) and args.delay:
            time.sleep(args.delay)
    print(f"published={published} unchanged={unchanged} skipped={skipped}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
