---
type: Reference
title: Photo to height with the AWP foam lessons
description: periodic seams usable for heights (periodic for photos, new periodic_blend for raw heights), photo flatten fit, tanh soft normalisation, sharp low cut, updated presets and photo_foam_topdown.
tags: [change, okf, seamless, photo, height, presets, foam]
---

# Photo to height with the AWP foam lessons

Round 3, step 3. Source of the lessons: Arcade Weather Physics `Tools~/foam/make_foam_mat_height.py` (Moisan
periodic seam instead of the half-tile cross-fade that made ghost clumps; flatten; tanh soft normalisation instead of
percentile clipping, which made flat plates).

## Summary

- **Seams.** New `seam_mode = periodic_blend`: Moisan's periodic part, then only its detail finer than
  `seam_detail_sigma` (new, 4 px) goes through a narrow `offset_blend` (`seam_detail_width`, new, 0.05). `periodic`
  documented as the photo mode. The "Make tileable" macro (Python and JS) picks `periodic` for photos,
  `periodic_blend` for heights, `offset_blend` for normal maps. Fix: `io.to_gray("luma")` clips before the sRGB
  decode (a periodic pass can go below 0, which gave NaN).
- **Flatten.** New `photo_flatten_mode` (`blur` default, `plane`, `poly2`): a least-squares fit of the log of the
  encoded RGB mean, divided out of the colour before the seam pass (stage `flatten`).
- **Soft normalisation.** `height_normalize = tanh` with `height_soft_k` (1.8 = the recipe's `tanh(0.55 z)`),
  `filters.soft_normalize`.
- **Low cut.** New `height_bandpass_low_sigma`: an order-4 Butterworth removal of wavelengths above `2 pi sigma`
  (`filters.low_cut`), after the high-pass in the height chain.
- **Presets.** `photo_rock`: `periodic` + `tanh`. `foam_mat`: `tanh`. `foam_mat_seam`: `periodic_blend` + `tanh`.
  New `photo_foam_topdown`: the AWP recipe, correlation **0.9925** with `AWPFoamMatHeight.png` from the same
  photo. Details in `presets/README.md`.

## Measurements (seam ratio of the normal / half-offset correlation of the height)

| Input | none | offset_blend | periodic | periodic_blend |
| --- | --- | --- | --- | --- |
| rock photo (photo kind, `photo_rock` before / after) | 1.13 / +0.19 | 1.06 / +0.78 | 0.95 / +0.17 | 1.02 / +0.27 |
| foam photo (photo kind, 1024) | 1.67 / -0.06 | 1.14 / +0.78 | 1.07..1.09 / -0.05 | 1.19 / -0.01 |
| foam height crop (height kind) | 1.83 / +0.07 | 1.10 / +0.78 | 1.20 / +0.02 | 1.04..1.10 / +0.03 |

Conclusion: `periodic` passes for photos (seam ~1, no spike); for raw heights `periodic_blend` (seam ~1.1, small
spike), as the test suite now requires. `offset_blend` always copies content (+0.7 and more).

## Decisions

- The brief allowed "whatever the foam recipe proved": on photos, Moisan on the source (which pbrgen already did
  with `seam_target = source`) is the recipe and measures ~1; the old docstring "slopes do not tile, use it for
  colour" was only true for raw heights, hence `periodic_blend` for those.
- `height_bandpass_low_sigma` uses the cut-off wavelength `2 pi sigma` so its sigma reads like a Gaussian's; its tip
  says which shape sizes a value removes.
- The flatten fit uses the encoded mean, not linear luma: the ratio is applied to encoded colour, and a fit in linear
  light over-corrected by the gamma (2.2x) in the first test.
- `foam_mat` got `tanh` too (the AWP height is already soft-normalised; tanh keeps it from clipping 1 % to plates).

## Tests

`tests/test_photo_height.py` (new, 6): tanh keeps the order, no plateau over 1 % (percentile makes ~1 %), equals the
height chain; periodic on a non-tiling photo stand-in: normal seam < 1.15 (none > 1.3), no half-offset spike,
offset_blend spikes; periodic_blend beats periodic and none on a raw height with half-offset corr < 0.2; low cut
removes a planted sinusoid (< 5 % left) and keeps the detail (> 95 %); plane flatten removes a planted gradient;
periodic_blend tiles and keeps the smooth part. Macro fixture regenerated (9 cases, two new seamless cases);
`test_macros` expects `periodic_blend` for the seamless macro on `foam_mat`.

## Validation

`scripts/validate_round3_photo.py`: `Captures/pbrgen/round3/photo_rock_before_after.jpg` (old vs new photo_rock:
source, height, normal, lit 2x2) and `photo_foam_recipe_vs_awp.jpg` (photo_foam_topdown vs the AWP bake).

## Issues / tasks

| Id | URL |
| --- | --- |
| round 3, step 3 | coordinator brief approved by the owner in the Driver2Driving project thread (2026-12-01) |

## Affected repositories

- `SimStm/PBRGenerator` (AWP files were only read)

## Product docs touched

- `knowledge/product/pipeline-and-maps.md` (seamless modes, flatten, height chain), `knowledge/product/testing.md`
