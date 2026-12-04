#!/usr/bin/env python3
"""Figures for thoughts/phone-exit-demo.md.

Each figure is written to thoughts/assets/<name>.svg and rasterised with
rsvg-convert. Content is taken from the merged code (fips2go PR #2,
shim/src/phone_exit.rs), not from the design intent: the byte cap this post
originally described does not exist, and the destination is not pinned.

Palette follows the site: nostr purple ground, bitcoin orange ink.
"""
from __future__ import annotations

import subprocess
from pathlib import Path

ASSETS = Path(__file__).resolve().parent.parent / "thoughts" / "assets"

HEAD = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{alt}">
  <style>
    .bg{{fill:#3b0764}}
    .card{{fill:#4c1d95;stroke:rgba(247,147,26,0.35);stroke-width:1.5}}
    .hot{{fill:#4c1d95;stroke:#fbbf24;stroke-width:2}}
    .bad{{fill:#3b0764;stroke:rgba(251,191,36,0.55);stroke-width:1.5;stroke-dasharray:6 4}}
    .t{{fill:#f7931a;font:600 15px system-ui,-apple-system,sans-serif}}
    .s{{fill:#fbbf24;font:400 12.5px system-ui,-apple-system,sans-serif}}
    .b{{fill:#f7931a;font:600 12.5px system-ui,-apple-system,sans-serif}}
    .m{{fill:#fbbf24;font:600 11px system-ui,-apple-system,sans-serif;letter-spacing:.09em}}
    .n{{fill:#fbbf24;font:700 18px system-ui,-apple-system,sans-serif}}
    .line{{stroke:#f7931a;stroke-width:2;fill:none;opacity:.75}}
    .dash{{stroke:#fbbf24;stroke-width:1.6;fill:none;stroke-dasharray:5 5;opacity:.6}}
    .x{{stroke:#fbbf24;stroke-width:2.4;fill:none;opacity:.9}}
  </style>
  <rect class="bg" width="{w}" height="{h}" rx="14"/>
"""

TAIL = "</svg>\n"


def write(name: str, body: str, w: int, h: int, alt: str) -> None:
    svg = HEAD.format(w=w, h=h, alt=alt) + body + TAIL
    (ASSETS / f"{name}.svg").write_text(svg, encoding="utf-8")
    subprocess.run(
        ["rsvg-convert", "-w", str(w * 2), "-o", str(ASSETS / f"{name}.png"),
         str(ASSETS / f"{name}.svg")],
        check=True,
    )
    print(f"wrote {name}.svg + {name}.png")


# ---------------------------------------------------------------- figure 1
# The path, and where the phone sits in it.
f1 = """
  <text class="m" x="30" y="36">THE DEMO PATH — one pinned device, both directions</text>

  <rect class="card" x="30" y="58" width="150" height="92" rx="10"/>
  <text class="t" x="50" y="88">Buyer device</text>
  <text class="s" x="50" y="110">an npub you pinned</text>
  <text class="s" x="50" y="130">mesh identity</text>

  <rect class="hot" x="238" y="58" width="176" height="92" rx="10"/>
  <text class="t" x="258" y="88">Phone</text>
  <text class="s" x="258" y="110">the exit, in this demo</text>
  <text class="s" x="258" y="130">an app, not a router</text>

  <rect class="card" x="472" y="58" width="150" height="92" rx="10"/>
  <text class="t" x="492" y="88">Phone's uplink</text>
  <text class="s" x="492" y="110">Wi-Fi or cellular</text>
  <text class="s" x="492" y="130">whatever it has</text>

  <rect class="card" x="680" y="58" width="150" height="92" rx="10"/>
  <text class="t" x="700" y="88">Internet</text>
  <text class="s" x="700" y="110">the destination</text>
  <text class="s" x="700" y="130">the buyer named</text>

  <path class="line" d="M180 104 H238"/>
  <path class="line" d="M414 104 H472"/>
  <path class="line" d="M622 104 H680"/>
  <text class="s" x="186" y="96">mesh</text>
  <text class="s" x="430" y="96">socket</text>
  <text class="s" x="636" y="96">IP</text>

  <path class="dash" d="M326 150 V196"/>
  <text class="s" x="30" y="216">The buyer's IPv4 packet arrives inside an IPv6 packet addressed to this phone.</text>
  <text class="s" x="30" y="238">The phone unwraps it, checks who sent it, and dials the destination itself.</text>
  <text class="s" x="30" y="260">Replies come back the same way, rewrapped for that one peer.</text>

  <rect class="bad" x="30" y="286" width="800" height="86" rx="10"/>
  <text class="m" x="50" y="310">WHAT THE PHONE CAN SEE</text>
  <text class="s" x="50" y="334">The mesh address of the sender — not a claim inside the packet, but what FIPS reconstructed</text>
  <text class="s" x="50" y="354">from the authenticated session that carried it. That is why the pin is an identity.</text>
"""
write("phone-exit-path", f1, 860, 400, "A buyer's packets travel over the FIPS mesh to the phone, which forwards them to the internet and returns the replies")

# ---------------------------------------------------------------- figure 2
# The refusal list, as the code applies it.
f2 = """
  <text class="m" x="30" y="36">EVERY PACKET PASSES THIS GATE — refusals are the default</text>

  <rect class="hot" x="30" y="56" width="240" height="64" rx="10"/>
  <text class="t" x="50" y="84">Packet arrives</text>
  <text class="s" x="50" y="104">from the mesh, already authenticated</text>

  <path class="line" d="M270 88 H320"/>
  <polygon points="320,88 310,83 310,93" fill="#f7931a" opacity="0.75"/>

  <rect class="card" x="320" y="46" width="510" height="150" rx="10"/>
  <text class="m" x="340" y="70">REFUSED, IN THIS ORDER</text>
  <text class="s" x="340" y="94">not from the one pinned peer · addressed to some other node</text>
  <text class="s" x="340" y="116">inner source is not that peer's derived 100.64 address</text>
  <text class="s" x="340" y="138">a fragment · not TCP or UDP</text>
  <text class="s" x="340" y="160">longer than one mesh packet (1280) · too short to be IP</text>
  <text class="s" x="340" y="182">the 64-flow budget is already spent</text>

  <path class="dash" d="M330 196 V232"/>
  <text class="s" x="340" y="222">only what survives all of that is forwarded</text>

  <rect class="card" x="30" y="240" width="240" height="86" rx="10"/>
  <text class="t" x="50" y="270">Admitted</text>
  <text class="s" x="50" y="292">MSS clamped to the</text>
  <text class="s" x="50" y="310">mesh, then dialled</text>

  <rect class="bad" x="320" y="240" width="510" height="86" rx="10"/>
  <text class="m" x="340" y="264">REPLIES ARE CHECKED TOO</text>
  <text class="s" x="340" y="288">A reply is only sent back if its inner destination is that peer's</text>
  <text class="s" x="340" y="308">derived address — then it is wrapped back onto the mesh.</text>

  <text class="s" x="30" y="356">This is the same shape as the client's own defence, turned around.</text>
"""
write("phone-exit-gate", f2, 860, 380, "A packet is refused unless it comes from the one pinned peer, to this node, with a matching inner source and TCP or UDP")

# ---------------------------------------------------------------- figure 3
# Why no root.
f3 = """
  <text class="m" x="30" y="36">WHY THIS NEEDS NO ROOT WHERE THE LINUX DAEMON DOES</text>

  <text class="b" x="30" y="70">On a Linux host</text>
  <rect class="card" x="30" y="82" width="380" height="130" rx="10"/>
  <text class="s" x="50" y="106">The mesh ends at a kernel TUN.</text>
  <text class="s" x="50" y="128">IP-in-IPv6 (next header 4 / 41) is not</text>
  <text class="s" x="50" y="150">delivered to userspace any other way,</text>
  <text class="s" x="50" y="172">so fips-exitd binds raw sockets.</text>
  <text class="s" x="50" y="196">That needs CAP_NET_RAW, CAP_NET_ADMIN.</text>

  <text class="b" x="450" y="70">On the phone</text>
  <rect class="hot" x="450" y="82" width="380" height="130" rx="10"/>
  <text class="s" x="470" y="106">The mesh ends in a TUN the app owns</text>
  <text class="s" x="470" y="128">and already reads packet by packet.</text>
  <text class="s" x="470" y="150">The same bytes arrive through a seam</text>
  <text class="s" x="470" y="172">the app already has, in userspace.</text>
  <text class="s" x="470" y="196">No raw socket. No system privilege.</text>

  <path class="dash" d="M430 82 V212"/>

  <rect class="bad" x="30" y="240" width="800" height="96" rx="10"/>
  <text class="m" x="50" y="264">SO THE DAEMON WAS NOT PORTED</text>
  <text class="s" x="50" y="288">Its raw-socket design solves a kernel boundary the phone does not have. Porting it</text>
  <text class="s" x="50" y="308">would have needed root and would have proved nothing about an unrooted app.</text>
  <text class="s" x="50" y="326">The demo reuses the app's existing forwarder instead.</text>
"""
write("phone-exit-noroot", f3, 860, 360, "On a Linux host the exit needs raw sockets and privileges; on a phone the mesh ends in an app-owned tunnel so the same bytes arrive in userspace")

# ---------------------------------------------------------------- figure 4
# What is actually bounded (and what is not).
f4 = """
  <text class="m" x="30" y="36">WHAT IS BOUNDED — read from the draft code, not the plan</text>

  <rect class="card" x="30" y="56" width="255" height="112" rx="10"/>
  <text class="n" x="50" y="90">1</text>
  <text class="t" x="76" y="90">peer</text>
  <text class="s" x="50" y="116">One npub, pinned. Everything</text>
  <text class="s" x="50" y="136">else is refused by identity.</text>
  <text class="s" x="50" y="156">A new pin turns the demo off.</text>

  <rect class="card" x="302" y="56" width="255" height="112" rx="10"/>
  <text class="n" x="322" y="90">64</text>
  <text class="t" x="372" y="90">flows</text>
  <text class="s" x="322" y="116">Distinct flows per run.</text>
  <text class="s" x="322" y="136">The 65th is refused. This is</text>
  <text class="s" x="322" y="156">a count, not a byte budget.</text>

  <rect class="card" x="574" y="56" width="256" height="112" rx="10"/>
  <text class="n" x="594" y="90">0</text>
  <text class="t" x="620" y="90">revenue</text>
  <text class="s" x="594" y="116">Nothing is charged.</text>
  <text class="s" x="594" y="136">Payments are a separate</text>
  <text class="s" x="594" y="156">piece of work entirely.</text>

  <rect class="bad" x="30" y="192" width="800" height="120" rx="10"/>
  <text class="m" x="50" y="216">NOT BOUNDED, AND WORTH KNOWING</text>
  <text class="s" x="50" y="240">The destination is not pinned. The peer decides where its packets go, and the phone</text>
  <text class="s" x="50" y="260">forwards them. Only replies are checked against the peer's own address.</text>
  <text class="s" x="50" y="284">There is no byte cap. Sixty-four flows of any size, for as long as the session lives,</text>
  <text class="s" x="50" y="304">and the operator pays for all of it.</text>

  <text class="s" x="30" y="340">Earlier fork PR #1 had different limits. These diagrams describe draft PR #2 at 6fa0bc04.</text>
"""
write("phone-exit-limits", f4, 860, 368, "The demo pins one peer and allows 64 flows; it does not cap bytes, does not pin a destination, and charges nothing")

print("all figures written")
