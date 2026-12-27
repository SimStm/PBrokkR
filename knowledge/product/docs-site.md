---
type: Reference
title: Documentation site
description: The bilingual user documentation in docs/site, its page layout, what is generated, and how to build and check it.
tags: [product, docs, starlight, i18n]
---

# Documentation site (`docs/site/`)

Astro Starlight, English at the root and Brazilian Portuguese under `pt-BR/`, with the same pages in both. It is the only place npm packages are installed (`docs/site/node_modules`, git-ignored; the npm cache goes to `.cache/npm`). The app itself still uses no package.

`scripts/pages.mjs` lists the pages in reading order; the sidebar, the build and the check read it. `scripts/prepare.mjs` turns the Markdown into the git-ignored `src/content/docs/` (callouts, code groups, relative links, description and search data). `prepare.mjs` and `check-locales.mjs` are the same files in every Forge app: change them in `forge.boilerplate.apps` first. The colours and the TL;DR box are in `src/styles/docs.css`.

| What | Where it comes from |
| --- | --- |
| `reference/params.md`, `params/*.md`, `reference/cli.md`, `mcp/tools.md` (both languages) | **generated** by `scripts/docs_reference.py` from `params.describe()`, the argparse parser and `mcp_server.TOOLS`; never edit by hand. The introduction, first settings, picture and guides of each group are in `GROUP_PAGES`, in the script |
| `public/images/app_*.jpg` | `scripts/app_screenshots.py --docs` (also writes `docs/images/` for the README) |
| `public/images/cmp_*.jpg` | `scripts/docs_images.py`: comparisons rendered by the pipeline, no browser; labels are parameter names so one image serves both languages |
| every other page | written by hand, in both languages |

## Page layout

Every page starts with a short introduction and `## TL;DR`, a numbered list of 3 to 7 steps that is enough for a reader in a hurry.

- A **guide** goes on with the tasks and ends with `## Troubleshooting` (a table: What you see, Why, Fix) and `## Related` (2 to 5 links).
- A **group of parameters** goes on with `## How to use`, a table (Setting, Default, Range, What it does) and `## Related`.
- In Portuguese the headings are "TL;DR", "Como usar", "Solução de problemas" (O que você vê, Por quê, Solução) and "Relacionados".
- One line per paragraph. A link to a page is relative (`../guide/install.md`); a path that starts with `/` is a file in `public/`.

## Checks

- `scripts/check-locales.mjs` (`npm run check`, also before every build) fails when a page breaks the layout, when the two languages differ, when a page is missing from `pages.mjs`, and on a broken link, anchor or picture. Exceptions are in `exempt`, in `pages.mjs`.
- `tests/test_docs.py`: the generated pages are up to date (`docs_reference.py --check`), the check above passes (when Node is present), and every parameter and MCP tool is documented.

## Commands

```sh
cd docs/site
npm_config_cache=../../.cache/npm npm ci         # once
npm run docs:dev                                 # live preview
npm run docs:build                               # static site in dist/
```

After changing a parameter, a CLI option or an MCP tool: `python scripts/docs_reference.py`.
