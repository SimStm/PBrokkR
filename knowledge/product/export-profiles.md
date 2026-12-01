---
type: Concept
title: Engine export profiles
description: How export_profile turns the same pipeline maps into an engine's file set, and what each profile writes.
tags: [product, export, profiles, unity, unreal, godot, normal-map]
---

# Engine export profiles

`pbrgen/profiles.py` is the single source of truth: `PROFILES` (one `Profile` per key, each with `FileSpec`s),
`required_maps`, `outputs`, `import_notes`, `describe`. Front ends: CLI `--profile` / `--set export_profile=...`,
`GET /api/profiles`, the `files` list of `/api/run` (`pipeline.planned_files`), the app's "Engine / target" select.

## Flow

1. `pipeline.run_array` computes the maps as always. When the profile is an engine one, `required_maps` forces
   height, normal, AO and roughness (and the albedo for photo inputs) whatever the `*_enabled` switches say; the
   maps stay in `normal_convention`, so the viewer and the preview are unchanged.
2. `pipeline.write_outputs` iterates `profiles.outputs(maps, params)`: `(manifest row, array)` per file. Packs go
   through `derive.pack_channels` with the profile's fixed spec (`metallic` is the constant parameter); a normal
   whose convention differs from the profile's gets `G = 1 - G`; RGB packs drop the alpha.
3. Then `<prefix>_manifest.json` (rows carry `import`: texture type, sRGB, compression, material slot) and
   `<prefix>_IMPORT_NOTES.md`. `pipeline.export` adds `<prefix>_params.json` with `"$output"` (profile, convention).

`standalone` keeps the pre-profile behaviour byte for byte (plus manifest and notes): the maps chosen by the
switches, `normal_convention`, `height_bits`, `pack_*`, `normal_suffix_convention`.

## Profiles

| Key | Files (`<name>` = `output_prefix`) | Normal | Packing |
| --- | --- | --- | --- |
| `unity_urp` | `_BaseMap`, `_Normal`, `_MetallicSmoothness`, `_Occlusion`, `_Height` | OpenGL | R metallic, G 0, B 0, A 1-roughness; AO alone (URP reads G) |
| `unity_hdrp` | `_BaseColor`, `_Normal`, `_MaskMap`, `_Height` | OpenGL | R metallic, G AO, B 1 (detail mask), A 1-roughness |
| `unreal` | `T_<name>_BC`, `_N`, `_ORM`, `_H` | DirectX | R AO, G roughness, B metallic |
| `godot` | `_albedo`, `_normal`, `_orm`, `_height.exr` (32-bit float) | OpenGL (Godot expects Y+) | R AO, G roughness, B metallic |

Heights are 16-bit PNG in every engine profile but Godot's (float EXR); the base colour (sRGB) only exists for
photo inputs, and the notes say so when it is missing.

## Engine facts the notes rely on

- **URP Lit** (URP 17.6 source, `LitInput.hlsl`, `ParallaxMapping.hlsl`): occlusion `.g`, parallax height `.g`,
  metallic `.r`, smoothness `.a` (Smoothness Source = Metallic Alpha). Hence: Default texture type, not Single
  Channel / R16 for occlusion and height.
- **Godot 4** (`doc/classes/BaseMaterial3D.xml`): `heightmap_flip_texture` false means white = high (true reads a
  Godot 3 depth map, white = deep); `orm_texture` R = AO, G = roughness, B = metallic; normal maps X+, Y+, Z+.
  `drivers/png/png_driver_common.cpp` converts 16-bit PNG components to 8 bits on import, so since round 3
  step 4 the Godot height is a one-channel float OpenEXR (`pbrgen/exr.py`). No `height_invert_for_engine`
  parameter was needed.
- **HDRP Lit**: mask map R metallic, G AO, B detail mask, A smoothness; height read from R (Format R16 keeps 16
  bits). From knowledge, not checked against HDRP source (the project uses URP only).
- **Unreal Engine 5**: ORM with Masks compression (sRGB off), Normalmap (BC5) with DirectX green, height with
  Grayscale compression (G8/16). That Grayscale keeps G16 for a 16-bit source is pbrgen's best knowledge; the
  notes ask to check the Format after import.

## Adding a profile

Add a `Profile` to `PROFILES` and its key to `PROFILE_KEYS` (the `export_profile` choices come from it), then the
expected names and channel constants in `tests/test_profiles.py` (names, channel order, green sign, parity) and a
row in the README tables. The UI reads labels and summaries from `/api/profiles`: nothing to add there.
