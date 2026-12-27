---
type: Change
title: Docs for the areas, welcome window, draft, themes and Preferences
description: The user documentation catches up with the interface of 2026-12-22, in both languages, before the next release.
tags: [change, okf, docs, ui]
---

# Docs for the areas, welcome window, draft, themes and Preferences

**Date:** 2026-12-27 · **Origin:** owner request (document what was not released yet, then publish a version). No issue number. **Repository:** PBrokkR. Follows [`docs-tldr-and-parameter-pages`](../docs-tldr-and-parameter-pages/README.md); the interface itself is [`forge-look-welcome-areas`](../../2026-12-22/forge-look-welcome-areas/README.md).

## What changed

- New pages **Welcome window and draft** (`guide/welcome`) and **Preferences** (`guide/preferences`), in English and Portuguese.
- **Tour of the app** starts with the three areas and covers the notices, the theme button, the "unsaved" mark and the keys `1` `2` `3`.
- **Panels and layouts**: the arrangement belongs to an area, the "Default" layout is "Complete", and "Reset this area's panels".
- **Your first material**, **Library and files**, **Exporting**, **Engine profiles** and **Working with other Forge apps** follow the areas and the new Preferences tabs.
- The repository README and the README of the downloads follow the same changes.
- `scripts/app_screenshots.py` takes every picture in English (one picture for both languages) and has `--only <cases>`. New picture: Preferences; retaken: the welcome window and the Library area.

## Corrected on the way

The code was read against each page. These were wrong before the new interface too:

- Input warnings are on the 3D preview and below the maps, not in the Log panel.
- One click opens a card of the library, not two. Opening an example, which has no image, keeps the open image.
- The address of the page keeps the image, the mode and the language, not the adjustments: those are in the draft.
- The chosen export folder is used until the app closes, not remembered per material.
- `.cache` is no longer "safe to delete" without a warning: it holds the draft.

## Checks

`npm run check` and `npm run docs:build` in `docs/site`, `python -m pytest -q tests`, `scripts/ui_smoke.py`, and the changed pages opened in a browser in both languages, light and dark.
