# fips-paid-exit-thoughts

Notes on paid exits, phones, and the packets in between.

Published at https://felixfelix-bot.github.io/fips-paid-exit-thoughts/

## Editing

- `thoughts/*.md` — the notes. Frontmatter carries the title, description and status.
- `thoughts/assets/*.png` — the figures.
- `site/style.css` — the theme (shared with `c03rad0r/tollgate-thoughts`).
- `site/build.py` — the generator. Pandoc turns Markdown into HTML.

## Build locally

```bash
sudo apt install pandoc
python3 site/build.py
python3 -m http.server -d site/public 8000
```

## Deploy

Push to `main`. The workflow builds `site/public` and deploys it to GitHub Pages.
