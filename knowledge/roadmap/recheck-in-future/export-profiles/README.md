---
type: Concept
title: "Engine export profiles: in-engine import checks"
description: "The engine export profiles are delivered; their import notes still have to be checked inside each engine."
tags: [roadmap, export-profiles, unity, unreal, godot]
---

# Engine export profiles: in-engine import checks

**Status:** recheck-in-future · **Priority:** — · **Created:** 2026-12-01 · **Updated:** 2026-12-01 · **Depends on:** — · **Origin:** round 3, step 2 (`knowledge/changes/2026-12-01/engine-export-profiles/`)

## Goal

Every export profile's files import into their engine with the settings of `<prefix>_IMPORT_NOTES.md` and look
like the pbrgen preview.

## What exists today

`pbrgen/profiles.py` writes `unity_urp`, `unity_hdrp`, `unreal` and `godot` sets with a manifest and import notes,
covered by `tests/test_profiles.py` (names, channel order, green sign, colour spaces, byte parity) and the sheets of
`scripts/validate_round3_profiles.py`. Nothing has been imported into an engine yet.

## Leftovers

- Unity 6 URP: a Lit material from the `unity_urp` set in Driver2Driving (occlusion and parallax read G).
- Unity 6 HDRP: the `unity_hdrp` set in an HDRP project (height from R with Format R16).
- Unreal Engine 5: does Grayscale compression keep the 16-bit `_H` as G16?
- Godot 4: confirm the 16-bit height arrives as 8 bits and the parallax direction with Flip Texture off.

## Draft acceptance

- Each set renders like the pbrgen viewport in its engine, with the notes followed as written; any wrong setting is
  fixed in `profiles.py` (and its test) and this item moves to `done`.
