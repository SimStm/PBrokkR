---
type: Concept
title: "Rectangular inputs without a square crop"
description: "Rectangular inputs without a square crop."
tags: [roadmap, rectangular-inputs]
---

# Rectangular inputs without a square crop

**Status:** proposed · **Priority:** 4 · **Created:** 2026-11-30 · **Updated:** 2026-11-30 · **Depends on:** — · **Origin:** README "Known limitations" at the 2026-11-30 bootstrap

## What exists today

`io.resize` (and the preview) centre-crops to a square, so rectangular inputs lose their sides.

## Proposal

Support non-square sizes end to end: resize by the long side keeping the aspect, seamless and FFT filters on (H, W) (they already accept it), `reference_size` measured on the width, the viewer with a matching aspect.

## Open questions

- Is a non-square output wanted for Unity, or is padding / tiling to square preferred?

## Draft acceptance

- A 2:1 input keeps all its content and still tiles; tests cover non-square sizes.
