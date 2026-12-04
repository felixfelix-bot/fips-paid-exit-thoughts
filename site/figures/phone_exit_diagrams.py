#!/usr/bin/env python3
"""Generate phone-exit SVG/PNG figures; --check measures actual Chrome text boxes.

Requires rsvg-convert and google-chrome (or chromium). No Python dependencies.
Text containers are intentional; checks reject text crossing their borders,
text/text overlaps, and text crossing arrows. Source: fips2go PR #1, not PR #2
in fips-phone-exit. See the post's source link and REPORT.md.
"""
from html import escape, unescape
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / 'thoughts/assets'
BG, PANEL, GOLD, ORANGE, LILAC = '#3b0764', '#4c1d95', '#fbbf24', '#f7931a', '#c4a0ff'


class Figure:
    def __init__(self, title, width, height):
        self.parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img"><title>{escape(title)}</title>',
                      f'<style>text{{font:22px sans-serif;fill:{GOLD}}}.heading{{font-weight:700;fill:{ORANGE}}}.note{{fill:{LILAC}}}</style>',
                      f'<rect data-background="1" width="{width}" height="{height}" fill="{BG}"/>']

    def text(self, x, y, label, cls=''):
        self.parts.append(f'<text x="{x}" y="{y}" class="{cls}">{escape(label)}</text>')

    def box(self, x, y, width, lines):
        self.parts.append(f'<g><rect data-container="1" x="{x}" y="{y}" width="{width}" height="100" rx="8" fill="{PANEL}" stroke="{GOLD}"/>')
        for i, label in enumerate(lines):
            self.text(x + 16, y + 38 + i * 30, label)
        self.parts.append('</g>')

    def arrow(self, x1, y1, x2, y2, color=ORANGE):
        self.parts.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="3"/>')
        if y1 == y2:
            d = 1 if x2 > x1 else -1
            points = f'{x2},{y2} {x2-10*d},{y2-6} {x2-10*d},{y2+6}'
        else:
            d = 1 if y2 > y1 else -1
            points = f'{x2},{y2} {x2-6},{y2-10*d} {x2+6},{y2-10*d}'
        self.parts.append(f'<polygon points="{points}" fill="{color}"/>')

    def svg(self):
        return '\n'.join(self.parts + ['</svg>'])


def figures():
    f = Figure('The bounded phone-exit path', 1200, 420)
    f.text(30, 42, 'ONE PEER → ONE DESTINATION', 'heading')
    f.text(30, 78, 'Intended packet path · authenticated remote-peer test still pending', 'note')
    boxes = [(['Authenticated', 'peer'], 205), (['Encrypted', 'FIPS mesh'], 195),
             (['Phone exit', 'admission'], 195), (['Protected', 'userspace socket'], 230),
             (['ONE allowed', 'destination'], 195)]
    x = 30
    for i, (lines, width) in enumerate(boxes):
        f.box(x, 125, width, lines)
        if i < 4:
            f.arrow(x + width + 3, 157, x + width + 28, 157)
            f.arrow(x + width + 28, 197, x + width + 3, 197, LILAC)
        x += width + 30
    f.text(30, 267, 'Orange → outbound     Lilac ← replies (wrapped back into the mesh)', 'note')
    f.text(30, 318, 'One peer · one IPv4 address + port · one flow per engine lifetime')
    f.text(30, 355, '1–16 MiB admitted-byte cap · debug-only · off by default · no payments')
    f.text(30, 392, 'The socket uses the phone’s connection, outside its VPN tunnel.', 'note')
    yield 'phone-exit-path', f.svg()

    f = Figure('Linux and Android packet delivery seams', 1100, 650)
    f.text(30, 42, 'SAME EXIT ROLE, DIFFERENT PACKET DELIVERY', 'heading')
    f.text(30, 90, 'LINUX EXIT DAEMON', 'heading')
    f.text(580, 90, 'ANDROID APP · THIS DEMO', 'heading')
    for x, rows in [(30, [['Kernel-delivered', 'IP-in-IPv6'], ['Raw socket', 'requires CAP_NET_RAW'], ['Linux exit daemon', 'privileged host setup']]),
                    (580, [['FIPS node → app-owned', 'mesh receive channel'], ['Demo exit admission', 'then userspace forwarder'], ['Protected socket', 'phone’s own connection']])]:
        for i, lines in enumerate(rows):
            y = 115 + i * 145
            f.box(x, y, 490, lines)
            if i < 2:
                f.arrow(x + 245, y + 105, x + 245, y + 137)
    f.text(30, 558, 'Raw-socket receive is privileged.', 'note')
    f.text(580, 558, 'No raw-socket receive; no root.', 'note')
    f.text(30, 607, 'Separate path: local phone apps ↔ VpnService TUN fd', 'heading')
    f.text(30, 638, 'Relayed peer packets reach demo admission from the mesh channel, not from that fd.', 'note')
    yield 'phone-exit-no-root', f.svg()


# Browser getBBox measures the actual font, not character-count estimates.
MEASURE = r"""
const svg = document.querySelector('svg'), problems = [];
const bb = e => {const b=e.getBBox();return {x:b.x,y:b.y,w:b.width,h:b.height}};
const overlap = (a,b) => Math.min(a.x+a.w,b.x+b.w)>Math.max(a.x,b.x)+0.5 && Math.min(a.y+a.h,b.y+b.h)>Math.max(a.y,b.y)+0.5;
const contains = (a,b) => b.x>=a.x+4 && b.y>=a.y+4 && b.x+b.w<=a.x+a.w-4 && b.y+b.h<=a.y+a.h-4;
const texts = [...svg.querySelectorAll('text')];
const shapes = [...svg.querySelectorAll('rect:not([data-background]),line,polygon')];
texts.forEach((t,i)=>{
 const a=bb(t), view=svg.viewBox.baseVal;
 if(a.x<0||a.y<0||a.x+a.w>view.width||a.y+a.h>view.height) problems.push('OVERFLOW '+t.textContent);
 texts.slice(i+1).forEach(u=>{if(overlap(a,bb(u)))problems.push('TEXT-TEXT '+t.textContent+' / '+u.textContent)});
 shapes.forEach(s=>{
  const b=bb(s);
  if(s.hasAttribute('data-container') && s.parentElement===t.parentElement){
   if(!contains(b,a))problems.push('CONTAINER '+t.textContent);
  } else {
   // Include stroke width for horizontal/vertical arrow shafts.
   if(s.tagName==='line'){b.x-=2;b.y-=2;b.w+=4;b.h+=4}
   if(overlap(a,b))problems.push('TEXT-SHAPE '+t.textContent+' / '+s.tagName);
  }
 });
});
document.body.innerHTML='<pre id="result">'+JSON.stringify({texts:texts.length,problems})+'</pre>';
"""


def check(svg):
    chrome = shutil.which('google-chrome') or shutil.which('chromium')
    if not chrome:
        raise RuntimeError('Chrome required for rendered geometry check')
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / 'measure.html'
        path.write_text(svg + '<script>' + MEASURE + '</script>')
        result = subprocess.run([chrome, '--headless', '--no-sandbox', '--disable-gpu',
                                 '--no-proxy-server', '--user-data-dir=' + tmp + '/profile',
                                 '--dump-dom', path.as_uri()], capture_output=True, text=True, check=True)
        match = re.search(r'<pre id="result">(.*?)</pre>', result.stdout, re.S)
        if not match:
            raise RuntimeError('Browser produced no geometry results: ' + result.stderr)
        data = json.loads(unescape(match.group(1)))
        print(json.dumps(data))
        if data['problems']:
            raise RuntimeError('Rendered layout collisions')


def main():
    ASSETS.mkdir(exist_ok=True)
    for stem, svg in figures():
        print(stem)
        check(svg)
        if '--check' not in sys.argv:
            path = ASSETS / (stem + '.svg')
            path.write_text(svg + '\n')
            png = path.with_suffix('.png')
            subprocess.run(['rsvg-convert', '-z', '2', '-o', str(png), str(path)], check=True)
            if not png.exists() or not png.stat().st_size:
                raise RuntimeError('Renderer produced no PNG: ' + str(png))
            print(f'{png}: {png.stat().st_size} bytes')


if __name__ == '__main__':
    main()
