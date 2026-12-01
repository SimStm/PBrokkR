---
type: Reference
title: Engine export profiles
description: export_profile writes the Unity URP, Unity HDRP, Unreal Engine 5 or Godot 4 file set (names, packing, normal convention, 16-bit height) with a manifest and import notes, from the same pipeline.
tags: [change, okf, export, profiles, unity, unreal, godot]
---

# Engine export profiles

Round 3, step 2 of the PBR generator work for Driver2Driving.

## Summary

- New `pbrgen/profiles.py`, the single source of truth for `standalone` (default, the previous behaviour),
  `unity_urp`, `unity_hdrp`, `unreal` and `godot`: file names, channel packing, bit depth, colour space, normal
  convention, import settings and material setup per file.
- New parameter `export_profile` (group Export), CLI `--profile`, `GET /api/profiles`, planned file names in
  `/api/run` (`files`), the export writes `<prefix>_IMPORT_NOTES.md` for every profile.
- `pipeline.write_outputs` is now the profile export layer; `run_array` forces the maps an engine profile needs.
- Web UI, step 3: "Engine / destino" select with a pt / en summary, the list of files to be written, convention /
  maps / height bits locked for engine profiles. Help in `param_help.py`.
- README: "Engine export profiles" section with a table per engine (map, file, channels, colour space, bits,
  import). Product doc `knowledge/product/export-profiles.md`; `normal-convention` rule extended.
- `scripts/validate_round3_profiles.py`: the rock photo (`photo_rock`) through every profile into
  `out/round3/profiles/<profile>/`, one labelled sheet per profile from the files on disk, JPGs to
  Driver2Driving `Captures/pbrgen/round3/`.

## Decisions

- Engine profiles write their whole set and ignore the standalone switches (`*_enabled`, `normal_convention`,
  `height_bits`, `pack_*`, `normal_suffix_convention`): the point of a profile is that the files come out right
  without knowing those. Base colour only for photo inputs (it is the seamless photo).
- The pipeline's normal stays in `normal_convention`; the export layer flips green for the engine. The preview and
  its DirectX display flip are unchanged.
- The import notes are `<prefix>_IMPORT_NOTES.md`, not a bare `IMPORT_NOTES.md`: `batch` writes many inputs into
  one folder, and a shared name would keep only the last input's file list.
- Godot 4 height orientation was checked in the engine's own docs (white = high unless `heightmap_flip_texture`),
  so `height_invert_for_engine` was not added. Godot's PNG importer reduces 16-bit PNGs to 8 bits: written in the
  notes.
- URP Lit samples occlusion and parallax from G (checked in URP 17.6 source in Driver2Driving's package cache):
  the notes say to keep those files in an RGB(A) format, not Single Channel / R16.

## Tests

- `tests/test_profiles.py` (new, 31 tests): names per profile; channel order with known AO / roughness / metallic
  constants (URP MetallicSmoothness and Occlusion, HDRP MaskMap, Unreal and Godot ORM); green sign on a dome (up for
  standalone / URP / HDRP / Godot, down for Unreal); colour space, 16-bit height and import settings in the
  manifest; import notes list every file and the convention; height input without base colour; engine profiles
  ignore the switches; planned files equal written files; CLI `--profile` and `$output`; `/api/profiles` and
  `files` in `/api/run`; CLI vs web export byte parity per engine profile.
- `scripts/ui_smoke.py`: new check "engine profile lists, locks and exports its files" (16/16).

## Open (roadmap `export-profiles`, recheck-in-future)

- Import each set in its engine and compare with the notes: URP and HDRP in Unity 6, UE5 (Grayscale G16 for the
  16-bit height), Godot 4 (16 -> 8-bit height import).

## Issues / tasks

| Id | URL |
| --- | --- |
| round 3, step 2 | owner-approved plan in the Driver2Driving project thread (2026-12-01) |

## Affected repositories

- `SimStm/PBRGenerator`

## Product docs touched

- `knowledge/product/export-profiles.md` (new), `architecture.md`, `web-app.md`, `testing.md`
- `knowledge/rules/normal-convention.md`
