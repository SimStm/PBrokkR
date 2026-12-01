# Presets

A preset is a flat JSON object with any subset of the parameters (`pbrgen params` lists them); missing keys take the
defaults, unknown keys are an error, and keys starting with `$` (`"$comment"`, the `"$output"` block of a
`<prefix>_params.json`) are notes that every reader skips. Use one with `pbrgen generate INPUT -p NAME` or the app's
"Starting point" list. Only the `*.json` files here are presets.

| Preset | For |
| --- | --- |
| `default` | a height map with the default settings |
| `photo_rock` | a photo or albedo of rock and ground: photo input, `periodic`, `tanh` range, albedo export, crevices, normal strength 8 |
| `photo_foam_topdown` | a top-down photo of churned foam, the AWP foam mat recipe (see below) |
| `foam_mat` | soft lumpy heights (the foam mat texture of Arcade Weather Physics): no seam pass, `tanh` range, normal strength 6, wider AO and curvature radii |
| `foam_mat_seam` | `foam_mat` plus `seam_mode=periodic_blend`, for foam heights that do not tile yet |
| `from_normal` | integrate an OpenGL normal map into height |
| `synthetic_smooth` | broad smooth heights that need a strong normal (strength 40, AO radii 8 / 24 / 64) |
| `proc_bubbles` | procedural foam bubbles (no input; seed 11, radii 6..36 px, coverage 0.8, overlap 0.3) |
| `proc_ropes` | procedural current ropes (20 deg, jitter 15, sharpness 0.6) |
| `proc_billows` | procedural soft billows (scale 256 px, 5 octaves, softness 0.5) |
| `proc_foam_mix` | `billows:add:1, ropes:multiply:0.35, bubbles:max:0.6` (smaller bubbles, coverage 0.5) |

The `proc_*` presets keep `foam_mat`'s derived-map settings, `resize 1024` and `height_normalize none` (the
generators already span 0..1).

## Why `foam_mat` has `seam_mode = none`

The foam mat heights `foam_mat` was made for already tile: they come from the Arcade Weather Physics foam scripts
(`Tools~/foam/make_foam_*.py` in that package), which draw on a torus. A seam pass on an input that already tiles
only costs: `offset_blend` blends in a half-tile-offset copy near the edges, which duplicates content there and
softens it. An A/B of both versions on the water in Unity (2026-11-30) showed no visible difference at the seams,
so the default is the cheaper, untouched `none`. `foam_mat_seam` is the variant for foam heights that do not tile
yet; since round 3 it uses `periodic_blend` instead of `offset_blend`, which duplicated whole clumps.

## Round 3 changes (2026-12-01)

- `photo_rock`: `seam_mode` `offset_blend` -> `periodic` (normal seam ratio 0.95, no half-offset copy: the
  correlation with the half-rolled height fell from +0.78 to +0.17, the photo's own value) and `height_normalize`
  `percentile` -> `tanh`.
- `foam_mat`, `foam_mat_seam`: `height_normalize = tanh` (no flat plates at the extremes).
- `photo_foam_topdown` (new): the recipe of `make_foam_mat_height.py` in AWP, expressed in pbrgen parameters:
  `input_channel average`, `resize 1024`, `periodic` seam on the photo, `photo_delight_sigma 140`, DoG bands from
  `photo_base_sigma 2.5` with weights micro 0 / fine 0.3 / medium 0.85 / large 1.3, `tanh` with `height_soft_k 1.8`
  (the recipe's `tanh(0.55 z)`), and `foam_mat`'s derived-map settings. Its height correlates 0.993 with
  `AWPFoamMatHeight.png` baked from the same photo (`foam_mat_photo_seedream55.png`); the weights were picked by a
  small grid search over channel, band weights, base sigma and octaves.
