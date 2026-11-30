---
type: Concept
title: "UI smoke test covers every control"
description: "UI smoke test covers every control."
tags: [roadmap, ui-smoke-coverage]
---

# UI smoke test covers every control

**Status:** proposed · **Priority:** 7 · **Created:** 2026-11-30 · **Updated:** 2026-11-30 · **Depends on:** — · **Origin:** README "Known limitations" at the 2026-11-30 bootstrap

## What exists today

`scripts/ui_smoke.py` drives the main controls (first preview, two macros, help, one slider, mesh, light, preset save, export, language) but not every one.

## Proposal

Generate the checks from `/api/params` and the macro list: each control is moved and must change the request or a map; add the viewer toolbar groups and the export options.

## Open questions

- None yet.

## Draft acceptance

- Every macro and every advanced parameter is exercised at least once in the smoke test.
