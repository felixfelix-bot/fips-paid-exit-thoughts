#!/usr/bin/env python3
"""Figures for thoughts/ordering-with-a-ring-proof.md and the handover page.

Every label here is taken from the code at the SHAs named in the post, not from
the design intent:
  contextvm-services @ 9062585, cvm-orders @ 9708f6e,
  cvm-service-kit @ 03451aa, cvm-registry @ 5e9373c

Palette follows the site: nostr-purple ground, bitcoin-orange ink.
Written to thoughts/assets/<name>.svg and rasterised with rsvg-convert.
"""
from __future__ import annotations

import subprocess
from pathlib import Path

ASSETS = Path(__file__).resolve().parent.parent / "thoughts" / "assets"

STYLE = """  <style>
    .bg{fill:#3b0764}
    .card{fill:#4c1d95;stroke:rgba(247,147,26,0.35);stroke-width:1.5}
    .live{fill:#4c1d95;stroke:#fbbf24;stroke-width:2}
    .gap{fill:#3b0764;stroke:rgba(251,191,36,0.55);stroke-width:1.5;stroke-dasharray:6 4}
    .t{fill:#f7931a;font:600 15px system-ui,-apple-system,sans-serif}
    .s{fill:#fbbf24;font:400 12.5px system-ui,-apple-system,sans-serif}
    .b{fill:#f7931a;font:600 12.5px system-ui,-apple-system,sans-serif}
    .m{fill:#fbbf24;font:600 11px system-ui,-apple-system,sans-serif;letter-spacing:.09em}
    .n{fill:#fbbf24;font:700 17px system-ui,-apple-system,sans-serif}
    .line{stroke:#f7931a;stroke-width:2;fill:none;opacity:.75}
    .dash{stroke:#fbbf24;stroke-width:1.6;fill:none;stroke-dasharray:5 5;opacity:.65}
    .no{stroke:#fbbf24;stroke-width:1.6;fill:none;opacity:.9}
  </style>
"""


def svg(name: str, alt: str, w: int, h: int, body: str) -> None:
    doc = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" '
        f'width="{w}" height="{h}" role="img" aria-label="{alt}">\n'
        + STYLE
        + f'  <rect class="bg" width="{w}" height="{h}" rx="14"/>\n'
        + body
        + "</svg>\n"
    )
    path = ASSETS / (name + ".svg")
    path.write_text(doc, encoding="utf-8")
    subprocess.run(
        ["rsvg-convert", "-w", str(w * 2), "-o", str(ASSETS / (name + ".png")), str(path)],
        check=True,
    )
    print("wrote", path)


# ---------------------------------------------------------------- figure 1
def order_flow() -> None:
    body = """
  <text class="m" x="30" y="38">WHAT ACTUALLY MOVES IN A SATS-PAID PICKUP ORDER</text>

  <rect class="live" x="30" y="58" width="176" height="150" rx="10"/>
  <text class="t" x="48" y="86">customer</text>
  <text class="s" x="48" y="110">PWA at /order/</text>
  <text class="s" x="48" y="132">picks from 17 live</text>
  <text class="s" x="48" y="152">venues, pays one</text>
  <text class="s" x="48" y="172">BOLT11 invoice</text>

  <rect class="live" x="238" y="58" width="200" height="150" rx="10"/>
  <text class="t" x="256" y="86">cvm-orders</text>
  <text class="s" x="256" y="110">prices from its own</text>
  <text class="s" x="256" y="132">catalog, never the</text>
  <text class="s" x="256" y="152">client. SQLite, one</text>
  <text class="s" x="256" y="172">claim per payment</text>

  <rect class="live" x="470" y="58" width="200" height="150" rx="10"/>
  <text class="t" x="488" y="86">treasury</text>
  <text class="s" x="488" y="110">sats in, fiat out:</text>
  <text class="s" x="488" y="132">2fiat virtual card,</text>
  <text class="s" x="488" y="152">topped up by the</text>
  <text class="s" x="488" y="172">invoice's own amount</text>

  <rect class="live" x="702" y="58" width="228" height="150" rx="10"/>
  <text class="t" x="720" y="86">venue checkout</text>
  <text class="s" x="720" y="110">driven in a browser,</text>
  <text class="s" x="720" y="132">captcha solved by a</text>
  <text class="s" x="720" y="152">human over VNC.</text>
  <text class="s" x="720" y="172">Card never enters a server</text>

  <path class="line" d="M206 133 H232"/>
  <path class="line" d="M438 133 H464"/>
  <path class="line" d="M670 133 H696"/>
  <polygon points="232,133 224,129 224,137" fill="#f7931a"/>
  <polygon points="464,133 456,129 456,137" fill="#f7931a"/>
  <polygon points="696,133 688,129 688,137" fill="#f7931a"/>

  <text class="m" x="30" y="248">THE THREE PLACES MONEY CAN BE STRANDED</text>
  <rect class="card" x="30" y="264" width="286" height="92" rx="10"/>
  <text class="b" x="48" y="288">1 · invoice re-quoted</text>
  <text class="s" x="48" y="310">a restart that mints a second</text>
  <text class="s" x="48" y="330">BOLT11 for a paid order.</text>
  <text class="s" x="48" y="348">Closed by a compare-and-set write.</text>

  <rect class="card" x="336" y="264" width="286" height="92" rx="10"/>
  <text class="b" x="354" y="288">2 · claim raced</text>
  <text class="s" x="354" y="310">two pollers, or a poll and the</text>
  <text class="s" x="354" y="330">sweep, both marking it paid.</text>
  <text class="s" x="354" y="348">Closed: one quote, one order, forever.</text>

  <rect class="card" x="642" y="264" width="288" height="92" rx="10"/>
  <text class="b" x="660" y="288">3 · sats settled, food not</text>
  <text class="s" x="660" y="310">the venue fails after the card</text>
  <text class="s" x="660" y="330">was charged. Refund leg exists</text>
  <text class="s" x="660" y="348">in code; no HTTP route wires it.</text>

  <text class="s" x="30" y="392">Sats are final before any fiat is spent (ADR-0008) — so the failure mode is always "we owe the customer", never "the venue was charged twice".</text>
"""
    svg(
        "cvm-order-flow",
        "Customer, order service, treasury and venue checkout, with the three places money can be stranded and how each is closed",
        960,
        410,
        body,
    )


# ---------------------------------------------------------------- figure 2
def ring_gate() -> None:
    body = """
  <text class="m" x="30" y="38">THE RING GATE: SEVEN CHECKS, IN ORDER, FIRST FAILURE WINS</text>

  <rect class="live" x="30" y="56" width="440" height="356" rx="10"/>
  <text class="b" x="52" y="82">verify_order_proof (trust/gate.py)</text>

  <text class="s" x="52" y="112">1  proof present and fields parse —</text>
  <text class="s" x="72" y="132"><tspan class="b">missing-proof / bad-proof-structure</tspan></text>
  <text class="s" x="52" y="160">2  no duplicate keys in the ring —</text>
  <text class="s" x="72" y="180"><tspan class="b">duplicate-ring-keys</tspan></text>
  <text class="s" x="52" y="208">3  ring size ≥ k_min (4 demo, 16 prod)</text>
  <text class="s" x="52" y="236">4  ring is a SUBSET of the pinned set —</text>
  <text class="s" x="72" y="256"><tspan class="b">not-in-set</tspan></text>
  <text class="s" x="52" y="284">5  the set is current, not future-dated</text>
  <text class="s" x="52" y="312">6  verifier rebuilds the message from ITS</text>
  <text class="s" x="72" y="332">own order first — <tspan class="b">order-mismatch</tspan></text>
  <text class="s" x="52" y="360">7  LSAG closes, image unseen — <tspan class="b">bad-signature</tspan></text>
  <text class="s" x="52" y="380">   or <tspan class="b">order-already-proven</tspan></text>
  <text class="s" x="52" y="404">The seen-set runs LAST, so a refused proof never burns an image.</text>

  <rect class="card" x="502" y="56" width="428" height="150" rx="10"/>
  <text class="m" x="522" y="82">THE ATTACK THE DESIGN EXISTS FOR</text>
  <text class="s" x="522" y="108">ring = {attacker key, three scraped member keys}</text>
  <text class="s" x="522" y="130">signed by the attacker.</text>
  <text class="s" x="522" y="158">"Does the ring contain a trusted key?" → yes,</text>
  <text class="s" x="522" y="178">and a naive verifier accepts it.</text>
  <text class="s" x="522" y="198">Subset, not "contains", is the rule. Test asserts both.</text>

  <rect class="card" x="502" y="222" width="428" height="164" rx="10"/>
  <text class="m" x="522" y="248">WHAT THE PROOF DOES NOT SAY</text>
  <text class="s" x="522" y="274">Which member signed. Whether one of them is</text>
  <text class="s" x="522" y="294">solvent, or still listed today, or a stolen hot key.</text>
  <text class="s" x="522" y="322">Anonymity is capped by the pinned set: a one-key</text>
  <text class="s" x="522" y="342">set is a signature with more arithmetic, and the</text>
  <text class="s" x="522" y="362">UI has to say so (ADR-0001 D12).</text>

  <text class="s" x="30" y="436">17 tests pass — after tests/gen_keys.py writes the gitignored keys.local.json. A fresh clone cannot run them until it does.</text>
"""
    svg(
        "cvm-ring-gate",
        "The ordered verification rules of the LSAG ring gate, the non-member attack it exists to refuse, and what the proof does not claim",
        960,
        452,
        body,
    )


# ---------------------------------------------------------------- figure 3
def repo_map() -> None:
    body = """
  <text class="m" x="30" y="38">FIVE REPOSITORIES, ONE AXIS EACH</text>

  <rect class="live" x="30" y="56" width="286" height="150" rx="10"/>
  <text class="t" x="48" y="82">contextvm-services</text>
  <text class="s" x="48" y="106">specs, ADRs, CEP drafts, the</text>
  <text class="s" x="48" y="126">venue catalog, and the venue</text>
  <text class="s" x="48" y="146">CVM server + ring gate.</text>
  <text class="b" x="48" y="176">what a venue declares</text>

  <rect class="live" x="336" y="56" width="286" height="150" rx="10"/>
  <text class="t" x="354" y="82">cvm-orders</text>
  <text class="s" x="354" y="106">order lifecycle, pricing,</text>
  <text class="s" x="354" y="126">invoice, exactly-once</text>
  <text class="s" x="354" y="146">settlement, queue.</text>
  <text class="b" x="354" y="176">where the money is safe</text>

  <rect class="live" x="642" y="56" width="288" height="150" rx="10"/>
  <text class="t" x="660" y="82">cvm-registry</text>
  <text class="s" x="660" y="106">collector, allow-list, cache,</text>
  <text class="s" x="660" y="126">and the two PWAs customers</text>
  <text class="s" x="660" y="146">and facilitators actually use.</text>
  <text class="b" x="660" y="176">what a customer clicks</text>

  <rect class="card" x="30" y="228" width="440" height="128" rx="10"/>
  <text class="t" x="48" y="254">cvm-service-kit</text>
  <text class="s" x="48" y="278">CEP-6 announcement emitter: one card per service,</text>
  <text class="s" x="48" y="298">computed input tier, geohash at two precisions,</text>
  <text class="s" x="48" y="318">per-tool cap. 24 tests. Payments and the ring gate</text>
  <text class="s" x="48" y="338">are still to come (v0.1).</text>

  <rect class="card" x="490" y="228" width="440" height="128" rx="10"/>
  <text class="t" x="508" y="254">felixfelix-bot/fips-paid-exit-thoughts</text>
  <text class="s" x="508" y="278">This site. Where the notes, the handover for another</text>
  <text class="s" x="508" y="298">agent, and the honest status board live — so nobody</text>
  <text class="s" x="508" y="318">has to read a commit log to find out what is real.</text>

  <text class="s" x="30" y="384">Each repo builds its own suite; the venue catalogue is data, and every served venue must be reproducible from committed evidence on disk.</text>
"""
    svg(
        "cvm-repo-map",
        "Map of the five repositories: spec and catalogue, order service, registry and PWAs, service kit, and this notes site",
        960,
        400,
        body,
    )


# ---------------------------------------------------------------- figure 4
def status_board() -> None:
    body = """
  <text class="m" x="30" y="38">WHAT IS REAL, AND WHAT ONLY READS AS REAL</text>

  <rect class="live" x="30" y="56" width="286" height="286" rx="10"/>
  <text class="b" x="48" y="82">verified by running it</text>
  <text class="s" x="48" y="110">venue suite, both runners:</text>
  <text class="s" x="48" y="130">74 deno + 188 bun, 0 failed</text>
  <text class="s" x="48" y="158">order service: 252 passed,</text>
  <text class="s" x="48" y="178">87.9% line coverage</text>
  <text class="s" x="48" y="206">ring gate: 17 passed</text>
  <text class="s" x="48" y="234">7 venues / 791 items in the</text>
  <text class="s" x="48" y="254">committed anchor</text>
  <text class="s" x="48" y="282">17 venues served live by the</text>
  <text class="s" x="48" y="302">catalog the PWAs read</text>

  <rect class="card" x="336" y="56" width="286" height="286" rx="10"/>
  <text class="b" x="354" y="82">merged, not wired</text>
  <text class="s" x="354" y="110">the ring gate has no</text>
  <text class="s" x="354" y="130">production caller — nothing</text>
  <text class="s" x="354" y="150">in the venue server is even</text>
  <text class="s" x="354" y="170">the same language</text>
  <text class="s" x="354" y="198">refund leg: code + tests,</text>
  <text class="s" x="354" y="218">no HTTP route</text>
  <text class="s" x="354" y="246">CEP drafts: status Draft,</text>
  <text class="s" x="354" y="266">number provisional</text>
  <text class="s" x="354" y="294">two venue PRs open since</text>
  <text class="s" x="354" y="314">9 October</text>

  <rect class="gap" x="642" y="56" width="288" height="286" rx="10"/>
  <text class="b" x="660" y="82">not built</text>
  <text class="s" x="660" y="110">settlement inside the venue</text>
  <text class="s" x="660" y="130">CVM itself (it is Stage 1:</text>
  <text class="s" x="660" y="150">"no settlement, no Lightning")</text>
  <text class="s" x="660" y="178">unattended fiat: the card rail</text>
  <text class="s" x="660" y="198">has no authorize endpoint, and</text>
  <text class="s" x="660" y="218">3-D Secure needs a human</text>
  <text class="s" x="660" y="246">a venue API that confirms an</text>
  <text class="s" x="660" y="266">order — the reference is read</text>
  <text class="s" x="660" y="286">off the confirmation page</text>

  <text class="s" x="30" y="376">The gap between the middle column and the right one is the whole handover: everything is tested, almost nothing is connected.</text>
"""
    svg(
        "cvm-status",
        "Three columns: verified by running it, merged but not wired, and not built",
        960,
        392,
        body,
    )


if __name__ == "__main__":
    ASSETS.mkdir(parents=True, exist_ok=True)
    order_flow()
    ring_gate()
    repo_map()
    status_board()
