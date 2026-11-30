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

## Status

Step 1: core library (io, filters, derive, params, pipeline). Later steps, with hooks already in place:
seamless tiling of the input (`pipeline.make_input_seamless`), height from a photo
(`pipeline.estimate_height_from_photo`), command line interface, web app.

Normal maps: OpenGL (green up, Unity) by default, `normal_convention = "directx"` for green down.
