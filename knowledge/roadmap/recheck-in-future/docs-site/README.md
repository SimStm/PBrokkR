---
type: Concept
title: "User documentation site (VitePress, en + pt-BR)"
description: "docs/site: a bilingual VitePress site explaining every feature with images and comparisons; delivered, not published."
tags: [roadmap, docs-site, vitepress, i18n]
---

# User documentation site (VitePress, en + pt-BR)

**Status:** recheck-in-future · **Priority:** — · **Created:** 2026-12-04 · **Updated:** 2026-12-04 · **Depends on:** — · **Origin:** owner request 2026-12-04

## Goal

Complete, didactic documentation of the project in English and Brazilian Portuguese, with images, examples and
comparisons, including how to set up the MCP server in each agent.

## Delivered (2026-12-04)

`docs/site/` (30 pages per language), `scripts/docs_reference.py` (generated parameter, CLI and MCP tool
references), `scripts/docs_images.py` (comparison images rendered by the pipeline), `scripts/app_screenshots.py
--docs` (app screenshots, also copied to the site), `tests/test_docs.py`. Product doc:
`knowledge/product/docs-site.md`.

## Leftovers

- Not published anywhere: no `base` path, no deploy workflow. See `pending/web-publication` option A.
- The Portuguese pages were machine-translated in one pass and checked for structure, not proof-read by the owner.
- No logo or hero image (generated images need the owner's yes); the home page is text only.
- The rock sample is already close to tileable, so the seam comparison is subtle: a photo with a strong border
  would teach better.
- No search index language tuning; VitePress local search is on with defaults.
