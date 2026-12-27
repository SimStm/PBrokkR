<p align="center"><img src="docs/brand/pbrokkr-logo.png" alt="PBrokkR" width="720" /></p>

# PBrokkR (PBRGenerator, `pbrgen`)

**Height-first PBR map generator: a desktop-like local app with a live 3D preview, a command line, a Python API and an
MCP server for AI agents.**

The product is called **PBrokkR** (Brokkr is the dwarf smith who forged Mjölnir; the capital P, B and R spell what it
forges). The Python package, the command and the launchers keep the short name `pbrgen`. The logo files live in
[`docs/brand/`](docs/brand/): the anvil icon, the wordmark and the full logo, transparent and used as drawn (no outline or
background added); the originals are in `docs/brand/source/`, and `scripts/make_brand_assets.py` makes
every size the app uses (favicon, app and program icons, top bar, About, docs site).

Full user documentation, in English and Portuguese, with images and comparisons: [`docs/site/`](docs/site/)
(see [Documentation site](#documentation-site)).

From one image (a height map, a photo or albedo, or a tangent-space normal map), or from a procedural generator,
PBrokkR makes a tileable height and
derives from it the normal, ambient occlusion, curvature, cavity, roughness, smoothness, a threshold mask and a packed
RGBA texture (a Unity mask map by default), plus the seamless albedo of a photo.

Height is the master map. Every other map is derived from it with wrap-around (FFT) filters, so a tileable height
gives tileable maps; a non-tiling input can be made to tile first. One JSON preset fully defines a run, and every run
saves the exact parameters it used, so any result can be reproduced byte for byte. Dependencies: numpy and Pillow.

![Simple mode on a rock photo: input kind cards, macro sliders, the 3D plane and the derived maps](docs/images/app_simple_rock_photo.jpg)

| Simple mode on a foam height map | Advanced mode with the help popover of a parameter |
| --- | --- |
| ![Simple mode, foam_mat preset](docs/images/app_simple_foam_mat.jpg) | ![Advanced mode, sphere preview, help popover of normal strength](docs/images/app_advanced_help.jpg) |

| Procedural card (no input): generator, seed, sliders, layers | Export step with an engine profile and the files it writes |
| --- | --- |
| ![Procedural foam mix: the Gerar (procedural) card with the bubble sliders and layers](docs/images/app_procedural_card.jpg) | ![Export step: Unreal Engine 5 profile, locked convention, list of files](docs/images/app_export_profiles.jpg) |

| Save a material: name, category, where it goes | The command palette (`Ctrl+K`) |
| --- | --- |
| ![Save material dialog with category suggestions](docs/images/app_save_material.jpg) | ![Command palette](docs/images/app_command_palette.jpg) |

| Layout "Classic" | Layout "Compare" |
| --- | --- |
| ![Classic layout](docs/images/app_layout_classic.jpg) | ![Compare layout](docs/images/app_layout_compare.jpg) |

## Contents

- [Features](#features)
- [Install](#install)
- [Quick start: web app](#quick-start-web-app)
- [Quick start: command line](#quick-start-command-line)
- [Library, materials and layouts](#library-materials-and-layouts)
- [Input kinds](#input-kinds)
- [Simple and advanced modes, macros](#simple-and-advanced-modes-macros)
- [CLI reference](#cli-reference)
- [Presets](#presets)
- [Parameters](#parameters)
- [New maps and physical scale](#new-maps-and-physical-scale)
- [Outputs and naming](#outputs-and-naming)
- [Engine export profiles](#engine-export-profiles)
- [Texture pack for AskrGarden](#texture-pack-for-askrgarden)
- [Using the maps in Unity](#using-the-maps-in-unity)
- [MCP server for AI agents](#mcp-server-for-ai-agents)
- [Documentation site](#documentation-site)
- [Python API](#python-api)
- [Architecture](#architecture)
- [Testing](#testing)
- [Known limitations](#known-limitations)
- [For contributors and agents](#for-contributors-and-agents)
- [License](#license)

## Features

- **Four input kinds**: height map (8- or 16-bit), photo / albedo (height estimated from the image), normal map
  (height integrated with Frankot-Chellappa), or none: procedural bubbles, ropes, billows and their mixes. The web app guesses the kind; one click changes it.
- **Seamless pass** for non-tiling inputs: variance-preserving offset blend, histogram-preserving blend, periodic +
  smooth decomposition, mirror; applied to the source or to the estimated height.
- **Derived maps**: normal (OpenGL or DirectX), AO, curvature, cavity, roughness, smoothness, threshold mask, packed
  RGBA with free channel sources, albedo.
- **Resolution independent**: pixel sizes and normal strength are defined at 1024 px and scale with the image, so a
  preset looks the same at 512 and at 4096.
- **Local web app** (no internet needed): step-by-step input / adjust / export, Portuguese (default) and English,
  simple mode with eight plain controls, advanced mode with all parameters and bilingual help, live three.js
  preview on a plane, sphere, cube or cylinder with tiling, displacement and movable light, URL that keeps the state,
  "Copy CLI" for the equivalent command.
- **Engine export profiles**: Unity 6 URP and HDRP Lit, Unreal Engine 5 and Godot 4 file sets with the engine's
  names, channel packing (MaskMap, MetallicSmoothness, ORM), normal convention and 16-bit height, plus a manifest
  and import notes.
- **Desktop-like shell**: menu bar, command palette (`Ctrl+K`), shortcuts, dockable panels whose borders push their
  neighbours, three built-in layouts and your own saved by name (JSON, import / export).
- **Library**: a folder you choose (default `Documents/PBrokkR`) with materials by category, thumbnails, exports
  and layouts; the bundled presets are read-only examples.
- **Texture pack**: one `.pbrpack` file that AskrGarden imports into a PBR material.
- **Desktop programs**: `pbrokkr` (the app window) and `pbrokkr-cli` (the command line), built with PyInstaller and
  published by a manual GitHub Actions release for Windows, Linux and macOS.
- **Feedback**: **Help > Leave your feedback** sends a 1-5 star rating, a kind and comments to the author; the only
  network request PBrokkR makes, and only on **Send**.
- **MCP server**: `pbrokkr-cli mcp` gives an AI agent the same commands as the CLI and the app.
- **Same bytes everywhere**: the web export, `pbrokkr-cli generate` and the MCP `generate` tool with the same parameters
  write identical files.
- **Reproducible runs**: `<prefix>_params.json` next to every output is itself a preset.

## Install

PBrokkR ships as two programs in one folder: **`pbrokkr`**, the app (double-click: it opens its window and stops when
the window is closed; a second start opens another window on the running app), and **`pbrokkr-cli`**, the command line
(`pbrokkr-cli generate`, `batch`, `params`, `macros`, `preset`, `serve`, `mcp`).

### Download (no Python needed)

Each [GitHub release](https://github.com/SimStm/PBrokkR/releases) has a Windows installer
(`pbrokkr-<version>-windows-x64-setup.exe`, per user, Start menu, `pbrokkr-cli` on the PATH, uninstaller), a macOS
disk image (`pbrokkr-<version>-macos-arm64.dmg`, `PBrokkR.app` to drag to Applications) and one zip per system
(`-windows-x64.zip`, `-linux-x64.zip`, `-macos-arm64.zip`), plus `SHA256SUMS.txt`. Unzip anywhere and run `pbrokkr`
(`pbrokkr.exe`). Nothing is written to that folder: the work goes to the library and the settings to
the user's config folder (`%APPDATA%\PBrokkR`, where the windowed app also writes `pbrokkr.log`). The programs are not
code-signed yet, so Windows SmartScreen and macOS Gatekeeper ask for confirmation on the first start. To call
`pbrokkr-cli` from any terminal with a zip, run `add-to-path.cmd` (Windows) or `./add-to-path.sh` (macOS / Linux) from
that folder once (user PATH only, no administrator; `/remove` / `--remove` undo it); the macOS disk image has the same
script as *Add pbrokkr-cli to PATH.command*. Same scheme as AskrGarden (`packaging/`).

### From source

Requirements: Python 3.10 or newer (developed on 3.13). Everything stays inside the repository folder: the virtual
environment in `.venv/`, the pip cache in `.cache/`. Nothing is installed globally.

**Windows (PowerShell)**

```powershell
git clone https://github.com/SimStm/PBrokkR.git
cd PBrokkR
py -3.13 -m venv .venv
$env:PIP_CACHE_DIR = "$PWD\.cache\pip"
.venv\Scripts\python -m pip install -r requirements.txt
```

**macOS / Linux**

```sh
git clone https://github.com/SimStm/PBrokkR.git
cd PBrokkR
python3 -m venv .venv
PIP_CACHE_DIR="$PWD/.cache/pip" .venv/bin/python -m pip install -r requirements.txt
```

`requirements.txt` lists numpy, Pillow and pytest (tests only).

From source, `pbrokkr.cmd` / `pbrokkr.sh` open the app window and `pbrokkr-cli.cmd` / `pbrokkr-cli.sh` are the command
line, with this venv, from any folder. In this README `pbrokkr-cli` stands for either the release program or that
launcher. The older `pbrgen.cmd` / `pbrgen.sh` and `python -m pbrgen` still work and take the same commands.

### Building and releasing

```powershell
$env:PIP_CACHE_DIR = "$PWD\.cache\pip"; $env:PYINSTALLER_CONFIG_DIR = "$PWD\.cache\pyinstaller"
.venv\Scripts\python -m pip install -r requirements-build.txt      # PyInstaller, build-time only
.venv\Scripts\python -m PyInstaller --noconfirm --clean packaging\pbrokkr.spec   # -> dist\pbrokkr\
```

Releases are made only by hand: **Actions > Release > Run workflow**, choosing `patch`, `minor` or `major`
(`gh workflow run release.yml -f bump=patch`). The workflow (`.github/workflows/release.yml`) decides the version
(the first release is the version in `pbrgen/__init__.py`; later ones bump the highest `v*` tag), writes it into the
app and the CHANGELOG, runs the tests, builds and smoke-tests the programs on Windows, Linux and macOS, and only when
all pass commits `Release vX.Y.Z` to `main`, tags it and publishes the release with the zips. Write the changes under
`## [Unreleased]` in `CHANGELOG.md`: they become the release notes.

## Quick start: web app

```powershell
pbrokkr-cli serve --app           # its own window (Edge or Chrome app mode); http://127.0.0.1:8765, local only
pbrokkr-cli serve --open          # a normal browser tab instead; --port to change the port
pbrokkr-cli serve --app --library D:\Textures\PBrokkR    # another library folder for this session
```

```sh
pbrokkr-cli serve --app
```

The interface is in Portuguese by default; the **EN** / **PT** button in the top bar (or View > English / Português)
switches it, and the choice is remembered.

**Top bar** (the same arrangement as AskrGarden's): the menus (**File, Edit, View, Help**), the three areas (**Material,
Library, Export**), buttons for open image, open material and save, the open file with its size and the "unsaved" mark,
the Simple / Advanced switch, **Command palette** (`Ctrl+K`), the theme and language buttons and **Export**. Every action is a command, so it is in a menu, in the palette and, for the common
ones, on a shortcut: `1` `2` `3` the areas, `Ctrl+O` open image, `Ctrl+Shift+O` open material, `Ctrl+S` save material, `Ctrl+Shift+S` save
as, `Ctrl+E` export, `Ctrl+,` preferences, `F1` shortcuts. File > Copy the command line (CLI) copies the equivalent
command; Help has the palette, the shortcuts, Leave your feedback and About.

**Panels** (each is a tab that can be moved, stacked, resized, maximised with a double click, or closed):

1. **Input**: drop an image (or click). "What kind of image is it?" offers four cards: photo / regular texture,
   height map (grey, light = high), normal map (purple/blue) and "Generate (procedural)". The app preselects its
   guess (marked "detected"); a click changes it.
2. **Adjust**, in simple or advanced mode (see [below](#simple-and-advanced-modes-macros)).
3. **Export**: engine / target (standalone loose maps, or the Unity URP, Unity HDRP, Unreal or Godot file set,
   with a one-line explanation), normal convention, which maps to write, size, height bit depth and format, file
   prefix, output folder, the texture pack block, the list of files the export will write, "Save material to the
   library…" and the equivalent CLI command. An engine profile sets the convention, the maps and the height bits
   itself, so those controls lock. The export button is disabled while the files on disk match what is on screen.
- **3D preview**, with three collapsible groups: **Mesh & tiling** (plane, sphere, cube or cylinder; tiling 1x to
  4x to look for seams; displacement; normal scale; wireframe), **Light** (direction, sun height, intensity,
  environment, exposure; Shift + drag moves the light) and **Display** (which maps the material uses; preview
  resolution 256 to 2048 px).
- **Maps**: click one to see it larger, "2x2" to see it tiled. "Pipeline maps / Profile files" switches the
  thumbnails between the pipeline's maps and the files the active export profile will write. Input warnings show below.
- **Library**: your materials by category and the bundled examples, with thumbnails and a search field.
- **Log**: the export log and stage timings.

Previews update live. The resize, seamless and height-estimation stages are cached per image, so a normal or AO
change only redoes the derived maps. **Export** writes the maps and `<prefix>_params.json` to
`<library>/exports/<prefix>/`, or to the folder you choose.

The URL keeps the open image, the mode and the language across a reload. It also accepts these options, for links and
screenshots on the same machine:

```
?upload=<id>&preset=<name>&mode=simple|advanced&lang=pt|en&profile=unity_urp&m_relief_depth=1.4
&help=normal_strength&q=<search>&panel=mesh|light|display&mesh=sphere&tiling=2&az=150&el=30
&area=material|library|export&theme=dark|light|system&welcome=1&layout=default|classic|compare&show=export,library
```

## Quick start: command line

```powershell
# One image. -p takes a JSON path or a name in presets/. Outputs are named after the input.
pbrokkr-cli generate rock.jpg -p photo_rock -o out\rock --sheet

# Override any parameter (lists as comma-separated numbers); --kind and --size are shortcuts.
pbrokkr-cli generate foam.png -p foam_mat --set normal_convention=directx --set ao_radii=4,12,32 --size 512

# Every image of a folder or glob.
pbrokkr-cli batch "textures\*_Albedo.jpg" -p photo_rock -o out\batch

# The simple-mode controls from the command line: same result as the web app's simple mode.
pbrokkr-cli generate rock.jpg -p photo_rock --macro relief_depth=1.4 --macro crevices=0.8 --macro seamless=on

# Reproduce a run exactly.
pbrokkr-cli generate rock.jpg -p out\rock\rock_params.json -o out\rock_again
```

On macOS / Linux use `./pbrgen.sh` and forward slashes.

## Library, materials and layouts

The **library** is one folder: `Documents/PBrokkR` by default, changed in **File > Preferences** or with
`serve --library DIR`.

```
<library>/
  materials/<category>/<name>.json          a saved material (every parameter + a "$material" note)
  materials/<category>/<name>_source.png    a copy of its input image, so the folder is portable
  exports/<prefix>/                         default export folder
  layouts/<name>.json                       window layouts saved by name
  thumbnails/                               one PNG per material and per example
  .cache/                                   opened images, the automatic draft and export records
```

- **Save material** (`Ctrl+S`) asks for a name and a **category**: click a suggestion or type any name (a new name
  makes a new sub-folder). The thumbnail is rendered at that moment. "Another folder…" saves anywhere.
- A material file is a preset: `pbrokkr-cli generate -p <library>/materials/rock/cliff.json` works.
- The presets in `presets/` appear as read-only **Examples**; saving one puts a copy in your library.
- The app has its own file dialog (the same on every system), with thumbnails and a path field.

**Areas, themes and the welcome window.** The app has three areas, **Material**, **Library** and **Export** (title bar, or
keys `1` `2` `3`): the same material, each with its own panels. It opens with a welcome window (open an image, start
without one, continue, recover the draft), has a dark and a light theme, and keeps an automatic draft of unsaved work,
image included.

**Panels and layouts.** Drag a border and the neighbours give way, one after the other, down to a minimum size. Drag
a tab onto another tab bar to stack it, onto a side of a panel to split it, or onto the edge of the window to give it
that whole side. **View > Layout** has *Complete*, *Classic* (the arrangement before PBrokkR 1.0.0) and *Compare*, plus **Save
layout as…**, **Manage layouts…**, **Import layout…** and **Export layout…**: a layout is a small JSON file in
`<library>/layouts/`.

## Input kinds

Set with `input_kind` (`--kind` on the CLI, the kind cards in the app).

- **`height`**: a height map, bright = high. One channel is used (`input_channel`: `luma`, `average`, `r`, `g`, `b`, `a`).
  16-bit PNGs are read at full precision, grey and colour alike, and the height is saved as 16-bit by default
  (8 bits terrace smooth slopes; see [8-bit heights](#8-bit-heights)).
- **`photo`**: a photo or albedo. The height is estimated (`pbrgen/height_from_photo.py`): the lighting is removed as
  a ratio (log luminance minus its large-scale blur), the image is split into difference-of-Gaussian bands, and four
  weights (micro, fine, medium, large) mix them back; dark narrow features can be pushed down as cracks. This is the
  "dark is deep" heuristic with control over scale: right for rock, ground, bark, plaster; wrong where colour does
  not follow relief. `height_invert` flips it. Turn on `albedo_enabled` to also export the seamless colour.
- **`normal`**: a tangent-space normal map (image models draw these well). The height is integrated with
  Frankot-Chellappa in the Fourier domain, so it tiles by construction. Set `input_normal_convention` to how the
  map was made.
- **`procedural`**: no input; the height is generated (see [Procedural heights](#procedural-heights)).

### Procedural heights

`input_kind = procedural` (the "Gerar (procedural)" card in the app, `--kind procedural` or a `proc_*` preset on the
CLI, where INPUT may be left out: `pbrokkr-cli generate --kind procedural -p proc_bubbles --size 1024 -o out\foam`)
generates the height with `pbrgen/procedural/` (numpy only), then runs the usual pipeline, so normal, AO, tone,
slope and the engine profiles work unchanged. Every generator tiles by construction and is deterministic for
`proc_seed`; sizes are px at `reference_size` and the noise is drawn on a fixed 1024 grid, so the 512 px preview
shows the same pattern as a 2048 px export. `--size` / `resize` sets the resolution (1024 when 0).

| Generator | What | Parameters |
| --- | --- | --- |
| `bubbles` | packed bubbles or cells (the AWP `make_foam_bubbles.py` recipe): dart throwing on the torus, largest first, foam's inverse-cubic size density, pressed together, wobbling outlines | `proc_bubble_min_radius`, `_max_radius`, `_coverage`, `_overlap`, `_profile` (hemisphere, dome, flat) |
| `ropes` | oriented ropes / ridges (after `make_foam_rope_field.py`): band-limited anisotropic noise turned to a direction, optionally wandering | `proc_rope_direction`, `_jitter`, `_wavelength`, `_length`, `_sharpness` |
| `billows` | multi-scale soft billows: octaves of band-limited \|noise\| with persistence and lacunarity, tanh-shaped | `proc_billow_scale`, `_octaves`, `_persistence`, `_lacunarity`, `_softness` |

`proc_layers` mixes them: `"billows:add:1, ropes:multiply:0.35, bubbles:max:0.6"` (generator:mode:weight; modes
add, max, multiply; layer i uses seed `proc_seed + i`; all layers share the `proc_*` parameters). Empty runs
`proc_generator` alone. Presets: `proc_bubbles`, `proc_ropes`, `proc_billows`, `proc_foam_mix`.

**Making an input tile** (`seam_mode`, `pbrgen/seamless.py`), before anything else:

| Mode | What it does | Use when |
| --- | --- | --- |
| `periodic` | removes only the smooth component of the edge mismatch (Moisan); nothing is copied | **photos** (`photo_rock`, `photo_foam_topdown`): the height estimate smooths the slope kink |
| `periodic_blend` | `periodic`, then only the detail finer than `seam_detail_sigma` is blended in a narrow band (`seam_detail_width`) | **raw heights** that do not tile (the "Make tileable" macro on a height) |
| `offset_blend` | blends with a half-tile-offset copy, variance-preserving so the band keeps its contrast | hides any seam, but duplicates whole shapes in a wide band (ghost clumps) |
| `histogram_preserving` | the same blend, mapped back to exactly the source's values | the colour distribution must not change |
| `mirror` | 2x2 mirrored tile resized back | reference only (shows symmetry) |
| `none` | unchanged | the input already tiles |

`seam_target = height` applies the seam pass to the estimated height and leaves the colour as it is.
Leave every seam pass off for inputs that already tile.

How the modes were chosen (round 3, `tests/test_photo_height.py`, `scripts/validate_round3_photo.py`): the seam
ratio of the derived normal (about 1 when the seam is invisible) and the correlation of the height with itself
rolled by half a tile (a spike means duplicated content). On the rock photo, `offset_blend` gave 1.06 and +0.78,
`periodic` 0.95 and +0.17 (the photo's own +0.19 without a seam pass); on the foam photo `periodic` gave 1.07 and
-0.09. On a raw height `periodic` leaves a kink (about 1.25) that `periodic_blend` takes to about 1.1 with little
duplication. The "Make tileable" macro now picks `periodic` for photos, `periodic_blend` for heights and
`offset_blend` for normal maps.

**Photo lighting and range** (the foam lessons): `photo_flatten_mode = plane` or `poly2` divides out a fitted
light gradient before the seam pass, on top of the log-space de-lighting (`photo_delight_sigma`);
`height_bandpass_low_sigma` is a sharp spectral cut of low-frequency swirls (wavelengths above `2 pi sigma`);
`height_normalize = tanh` squashes the z-score with `tanh(z / height_soft_k)` and stretches min..max, so the order of
heights is kept and no flat plates appear (a percentile clip flattens 1 % of the area into plates).

**16-bit inputs.** Every 16-bit PNG keeps its 16 bits: grey (through Pillow), and RGB, RGBA and grey + alpha
(through `pbrgen/png16.py`, because Pillow reduces those to 8 bits on open). Interlaced 16-bit colour PNGs are the
exception: save them without interlacing.

### 8-bit heights

An 8-bit height has at most 256 levels. A gentle slope becomes flat terraces, and the normal, curvature, cavity and
roughness draw a contour line at every step once lit. When the height source of a `height` run has 256 levels or
fewer and one of those maps is written, the run warns: `warning: ...` on the CLI's stderr, a `warnings` list in the
API (`run_array(..., warnings=[])`, `/api/run`, `/api/export`) and a badge with an "Apply suggestion" button in the
app. The fix, best first: a 16-bit source; or `height_dequantize_blur`, a Gaussian blur of the raw height before the
height chain, with the suggested value (half a terrace, 1 to 4 source pixels, in pixels at `reference_size`). The
warning stays quiet once `height_dequantize_blur` or `height_blur` reaches half a pixel.

## Simple and advanced modes, macros

**Simple mode** shows eight plain controls, each with one sentence and the maps it affects. Each one moves several
real parameters, **relative to the preset**: at its neutral value it changes nothing. "See in advanced" opens the
advanced mode filtered to the parameters that control moves, marked "macro".

| Macro | Range | Neutral | Moves |
| --- | --- | --- | --- |
| `relief_depth` | 0 – 3 | 1 | normal strength (× value); AO, cavity and curvature strength (× (1 + value) / 2) |
| `detail_scale` | -1 (fine grain) – +1 (large forms) | 0 | AO / curvature / cavity radii; photo band weights (photo input) |
| `smooth` | 0 – 1 | 0 | height blur; micro band weight (photo input) |
| `ao_amount` | 0 – 2 | 1 | AO and cavity strength |
| `roughness` | -1 (shiny) – +1 (matte) | 0 | roughness min / max |
| `crevices` | 0 – 2 | 0 | photo crevice strength and cavity strength (photo input only) |
| `seamless` | on / off | the preset's | `seam_mode` |
| `invert` | on / off | off | `height_invert` |

`pbrokkr-cli macros` prints the exact list. The macros live in `pbrgen/macros.py` and are mirrored line for line in
`web/macros.js`; both use only `+ - * /` and `floor`, so Python and JavaScript give bit-identical values, and a
simple-mode result is reproducible with `pbrokkr-cli generate --macro`.

**Advanced mode** shows all 65 parameters in their groups. "?" opens the help of a parameter: what it does, the maps
it affects, the typical range, a tip and the default. The search box filters by name or description in either
language. Groups that do not apply to the input kind are hidden (Photo for a height map). Changed values are
highlighted; reset per parameter, per group or everything.

## CLI reference

```
pbrgen generate INPUT [-p PRESET] [-o OUT_DIR] [--set KEY=VALUE ...] [--macro NAME=VALUE ...]
                [--kind height|photo|normal|procedural] [--size N] [--profile PROFILE] [--pack [KIND]] [--sheet]
pbrgen batch GLOB_OR_DIR -p PRESET -o OUT_DIR [--set ...] [--macro ...] [--kind ...] [--size N] [--sheet]
pbrgen params [--json] [--lang en|pt]
pbrgen macros
pbrgen preset new NAME [--from PRESET] [--set KEY=VALUE ...] [--macro NAME=VALUE ...] [--force]
pbrgen serve [--port 8765] [--open] [--app] [--library DIR]
pbrgen mcp [--library DIR]
pbrgen manifest
pbrgen call FEATURE [--args JSON|@FILE] [--library DIR]
```

| Command | Does |
| --- | --- |
| `generate` | one input -> maps in `OUT_DIR` (default `out/<input name>`); `--sheet` adds a labelled contact sheet |
| `batch` | every image matching a glob or inside a folder, into one `OUT_DIR`; each input's file name becomes its prefix, so outputs never collide |
| `params` | every parameter with default, range, help, tip and affected maps; `--lang pt` for Portuguese, `--json` for tools |
| `macros` | macro names, ranges and neutral values |
| `preset new` | writes `presets/NAME.json` from defaults or `--from`, with `--set` / `--macro` applied; `--force` overwrites |
| `serve` | starts the web app; `--app` opens it in its own window, `--library` sets the library folder for the session |
| `mcp` | runs the MCP server on stdin / stdout for an AI agent (see [MCP server](#mcp-server-for-ai-agents)) |
| `manifest` | the Forge app contract: name, version and every feature (the MCP tools) with its arguments, as JSON |
| `call` | runs one feature (an MCP tool) with JSON arguments and prints its JSON result; other Forge apps use it |

- `PRESET` is a path to a JSON file or the name of one in `presets/` (`photo_rock` = `presets/photo_rock.json`).
- `--set KEY=VALUE`: any parameter; booleans as `true/false`, `on/off`, `yes/no` or `1/0`, lists as comma-separated
  numbers.
- `--kind` is a shortcut for `--set input_kind=...`, `--size` for `--set resize=...`, `--profile` for
  `--set export_profile=...` (`standalone`, `unity_urp`, `unity_hdrp`, `unreal`, `godot`; see
  [Engine export profiles](#engine-export-profiles)).
- `--pack [KIND]` also writes `<prefix>.pbrpack` (`generic` by default, `bark`, `leaf`, `ground`); see
  [Texture pack](#texture-pack-for-askrgarden).
- **Order**: defaults, then the preset, then `--set`, then `--macro`, then `--set` again. An explicit `--set` always
  wins over a macro, and the macros see the final input kind.
- **Exit codes**: 0 success, 1 a run failed, 2 bad usage (unknown key, bad value, missing input or preset).

## Presets

| Preset | For |
| --- | --- |
| `default` | a height map with the default settings |
| `photo_rock` | a photo or albedo of rock and ground: photo input, `periodic`, `tanh` range, albedo export, crevices, normal strength 8 |
| `photo_foam_topdown` | a top-down photo of churned foam: the AWP foam mat recipe (`make_foam_mat_height.py`): `periodic`, de-light 140 px, band weights 0 / 0.3 / 0.85 / 1.3 from 2.5 px, `tanh` range; correlation 0.993 with the AWP bake of the same photo |
| `foam_mat` | soft lumpy heights (made for the foam mat texture of Arcade Weather Physics): no seam pass (the input already tiles), `tanh` range, normal strength 6, wider AO and curvature radii |
| `foam_mat_seam` | `foam_mat` plus `seam_mode=periodic_blend`, for foam heights that do not tile yet |
| `from_normal` | integrate an OpenGL normal map into height |
| `synthetic_smooth` | broad smooth heights that need a strong normal (strength 40, AO radii 8 / 24 / 64) |
| `proc_bubbles`, `proc_ropes`, `proc_billows` | procedural foam bubbles, current ropes (20 deg, wandering), soft billows (no input) |
| `proc_foam_mix` | billows + ropes (multiply) + bubbles (max): a procedural foam mat |

A preset is a flat JSON object with any subset of the parameters; missing keys take the defaults, unknown keys are an
error. Save new ones with `pbrokkr-cli preset new` or "Save as preset" in the app.

## Parameters

102 parameters in 17 groups. `pbrokkr-cli params` (or `--lang pt`) prints them all with their help; the web app shows the
same text, from the same source.

| Group | Parameters |
| --- | --- |
| General | `reference_size`, `resize`, `output_prefix` |
| Input | `input_kind`, `input_channel`, `input_normal_convention`, `albedo_enabled` |
| Procedural | `proc_generator`, `proc_seed`, `proc_layers`, `proc_bubble_*` (5), `proc_rope_*` (5), `proc_billow_*` (5) |
| Seam | `seam_mode`, `seam_target`, `seam_blend_width`, `seam_mask_softness`, `seam_detail_sigma`, `seam_detail_width` |
| Photo | `photo_flatten_mode`, `photo_delight_sigma`, `photo_local_contrast_sigma`, `photo_local_contrast`, `photo_octaves`, `photo_base_sigma`, `photo_weight_micro`, `photo_weight_fine`, `photo_weight_medium`, `photo_weight_large`, `photo_crevice_strength`, `photo_crevice_radius` |
| Height | `height_invert`, `height_highpass`, `height_blur`, `height_dequantize_blur`, `height_bandpass_low_sigma`, `height_normalize`, `height_soft_k`, `height_low_percentile`, `height_high_percentile`, `height_levels_low`, `height_levels_high`, `height_contrast`, `height_gamma`, `height_bits`, `height_format` |
| Physical | `tile_size_m`, `height_range_m` |
| Normal | `normal_enabled`, `normal_strength`, `normal_convention`, `normal_method`, `normal_suffix_convention` |
| AO | `ao_enabled`, `ao_radii`, `ao_strength`, `ao_power` |
| Curvature | `curvature_enabled`, `curvature_radii`, `curvature_strength` |
| Cavity | `cavity_enabled`, `cavity_radius`, `cavity_strength` |
| Roughness | `roughness_enabled`, `roughness_min`, `roughness_max`, `roughness_cavity_weight`, `roughness_curvature_weight`, `roughness_height_weight`, `roughness_contrast`, `smoothness_enabled` |
| Tone | `tone_enabled`, `tone_height_weight`, `tone_band_weight`, `tone_grain_weight` |
| Slope | `slope_enabled`, `slope_scale`, `slope_pack_height` |
| Mask | `mask_enabled`, `mask_coverage`, `mask_softness` |
| Pack | `metallic`, `pack_enabled`, `pack_suffix`, `pack_channels`, `pack_r`, `pack_g`, `pack_b`, `pack_a` |
| Export | `export_profile` |

- Sizes in pixels (radii, blurs) and the normal strength are defined at `reference_size` (1024) pixels across and
  scale with the image. That is also why the 512 px preview looks like the full export (finer detail aside).
- `height_normalize = percentile` (the default) maps the 0.5 % and 99.5 % percentiles to black and white; `tanh`
  soft-clips the z-score instead (the photo and foam presets use it); `none` keeps a ready height byte for byte;
  `equalize` is histogram equalisation.
- `height_dequantize_blur` is a small Gaussian blur of the raw height before the height chain, for 8-bit heights
  (see [8-bit heights](#8-bit-heights)). `normal_suffix_convention` names the normal `_Normal_GL` / `_Normal_DX`.
- Pack channel sources: a map name (`ao`, `roughness`, `height`, `curvature`, `cavity`, `mask`, `metallic`...),
  `normal.x` / `.y` / `.z`, a constant such as `0.5`, or `1-<map>`.

The English doc of each parameter is in `pbrgen/params.py`; the Portuguese help, the tips in both languages and the
maps each affects are in `pbrgen/param_help.py`.

## New maps and physical scale

The lessons of the AWP foam mat, as maps (`pbrgen/derive.py`, `pbrgen/exr.py`):

- **Tone** (`tone_enabled`): brightness variation for the albedo (multiply it in), from the same source: the
  height's own shading (height minus a 40 px blur), the source's clump-scale variation (luminance minus a 24 px blur)
  and its fine grain (minus a 2 px blur), each tanh-normalised and mixed by `tone_height_weight`,
  `tone_band_weight`, `tone_grain_weight`. Band-limited: nothing larger than about 40 px, so no blotches. Linear.
  From the foam photo it correlates 0.996 with the tone of the AWP bake (`AWPFoamMatDetail` G).
- **Slope** (`slope_enabled`): the baked slope, R = dH/dx and G = dH/dv (v up), signed, 16-bit, encoded
  `0.5 + 0.5 * slope / slope_scale`. `slope_scale` 0 picks the largest slope rounded up to two figures; the value
  used, the decode formula and the units are in the manifest. A shader should read this instead of taking screen
  derivatives of a bilinear height (they draw facets and stair steps). `slope_pack_height` also writes a 16-bit RGBA
  file with the height in B and A.
- **Physical scale** (`tile_size_m`, `height_range_m`; "Tile size (m)" and "Max height (m)" in Simple mode): with
  both set, the normal strength is derived (`height_range_m / tile_size_m * reference_size`) and `normal_strength`
  is ignored, and slopes are in metres per metre. The same 5 cm of relief on a 1 m tile gives strength 51.2, on a
  4 m tile 12.8. The manifest records both values and the derived strength.
- **Two-channel pack** (`pack_channels = rg`): only R and G (B = 0, no alpha) for a BC5 texture, e.g.
  `pack_r = ao`, `pack_g = tone` (the AWP detail texture). The manifest says BC5.
- **EXR heights** (`height_format = exr_float` or `exr_half`): a one-channel (R) scanline OpenEXR with ZIP
  compression, written with numpy + zlib. Godot imports a 16-bit PNG as 8 bits; an EXR keeps the float. The `godot`
  profile always writes its height this way. Checked with ImageMagick (OpenEXR) reading the file back.

## Outputs and naming

A run writes PNGs named `<prefix>_<Suffix>.png` into the output folder:

| Map | File | Bits | Default |
| --- | --- | --- | --- |
| Height | `<prefix>_Height.png` | 16 (`height_bits`) | on |
| Normal | `<prefix>_Normal.png` | 8 RGB | on |
| Ambient occlusion | `<prefix>_AO.png` | 8 | on |
| Curvature (0.5 = flat) | `<prefix>_Curvature.png` | 8 | on |
| Cavity | `<prefix>_Cavity.png` | 8 | on |
| Roughness | `<prefix>_Roughness.png` | 8 | on |
| Smoothness (`1 - roughness`) | `<prefix>_Smoothness.png` | 8 | off |
| Threshold mask | `<prefix>_Mask.png` | 8 | off |
| Tone (albedo brightness variation) | `<prefix>_Tone.png` | 8 | off (`tone_enabled`) |
| Slope (dH/dx, dH/dv, signed) | `<prefix>_Slope.png` | 16 RGB | off (`slope_enabled`) |
| Slope + height | `<prefix>_SlopeHeight.png` | 16 RGBA | off (`slope_pack_height`) |
| Packed RGBA, or RG for BC5 (`pack_channels`) | `<prefix>_MaskMap.png` (`pack_suffix`) | 8 RGBA / RGB | on |
| Albedo (seamless colour) | `<prefix>_Albedo.png` | 8 RGB | photo input, `albedo_enabled` |

Plus:

- `<prefix>_manifest.json`: one row per file with the map, channels, bit depth, colour space (`sRGB` for the
  albedo, `linear` for every data map) and, for the normal, its convention and green direction. File names only, no
  time stamp: the CLI and the web export write the same bytes.
- `<prefix>_params.json`: the exact parameters used, a valid preset. Its first key, `"$output"`, notes the normal
  convention and the manifest's name; every preset reader skips `$` keys.
- With `--sheet`, `<prefix>_sheet.png`.

`output_prefix` empty or `Texture` uses the input file name. With `normal_suffix_convention` the normal is
`<prefix>_Normal_GL.png` or `<prefix>_Normal_DX.png`, so a folder shared by several engines says which green it has.

## Engine export profiles

`export_profile` (`--profile` on the CLI, "Engine / target" in the app's Export step) picks which files an export
writes. The pipeline is the same for every profile; only the export layer (`pbrgen/profiles.py`, the one source for
the CLI, the server and the UI) differs. `standalone` (the default) is the loose maps described above. The engine
profiles always write their whole set, whatever the per-map switches, `normal_convention`, `height_bits` and `pack_*`
say: the normal gets the engine's convention (pbrgen flips the green channel when it differs from
`normal_convention`), the height is 16-bit, and AO, roughness and metallic (`metallic`) are packed the engine's
way. The base colour is the seamless photo, so it is written for photo inputs only.

Every profile also writes `<prefix>_manifest.json` and `<prefix>_IMPORT_NOTES.md`: the exact import settings for
that engine (sRGB on/off, texture type, compression, material slot) and the material setup. The notes file carries
the prefix so a `batch` into one folder does not overwrite it.

**Unity 6 URP (Lit)** (`--profile unity_urp`), normal opengl:

| Map | File | Channels | Colour space | Bits | Import |
| --- | --- | --- | --- | --- | --- |
| base_color | `<name>_BaseMap.png` | RGB | sRGB | 8 | Default; sRGB on; High Quality (BC7) |
| normal | `<name>_Normal.png` | RGB | linear | 8 | Normal map; n/a (Normal map type); High Quality (BC5) |
| metallic_smoothness | `<name>_MetallicSmoothness.png` | R metallic, G 0, B 0, A 1-roughness | linear | 8 | Default; sRGB off; High Quality (BC7), Alpha Source = Input Texture Alpha |
| occlusion | `<name>_Occlusion.png` | gray (URP Lit reads G) | linear | 8 | Default; sRGB off; Normal Quality (BC1); not Single Channel (URP Lit reads G, which an R8 format leaves at 0) |
| height | `<name>_Height.png` | gray (URP Lit reads G) | linear | 16 | Default; sRGB off; None; keep an RGB(A) format (URP Lit's parallax reads G: R16 / Single Channel leave it at 0) |

**Unity 6 HDRP (Lit)** (`--profile unity_hdrp`), normal opengl:

| Map | File | Channels | Colour space | Bits | Import |
| --- | --- | --- | --- | --- | --- |
| base_color | `<name>_BaseColor.png` | RGB | sRGB | 8 | Default; sRGB on; High Quality (BC7) |
| normal | `<name>_Normal.png` | RGB | linear | 8 | Normal map; n/a (Normal map type); High Quality (BC5) |
| mask_map | `<name>_MaskMap.png` | R metallic, G ao, B 1, A 1-roughness | linear | 8 | Default; sRGB off; High Quality (BC7) |
| height | `<name>_Height.png` | gray | linear | 16 | Default; sRGB off; None, Format R16 (keeps the 16 bits) |

**Unreal Engine 5** (`--profile unreal`), normal directx:

| Map | File | Channels | Colour space | Bits | Import |
| --- | --- | --- | --- | --- | --- |
| base_color | `T_<name>_BC.png` | RGB | sRGB | 8 | Texture (Compression Default); sRGB on; Default (DXT1/5, BC1/3) or BC7 |
| normal | `T_<name>_N.png` | RGB | linear | 8 | Normal map; sRGB off; Normalmap (BC5); Flip Green Channel off (the file is already DirectX) |
| orm | `T_<name>_ORM.png` | R ao, G roughness, B metallic | linear | 8 | Texture (Compression Masks); sRGB off; Masks (no sRGB) |
| height | `T_<name>_H.png` | gray | linear | 16 | Texture (Compression Grayscale); sRGB off; Grayscale (G8/16: a 16-bit source stays G16); or HDR / Single Float for full range |

**Godot 4 (ORMMaterial3D)** (`--profile godot`), normal opengl:

| Map | File | Channels | Colour space | Bits | Import |
| --- | --- | --- | --- | --- | --- |
| base_color | `<name>_albedo.png` | RGB | sRGB | 8 | Texture2D; by usage (the albedo slot reads sRGB); VRAM Compressed |
| normal | `<name>_normal.png` | RGB | linear | 8 | Texture2D, Normal Map = Enable; by usage (linear); VRAM Compressed (RGTC / BC5 for normal maps) |
| orm | `<name>_orm.png` | R ao, G roughness, B metallic | linear | 8 | Texture2D; by usage (linear); VRAM Compressed |
| height | `<name>_height.exr` | R (one-channel EXR) | linear | 32 | Texture2D; by usage (linear); Lossless (no VRAM compression for heights); 32-bit float OpenEXR |

Engine notes:

- **Unity URP**: URP Lit reads the occlusion from G and the parallax height from G, so keep both in an RGB(A)
  format (Default texture type, not Single Channel / R16, which leave G at 0). The 16-bit height keeps full
  precision for terrain, tessellation or a custom shader reading `.r` from Format R16.
- **Unreal**: `T_` is added to the name unless it already starts with it. Whether the Grayscale compression keeps
  G16 for a 16-bit source is pbrgen's best knowledge of UE5: check the Format after import.
- **Godot 4** reads white as high (`heightmap_flip_texture` off; on turns a Godot 3 depth map around), and its PNG
  importer converts 16-bit PNGs to 8 bits per channel, so the Godot profile writes the height as a 32-bit float
  OpenEXR (channel R), which it imports at full precision.

## Texture pack for AskrGarden

`texpack_enabled` (the "Texture pack" block of the Export panel, or `--pack [KIND]`) also writes
`<prefix>.pbrpack`: one zip with the manifest, the PNG maps and a small `pbrpack.json`. AskrGarden (the tree
generator, sibling project) imports it into a PBR Material node in one step.

```powershell
pbrokkr-cli generate --kind procedural -p proc_ropes --pack bark -o out\bark
```

| Parameter | Meaning |
| --- | --- |
| `texpack_enabled` | write the pack |
| `texpack_kind` | `generic`, `bark`, `leaf` (cut-out, two-sided), `ground`: the importer's material defaults |
| `texpack_name` | material and folder name; empty = the output prefix |
| `texpack_alpha_mode`, `texpack_alpha_cutoff`, `texpack_double_sided` | override what the kind says |
| `texpack_atlas` | leaf atlas regions: `u0, v0, u1, v1` rectangles separated by `;` |
| `texpack_translucency` | light through the material (leaves), 0..1 |

The writer is deterministic (same parameters, same bytes) and a pack holds PNGs only: not with the Godot profile or
an EXR height. Format: [`knowledge/product/texture-pack.md`](knowledge/product/texture-pack.md).

AskrGarden can also run PBrokkR itself (**Make with PBrokkR…**). Every PBrokkR run leaves
`%APPDATA%/SIMSDEV Forge/apps/pbrokkr.json` saying where it is, so AskrGarden finds the installed program (or a
checkout) without a setting; in its Preferences you may also pick either folder by hand. Details:
[`knowledge/product/forge-apps.md`](knowledge/product/forge-apps.md).

## Using the maps in Unity

- **Shortcut**: `--profile unity_urp` or `--profile unity_hdrp` writes the Lit set with its import notes (see
  [Engine export profiles](#engine-export-profiles)). The notes below are for the standalone maps.
- **Normals: OpenGL, not DirectX.** Unity, Blender and three.js use the OpenGL convention: green points up the
  texture (+Y). This is the default (`normal_convention = opengl`). Use `directx` only for engines that expect green
  down (Unreal, 3ds Max). Importing a DirectX map into Unity inverts the relief: bumps look carved in. Import
  `_Normal.png` with Texture Type = Normal map.
- **Mask map**: the default pack is the HDRP / URP Lit mask map layout: R metallic (`metallic`, 0 by default),
  G ambient occlusion, B detail mask (1), A smoothness (`1-roughness`). Import `_MaskMap.png` with sRGB off.
- **Heights are 16-bit.** Import `_Height.png` with sRGB off; for parallax or displacement keep it uncompressed or
  use a high-precision format (8 bits terrace smooth slopes).
- Data maps (AO, curvature, cavity, roughness, mask) are linear: sRGB off. The albedo is sRGB.

## MCP server for AI agents

`pbrokkr-cli mcp` is a [Model Context Protocol](https://modelcontextprotocol.io/) server over stdio (standard library
only). It gives an agent twelve tools, each documented in its own description: `generate`, `batch`, `preview`
(returns a picture, writes nothing), `list_params`, `describe_param`, `list_presets`, `get_preset`, `list_macros`,
`list_profiles`, `get_library`, `list_materials`, `save_material`. `generate` writes the same bytes as the command
line.

What every agent needs (replace the folder with yours):

```json
{
  "mcpServers": {
    "pbrokkr": {
      "command": "C:\\Tools\\PBRGenerator\\.venv\\Scripts\\python.exe",
      "args": ["-m", "pbrgen", "mcp"],
      "env": { "PYTHONPATH": "C:\\Tools\\PBRGenerator" }
    }
  }
}
```

```powershell
claude mcp add pbrokkr --env PYTHONPATH=C:\Tools\PBRGenerator -- C:\Tools\PBRGenerator\.venv\Scripts\python.exe -m pbrgen mcp
```

Step-by-step pages for Claude Code and Claude Desktop, Codex, OpenCode, Cursor and Grok Build, Antigravity and any
stdio client, plus the tool reference: [`docs/site/mcp/`](docs/site/mcp/index.md).

## Documentation site

[`docs/site/`](docs/site/) is an Astro Starlight site, in English and Brazilian Portuguese, that explains every feature
with screenshots and side-by-side comparisons: guide, input kinds, maps, simple and advanced modes, export, engine
profiles, texture pack, CLI, parameters, Python API and MCP.

```powershell
cd docs\site
$env:npm_config_cache = "$PWD\..\..\.cache\npm"
npm install                 # once; about 100 MB in docs/site/node_modules, nothing global
npm run docs:dev            # live preview on http://localhost:4321
npm run docs:build          # static site in docs/site/dist
```

The parameter, CLI and MCP tool references are generated from the code
(`.venv\Scripts\python scripts\docs_reference.py`); the comparison images by `scripts\docs_images.py`.

## Python API

```python
from pbrgen import params, pipeline

p = params.load_json("presets/photo_rock.json")        # or params.Params(input_kind="photo", ...)
maps = pipeline.run(p, "rock.jpg")                     # {name: float32 array in [0, 1]}
pipeline.write_outputs(maps, "out/rock", p)            # same files as `pbrokkr-cli generate`
params.save_json(p, "out/rock/rock_params.json")

# In memory: run_array takes an (H, W) or (H, W, C) float array; a cache dict reuses the slow stages.
from pbrgen import io
image = io.load_image("rock.jpg")
cache = {}
maps = pipeline.run_array(p, image, cache=cache)

# Simple-mode macros on a parameter dict
from pbrgen import macros
d = macros.apply_macros(p.to_dict(), {"relief_depth": 1.5, "seamless": True})
```

## Architecture

```
pbrgen/
  io.py                load / save (float32 in [0, 1]; 8- and 16-bit PNG)
  filters.py           wrap-around FFT blurs, high-pass, levels, normalise, equalise
  seamless.py          offset_blend, histogram_preserving, periodic, mirror
  height_from_photo.py photo -> height; normal -> height (Frankot-Chellappa)
  derive.py            height -> normal, AO, curvature, cavity, roughness, mask, channel packing
  pipeline.py          run_array / run / write_outputs / export, per-image stage cache
  profiles.py          engine export profiles: files, packing, normal convention, import notes
  manifest.py          <prefix>_manifest.json, "$output" notes of <prefix>_params.json
  png16.py             16-bit colour PNG reader / 16-bit PNG writer
  exr.py               one-channel OpenEXR writer / reader
  procedural/          procedural heights: bubbles, ropes, billows, layers
  diagnostics.py       input warnings (8-bit heights)
  params.py            parameter schema (one flat dataclass), groups, ranges, validation, describe()
  param_help.py        Portuguese help, tips in both languages, affected maps
  macros.py            simple-mode macros (mirrored by web/macros.js)
  cli.py               command line
  library.py           user library: materials, categories, layouts, settings
  thumbnail.py         material thumbnails
  pack.py              .pbrpack texture packs (AskrGarden)
  mcp_server.py        MCP server over stdio (pbrokkr-cli mcp)
  server.py            local JSON API (stdlib http.server, 127.0.0.1) + static files, window presence
  desktop.py           entry points of the pbrokkr (app window) and pbrokkr-cli programs
  feedback.py          Help > Leave feedback: relays the form to the author's feedback API
  sheet.py, synthetic.py  contact sheets, synthetic test heights
presets/               JSON presets
packaging/             PyInstaller spec, entry scripts, Windows installer (pbrokkr.iss), add-to-PATH scripts
.github/workflows/     release.yml: the manual release (version, build, tag, GitHub release)
web/                   index.html, app.js, advanced.js, viewer.js, macros.js, i18n.js, style.css, vendor/three/,
                       shell.js, dock.js, layout.js, dialogs.js, library.js, workspace.js, look.js, toast.js,
                       welcome.js, preferences.js, api.js (the desktop shell)
docs/site/             Astro Starlight user documentation (en + pt-BR)
tests/                 pytest suites, macro fixture, Node parity check
scripts/               UI smoke test, screenshots, validation sheets
knowledge/             agent and product docs, change records, roadmap
```

Pipeline: resize (centre square crop) -> seamless (source or height) -> height estimate (photo / normal) -> height
chain (invert, high-pass, blur, normalise, levels, contrast, gamma) -> derived maps -> pack -> albedo. The CLI, the
web preview, the web export and the Python API all call this one pipeline; the front ends never compute maps
themselves.

Web API (all local):

| Route | Does |
| --- | --- |
| `GET /api/params` | schema and help of every parameter |
| `GET /api/profiles` | export profiles: pt / en labels and summaries, fixed normal convention, files |
| `GET /api/presets`, `GET /api/presets/<name>` | list / read presets |
| `POST /api/upload` | raw image bytes + `X-Filename` -> id, size, channels, guessed kind |
| `GET /api/uploads/<id>` | info of an earlier upload (found again after a server restart) |
| `POST /api/run` | preview maps as PNG data URLs, timings, seam metrics, input warnings, planned file names |
| `POST /api/export` | full resolution into the chosen folder, default `<library>/exports/<prefix>/` (maps, manifest, import notes, params, optional pack), warnings |
| `POST /api/export/status` | whether the last export still matches the parameters (the export button's state) |
| `/api/draft`, `/api/apps` | the automatic draft of unsaved work; the other Forge apps found or linked |
| `/api/settings`, `/api/library`, `/api/materials/save`, `/api/materials/open`, `/api/thumb`, `/api/browse`, `/api/open-image`, `/api/reveal`, `/api/layouts*` | library, materials, thumbnails, file dialog, layouts: [`knowledge/product/library.md`](knowledge/product/library.md) |

More detail: [`knowledge/product/architecture.md`](knowledge/product/architecture.md) and
[`knowledge/product/pipeline-and-maps.md`](knowledge/product/pipeline-and-maps.md).

## Testing

```powershell
.venv\Scripts\python -m pytest -q tests          # core, seamless, photo, CLI, server, macro parity, help
.venv\Scripts\python scripts\ui_smoke.py         # drives the web app in headless Edge or Chrome over CDP
.venv\Scripts\python scripts\app_screenshots.py  # refreshes the UI screenshots
```

- Browser scripts run **one at a time** (they share a lock file and kill their browser's process tree when done).
- `tests/test_server.py` checks that a web export and `pbrokkr-cli generate` write the same bytes; `tests/test_mcp.py`
  does the same for the MCP `generate` tool; `tests/test_pack.py` for the texture pack; `tests/test_library.py`,
  `tests/test_layout_js.py` and `tests/test_docs.py` cover the library, the dock layout and the documentation site;
  `tests/test_feedback.py` the feedback relay (against a fake API) and the window presence; `tests/test_release.py`
  the release version rule and CHANGELOG rewrite.
- `tests/test_macros.py` checks `pbrgen/macros.py` against `tests/fixtures/macro_cases.json`, and `web/macros.js`
  through Node when Node is installed (`tests/js/check_macros.mjs`). Rebuild the fixture with
  `scripts/make_macro_fixture.py` after changing a macro. It also checks that every parameter has help in both
  languages.
- The UI smoke test checks the first preview; `macros.js` in the browser against the Python fixture; two simple-mode
  controls firing a run and changing the viewport or the roughness map; "see in advanced"; the search; a help
  popover; an advanced slider; the mesh switch; Shift + drag light; the save dialog (category, thumbnail); export into
  the library and the button going disabled; the texture pack; the menu, the palette and the layouts (a border
  dragged with the mouse, a tab docked on an edge, a layout saved by name); the areas, the light theme and Preferences;
  no horizontal scroll at 1280 px; the language switch; the draft and the welcome window (30 checks).
- `scripts/validate_step1.py`, `validate_step2.py`, `foam_compare.py` and `foam_variants.py` rebuild comparison
  sheets in `out/`. They and the UI scripts read sample textures from the Driver2Driving project: by default a
  sibling checkout at `../Driver2Driving/Driver2Driving`, or the folder in `PBRGEN_D2D_ROOT`. The pytest suite needs
  no external files.

## Known limitations

Each one is a roadmap item in [`knowledge/roadmap/pending/`](knowledge/roadmap/README.md).

- The height of a photo is an estimate. It reads brightness as height, so painted patterns, dark bumps or strong
  shadows give wrong relief. Check it in the viewport, and use a real height or a normal map when you have one.
- The input-kind guess is a simple colour test (grey, blue-violet around (0.5, 0.5, 1), else photo). A tinted height
  map or a very flat photo can be guessed wrong: the card is one click away.
- Opened images stay in `<library>/.cache/session/` and nothing prunes that folder yet
  ([`persistent-uploads`](knowledge/roadmap/recheck-in-future/persistent-uploads/README.md)).
- One run at a time: a 2048 px export blocks the preview for about 5 s.
- Preview and `resize` centre-crop to a square: rectangular inputs lose their sides.
- Normal, packed and albedo PNGs are 8-bit; only the height (PNG16 or EXR) and the slope maps (16-bit RGB / RGBA)
  have more precision. A `color_bits` option for the others is a roadmap item.
- AO is a height-difference estimate, not ray-traced, and roughness is a simple mix of cavity and curvature: good
  starting points, not measured values.
- The UI smoke test drives the main controls, not every one of them.
- Procedural layers share one parameter set per generator: two bubble layers with different radii are not
  possible yet.
- PBrokkR is not published on the web; `web-publication` holds the design notes.
- `pbrokkr-cli generate` reports no progress while it runs and cannot be cancelled cleanly (`cli-progress-and-cancel`).

Delivered in PBrokkR 1.0.0 with named leftovers (see `knowledge/roadmap/recheck-in-future/`): the desktop shell and library
(some dialogs not yet seen in a browser), the MCP server (not yet tried inside each agent), the texture pack (not yet
imported in AskrGarden's editor), the documentation site (not published) and the desktop programs (unsigned, the
Linux and macOS builds not yet opened on a desktop, no auto-update).

## For contributors and agents

Read [`AGENTS.md`](AGENTS.md) first: it explains the rules (height is the master map, one pipeline with byte parity,
the Python / JavaScript macro mirror, one source of parameter help, English code with a pt-BR + English UI, nothing
installed outside the repo) and the knowledge system in [`knowledge/`](knowledge/README.md). History is in
[`CHANGELOG.md`](CHANGELOG.md).

See [contribution guidelines](CONTRIBUTING.md) and [private security reporting](SECURITY.md).

## License

Copyright © Lucas Sims. Licensed under [GNU GPL version 3 only](LICENSE).

Third-party code: three.js r170 and its `OrbitControls` / `RoomEnvironment` addons are vendored in
`web/vendor/three/` under the MIT License (see [`web/vendor/three/LICENSE`](web/vendor/three/LICENSE)).
