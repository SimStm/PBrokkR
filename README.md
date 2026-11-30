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

The interface is in Portuguese by default; PT / EN in the top bar switches it (the choice is remembered). The top
bar also shows the input file and size, the Simple / Advanced switch, Copy CLI and Export.

The left panel goes step by step:

1. **Entrada / Input**: drop an image (or click). "Que tipo de imagem é?" offers three cards: photo / regular
   texture, height map (grey, light = high) and normal map (purple/blue). The app preselects its guess (marked
   "detectado"); a click changes it. "Ponto de partida" loads a preset.
2. **Ajustes / Adjust**, in one of two modes:
   - **Simple**: eight plain controls, each with one sentence and the maps it affects: relief depth, fine grain vs
     large forms, smooth, shadow in the gaps (AO), roughness (shiny vs matte), emphasise cracks (photo only), make
     tileable, invert relief. Each one moves several real parameters (`pbrgen/macros.py`, mirrored in
     `web/macros.js`), relative to the preset: at its neutral value it changes nothing. "Ver no avançado" opens
     the advanced mode filtered to the parameters that control moves, marked "macro".
   - **Advanced**: all 65 parameters in their groups. "?" opens the help of a parameter: what it does, the maps it
     affects, the typical range, a tip and the default. The search box filters by name or description (in either
     language). Groups that do not apply to the input kind are hidden (Photo for a height map), the relevant ones
     open. Changed values are highlighted; reset per parameter, per group or everything.
3. **Exportar / Export**: normal convention (OpenGL for Unity), which maps to write, size, height bit depth, file
   prefix, save as preset, and the equivalent CLI command.

The viewport toolbar has three collapsible groups: Mesh & tiling (plane, sphere, cube or cylinder, tiling 1x to 4x
to look for seams, displacement, normal scale, wireframe), Light (direction, sun height, intensity, environment,
exposure; or Shift + drag on the viewport) and Display (which maps the material uses, preview resolution). The right
panel shows the maps: click one to see it larger, "Ampliar 2x2" to see it tiled. The export log (folder once, then
the file names) and the stats are drawers, closed by default.

Previews (256 to 2048 px) update live; the resize, seamless and height-estimation stages are cached, so a normal or
AO change only redoes the derived maps. Export writes the maps and `<prefix>_params.json` to
`out/app/exports/<prefix>/`, byte for byte what `pbrgen generate` writes with the same parameters. Copy CLI gives
that command: `-p <preset>`, `--set` for the values you changed and `--macro` for the simple-mode controls.

The URL keeps the state: `?upload=<id>&preset=<name>&mode=simple|advanced&lang=pt|en&m_relief_depth=1.4`
`&help=normal_strength&q=<search>&panel=mesh|light|display&mesh=sphere&tiling=2&az=150&el=30`. The viewer uses
three.js r170, vendored in `web/vendor/three/`, so the app works offline. At 1280 px wide nothing scrolls sideways;
below 1100 px the maps panel moves under the viewport.

## Quick start: command line

```powershell
# One image. -p takes a JSON path or a name in presets/. Outputs are named after the input.
.\pbrgen.cmd generate rock.jpg -p photo_rock -o out\rock --sheet

# Override any parameter (lists as comma-separated numbers); --kind and --size are shortcuts.
.\pbrgen.cmd generate foam.png -p foam_mat --set normal_convention=directx --set ao_radii=4,12,32 --size 512

# Every image of a folder or glob.
.\pbrgen.cmd batch "textures\*_Albedo.jpg" -p photo_rock -o out\batch

# The simple-mode controls from the command line: same result as the web app's simple mode.
.\pbrgen.cmd generate rock.jpg -p photo_rock --macro relief_depth=1.4 --macro crevices=0.8 --macro seamless=on
.\pbrgen.cmd macros                 # names, ranges and neutral values

# All parameters with default, range, help, tip and the maps each affects (--lang pt for Portuguese);
# write a new preset into presets/.
.\pbrgen.cmd params --lang pt
.\pbrgen.cmd preset new my_rock --from photo_rock --set normal_strength=10

# Reproduce a run exactly.
.\pbrgen.cmd generate rock.jpg -p out\rock\rock_params.json -o out\rock_again
```

Order of the options: the preset, then `--set`, then `--macro`, then `--set` again, so an explicit `--set` always
wins over a macro, and the macros see the final input kind (`--kind`).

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
and Pack (channel sources of the packed texture). The English doc of each is in `pbrgen/params.py`; the Portuguese
help, the tips in both languages and the maps each affects are in `pbrgen/param_help.py`. `pbrgen params` and the
web app read the same text (`params.describe()`), so there is one source.

The simple-mode controls (`pbrgen/macros.py`, `pbrgen macros`) are relative: they multiply or shift the values of
the preset, using only `+ - * /` and `floor`, so Python and JavaScript give bit-identical results.
`tests/fixtures/macro_cases.json` (rebuilt by `scripts/make_macro_fixture.py`) is checked on both sides: by
pytest, through Node for `web/macros.js` when Node is installed, and in the browser by the UI smoke test.

Sizes in pixels (radii, blurs) and the normal strength are defined at `reference_size` (1024) pixels across and
scale with the image, so a preset looks the same at 512 and at 4096. That is also why the 512 px preview looks like the full export (finer detail aside).

## Normal maps in Unity: OpenGL, not DirectX

Unity, Blender and three.js use the OpenGL convention: green points up the texture (+Y). This is the default
(`normal_convention = "opengl"`), and a bump looks lit from above in the green channel. Use `directx` only for engines
that expect green down (Unreal, 3ds Max). Importing a DirectX map into Unity inverts the relief: bumps look carved
in. The web viewer flips a DirectX map for display and says so.

## Tests and checks

```powershell
.venv\Scripts\python -m pytest -q tests          # core, seamless, photo, CLI, server, macro parity, help
.venv\Scripts\python scripts\ui_smoke.py         # drives the web app in headless Edge or Chrome over CDP
.venv\Scripts\python scripts\app_screenshots.py  # screenshots (JPG to Driver2Driving/Captures/pbrgen/ui_v2)
```

`scripts/validate_step1.py`, `validate_step2.py` and `foam_compare.py` rebuild the comparison sheets in `out/`.
`scripts/foam_variants.py` runs `foam_mat` and `foam_mat_seam` on the AWP foam height and compares them.

The UI smoke test checks the first preview; macros.js in the browser against the Python fixture; two simple-mode
controls firing a run and changing the viewport or the roughness map; "Ver no avançado"; the search; a help
popover; an advanced slider; the mesh switch; Shift + drag light; preset save; export; no horizontal scroll at
1280 px; the language switch.

## Known limitations

- The height of a photo is an estimate. It reads brightness as height, so painted patterns, dark bumps or strong
  shadows give wrong relief. Check it in the viewport, and use a real height or a normal map when you have one.
- Preview and `resize` centre-crop to a square: rectangular inputs lose their sides.
- The web app keeps uploads in memory. After a restart, an old `?upload=<id>` link answers 404: upload again.
- One run at a time: a 2048 px export blocks the preview for about 5 s.
- Colour PNGs are written as 8-bit (a Pillow limit). Only the height is 16-bit.
- AO is a height-difference estimate, not ray-traced, and roughness is a simple mix of cavity and curvature: good
  starting points, not measured values.
- The UI smoke test drives the main controls, not every one of them.
- The input-kind guess is a simple colour test (grey, blue-violet around (0.5, 0.5, 1), else photo). A tinted height
  map or a very flat photo can be guessed wrong: the card is one click away.
- `height_normalize = percentile` (the default) stretches a height that already spans 0 to 1 a little: the 0.5 % and
  99.5 % percentiles become black and white. Use `none` to keep a ready height byte for byte.
