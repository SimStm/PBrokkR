---
type: Concept
title: "Per-layer parameters for procedural mixes"
description: "proc_layers mixes generators, but all layers of one generator share its proc_* parameters."
tags: [roadmap, procedural-layer-params, procedural]
---

# Per-layer parameters for procedural mixes

**Status:** proposed · **Priority:** 8 · **Created:** 2026-12-01 · **Updated:** 2026-12-01 · **Depends on:** — · **Origin:** round 3, step 5 (`knowledge/changes/2026-12-01/procedural-heights/`)

## Goal

Mix, for example, large and small bubbles, or two rope directions, in one procedural height.

## What exists today

`pbrgen/procedural/__init__.py`: `proc_layers` ("billows:add:1, bubbles:max:0.6") blends generators with add / max /
multiply and a weight; every layer of a generator uses the same `proc_<generator>_*` parameters (seed
`proc_seed + i`).

## Proposal

Allow per-layer overrides in the item syntax, e.g. `bubbles:max:0.6{max_radius=12,coverage=0.4}`, parsed into a
copy of the parameters for that layer; keep the flat schema (the string stays one parameter) and the UI's simple
layer field.

## Open questions

- Is a small layer editor needed in the app, or is the string enough?

## Draft acceptance

- Two bubble layers with different radii in one preset; parsing errors are reported like the current ones; tests for
  the override syntax.
