# CLAUDE.md: warriorpoet.github.io

Read STATUS.md first. It is the state of record. Update it in the same commit as any site change.

## The site
- WritingsofAWarriorPoetZFox.com on GitHub Pages, branch main. Static HTML, no framework.
- This repo is public. Nothing private goes in any file, including this one.

## Hard rules
- No em dashes anywhere. Use periods, commas, or line breaks.
- My daughter is "my daughter" in anything public. Never by name.
- No faces in any image.
- A local pre-commit hook enforces the first two. Never bypass it (no --no-verify).
- Never publish: private letters, legal documents, vows, sealed pieces, or anything naming employers or former partners. When unsure, hold it and ask.

## Design (STAND-TO)
Ink, bone paper, ember accent. EB Garamond body, IBM Plex Mono metadata. Single column. Sunrise footer on every page.

## Working rules
- I approve every commit and every push. Show the diff first.
- Poem edits: change as little as possible, keep my cadence, reprint the whole poem.
- New pages go in sitemap.xml and search.json in the same commit.
- Every poem ships with its own share card and a feed entry. Before push, run
  python3 tools/make-cards.py and python3 tools/make-feed.py. A batch is not done
  until both report clean. Never ship a poem still pointing at og/default.png.
- Never claim something is live until the push succeeded and the page loads.
- Keep replies short. Field notebook, not consultant.
