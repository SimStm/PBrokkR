---
type: Reference
title: Documentation site
description: docs/site: the bilingual VitePress user documentation, what is generated, and how to build it.
tags: [product, docs, vitepress, i18n]
---

# Documentation site (`docs/site/`)

VitePress 1.6.4, English at the root and Brazilian Portuguese under `pt-BR/`, one page tree for both
(`.vitepress/config.mts`). It is the only place npm packages are installed (`docs/site/node_modules`, git-ignored;
the npm cache goes to `.cache/npm`). The app itself still uses no package.

| What | Where it comes from |
| --- | --- |
| `reference/params.md`, `reference/cli.md`, `mcp/tools.md` (both languages) | **generated** by `scripts/docs_reference.py` from `params.describe()`, the argparse parser and `mcp_server.TOOLS`; never edit by hand |
| `public/images/app_*.jpg` | `scripts/app_screenshots.py --docs` (also writes `docs/images/` for the README) |
| `public/images/cmp_*.jpg` | `scripts/docs_images.py`: comparisons rendered by the pipeline, no browser; labels are parameter names so one image serves both languages |
| every other page | written by hand, in both languages |

## Checks

- `scripts/check-locales.mjs` (`npm run check`, also before every build): both languages have the same pages, the
  same number of headings and code blocks, and the same images.
- `tests/test_docs.py`: the generated pages are up to date (`docs_reference.py --check`), the locales match (when
  Node is present), and every image a page names exists.

## Commands

```sh
cd docs/site
npm_config_cache=../../.cache/npm npm install    # once
npm run docs:dev                                 # live preview
npm run docs:build                               # static site in .vitepress/dist
```

After changing a parameter, a CLI option or an MCP tool: `python scripts/docs_reference.py`.
