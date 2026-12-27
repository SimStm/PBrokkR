---
type: Change
title: Docs with a highlighted TL;DR and a page per group of parameters
description: Every guide has the same layout, each group of parameters has its own page, and the check enforces it.
tags: [change, okf, docs]
---

# Docs with a highlighted TL;DR and a page per group of parameters

Only the home page had a TL;DR, guides ended in different ways, and all parameters were in one long page. Now every page opens with an introduction and a highlighted **TL;DR**, a guide ends with **Troubleshooting** and **Related**, and each of the 18 groups of parameters has a page with defaults, ranges and tips.

- `docs/site/scripts/pages.mjs` lists the pages for the sidebar, the build and the check. `prepare.mjs` replaces `content.mjs`.
- `scripts/docs_reference.py` writes `params/*.md`; `reference/params.md` is now the index of the groups, at the same address.
- Links between pages are relative, so the check can follow them in both languages.
- `tests/test_docs.py` runs the check of the site instead of its own link test.
- Corrected: *Limitations* said an installer was only planned; the installers exist.
- `knowledge/product/docs-site.md` described the old VitePress site; it now describes this one, with the page layout.

## Checked

`npm run docs:build` (50 pages in each language), `tests/test_docs.py`, and pages opened in Chrome in both languages, light and dark.
