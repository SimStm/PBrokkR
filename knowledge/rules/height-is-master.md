---
type: Playbook
title: Height is the master map
description: Every derived map is computed from the final height with wrap-around filters, so tiling is preserved.
tags: [agents, rules, pipeline, tiling]
---

# Height is the master map

- Do compute normal, AO, curvature, cavity, roughness, smoothness, mask and the packed texture from the final
  height produced by `pipeline.make_height` (after seamless, estimation and the height chain).
- Do use only wrap-around operations: FFT convolutions in `pbrgen/filters.py` or `np.roll`. A tileable height
  must give tileable maps.
- Do express pixel sizes at `reference_size` and scale them with `params.pixel_scale(width)`.
- Do not derive a map from the input colour, except `albedo` (the seamless source itself) and `tone`, which mixes
  the height's shading with the band-passed luminance of the same seamless source (it falls back to the height
  when the source does not tile, `seam_target = height`).
- Do not clamp, pad or reflect at the borders.
- See also: `knowledge/product/pipeline-and-maps.md`.
