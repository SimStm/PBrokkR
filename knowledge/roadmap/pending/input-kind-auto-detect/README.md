---
type: Concept
title: "Better input-kind auto-detection"
description: "Better input-kind auto-detection."
tags: [roadmap, input-kind-auto-detect]
---

# Better input-kind auto-detection

**Status:** proposed · **Priority:** 1 · **Created:** 2026-11-30 · **Updated:** 2026-11-30 · **Depends on:** — · **Origin:** README "Known limitations" at the 2026-11-30 bootstrap

## What exists today

`server.guess_kind` is a colour test on a 4x-subsampled image: mean channel spread < 0.01 -> height; mean near (0.5, 0.5) with blue > 0.75 -> normal; else photo. A tinted height map or a very flat, greyish photo can be guessed wrong (the user fixes it with one click on the kind cards).

## Proposal

Add cheap, explainable features: per-pixel normal length `|2c - 1|` close to 1 for normal maps, share of pixels with saturation near 0 for heights, 16-bit / single-channel files as strong height evidence, and file-name hints (`_Normal`, `_Height`, `_Albedo`, `_BaseColor`). Return a confidence; below a threshold, mark the guess as uncertain in the UI.

## Open questions

- Should the CLI also auto-detect when `--kind` is not given (today the preset decides)?

## Draft acceptance

- A labelled set of sample inputs (heights, tinted heights, normals in both conventions, photos) is guessed right, covered by a test.
- The UI shows when the guess is uncertain.
