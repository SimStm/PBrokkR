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

`pbrgen.cmd` (Windows) and `pbrgen.sh` (macOS, Linux, Git Bash) run the CLI with the project venv from any folder;
`python -m pbrgen` does the same from this folder.

```powershell
# One image. -p takes a JSON path or a name in presets/. Outputs are named after the input.
.\pbrgen.cmd generate rock.jpg -p photo_rock -o out\rock --sheet

# Override any parameter (lists as comma-separated numbers); --kind and --size are shortcuts.
.\pbrgen.cmd generate foam.png -p foam_mat --set normal_convention=directx --set ao_radii=4,12,32 --size 512

# Every image of a folder or glob.
.\pbrgen.cmd batch "textures\*_Albedo.jpg" -p photo_rock -o out\batch

# All parameters with default, allowed values and doc; write a new preset into presets/.
.\pbrgen.cmd params
.\pbrgen.cmd preset new my_rock --from photo_rock --set normal_strength=10
```

Each run writes `<prefix>_params.json` next to its maps: the exact parameters used. Passing it back with `-p`
reproduces the run byte for byte. Exit codes: 0 success, 1 a run failed, 2 bad usage (unknown key, bad value,
missing input or preset).

Presets: `default`, `photo_rock` (photo or albedo of rock and ground), `foam_mat` (soft lumpy height, offset_blend),
`from_normal` (integrate a normal map), `synthetic_smooth` (broad smooth heights).

From Python:

```python
from pbrgen import params, pipeline
p = params.load_json("presets/photo_rock.json")
maps = pipeline.run(p, "rock.jpg")
pipeline.write_outputs(maps, "out/rock", p)
```

Tests: `.venv\Scripts\python -m pytest -q tests`

## Web app

```powershell
.\pbrgen.cmd serve --open          # http://127.0.0.1:8765, local only
```

Drop an image, pick a preset, move the sliders: previews (256 to 2048 px) update live through the same pipeline as
the CLI, and the resize, seamless and height-estimation stages are cached, so moving a derive parameter only redoes
the derived maps. The viewport (three.js r170, vendored in `web/vendor/`, works offline) shows the maps on a plane,
sphere, cube or cylinder with tiling, displacement, normal scale, a movable light (Shift + drag) and per-map
toggles. Thumbnails open 2x2 tiled. "Export full resolution" writes to `out/app/exports/<prefix>/` (byte-identical
to `pbrgen generate` with the same parameters); "Copy CLI command" gives that command with the non-default values.
`?upload=<id>&preset=<name>&mesh=sphere&tiling=2` in the URL reopens a state. `scripts/app_screenshots.py` takes
headless Edge or Chrome screenshots of it.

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
- Step 3: command line interface (`pbrgen/cli.py`) and presets.
- Step 4: local web app (`pbrgen/server.py`, `web/`).

Normal maps: OpenGL (green up, Unity) by default, `normal_convention = "directx"` for green down.
