# PBRGenerator (pbrgen)

A standalone generator of tileable PBR maps. From one image (a height map, a photo or albedo, or a normal map) it
makes the height and, from it, the normal, ambient occlusion, curvature, cavity, roughness, smoothness, a threshold
mask and packed RGBA textures (a Unity mask map by default), plus the seamless albedo of a photo.

Height is the master map. Every other map is derived from it with wrap-around (FFT) filters, so a tileable height
gives tileable maps; a non-tiling input can be made to tile first. One JSON preset fully defines a run, and every
run saves the exact parameters it used, so any result can be reproduced byte for byte. numpy and Pillow only.

There are three ways to use it, all on the same pipeline: a local web app with a 3D preview, a command line, and a
Python API.

## Install

Everything stays inside this folder: the virtual environment in `.venv`, the pip cache in `.cache`.

```powershell
py -3.13 -m venv .venv
$env:PIP_CACHE_DIR = "$PWD\.cache\pip"
.venv\Scripts\python -m pip install -r requirements.txt
```

On macOS or Linux: `python3 -m venv .venv`, `PIP_CACHE_DIR=$PWD/.cache/pip .venv/bin/python -m pip install -r
requirements.txt`. `requirements.txt` lists numpy, Pillow and pytest (tests only).

`pbrgen.cmd` (Windows) and `pbrgen.sh` (macOS, Linux, Git Bash) run pbrgen with this venv from any folder;
`python -m pbrgen` does the same from this folder.

## Quick start: web app

```powershell
.\pbrgen.cmd serve --open          # http://127.0.0.1:8765, local only; --port to change it
```

1. Drop an image on the left panel (or click to choose one).
2. Pick a preset and press Load, or set `kind` in the Input group.
3. Move the sliders. The preview (256 to 2048 px) updates live. The resize, seamless and height-estimation stages
   are cached, so a normal or AO slider only redoes the derived maps.
4. Check the result in the viewport: plane, sphere, cube or cylinder, tiling 1x to 4x to look for seams,
   displacement, normal scale, light azimuth, elevation and intensity (or Shift + drag on the viewport), environment,
   exposure, per-map toggles and wireframe. Thumbnails on the right open 2x2 tiled.
5. "Export full resolution" writes the maps and `<prefix>_params.json` to `out/app/exports/<prefix>/`. The bytes are
   identical to `pbrgen generate` with the same parameters. "Copy CLI command" gives that command, with only the
   values that differ from the defaults.

Presets can be saved from the panel (they go to `presets/`). The URL keeps the state:
`?upload=<id>&preset=<name>&mesh=sphere&tiling=2&az=150&el=30`. The viewer uses three.js r170, vendored in
`web/vendor/three/`, so the app works offline.

## Quick start: command line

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

# Reproduce a run exactly.
.\pbrgen.cmd generate rock.jpg -p out\rock\rock_params.json -o out\rock_again
```

Exit codes: 0 success, 1 a run failed, 2 bad usage (unknown key, bad value, missing input or preset).

From Python:

```python
from pbrgen import params, pipeline
p = params.load_json("presets/photo_rock.json")
maps = pipeline.run(p, "rock.jpg")          # {name: float32 array}
pipeline.write_outputs(maps, "out/rock", p)
```

## Input kinds

- `height`: a height map, bright = high. One channel is used (`input_channel`). 16-bit PNGs are read at full
  precision, and the height is saved as 16-bit by default (8 bits terrace smooth slopes).
- `photo`: a photo or albedo. Height is estimated (`pbrgen/height_from_photo.py`): the lighting is removed as a
  ratio, the image is split into difference-of-Gaussian bands, and four weights (micro, fine, medium, large) mix them
  back; dark narrow features can be pushed down as cracks. This is the "dark is deep" heuristic with control over
  scale: right for rock, ground, bark, plaster; wrong where colour does not follow relief. `height_invert` flips it.
  Turn on `albedo_enabled` to also export the seamless colour.
- `normal`: a tangent-space normal map (image models draw these well). Height is integrated with Frankot-Chellappa
  in the Fourier domain, so it tiles by construction. Set `input_normal_convention` to how the map was made.

`seam_mode` makes a non-tiling input tile before anything else (`pbrgen/seamless.py`):

- `offset_blend`: blends with a half-tile-offset copy, variance-preserving so the band keeps its contrast. The usual
  choice. It duplicates content near the edges, so leave it off for inputs that already tile.
- `histogram_preserving`: the same blend, mapped back to exactly the source's values.
- `periodic`: removes only the smooth component of the edge mismatch (Moisan). No visible blend, but on strongly
  non-tiling inputs the slope can keep a kink at the seam, which a normal map shows.
- `mirror`: reference only (shows symmetry). `none`: the input already tiles.

`seam_target = "height"` applies it to the estimated height and leaves the colour as it is.

## Presets

| Preset | For |
| --- | --- |
| `default` | a height map with the default settings |
| `photo_rock` | a photo or albedo of rock and ground: photo input, offset_blend, albedo export, crevices |
| `foam_mat` | soft lumpy heights like the AWP foam mat: no seam pass (the input already tiles), wider AO and curvature radii |
| `foam_mat_seam` | `foam_mat` plus `seam_mode=offset_blend`, for foam sources that do not tile yet |
| `from_normal` | integrate an OpenGL normal map into height |
| `synthetic_smooth` | broad smooth heights that need a strong normal |

## Parameters

65 parameters in groups: General (reference and output size, file prefix), Input, Seam, Photo, Height (invert,
high-pass, blur, normalisation, levels, contrast, gamma, bit depth), Normal, AO, Curvature, Cavity, Roughness, Mask
and Pack (channel sources of the packed texture). `pbrgen params` lists each with its default, allowed values and
doc; the web app builds its controls from the same list.

Sizes in pixels (radii, blurs) and the normal strength are defined at `reference_size` (1024) pixels across and
scale with the image, so a preset looks the same at 512 and at 4096. That is also why the 512 px preview looks like the full export (finer detail aside).

## Normal maps in Unity: OpenGL, not DirectX

Unity, Blender and three.js use the OpenGL convention: green points up the texture (+Y). This is the default
(`normal_convention = "opengl"`), and a bump looks lit from above in the green channel. Use `directx` only for engines
that expect green down (Unreal, 3ds Max). Importing a DirectX map into Unity inverts the relief: bumps look carved
in. The web viewer flips a DirectX map for display and says so.

## Tests and checks

```powershell
.venv\Scripts\python -m pytest -q tests          # core, seamless and photo, CLI, server (export = CLI bytes)
.venv\Scripts\python scripts\ui_smoke.py         # drives the web app in headless Edge or Chrome over CDP
.venv\Scripts\python scripts\app_screenshots.py  # screenshots of the app
```

`scripts/validate_step1.py`, `validate_step2.py` and `foam_compare.py` rebuild the comparison sheets in `out/`.

## Known limitations

- The height of a photo is an estimate. It reads brightness as height, so painted patterns, dark bumps or strong
  shadows give wrong relief. Check it in the viewport, and use a real height or a normal map when you have one.
- Preview and `resize` centre-crop to a square: rectangular inputs lose their sides.
- The web app keeps uploads in memory. After a restart, an old `?upload=<id>` link answers 404: upload again.
- One run at a time: a 2048 px export blocks the preview for about 5 s.
- Colour PNGs are written as 8-bit (a Pillow limit). Only the height is 16-bit.
- AO is a height-difference estimate, not ray-traced, and roughness is a simple mix of cavity and curvature: good
  starting points, not measured values.
- The UI smoke test drives the main controls (a slider, mesh, light drag, preset save, export), not every control.
