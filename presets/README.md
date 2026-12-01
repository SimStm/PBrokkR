# Presets

A preset is a flat JSON object with any subset of the parameters (`pbrgen params` lists them); missing keys take the
defaults, unknown keys are an error, and keys starting with `$` (`"$comment"`, the `"$output"` block of a
`<prefix>_params.json`) are notes that every reader skips. Use one with `pbrgen generate INPUT -p NAME` or the app's
"Starting point" list. Only the `*.json` files here are presets.

| Preset | For |
| --- | --- |
| `default` | a height map with the default settings |
| `photo_rock` | a photo or albedo of rock and ground: photo input, `offset_blend`, albedo export, crevices, normal strength 8 |
| `foam_mat` | soft lumpy heights (the foam mat texture of Arcade Weather Physics): no seam pass, normal strength 6, wider AO and curvature radii |
| `foam_mat_seam` | `foam_mat` plus `seam_mode=offset_blend`, for foam sources that do not tile yet |
| `from_normal` | integrate an OpenGL normal map into height |
| `synthetic_smooth` | broad smooth heights that need a strong normal (strength 40, AO radii 8 / 24 / 64) |

## Why `foam_mat` has `seam_mode = none`

The foam mat heights `foam_mat` was made for already tile: they come from the Arcade Weather Physics foam scripts
(`Tools~/foam/make_foam_*.py` in that package), which draw on a torus. A seam pass on an input that already tiles
only costs: `offset_blend` blends in a half-tile-offset copy near the edges, which duplicates content there and
softens it. An A/B of both versions on the water in Unity (2026-11-30) showed no visible difference at the seams,
so the default is the cheaper, untouched `none`. `foam_mat_seam` keeps the `offset_blend` variant for foam sources
that do not tile yet (a photo, an AI image).
