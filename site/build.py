#!/usr/bin/env python3
"""Build the site.

Reads the Markdown in ../thoughts, converts it with pandoc, and writes static
HTML into public/. Stdlib plus pandoc; no other dependencies.

    python3 site/build.py
    python3 -m http.server -d site/public 8000
"""

from __future__ import annotations

import html
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT.parent / "thoughts"
OUT = ROOT / "public"

SITE = "Paid exits, phones and the packets in between"
BASE = os.environ.get("SITE_BASE", "https://felixfelix-bot.github.io/fips-paid-exit-thoughts/")

NAV = [
    ("Notes", "index.html"),
    ("GitHub", "https://github.com/felixfelix-bot/fips-paid-exit-thoughts"),
]


def frontmatter(text: str) -> tuple[dict[str, str], str]:
    if not text.startswith("---"):
        return {}, text
    _, meta, body = text.split("---", 2)
    data = {}
    for line in meta.strip().splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            data[k.strip()] = v.strip().strip('"')
    return data, body.lstrip("\n")


def rewrite_links(body: str) -> str:
    # images live beside the notes in thoughts/assets
    body = re.sub(r"\]\(\.\./reports/fips/blog/([^)]+)\)", r"](assets/\1)", body)
    body = re.sub(r"\]\(([a-z0-9-]+)\.md(#[^)]*)?\)", r"](\1.html\2)", body)
    return body


def pandoc(body: str) -> str:
    proc = subprocess.run(
        ["pandoc", "-f", "markdown+smart", "-t", "html5", "--no-highlight", "--wrap=none"],
        input=body, text=True, capture_output=True, check=True,
    )
    # No class surgery here: pandoc (3.1.3) preserves the class attribute on
    # <figure> written directly in the markdown, and the notes already mark
    # wide figures explicitly with <figure class="wide-scroll">.
    return proc.stdout


def render(template: str, **kw: str) -> str:
    out = template
    for k, v in kw.items():
        out = out.replace("{{" + k + "}}", v)
    return out


def main() -> int:
    template = (ROOT / "template.html").read_text()
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "assets").mkdir(parents=True)

    pages = []
    for md in sorted(SRC.glob("*.md")):
        meta, body = frontmatter(md.read_text())
        if not meta.get("title"):
            continue
        body = rewrite_links(body)
        body = re.sub(r"^# .*\n+\n?", "", body, count=1)
        content = pandoc(body)
        pages.append({
            "slug": md.stem,
            "title": meta.get("title", md.stem),
            "description": meta.get("description", ""),
            "status": meta.get("status", ""),
            "date": meta.get("date", ""),
            "content": content,
        })

    for page in pages:
        kicker = "" if page["slug"] == "index" else f'<p class="kicker">{html.escape(page["status"])}</p>'
        nav = "".join(f'<a href="{href}">{html.escape(label)}</a>' for label, href in NAV)
        chrome = f"""
        <div class="wrap">
          <header class="site">
            <a class="mark" href="index.html"><span class="dot"></span>Paid exits</a>
            <nav>{nav}</nav>
            <button class="theme" id="theme" aria-label="Toggle theme">◐</button>
          </header>
          <main>
            {kicker}
            <h1>{html.escape(page["title"])}</h1>
            <p class="lede">{html.escape(page["description"])}</p>
            {page["content"]}
          </main>
          <footer class="site">
            <p>Notes on paid exits, phones and the packets in between.
            Canonical at <a href="{BASE}">felixfelix-bot.github.io/fips-paid-exit-thoughts</a>.</p>
          </footer>
        </div>
        <script>
          (function () {{
            var saved = localStorage.getItem('theme');
            if (saved) document.documentElement.dataset.theme = saved;
            document.getElementById('theme').onclick = function () {{
              var cur = document.documentElement.dataset.theme;
              var next = (cur === 'light') ? 'dark' : 'light';
              document.documentElement.dataset.theme = next;
              localStorage.setItem('theme', next);
            }};
          }})();
        </script>"""

        page_html = render(
            template,
            title=html.escape(page["title"]),
            description=html.escape(page["description"]),
            canonical=BASE + ("" if page["slug"] == "index" else page["slug"] + ".html"),
            chrome=chrome,
        )
        name = "index.html" if page["slug"] == "index" else page["slug"] + ".html"
        (OUT / name).write_text(page_html)

    shutil.copy2(ROOT / "style.css", OUT / "style.css")

    assets = SRC / "assets"
    if assets.exists():
        for item in assets.iterdir():
            if item.is_file():
                shutil.copy2(item, OUT / "assets" / item.name)

    # RSS
    items = "".join(
        f"""<item><title>{html.escape(p["title"])}</title>
        <link>{BASE}{'' if p['slug'] == 'index' else p['slug'] + '.html'}</link>
        <guid>{BASE}{'' if p['slug'] == 'index' else p['slug'] + '.html'}</guid>
        <description>{html.escape(p["description"])}</description></item>"""
        for p in pages if p["slug"] != "index"
    )
    (OUT / "feed.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel>'
        f"<title>{SITE}</title><link>{BASE}</link><description>Notes on paid exits and phones.</description>"
        f"{items}</channel></rss>"
    )

    (OUT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
        + "".join(f"<url><loc>{BASE}{'' if p['slug'] == 'index' else p['slug'] + '.html'}</loc></url>" for p in pages)
        + "</urlset>"
    )

    # GitHub Pages must not run Jekyll over the output
    (OUT / ".nojekyll").write_text("")

    print(f"built {len(pages)} pages into {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
