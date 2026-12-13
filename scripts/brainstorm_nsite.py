#!/usr/bin/env python3
"""Build and publish this site as a NIP-5A nsite on Nostr.

The manifest is a replaceable kind-35128 event; the files are uploaded to
Blossom and addressed by SHA-256. Brainstorm renders it at
https://brainstorm.world/s/<naddr>.

Usage:
    python3 scripts/brainstorm_nsite.py
    python3 scripts/brainstorm_nsite.py --dry-run
    python3 scripts/brainstorm_nsite.py --no-build

Signing:
    Set NOSTR_BUNKER_URL (NIP-46, preferred) or NOSTR_SECRET_KEY. Never
    commit a secret.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONFIG = ROOT / "brainstorm.json"
STATE = ROOT / ".brainstorm-mirror.json"
DEFAULT_SERVER = "https://blossom.primal.net"
DEFAULT_GATEWAY = "nsite.run"


def eprint(*args: object, end: str = "\n") -> None:
    print(*args, file=sys.stderr, end=end)


def load_config() -> dict:
    with CONFIG.open(encoding="utf-8") as fh:
        return json.load(fh)


def load_state() -> dict:
    if not STATE.exists():
        return {"version": 1, "posts": {}, "nsites": {}}
    with STATE.open(encoding="utf-8") as fh:
        data = json.load(fh)
    data.setdefault("posts", {})
    data.setdefault("nsites", {})
    return data


def save_state(state: dict) -> None:
    tmp = STATE.with_suffix(".json.tmp")
    with tmp.open("w", encoding="utf-8") as fh:
        json.dump(state, fh, indent=2, sort_keys=True)
        fh.write("\n")
    tmp.replace(STATE)


def encode_naddr(pubkey: str, identifier: str) -> str:
    proc = subprocess.run(
        ["nak", "encode", "naddr", "--kind", "35128", "--pubkey", pubkey, "--identifier", identifier],
        capture_output=True,
        text=True,
    )
    return proc.stdout.strip().splitlines()[-1] if proc.stdout.strip() else ""


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--dry-run", action="store_true", help="build and print the command, do not sign or upload")
    parser.add_argument("--no-build", action="store_true", help="reuse the existing site/public")
    parser.add_argument("--server", default=DEFAULT_SERVER, help=f"Blossom server (default {DEFAULT_SERVER})")
    parser.add_argument("--gateway", default=DEFAULT_GATEWAY, help=f"nsite gateway hostname (default {DEFAULT_GATEWAY})")
    parser.add_argument("--relay", action="append", default=[], help="relay (repeatable; overrides config)")
    parser.add_argument("--sec", default=os.environ.get("NOSTR_BUNKER_URL") or os.environ.get("NOSTR_SECRET_KEY"), help="NIP-46 bunker URL or nsec; defaults to NOSTR_BUNKER_URL/NOSTR_SECRET_KEY")
    args = parser.parse_args()

    cfg = load_config()
    nsite = cfg.get("nsite") or {}
    for key in ("identifier", "title", "description", "source"):
        if not nsite.get(key):
            eprint(f"brainstorm.json nsite.{key} is required")
            return 2

    public = ROOT / "site" / "public"
    if not args.no_build:
        print("building site…")
        subprocess.run(["python3", "site/build.py"], cwd=ROOT, check=True)
    if not public.is_dir():
        eprint(f"missing {public}; run python3 site/build.py")
        return 2

    files = [p for p in public.rglob("*") if p.is_file() and p.name not in (".nojekyll", ".DS_Store")]
    size = sum(p.stat().st_size for p in files)
    print(f"{len(files)} files, {size / 1_000_000:.1f} MB in {public}")
    if args.dry_run:
        print("would publish:", nsite["identifier"], nsite["title"])
        return 0

    if not args.sec:
        eprint("no signer: set NOSTR_BUNKER_URL (NIP-46) or NOSTR_SECRET_KEY, or pass --sec")
        return 2

    relays = args.relay or cfg.get("relays") or []
    env = os.environ.copy()
    env["NOSTR_SECRET_KEY"] = args.sec
    staging = Path(tempfile.mkdtemp(prefix="brainstorm-nsite-"))
    try:
        upload_dir = staging / "public"
        shutil.copytree(public, upload_dir, ignore=shutil.ignore_patterns(".nojekyll", ".DS_Store"))
        cmd = [
            "nak",
            "nsite",
            "upload",
            str(upload_dir),
            "--identifier",
            nsite["identifier"],
            "--title",
            nsite["title"],
            "--description",
            nsite["description"],
            "--source",
            nsite["source"],
            "--server",
            args.server,
            "--yes",
            *relays,
        ]
        proc = subprocess.run(cmd, capture_output=True, text=True, env=env)
    finally:
        shutil.rmtree(staging, ignore_errors=True)
    if proc.stdout:
        print(proc.stdout, end="")
    if proc.stderr:
        eprint(proc.stderr, end="")
    if proc.returncode != 0:
        return proc.returncode

    output = proc.stdout + "\n" + proc.stderr
    manifest = None
    for line in output.splitlines():
        line = line.strip()
        if line.startswith("{"):
            try:
                candidate = json.loads(line)
            except json.JSONDecodeError:
                continue
            if candidate.get("kind") == 35128 and candidate.get("sig"):
                manifest = candidate
    label = ""
    for line in output.splitlines():
        line = line.strip()
        if re.fullmatch(r"[0-9a-z-]{40,}", line) and line not in relays:
            label = line
    pubkey = manifest.get("pubkey") if manifest else ""
    naddr = encode_naddr(pubkey, nsite["identifier"]) if pubkey else ""
    url = f"https://{label}.{args.gateway}/" if label else ""

    state = load_state()
    entry = state["nsites"].get(nsite["identifier"], {})
    entry.update(
        {
            "identifier": nsite["identifier"],
            "title": nsite["title"],
            "source": nsite["source"],
            "server": args.server,
            "relays": relays,
        }
    )
    if manifest:
        entry["event_id"] = manifest["id"]
        entry["pubkey"] = pubkey
        entry["d"] = nsite["identifier"]
    if label:
        entry["label"] = label
    if naddr:
        entry["naddr"] = naddr
    if url:
        entry["url"] = url
    state["nsites"][nsite["identifier"]] = entry
    save_state(state)
    print(f"nsite {nsite['identifier']}: {entry.get('naddr', '?')} {entry.get('url', '')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
