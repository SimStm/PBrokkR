---
type: Concept
title: "16-bit colour PNG output"
description: "16-bit colour PNG output."
tags: [roadmap, color-png-16bit]
---

# 16-bit colour PNG output

**Status:** proposed · **Priority:** 5 · **Created:** 2026-11-30 · **Updated:** 2026-11-30 · **Depends on:** — · **Origin:** README "Known limitations" at the 2026-11-30 bootstrap

## What exists today

Colour PNGs (normal, packed, albedo) are written as 8-bit because Pillow cannot write 16-bit RGB(A) PNGs; only the single-channel height is 16-bit.

## Proposal

Write 16-bit RGB(A) PNGs with a small pure-Python PNG encoder (zlib + struct, stdlib) or offer EXR/TIFF, behind a `color_bits` parameter that defaults to 8 (current bytes unchanged).

## Open questions

- Which maps need it in practice (normal is the usual one)?

## Draft acceptance

- `color_bits = 16` writes a 16-bit normal that Unity imports correctly; default output bytes unchanged.
