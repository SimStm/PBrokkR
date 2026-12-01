# Changelog

All notable changes to **PBRGenerator (pbrgen)** are documented here (English, macro view, newest first).

Deep detail lives in OKF bundles under `knowledge/changes/<yyyy-MM-dd>/<feature-or-fix-name>/`.
Format inspired by [Keep a Changelog](https://keepachangelog.com/).

## [Unreleased]

Nothing yet.

## [2.0.0] - 2026-12-01

Round 3 for Driver2Driving: precision, engine profiles, the AWP foam lessons, new maps and procedural heights.
Breaking for users of the old defaults only where noted: `photo_rock` now uses `periodic` + `tanh`, the Godot
profile writes its height as EXR, and the seamless macro picks the mode per input kind.

### Added

- Thumbnails switch between the pipeline's maps and the active profile's files ("Mapas do pipeline / Arquivos do
  perfil", `profile_files` in `/api/run`); README screenshots of the procedural card and the Export step with an
  engine profile; `scripts/app_screenshots.py --docs`; UI smoke covers the profile toggle and the procedural card
  (18 checks); `?profile=` URL option.
  OKF: [`knowledge/changes/2026-12-01/ship-2-0/`](knowledge/changes/2026-12-01/ship-2-0/README.md)
- Procedural heights (`input_kind = procedural`, `pbrgen/procedural/`): `bubbles` (the AWP foam bubble recipe),
  `ropes` (oriented ridges after the AWP rope field), `billows` (multi-scale soft billows) and `proc_layers` mixes
  (add / max / multiply); seeded, tileable, resolution independent. CLI without INPUT, `/api/run` and
  `/api/export` without an upload, a "Gerar (procedural)" card with generator, seed ("Sortear") and sliders in the
  app. Presets `proc_bubbles`, `proc_ropes`, `proc_billows`, `proc_foam_mix`.
  OKF: [`knowledge/changes/2026-12-01/procedural-heights/`](knowledge/changes/2026-12-01/procedural-heights/README.md)

- New maps and physical scale: `tone` (band-limited albedo brightness variation, the AWP foam detail G),
  `slope` (baked signed dH/dx, dH/dv, 16-bit, scale in the manifest) and `slope_pack_height` (16-bit RGBA),
  `tile_size_m` / `height_range_m` (physical normal strength and slopes, shown in Simple mode), `pack_channels = rg`
  (two-channel BC5 pack), `height_format = exr_float | exr_half` (one-channel OpenEXR, `pbrgen/exr.py`; the Godot
  profile now writes its height as float EXR). 16-bit colour PNG writing in `io.save_png`.
  OKF: [`knowledge/changes/2026-12-01/maps-and-physical-scale/`](knowledge/changes/2026-12-01/maps-and-physical-scale/README.md)
- Photo to height with the AWP foam lessons: `seam_mode = periodic_blend` (Moisan + a narrow blend of the fine detail
  only) for raw heights, `periodic` documented and measured as the photo mode (no duplicated content), the
  "Make tileable" macro picks per input kind; `photo_flatten_mode` (plane / poly2 light-gradient fit),
  `height_normalize = tanh` with `height_soft_k`, `height_bandpass_low_sigma` (sharp low cut). Presets: `photo_rock`
  periodic + tanh, `foam_mat` / `foam_mat_seam` tanh (the latter periodic_blend), new `photo_foam_topdown` (the
  AWP foam mat recipe, correlation 0.993 with its bake).
  OKF: [`knowledge/changes/2026-12-01/photo-height-foam-lessons/`](knowledge/changes/2026-12-01/photo-height-foam-lessons/README.md)
- Engine export profiles (`export_profile`, CLI `--profile`, "Engine / destino" in the app's Export step):
  `unity_urp`, `unity_hdrp`, `unreal` and `godot` write the engine's file set (names, MaskMap /
  MetallicSmoothness / ORM packing, normal convention, 16-bit height) with `<prefix>_IMPORT_NOTES.md`;
  `standalone` stays the default. `pbrgen/profiles.py` is the single source; `GET /api/profiles` and the planned
  file list of `/api/run` feed the UI.
  OKF: [`knowledge/changes/2026-12-01/engine-export-profiles/`](knowledge/changes/2026-12-01/engine-export-profiles/README.md)
- 16-bit RGB / RGBA / grey + alpha PNG inputs keep their precision (`pbrgen/png16.py`; Pillow truncated them to 8
  bits). An 8-bit height whose normals or slopes are derived now warns (CLI stderr, API `warnings`, app badge) and
  suggests the new `height_dequantize_blur`. Every export writes `<prefix>_manifest.json` (channels, bit depth,
  colour space, normal convention per file); `<prefix>_params.json` gains an `"$output"` note block; the new
  `normal_suffix_convention` names the normal `_Normal_GL` / `_Normal_DX`. `presets/README.md` explains why
  `foam_mat` keeps `seam_mode = none`.
  OKF: [`knowledge/changes/2026-12-01/input-precision-and-manifest/`](knowledge/changes/2026-12-01/input-precision-and-manifest/README.md)
- Agent docs and knowledge system: `AGENTS.md`, `CLAUDE.md`, `knowledge/` (rules, product, changes, roadmap),
  this changelog, a complete README with screenshots, a wider `.gitignore`. Scripts read the Driver2Driving
  sample path from `PBRGEN_D2D_ROOT` (default: a sibling checkout) instead of a hard-coded drive path.
  OKF: [`knowledge/changes/2026-11-30/agents-knowledge-bootstrap/`](knowledge/changes/2026-11-30/agents-knowledge-bootstrap/README.md)

### Fixed

- `io.to_gray(..., "luma")` clips colour before the sRGB decode: a periodic seam pass could push values below 0
  and produce NaN.
  OKF: [`knowledge/changes/2026-12-01/photo-height-foam-lessons/`](knowledge/changes/2026-12-01/photo-height-foam-lessons/README.md)

## [1.0.0] - 2026-11-29

History before the knowledge system (see `git log`), summarised:

### Added

- Core library: wrap-around filters, height chain, normal / AO / curvature / cavity / roughness / mask / channel
  packing, 8- and 16-bit PNG I/O, contact sheets.
- Seamless input (offset_blend, histogram_preserving, periodic, mirror); height from a photo (de-lighting, DoG
  bands, crevices); height from a normal map (Frankot-Chellappa).
- CLI (`generate`, `batch`, `params`, `macros`, `preset new`, `serve`) and presets (`default`, `photo_rock`,
  `foam_mat`, `foam_mat_seam`, `from_normal`, `synthetic_smooth`).
- Local web app with a three.js preview, stage cache and byte-identical export.
- Web UI v2: pt-BR / English, step-by-step input / adjust / export, simple mode with macros mirrored in Python and
  JavaScript, advanced mode with bilingual help per parameter, URL state, UI smoke test.
