# Handover: writing and publishing blog posts

## Purpose and audience

These notes explain technical work to humans first and provide enough source links for another agent to continue it. They are used for:
- Shareable explanations of architecture, trade-offs and limits.
- Maintainer outreach: evidence, proposed contribution, then numbered questions.
- Cross-context handovers: repository paths, pinned revisions, test commands and remaining work.

Keep posts concise. Start with the finding or question; separate observed facts, proposals and unknowns. A blog is not a substitute for an accepted ADR, test report or maintainer approval. Existing posts can contain errors: verify their claims rather than copying them as authority.

## Repository and paths

- Repository: https://github.com/felixfelix-bot/fips-paid-exit-thoughts
- Public index: https://felixfelix-bot.github.io/fips-paid-exit-thoughts/
- Local primary clone: `~/repos/fips-paid-exit-thoughts` (shared; do not author there).
- Posts: `thoughts/<slug>.md`.
- Manually curated index: `thoughts/index.md`.
- Images: `thoughts/assets/` (SVG and optional PNG).
- Build: `site/build.py`, Python standard library plus Pandoc.
- Presentation: `site/style.css` and `site/template.html`.
- Generated output: `site/public/`; the build deletes and regenerates it.
- Deployment: `.github/workflows/pages.yml`, on pushes to `main` or manual dispatch.

A filename becomes its public URL: `thoughts/example-note.md` → `example-note.html`. Preserve published slugs so shared links keep working. `docs/` handovers like this one are repository documentation, not public posts: the generator scans only top-level `thoughts/*.md`.

## Safe start

```bash
git -C ~/repos/fips-paid-exit-thoughts fetch origin main
git -C ~/repos/fips-paid-exit-thoughts worktree add \
  -b pr/example-note ~/worktrees/example-note origin/main
cd ~/worktrees/example-note
```

Inspect current `origin/main`, README, workflow and build script. Do not copy an old index wholesale, stash another writer's edits, or force-push to resolve a conflict. Reconcile only your additions with the current index.

## Post template

```markdown
---
title: A short, specific title
description: One sentence explaining what the reader will learn.
status: "Proposal — not validated on hardware"
date: 2026-12-04
---

Finding or motivation in one paragraph.

## Evidence
Pinned source links and exactly what was tested.

## Limits and questions
What remains unknown, followed by numbered questions for the recipient.
```

Use the actual publication date. Frontmatter requires `title`; files without it are silently skipped. The parser is simple key/value handling, not a full YAML parser: avoid multiline YAML. The template supplies the H1; a leading body H1 is removed. RSS and sitemap entries are generated automatically; index entries are not.

## Add the index entry in the same commit

Under the appropriate section of `thoughts/index.md`, add:

```markdown
### [Short title](example-note.html)

One or two sentences describing the contribution and intended reader.
```

Use relative `.html` links. The builder also rewrites simple lowercase-hyphenated `.md` links, but not every possible filename. Check the existing editorial order; do not assume automatic chronological sorting. Avoid hardcoded post counts in the index description.

A built post can be live but unlisted. Verify the generated index actually links to the new page. Check rendered links, not just literal Markdown patterns: raw HTML and links with fragments are also possible. Any intentionally unlisted page should have a documented reason. Do not infer the current index state from an old checkout.

## Images and verification

Reference `assets/<name>.svg` from the post, with useful alt text and a caption. Keep the generator and test evidence. For dense diagrams, the existing `figure.wide-scroll` style allows contained horizontal scrolling; verify it in the rebuilt HTML. Assets are copied only from files directly inside `thoughts/assets/`.

```bash
python3 site/build.py
python3 site/check_assets.py
```

Inspect the generated page, index link, relative links and image files. Run existing relevant tests. `check_assets.py` checks image references and placeholder text, not factual accuracy, index completeness or every hyperlink. Browser scripts may be page-specific: inspect their URL/port and viewport settings before using them on a new post. Playwright must resolve from the script's environment; merely changing shell directory does not fix ESM package resolution. Use a matching installed browser, not a guessed cache path.

For figures, check desktop and mobile rendering, actual text geometry and a fresh visual review. Zero page overflow does not prove text is legible or arrows are correct. Verify claims against pinned code; keep serial framing, radio packets and network routing distinct. Tests of a model do not validate its physical assumptions.

## Publish and verify

Stage explicit files, commit and push the feature branch. Open a PR against `main`; review its actual diff and build evidence. Under the operator's standing policy, useful tested work in this controlled repository can be merged after applicable gates pass. Do not publish speculative conclusions as verified facts.

After merge, check the `pages` run for the exact merged SHA. Fetch both the live post and index; require HTTP success **and** the expected new text/link. Check new assets too. Deployment may lag merge or an earlier run may be cancelled by a newer push. Report the working public URL only after read-back.

If the `gh` wrapper reports a broken SOCKS connection, inspect it; `/usr/bin/gh` bypasses the known local wrapper. Do not change global network configuration as part of writing a post.

## Completion handoff

Return: public post URL (or repository link for a docs-only handover), PR and merged SHA, exact checks run, deployment state, and remaining questions. Never call a post complete solely because its file was written or its workflow started.
