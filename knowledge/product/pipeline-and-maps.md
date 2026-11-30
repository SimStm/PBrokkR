---
type: Concept
title: Pipeline stages and output maps
description: Input kinds, the seamless pass, the height chain and how each derived map is computed.
tags: [product, pipeline, maps]
---

# Pipeline stages and output maps

## Input kinds (`input_kind`)

| Kind | Height comes from | Module |
| --- | --- | --- |
| `height` | one channel of the image (`input_channel`), bright = high; 16-bit PNG read at full precision | `io.py` |
| `photo` | luminance -> de-light (log minus large blur) -> optional local contrast -> difference-of-Gaussian bands mixed by four weights (micro, fine, medium, large) -> crevice push-down (black top-hat) | `height_from_photo.py` |
| `normal` | Frankot-Chellappa integration in the Fourier domain (periodic by construction); `input_normal_convention` says how the map was made | `height_from_photo.py` |

The web app guesses the kind (`server.guess_kind`): grey -> height, mean near (0.5, 0.5, >0.75) -> normal,
else photo. The user can override it.

## Seamless (`seam_mode`, `seam_target`)

`offset_blend` (variance-preserving blend with a half-tile-offset copy, Heitz & Neyret 2018),
`histogram_preserving` (same blend in Gaussianised space, mapped back to the source histogram), `periodic`
(periodic + smooth decomposition, Moisan 2011; values continuous, slopes may kink), `mirror` (reference only),
`none`. `seam_target = source` blends the input before estimation; `height` blends the estimated height and
leaves the colour untouched.

## Height chain (`pipeline.make_height`)

invert -> high-pass -> blur -> normalise (`percentile` default: 0.5 / 99.5 %, `equalize` or `none`) -> levels ->
contrast -> gamma. Saved as 16-bit by default.

## Derived maps (`derive.py`)

| Map | Method | Notes |
| --- | --- | --- |
| Normal | Sobel or central differences, wrap-around, `normal_strength` at `reference_size` | OpenGL default |
| AO | height difference to blurred heights at several radii (`ao_radii`), `strength`, `power` | an estimate, not ray-traced |
| Curvature | multi-radius convexity (Laplacian-like), 0.5 = flat | |
| Cavity | small-radius concavity | |
| Roughness | `min..max` mix of cavity, curvature and height weights, contrast | heuristic |
| Smoothness | `1 - roughness` | off by default |
| Mask | smooth threshold of the height at `mask_coverage` | off by default |
| Packed | RGBA from sources: a map name, `normal.x`, a constant, `1-<map>`; default Unity mask map | `pack_*` |
| Albedo | the (seamless) source colour | photo input with `albedo_enabled` |

Maps computed only as inputs (curvature / cavity / roughness for packing) are not written unless enabled.

## Outputs

`<out>/<prefix>_<Suffix>.png` for Height, Normal, AO, Curvature, Cavity, Roughness, Smoothness, Mask, Albedo and
the pack suffix (`MaskMap`), plus `<prefix>_params.json` (the exact parameters; itself a preset) and, with
`--sheet`, `<prefix>_sheet.png`. Colour PNGs are 8-bit; the height uses `height_bits`.
