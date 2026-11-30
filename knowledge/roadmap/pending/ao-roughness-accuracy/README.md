---
type: Concept
title: "More faithful AO and roughness"
description: "More faithful AO and roughness."
tags: [roadmap, ao-roughness-accuracy]
---

# More faithful AO and roughness

**Status:** proposed · **Priority:** 6 · **Created:** 2026-11-30 · **Updated:** 2026-11-30 · **Depends on:** — · **Origin:** README "Known limitations" at the 2026-11-30 bootstrap

## What exists today

AO is a height-difference estimate at a few radii (`derive.ambient_occlusion`), not ray-traced; roughness is a linear mix of cavity, curvature and height. Both are good starting points, not measured values.

## Proposal

Add an optional horizon-based AO (a few directions over the wrap-around height, scaled by `reference_size`), compared against the current AO on the presets; keep the current method as the default and the cheap path.

## Open questions

- Is the extra cost acceptable at 2048-4096 px in the CLI only?

## Draft acceptance

- Side-by-side sheet against the current AO on `photo_rock` and `foam_mat`; timing at 1024 and 4096 px.
