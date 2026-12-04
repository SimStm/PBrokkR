---
type: Concept
title: "Texture pack export (.pbrpack) for AskrGarden"
description: "Export one .pbrpack file (a zip of the manifest, the maps and a small descriptor) that AskrGarden imports into a PBR Material node in one step."
tags: [roadmap, texture-pack-export, askrgarden, treegen, export-profiles]
---

# Texture pack export (`.pbrpack`) for AskrGarden

**Status:** recheck-in-future · **Priority:** — · **Created:** 2026-12-03 · **Updated:** 2026-12-04 · **Depends on:** — · **Origin:** AskrGarden (sibling repository `TreeGenerator`, package `treegen`) owner item 8, 2026-12-03

## Delivered (2026-12-04)

`pbrgen/pack.py` (deterministic writer), parameters `texpack_*` (group "Texture pack"), `pbrgen generate --pack
[KIND]`, the "Texture pack" block of the Export panel, the MCP `generate` argument `pack`, `tests/test_pack.py`
(layout, byte parity CLI / web, AskrGarden's reader accepts the file when the sibling checkout is present).
Change bundle: `knowledge/changes/2026-12-04/pbrokkr-desktop-shell-library-mcp-docs/`. Product doc:
`knowledge/product/texture-pack.md`.

**Leftovers:** import a pack made by the app into AskrGarden's editor and look at the material in its viewport
(only the reader was run, not the editor); a leaf pack with an atlas from a real leaf texture.

## Goal

PBRGenerator writes **one file**, `<prefix>.pbrpack`, holding the texture maps, the existing `<prefix>_manifest.json`
and the few material parameters a manifest does not carry. AskrGarden's PBR Material node imports it in one step
(editor button *Import texture pack…*, `treegen import file.pbrpack`) and every slot, colour space, normal convention,
tile size and alpha setting comes out right without picking anything by hand.

The AskrGarden side is already implemented (`treegen/texpack.py`, `POST /api/texpack`, the editor, `treegen
pack-textures` as a reference writer). This item is the PBRGenerator exporter. The authoritative copy of the format is
the "Texture pack" section of `TreeGenerator/knowledge/product/textures-and-materials.md`; the spec below is a copy of
it, so implementing this item works with AskrGarden as-is. If the two ever differ, AskrGarden's file wins and this
README is updated.

## What exists today

- `pbrgen/manifest.py`: `<prefix>_manifest.json` (`build`, `entry`, `write`): per file the map, `file`, `channels`,
  `bit_depth`, `color_space` (`sRGB` colour, `linear` data), for normals `normal_convention` (`opengl` / `directx`) and
  `green`; top level `generator`, `profile`, `output_prefix`, `size`, `normal_convention`, `texture_space`, and
  `physical_scale` (`tile_size_m`, `height_range_m`, ...) when `tile_size_m` is set.
- `pbrgen/pipeline.py` `write_outputs(maps, out_dir, params)`: writes the files of `params.export_profile`
  (`pbrgen/profiles.py`), then the manifest and `<prefix>_IMPORT_NOTES.md`; returns `{name: path}`.
- `pbrgen/server.py` `run_export` (`POST /api/export`) and `pbrgen/cli.py` `generate` / `batch` call `write_outputs`;
  CLI and web export write the same bytes (`tests/test_server.py`).
- AskrGarden reads the manifest today (`treegen/material.py` `read_manifest`) from a folder; users point a node at the
  manifest by hand and type the tile size, alpha mode and atlas themselves.
- Manifest rows have no notion of *what the set is for* (bark, leaf, ground), of alpha/cutout settings, two-sided
  materials or leaf-atlas regions.

## Proposal

1. A new export option `pack` (CLI `--pack [bark|leaf|ground|generic]`, web export checkbox + kind select) that, after
   `write_outputs`, writes `<out_dir>/<prefix>.pbrpack` with the files just written. Packs use the `standalone`
   profile's loose maps by default (AskrGarden packs channels itself per target); an engine profile may be packed too,
   AskrGarden understands the packed-channel description. Reuse `pbrgen/manifest.py` constants; add `pbrgen/pack.py`.
2. New parameters (and `pbrgen/param_help.py` help in both languages): `pack_kind`, `pack_name` (default: the output
   prefix), and the material block values the user cannot get from the image: `pack_alpha_mode`, `pack_alpha_cutoff`,
   `pack_double_sided`, `pack_atlas` (leaf regions), `pack_translucency`. `tile_size_m` already exists (`physical_scale`).
3. The writer is deterministic (same inputs, same bytes): sorted entries, 1980-01-01 time stamps, no extra attributes.
   A reference implementation to port line by line is `treegen/texpack.py` `write_pack` in the TreeGenerator repository.

### Pack format, version 1

**Container.** A zip, extension `.pbrpack`, **flat** (or inside one top folder, which readers strip): the manifest
`<prefix>_manifest.json`, every PNG it lists (PNG only; no JPEG, no EXR) and `pbrpack.json`. No sub-folders, links,
absolute or `..` names. `<prefix>_IMPORT_NOTES.md` may be included; readers skip `.md` / `.txt` members. Limits readers
enforce: 64 members, 64 MiB per member, 256 MiB in total, PNG signature on every `.png`.

**Manifest.** The existing `<prefix>_manifest.json` byte for byte; nothing is added to it. It stays the source of the
colour space per map (`color_space` per row), of the normal convention (`normal_convention`, top level and on the
normal row), of the generator name and version (`generator`) and of `physical_scale.tile_size_m`. AskrGarden fills
slots from these map names: `albedo`, `normal`, `roughness`, `smoothness`, `metallic`, `ao`, `height`; packed files
through their `channels` description; and for leaf sets `opacity`, `translucency`, `tint_mask`, `emissive`. An RGBA
albedo carries alpha. Other maps (`curvature`, `cavity`, `mask`, ...) are kept but fill no slot.

**Descriptor** `pbrpack.json`:

```json
{
  "format": "pbrpack",
  "pack_version": 1,
  "generator": "pbrgen 1.0.0",
  "name": "bark_ropes",
  "kind": "bark",
  "manifest": "bark_ropes_manifest.json",
  "material": {
    "tile_size_m": 0.8,
    "alpha_mode": "opaque",
    "alpha_cutoff": 0.5,
    "double_sided": false,
    "atlas": [[0.0, 0.0, 0.5, 0.5], [0.5, 0.0, 1.0, 0.5]],
    "normal_scale": 1.0,
    "translucency_factor": 0.0
  }
}
```

- Required: `format` = `"pbrpack"`, `pack_version` (integer, 1 today; bumped only when an older reader would misread
  the pack). Optional: everything else; unknown keys are ignored.
- `kind`: `bark` | `leaf` | `ground` | `generic` (default). Chooses defaults only: bark and ground opaque and
  one-sided; leaf `mask`, cutoff 0.5, two-sided.
- `material` (each key optional, same names as AskrGarden's `pbr_material` params): `tile_size_m` 0.01-100 (metres per
  tile; wins over the manifest's `physical_scale`), `alpha_mode` `opaque` | `mask`, `alpha_cutoff` 0-1, `double_sided`
  bool, `atlas` list of `[u0, v0, u1, v1]` in 0-1 with `u1 > u0`, `v1 > v0` (v down as in glTF, the leaf base at v1),
  `normal_scale` 0-4, `translucency_factor` 0-1.
- `name` names the material and the unpack folder (`[A-Za-z0-9._-]`); `manifest` names the manifest file.
- The normal convention and the colour spaces are **not** repeated in the descriptor.

**Tiny example** (a bark pack: five files)

```
bark_ropes.pbrpack
  pbrpack.json                   (the descriptor above, kind "bark", material.tile_size_m 0.8)
  bark_ropes_manifest.json       {"generator": "pbrgen 1.0.0", "profile": "standalone", "output_prefix": "bark_ropes",
                                  "normal_convention": "opengl", "physical_scale": {"tile_size_m": 0.8, ...},
                                  "files": [{"map": "height", "file": "bark_ropes_Height.png", "channels": "gray",
                                             "bit_depth": 16, "color_space": "linear"},
                                            {"map": "normal", "file": "bark_ropes_Normal.png", "channels": "RGB",
                                             "bit_depth": 8, "color_space": "linear", "normal_convention": "opengl"},
                                            {"map": "roughness", "file": "bark_ropes_Roughness.png", ...}]}
  bark_ropes_Height.png  bark_ropes_Normal.png  bark_ropes_Roughness.png
```

AskrGarden answers with `{"manifest": "textures/bark_ropes/bark_ropes_manifest.json", "params": {"name": "bark_ropes",
"alpha_mode": "opaque", "double_sided": false, "tile_size_m": 0.8, "tile_size_from_manifest": false}}` and sets the
node's `pbrgen_manifest` and those params in one edit.

## Open questions

- Should a leaf pack also carry the cut-out albedo atlas (PBRGenerator's tiling pass is off for leaves, so the albedo
  comes from the user's image)? Proposal: yes, as an `albedo` row with `RGBA` channels; no change to the manifest.
- Do engine-profile packs (`unity_urp`, ...) need a descriptor flag, or is the manifest's `profile` enough?
- Where does the `kind` come from in the web UI: a select in the export panel, or inferred from the preset?

## Draft acceptance

- `pbrgen generate bark.png --pack bark` writes `bark.pbrpack` next to the maps; two runs give identical bytes.
- Unit test: the pack opens as a zip, holds the manifest, every file the manifest lists and a valid `pbrpack.json`;
  names are flat, sorted, with fixed time stamps; the manifest inside equals the one on disk.
- CLI and web export write the same pack bytes (`tests/test_server.py`).
- **A pack exported here imports in AskrGarden:** `treegen import bark.pbrpack` (TreeGenerator repository) lists the
  expected slots with the right colour spaces and normal convention, and the editor's *Import texture pack…* fills a
  PBR Material node (manifest, tile size, alpha mode) with no warnings. Recorded in the change bundle.
- README "Known limitations" and the CHANGELOG mention the pack.
