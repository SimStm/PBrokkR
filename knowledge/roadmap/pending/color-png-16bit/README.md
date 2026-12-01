---
type: Concept
title: "16-bit colour PNG output"
description: "16-bit colour PNG output."
tags: [roadmap, color-png-16bit]
---

# 16-bit colour PNG output

**Status:** proposed · **Priority:** 5 · **Created:** 2026-11-30 · **Updated:** 2026-12-01 · **Depends on:** — · **Origin:** README "Known limitations" at the 2026-11-30 bootstrap

## What exists today

Colour PNGs (normal, packed, albedo) are written as 8-bit because Pillow cannot write 16-bit RGB(A) PNGs; only the single-channel height is 16-bit.

Since 2026-12-01 `pbrgen/png16.py` reads 16-bit colour PNGs at full precision and has a 16-bit PNG writer for 1 to
4 channels (`write_png16`), and `io.save_png(..., bits=16)` uses it for colour: the slope maps (round 3, step 4)
are 16-bit RGB / RGBA. Left to do: the `color_bits` parameter, its wiring in
`io.save_png` / `pipeline.write_outputs` and the manifest, and an import check in Unity.

## Proposal

Write 16-bit RGB(A) PNGs with a small pure-Python PNG encoder (zlib + struct, stdlib) or offer EXR/TIFF, behind a `color_bits` parameter that defaults to 8 (current bytes unchanged).

## Open questions

- Which maps need it in practice (normal is the usual one)?

## Draft acceptance

- `color_bits = 16` writes a 16-bit normal that Unity imports correctly; default output bytes unchanged.
