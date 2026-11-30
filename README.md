# PBRGenerator

Standalone generator of tileable PBR maps from a height map. Height is the master map; normal, AO, curvature,
cavity, roughness, a threshold mask and packed RGBA textures (Unity mask map by default) are derived from it with
wrap-around (FFT) filters, so a tileable height gives tileable maps. One JSON preset (`pbrgen/params.py`,
examples in `presets/`) fully defines a run.

## Setup (everything stays inside this folder)

```powershell
py -3.13 -m venv .venv
$env:PIP_CACHE_DIR = "$PWD\.cache\pip"
.venv\Scripts\python -m pip install -r requirements.txt
```

## Use

```powershell
.venv\Scripts\python -m pytest -q tests
.venv\Scripts\python scripts\validate_step1.py [height.png ...]
```

```python
from pbrgen import params, pipeline
p = params.load_json("presets/default.json")
maps = pipeline.run(p, "rock_height.png")
pipeline.write_outputs(maps, "out/rock", p)
```

## Inputs

- `input_kind = "height"`: a height map (one channel of it, `input_channel`).
- `input_kind = "photo"`: a photo or albedo; height is estimated (`pbrgen/height_from_photo.py`: de-lighting,
  difference-of-Gaussian bands weighted as micro / fine / medium / large, crevice emphasis).
- `input_kind = "normal"`: a tangent-space normal map; height is integrated (Frankot-Chellappa, wrap-around FFT).

`seam_mode` makes a non-tiling input tile first (`pbrgen/seamless.py`): `offset_blend` (variance-preserving
half-offset blend, the default choice for height), `histogram_preserving`, `periodic` (colour only: slopes keep
the seam), `mirror` (reference). `seam_target = "height"` applies it to the estimated height instead of the source.

## Status

- Step 1: core library (io, filters, derive, params, pipeline). `scripts/validate_step1.py`
- Step 2: seamless input, height from a photo, height from a normal map. `scripts/validate_step2.py`
- Later: command line interface, web app.

Normal maps: OpenGL (green up, Unity) by default, `normal_convention = "directx"` for green down.
