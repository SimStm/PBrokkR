# Changelog

All notable changes to **PBrokkR (PBRGenerator, `pbrgen`)** are documented here (English, macro view, newest first).

Deep detail lives in OKF bundles under `knowledge/changes/<yyyy-MM-dd>/<feature-or-fix-name>/`. Format inspired by [Keep a Changelog](https://keepachangelog.com/).

## [Unreleased]

Nothing yet.

## [1.2.0] - 2026-12-27

### Added

- Three areas (**Material**, **Library**, **Export**; keys `1` `2` `3`), each with its own panels. ([forge-look-welcome-areas](knowledge/changes/2026-12-22/forge-look-welcome-areas/README.md))
- A light theme, a compact density, and notices for what was saved or exported. ([forge-look-welcome-areas](knowledge/changes/2026-12-22/forge-look-welcome-areas/README.md))
- A welcome window: open an image, start without one, continue the last material, recover the draft. ([forge-look-welcome-areas](knowledge/changes/2026-12-22/forge-look-welcome-areas/README.md))
- An automatic draft of unsaved work, image included, and an "unsaved" mark in the title bar. ([forge-look-welcome-areas](knowledge/changes/2026-12-22/forge-look-welcome-areas/README.md))
- Preferences in tabs, with the other Forge apps found on the computer. ([forge-look-welcome-areas](knowledge/changes/2026-12-22/forge-look-welcome-areas/README.md))
- YmirLand is found on the computer like the other Forge apps, installed or from source. ([ymirland](knowledge/changes/2026-12-20/ymirland/README.md))
- Documentation for the areas, the welcome window, the draft, the themes and Preferences, in English and Portuguese. ([docs-new-interface](knowledge/changes/2026-12-27/docs-new-interface/README.md))

### Changed

- The documentation is easier to scan: every page starts with a highlighted TL;DR, guides end with troubleshooting, and each group of parameters has its own page. ([docs-tldr-and-parameter-pages](knowledge/changes/2026-12-27/docs-tldr-and-parameter-pages/README.md))
- Release notes and the CHANGELOG are easier to read: no line breaks inside a paragraph, and no internal links in the releases. ([changelog-one-line](knowledge/changes/2026-12-25/changelog-one-line/README.md))
- The look follows the other Forge apps: same sizes, rounded panels, sentence-case titles. ([forge-look-welcome-areas](knowledge/changes/2026-12-22/forge-look-welcome-areas/README.md))
- The built-in layout "Default" is now called "Complete". ([forge-look-welcome-areas](knowledge/changes/2026-12-22/forge-look-welcome-areas/README.md))

### Fixed

- An image that was only opened is found again after the app restarts. ([forge-look-welcome-areas](knowledge/changes/2026-12-22/forge-look-welcome-areas/README.md))
- The documentation said the wrong thing about where input warnings show, how a library card opens and what a reload keeps. ([docs-new-interface](knowledge/changes/2026-12-27/docs-new-interface/README.md))

## [1.1.1] - 2026-12-21

### Added

- The Forge app contract: `pbrokkr-cli manifest` (name, version and every feature with its input schema) and `pbrokkr-cli call <feature> --args JSON` (one MCP tool, JSON in and out), so other Forge apps run PBrokkR the same way whether it is installed or a source checkout. ([forge-app-contract](knowledge/changes/2026-12-20/forge-app-contract/README.md))
- Every run writes `%APPDATA%/SIMSDEV Forge/apps/pbrokkr.json` (macOS: `~/Library/Application Support/SIMSDEV Forge/apps`), so AskrGarden finds the installed PBrokkR by itself. ([forge-app-contract](knowledge/changes/2026-12-20/forge-app-contract/README.md))
- Docs page **Working with other Forge apps** (en + pt-BR). ([forge-app-contract](knowledge/changes/2026-12-20/forge-app-contract/README.md))

## [1.1.0] - 2026-12-20

- Prepare public documentation, GPLv3 distribution and contribution checks. ([open-source-preparation](knowledge/changes/2026-12-19/open-source-preparation/README.md))
- The release workflow pushes its version commit with a dedicated deploy key, so `main` can require reviewed pull requests.

## [1.0.2] - 2026-12-04

A Windows installer and a macOS disk image next to the zips, and the CLI on the PATH the same way as AskrGarden.

### Added

- Windows installer `pbrokkr-<version>-windows-x64-setup.exe` (Inno Setup, `packaging/pbrokkr.iss`): per user, no administrator, Start menu, optional desktop icon, "Add pbrokkr-cli to the PATH" ticked by default, uninstaller that takes it off the PATH again. ([desktop-release-and-feedback](knowledge/changes/2026-12-04/desktop-release-and-feedback/README.md))
- macOS disk image `pbrokkr-<version>-macos-arm64.dmg`: `PBrokkR.app` to drag to Applications and *Add pbrokkr-cli to PATH.command*. ([desktop-release-and-feedback](knowledge/changes/2026-12-04/desktop-release-and-feedback/README.md))

### Changed

- The add-to-PATH scripts are AskrGarden's: `add-to-path.cmd` (`/remove` undoes it) on Windows and `add-to-path.sh` (`--remove`) on macOS / Linux, which adds one line to the shell start-up file instead of launchers in `~/.local/bin`. `remove-from-path.cmd` and `add-to-path.ps1` are gone. ([desktop-release-and-feedback](knowledge/changes/2026-12-04/desktop-release-and-feedback/README.md))

## [1.0.1] - 2026-12-04

The app's shell now looks like AskrGarden's, PBrokkR has its own logo, the release zip carries a user-only README and scripts that put `pbrokkr-cli` on the PATH.

### Added

- The PBrokkR logo (anvil emblem and runic wordmark) in the top bar, the About dialog, the favicon, the program icons (`pbrokkr.exe` / `pbrokkr-cli.exe`, macOS `.icns`), the README and the docs site; `docs/brand/source/` holds the originals and `scripts/make_brand_assets.py` makes every size. ([desktop-release-and-feedback](knowledge/changes/2026-12-04/desktop-release-and-feedback/README.md))
- `add-to-path.cmd` / `remove-from-path.cmd` (Windows, user PATH, no administrator) and `add-to-path.sh` (macOS / Linux, launchers in `~/.local/bin`) in the release zips, so `pbrokkr-cli` works in any terminal. ([desktop-release-and-feedback](knowledge/changes/2026-12-04/desktop-release-and-feedback/README.md))

### Changed

- Top bar like AskrGarden's: 48 px, a larger brand, icon buttons for open image / open material / save, the open file centred, a "Command palette" field, one EN / PT button and an Export button with an icon. "Copy CLI" moved to the File menu. ([desktop-release-and-feedback](knowledge/changes/2026-12-04/desktop-release-and-feedback/README.md))
- Menus with icons and key caps, in AskrGarden's order: View has "Reset to the default layout" and one language toggle; Help has the palette, shortcuts (`F1`), "Leave your feedback…" and About. ([desktop-release-and-feedback](knowledge/changes/2026-12-04/desktop-release-and-feedback/README.md))
- Preferences: Files (library folder with Change, Use the default, Open folder, applied at once) and General (language, adjustment mode, reset layout); About: name and slogan, the name's origin, creator with links and the Sims.dev logo, version and library. ([desktop-release-and-feedback](knowledge/changes/2026-12-04/desktop-release-and-feedback/README.md))
- The release zip's `README.md` is `packaging/README.md` (how to use the programs), not the repository README. ([desktop-release-and-feedback](knowledge/changes/2026-12-04/desktop-release-and-feedback/README.md))

### Fixed

- The feedback dialog no longer scrolls sideways, and its line naming the API host is gone. ([desktop-release-and-feedback](knowledge/changes/2026-12-04/desktop-release-and-feedback/README.md))
- A procedural preset opened from the URL showed "no image loaded" in the title bar. ([desktop-release-and-feedback](knowledge/changes/2026-12-04/desktop-release-and-feedback/README.md))

## [1.0.0] - 2026-12-04

The product is now called **PBrokkR** (the package and the command stay `pbrgen`), and its version numbers start again at 1.0.0. The entries below this one are the versions of PBRGenerator (`pbrgen`) before the rename. The AskrGarden improvements arrive: a desktop-like shell, a user library, a texture pack; plus an MCP server and a documentation site.

### Added

- **Desktop programs**: `pbrokkr` (double-click: server + app window, one instance, stops when the window closes) and `pbrokkr-cli` (the command line under its release name), built with PyInstaller (`packaging/pbrokkr.spec`) for Windows, Linux and macOS. Source launchers `pbrokkr.cmd` / `.sh` and `pbrokkr-cli.cmd` / `.sh`; `serve --exit-when-closed`; window heartbeat (`POST /api/heartbeat`, `/api/bye`). ([desktop-release-and-feedback](knowledge/changes/2026-12-04/desktop-release-and-feedback/README.md))
- **Release workflow** (`.github/workflows/release.yml`), started by hand with patch / minor / major: writes the version into the app, tests, builds and smoke-tests on three systems, then tags `vX.Y.Z` and publishes a GitHub release with one zip per system and SHA-256 sums. `scripts/release.py` (next, apply, notes). ([desktop-release-and-feedback](knowledge/changes/2026-12-04/desktop-release-and-feedback/README.md))
- **Feedback**: Help > Leave your feedback (`Ajuda > Deixe seu Feedback`): name, e-mail, kind, 1-5 stars, comments and optional liked / disliked; relayed by the local server to the author's feedback API (`POST /api/feedback`) with an idempotency key. The only network request of the app, and only on Send. ([desktop-release-and-feedback](knowledge/changes/2026-12-04/desktop-release-and-feedback/README.md))
- Tests `test_feedback.py`, `test_release.py`; a feedback check in the UI smoke test (25 checks). ([desktop-release-and-feedback](knowledge/changes/2026-12-04/desktop-release-and-feedback/README.md))
- **Desktop-like shell**: menu bar (File, Edit, View, Help), command palette (`Ctrl+K`), keyboard shortcuts, panels that dock, stack as tabs, maximise and close; a dragged border pushes its neighbours in cascade; a tab dropped on a window edge takes that whole side. Built-in layouts Default, Classic (the previous arrangement) and Compare; your own layouts saved by name as JSON in the library, with import and export. `serve --app` opens its own window. ([pbrokkr-desktop-shell-library-mcp-docs](knowledge/changes/2026-12-04/pbrokkr-desktop-shell-library-mcp-docs/README.md))
- **Library**: a folder you choose (default `<Documents>/PBrokkR`, `serve --library DIR`, Preferences) holding materials by category, exports, layouts, thumbnails and a cache. Save dialog with category suggestions and free typing; own file dialog with thumbnails; thumbnails rendered at save time; bundled presets as read-only examples; a Library panel. ([pbrokkr-desktop-shell-library-mcp-docs](knowledge/changes/2026-12-04/pbrokkr-desktop-shell-library-mcp-docs/README.md))
- **Texture pack**: `<prefix>.pbrpack` for AskrGarden (`texpack_*` parameters, `pbrgen generate --pack [KIND]`, a block in the Export panel); deterministic, same bytes from every front end. ([pbrokkr-desktop-shell-library-mcp-docs](knowledge/changes/2026-12-04/pbrokkr-desktop-shell-library-mcp-docs/README.md))
- **MCP server**: `pbrgen mcp [--library DIR]`, stdio, standard library only, twelve documented tools (`generate`, `batch`, `preview`, `list_params`, `describe_param`, `list_presets`, `get_preset`, `list_macros`, `list_profiles`, `get_library`, `list_materials`, `save_material`). ([pbrokkr-desktop-shell-library-mcp-docs](knowledge/changes/2026-12-04/pbrokkr-desktop-shell-library-mcp-docs/README.md))
- **Documentation site** in `docs/site/` (VitePress, English and Brazilian Portuguese): guide, inputs, maps, simple and advanced modes, export, profiles, texture pack, Python API, MCP setup per agent; parameter, CLI and MCP tool references generated by `scripts/docs_reference.py`; comparison images by `scripts/docs_images.py`. ([pbrokkr-desktop-shell-library-mcp-docs](knowledge/changes/2026-12-04/pbrokkr-desktop-shell-library-mcp-docs/README.md))
- Export freshness: the export button is disabled while the files on disk match the screen (`POST /api/export/status`). ([pbrokkr-desktop-shell-library-mcp-docs](knowledge/changes/2026-12-04/pbrokkr-desktop-shell-library-mcp-docs/README.md))
- URL options `layout`, `show`, `cmd`; README screenshots of the save dialog, the palette and two layouts. ([pbrokkr-desktop-shell-library-mcp-docs](knowledge/changes/2026-12-04/pbrokkr-desktop-shell-library-mcp-docs/README.md))
- Tests: `test_pack.py`, `test_library.py`, `test_mcp.py`, `test_layout_js.py`, `test_docs.py`, `test_askrgarden_contract.py`; the UI smoke test has 24 checks. Rule `knowledge/rules/browser-tests.md`. ([pbrokkr-desktop-shell-library-mcp-docs](knowledge/changes/2026-12-04/pbrokkr-desktop-shell-library-mcp-docs/README.md))
- Roadmap: `web-publication` (pending); `mcp-server`, `desktop-shell-and-library`, `docs-site` and `texture-pack-export` (recheck-in-future). ([pbrokkr-desktop-shell-library-mcp-docs](knowledge/changes/2026-12-04/pbrokkr-desktop-shell-library-mcp-docs/README.md))

### Changed

- Commands are written `pbrokkr-cli ...` in the docs, the README, "Copy CLI", `--help` and the MCP tool texts; `pbrgen.cmd` / `pbrgen.sh` / `python -m pbrgen` still work. `--version` prints `PBrokkR <version>`. ([pbrokkr-desktop-shell-library-mcp-docs](knowledge/changes/2026-12-04/pbrokkr-desktop-shell-library-mcp-docs/README.md))
- Roadmap `desktop-app` moved to recheck-in-future (signing, macOS bundle, desktop checks on Linux / macOS left). ([pbrokkr-desktop-shell-library-mcp-docs](knowledge/changes/2026-12-04/pbrokkr-desktop-shell-library-mcp-docs/README.md))
- The app saves **materials** to the library instead of presets to `presets/`; web exports default to `<library>/exports/<prefix>/`; session uploads live in `<library>/.cache/session/`. ([pbrokkr-desktop-shell-library-mcp-docs](knowledge/changes/2026-12-04/pbrokkr-desktop-shell-library-mcp-docs/README.md))
- Toolbars and forms reflow by the width of their panel (container queries), so nothing overlaps in a narrow panel. ([pbrokkr-desktop-shell-library-mcp-docs](knowledge/changes/2026-12-04/pbrokkr-desktop-shell-library-mcp-docs/README.md))
- The browser scripts (`ui_smoke.py`, `app_screenshots.py`) run one at a time behind a lock file and kill their browser's whole process tree. ([pbrokkr-desktop-shell-library-mcp-docs](knowledge/changes/2026-12-04/pbrokkr-desktop-shell-library-mcp-docs/README.md))

### Removed

- `POST /api/presets/<name>` and the "save as preset" control of the Export step (`pbrgen preset new` remains). ([pbrokkr-desktop-shell-library-mcp-docs](knowledge/changes/2026-12-04/pbrokkr-desktop-shell-library-mcp-docs/README.md))

## [2.0.0] - 2026-12-01

Round 3 for Driver2Driving: precision, engine profiles, the AWP foam lessons, new maps and procedural heights. Breaking for users of the old defaults only where noted: `photo_rock` now uses `periodic` + `tanh`, the Godot profile writes its height as EXR, and the seamless macro picks the mode per input kind.

### Added

- Thumbnails switch between the pipeline's maps and the active profile's files ("Mapas do pipeline / Arquivos do perfil", `profile_files` in `/api/run`); README screenshots of the procedural card and the Export step with an engine profile; `scripts/app_screenshots.py --docs`; UI smoke covers the profile toggle and the procedural card (18 checks); `?profile=` URL option. ([ship-2-0](knowledge/changes/2026-12-01/ship-2-0/README.md))
- Procedural heights (`input_kind = procedural`, `pbrgen/procedural/`): `bubbles` (the AWP foam bubble recipe), `ropes` (oriented ridges after the AWP rope field), `billows` (multi-scale soft billows) and `proc_layers` mixes (add / max / multiply); seeded, tileable, resolution independent. CLI without INPUT, `/api/run` and `/api/export` without an upload, a "Gerar (procedural)" card with generator, seed ("Sortear") and sliders in the app. Presets `proc_bubbles`, `proc_ropes`, `proc_billows`, `proc_foam_mix`. ([procedural-heights](knowledge/changes/2026-12-01/procedural-heights/README.md))
- New maps and physical scale: `tone` (band-limited albedo brightness variation, the AWP foam detail G), `slope` (baked signed dH/dx, dH/dv, 16-bit, scale in the manifest) and `slope_pack_height` (16-bit RGBA), `tile_size_m` / `height_range_m` (physical normal strength and slopes, shown in Simple mode), `pack_channels = rg` (two-channel BC5 pack), `height_format = exr_float | exr_half` (one-channel OpenEXR, `pbrgen/exr.py`; the Godot profile now writes its height as float EXR). 16-bit colour PNG writing in `io.save_png`. ([maps-and-physical-scale](knowledge/changes/2026-12-01/maps-and-physical-scale/README.md))
- Photo to height with the AWP foam lessons: `seam_mode = periodic_blend` (Moisan + a narrow blend of the fine detail only) for raw heights, `periodic` documented and measured as the photo mode (no duplicated content), the "Make tileable" macro picks per input kind; `photo_flatten_mode` (plane / poly2 light-gradient fit), `height_normalize = tanh` with `height_soft_k`, `height_bandpass_low_sigma` (sharp low cut). Presets: `photo_rock` periodic + tanh, `foam_mat` / `foam_mat_seam` tanh (the latter periodic_blend), new `photo_foam_topdown` (the AWP foam mat recipe, correlation 0.993 with its bake). ([photo-height-foam-lessons](knowledge/changes/2026-12-01/photo-height-foam-lessons/README.md))
- Engine export profiles (`export_profile`, CLI `--profile`, "Engine / destino" in the app's Export step): `unity_urp`, `unity_hdrp`, `unreal` and `godot` write the engine's file set (names, MaskMap / MetallicSmoothness / ORM packing, normal convention, 16-bit height) with `<prefix>_IMPORT_NOTES.md`; `standalone` stays the default. `pbrgen/profiles.py` is the single source; `GET /api/profiles` and the planned file list of `/api/run` feed the UI. ([engine-export-profiles](knowledge/changes/2026-12-01/engine-export-profiles/README.md))
- 16-bit RGB / RGBA / grey + alpha PNG inputs keep their precision (`pbrgen/png16.py`; Pillow truncated them to 8 bits). An 8-bit height whose normals or slopes are derived now warns (CLI stderr, API `warnings`, app badge) and suggests the new `height_dequantize_blur`. Every export writes `<prefix>_manifest.json` (channels, bit depth, colour space, normal convention per file); `<prefix>_params.json` gains an `"$output"` note block; the new `normal_suffix_convention` names the normal `_Normal_GL` / `_Normal_DX`. `presets/README.md` explains why `foam_mat` keeps `seam_mode = none`. ([input-precision-and-manifest](knowledge/changes/2026-12-01/input-precision-and-manifest/README.md))
- Agent docs and knowledge system: `AGENTS.md`, `CLAUDE.md`, `knowledge/` (rules, product, changes, roadmap), this changelog, a complete README with screenshots, a wider `.gitignore`. Scripts read the Driver2Driving sample path from `PBRGEN_D2D_ROOT` (default: a sibling checkout) instead of a hard-coded drive path. ([agents-knowledge-bootstrap](knowledge/changes/2026-11-30/agents-knowledge-bootstrap/README.md))

### Fixed

- `io.to_gray(..., "luma")` clips colour before the sRGB decode: a periodic seam pass could push values below 0 and produce NaN. ([photo-height-foam-lessons](knowledge/changes/2026-12-01/photo-height-foam-lessons/README.md))

## [1.0.0] - 2026-11-29

History before the knowledge system (see `git log`), summarised:

### Added

- Core library: wrap-around filters, height chain, normal / AO / curvature / cavity / roughness / mask / channel packing, 8- and 16-bit PNG I/O, contact sheets.
- Seamless input (offset_blend, histogram_preserving, periodic, mirror); height from a photo (de-lighting, DoG bands, crevices); height from a normal map (Frankot-Chellappa).
- CLI (`generate`, `batch`, `params`, `macros`, `preset new`, `serve`) and presets (`default`, `photo_rock`, `foam_mat`, `foam_mat_seam`, `from_normal`, `synthetic_smooth`).
- Local web app with a three.js preview, stage cache and byte-identical export.
- Web UI v2: pt-BR / English, step-by-step input / adjust / export, simple mode with macros mirrored in Python and JavaScript, advanced mode with bilingual help per parameter, URL state, UI smoke test.
