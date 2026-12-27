# AGENTS.md — PBrokkR (PBRGenerator, pbrgen)

Agent-facing guide for this repository. Read it whole before changing anything. `CLAUDE.md` only imports this file
(`@AGENTS.md`), so edits go here.

The product is named **PBrokkR** (capital P, B, R; Brokkr forged Mjölnir). The repository, the Python package, the
module (`python -m pbrgen`) and the file names keep `PBRGenerator` / `pbrgen`: use "PBrokkR" in user-facing text
and `pbrgen` for anything imported. The released programs are `pbrokkr` (the app window) and `pbrokkr-cli` (the
command line); user-facing docs and "Copy CLI" write commands as `pbrokkr-cli ...`. `pbrgen.cmd` / `pbrgen.sh` remain
as aliases (AskrGarden calls them).

**A height-first generator of tileable PBR maps.** From one image (a height map, a photo or albedo, or a tangent-space
normal map) pbrgen makes the height and derives normal, AO, curvature, cavity, roughness, smoothness, a threshold mask
and a packed RGBA texture (a Unity mask map by default), plus the seamless albedo of a photo. Four front ends share
one pipeline: a CLI, a local desktop-like web app with a three.js 3D preview, a Python API and an MCP server.

It is **not** a Unity package and not a Substance-style node editor. It was built for the Driver2Driving Unity
project (a sibling checkout, used only as the source of sample textures and capture folders by `scripts/`), but it
runs standalone and depends on numpy and Pillow only.

**Language:** code, identifiers, comments, docstrings, `knowledge/`, `CHANGELOG.md` and `README.md` are in
**English**. The web UI is bilingual: Portuguese (pt-BR, the default) and English, in `web/i18n.js` and
`pbrgen/param_help.py`. Chat with the owner may be in Portuguese; durable artifacts stay in English.

## Before you start

1. Read this file.
2. Read every `knowledge/rules/*.md` file **except** `knowledge/rules/README.md`.
3. Skim the relevant `knowledge/product/` docs (start with `architecture.md`).
4. For planned work, check `knowledge/roadmap/` first: future work lives only there.

## Stack

| Layer | Choice |
| --- | --- |
| Language | Python 3.13 (3.10+ works), plain ES modules in the browser |
| Image maths | numpy (FFT, wrap-around filters), Pillow (PNG/JPG I/O) |
| CLI | `argparse` (`pbrgen/cli.py`) |
| Web server | Python standard library `http.server`, bound to 127.0.0.1 (`pbrgen/server.py`) |
| Web UI | vanilla JS + three.js r170 vendored in `web/vendor/three/` (MIT, works offline) |
| MCP server | Python standard library, JSON-RPC over stdio (`pbrgen/mcp_server.py`) |
| User docs | Astro Starlight in `docs/site/` (en + pt-BR); the only npm packages in the repo, dev-only |
| Tests | pytest (`tests/`), Node for the JS macro parity check (optional), headless Edge/Chrome over CDP for the UI smoke test |
| Lint / format | none configured; follow the existing style (120-column lines, double quotes) |

## Project structure

```
pbrgen/              core library + front ends
  io.py              load/save; arrays are float32 in [0, 1]; 8- or 16-bit PNG
  png16.py           16-bit RGB(A) / grey + alpha PNG decoder and 16-bit PNG writer (Pillow truncates these)
  exr.py             one-channel OpenEXR writer / reader (heights for Godot and displacement), numpy + zlib
  procedural/        input_kind procedural: bubbles, ropes, billows, layers; seeded, tileable, resolution-free
  diagnostics.py     input warnings (8-bit height whose slopes are derived)
  manifest.py        <prefix>_manifest.json and the "$output" notes of <prefix>_params.json
  profiles.py        engine export profiles (standalone, unity_urp, unity_hdrp, unreal, godot): files, packing,
                     normal convention, import notes; the export layer of write_outputs
  filters.py         wrap-around (FFT) blurs, high-pass, levels, normalise
  seamless.py        offset_blend, histogram_preserving, periodic, mirror
  height_from_photo.py  photo -> height (de-light + DoG bands + crevices); normal -> height (Frankot-Chellappa)
  derive.py          height -> normal, AO, curvature, cavity, roughness, mask, channel packing
  pipeline.py        run_array / run / write_outputs, with a per-image stage cache
  params.py          the full parameter schema (dataclass Params), groups, validation, describe()
  param_help.py      pt-BR help, tips in both languages, maps each parameter affects
  macros.py          simple-mode macros (mirrored line for line by web/macros.js)
  cli.py             generate, batch, params, macros, preset new, serve, mcp
  library.py         user library folder: materials by category, layouts, settings, file browsing
  thumbnail.py       material thumbnails rendered by the pipeline
  pack.py            <prefix>.pbrpack texture packs for AskrGarden (deterministic zip)
  mcp_server.py      MCP server over stdio: the CLI / app features as documented tools
  server.py          local JSON API + static files for web/; window presence (heartbeat) for the desktop program
  desktop.py         entry points of the released programs: pbrokkr (app window) and pbrokkr-cli (command line)
  feedback.py        Help > Leave feedback: validates and relays the form to the author's feedback API
  sheet.py, synthetic.py  contact sheets and synthetic heights for validation
presets/             JSON presets (a preset = a flat Params dict)
packaging/           pbrokkr.spec (PyInstaller, two programs in one folder; PBrokkR.app on macOS) + entry scripts,
                     pbrokkr.iss (Windows installer), add-to-path.cmd / .sh, the user README of the downloads
.github/workflows/   release.yml: manual release (patch / minor / major), builds, tags, publishes the GitHub release
web/                 index.html, app.js, advanced.js, viewer.js, macros.js, i18n.js, style.css, vendor/three/
                     shell.js (commands, menus, palette), dock.js + layout.js (dock panels), dialogs.js,
                     library.js, workspace.js, look.js (theme, density), toast.js, welcome.js, preferences.js, api.js
tests/               pytest suites, fixtures/macro_cases.json, js/check_macros.mjs
scripts/             ui_smoke.py, app_screenshots.py, make_brand_assets.py, validation and comparison sheets
docs/images/         README screenshots
docs/brand/          logo files (source/ = the owner's originals) and their README sizes, used as drawn
docs/site/           Astro Starlight user documentation; reference pages generated by scripts/docs_reference.py
knowledge/
  rules/             short always-on rules (any agent)
  product/           durable product knowledge
  changes/           OKF change bundles
  roadmap/           future work, one folder per item, grouped by status
```

Generated, never committed: `.venv/`, `.cache/` (pip cache), `out/` (CLI runs, sheets, web exports and the web
upload session folder `out/app/session/`).

## Conventions that matter

These are enforced by tests or by the rules in `knowledge/rules/`:

- **Height is the master map.** Everything else derives from the final height with wrap-around filters, so a
  tileable height gives tileable maps. See `knowledge/rules/height-is-master.md`.
- **One pipeline for every front end.** The CLI, the web preview, the web export and the Python API all call
  `pipeline.run_array` / `write_outputs`. An export and `pbrgen generate` with the same parameters write the same
  bytes (`tests/test_server.py`). See `knowledge/rules/one-pipeline.md`.
- **Macros are mirrored.** `pbrgen/macros.py` and `web/macros.js` are line-for-line twins using only `+ - * /` and
  `floor`, checked against `tests/fixtures/macro_cases.json`. See `knowledge/rules/macros-mirror.md`.
- **One source of parameter help.** English doc in `params.py`, Portuguese help and tips in `param_help.py`, both
  served by `params.describe()` to the CLI and `/api/params`. Every parameter needs an entry (tested).
- **Pixel sizes scale with the image.** Radii, blurs and normal strength are defined at `reference_size` (1024) px.
- **OpenGL normals by default** (Unity, Blender, three.js: green = +Y). See `knowledge/rules/normal-convention.md`.
- **Every run is reproducible.** `<prefix>_params.json` is written next to the maps and is itself a preset.
- **Every UI string is bilingual.** Labels live in `web/i18n.js` in pt and en (tested); commands, menus and dialogs
  included.
- **The Forge look.** Sizes and colours are the tokens at the top of `web/style.css` (two themes, contrast checked by the
  smoke test); areas, welcome window, notices, draft and Preferences tabs follow the `forge-boilerplate` repository. See
  `knowledge/product/desktop-shell.md`.
- **One browser at a time, never the user's library.** See `knowledge/rules/browser-tests.md`.
- **Generated docs pages are not edited by hand.** `docs/site/reference/params.md`, `params/*.md`, `reference/cli.md` and
  `mcp/tools.md` (both languages) come from `scripts/docs_reference.py` (`tests/test_docs.py`).
- **One layout for every docs page.** Introduction, highlighted `## TL;DR`, the content, `## Troubleshooting`,
  `## Related`. `npm run check` in `docs/site` enforces it. See `knowledge/product/docs-site.md`.
- **Nothing is installed on C:.** The venv and the pip cache live inside the repo. See
  `knowledge/rules/local-environment.md`.

## Knowledge

### Always-on rules — `knowledge/rules/`

Short, tool-agnostic rules. Load them at task start. Add a new short rule when a constraint should apply to every
future task, and index it in `knowledge/rules/README.md`. Do not rely on IDE-only rule folders.

### Product knowledge — `knowledge/product/`

When work introduces or changes durable behaviour (a new map, a new stage, an API route, a CLI command), create or
update `knowledge/product/<topic>.md`. Change-specific notes go to `knowledge/changes/`.

### OKF changes — `knowledge/changes/` (required for every feature or fix)

Spec: [Open Knowledge Format (OKF)](https://github.com/GoogleCloudPlatform/knowledge-catalog/blob/main/okf/SPEC.md).

```
knowledge/changes/<yyyy-MM-dd>/<feature-or-fix-name>/
  README.md
  *.md
```

1. One directory = one implementation set. Follow-ups stay in the same directory.
2. Cross-repo work (for example a preset made for the Driver2Driving foam texture) uses the same
   `<feature-or-fix-name>` in every affected repository.
3. The bundle `README.md` lists issues/tasks (id and URL when known) and affected repositories.
4. Every file has OKF frontmatter (`type` required; prefer `title`, `description`, `tags`).

### Roadmap — `knowledge/roadmap/`

Future work lives only here, one folder per item under its status folder (`pending`, `in-progress`,
`in-validation`, `recheck-in-future`, `done`). Rule: `knowledge/rules/roadmap.md`.

### Self-learning loop

| After the work… | Write to… |
| --- | --- |
| Constraint for every future task | `knowledge/rules/<topic>.md` + index in `rules/README.md` |
| Durable product/domain behaviour | `knowledge/product/<topic>.md` |
| This feature/fix set | `knowledge/changes/<date>/<name>/` |
| Work for later, or a status change of planned work | `knowledge/roadmap/<status>/<item>/` + index |
| Human macro history | `CHANGELOG.md` (link the OKF bundle) |
| Human onboarding / run / structure changed | `README.md` |

- Prefer updating an existing doc over writing a near-duplicate.
- A chat conclusion that changes how pbrgen behaves is incomplete until it is written into `knowledge/`.

### Agent definition of done

- [ ] Code + tests as needed; `python -m pytest -q tests` passes
- [ ] UI changes: `scripts/ui_smoke.py` passes (and screenshots refreshed if the look changed); one browser at a time
- [ ] Parameter, CLI option or MCP tool changed: `scripts/docs_reference.py` run, and the docs site pages updated in
      both languages
- [ ] OKF bundle created/updated for the change set
- [ ] `CHANGELOG.md` entry linked to the OKF bundle
- [ ] Product docs and/or rules updated if durable behaviour or constraints changed
- [ ] Roadmap item moved / updated if the work came from one
- [ ] `README.md` updated if the human-facing surface changed (commands, parameters, presets, UI)

## CHANGELOG.md

Append a macro entry after each feature or fix set (English, newest first). Keep a Changelog categories: Added, Changed, Fixed, Removed.

- Never break a line inside a paragraph or an item: one paragraph, one line. The screen that shows it wraps the text.
- An item ends with its bundle in parentheses, when it has one: `- What changed. ([bundle-name](knowledge/changes/<date>/<bundle-name>/README.md))`. No `OKF:` lines at the top of a version.
- Release notes are written for the people who download the app: `scripts/release.py notes` takes the version's section without the bundle links and without broken lines. A release text written by hand follows the same two rules.

## README.md

`README.md` is the human manual: install, quick starts, CLI reference, presets, parameters, outputs, Unity notes,
limitations. Update it in the same change when any of those change. Its "Known limitations" list mirrors the open
items of `knowledge/roadmap/pending/`.

## Code quality bar

- numpy only for image maths: no OpenCV, scipy or GPU dependencies without the owner's agreement. Stdlib only for
  the server.
- Every spatial operation wraps around (FFT or `np.roll`). A filter that clamps at the border breaks tiling.
- Arrays are float32 in [0, 1] between stages; quantise only in `io.save_png`.
- Keep the pipeline deterministic: no randomness without a seed parameter, no dependence on cache state (the cache
  gives identical results by contract).
- New parameter: field + English doc in `params.py`, entry in `param_help.py` (pt help, pt/en tip, affects), a
  group in `params.GROUPS`, a test, and the README parameter section.
- Changes to `macros.py` go to `web/macros.js` in the same change; rebuild the fixture with
  `scripts/make_macro_fixture.py`.
- The server stays local (127.0.0.1) and single-user; do not add auth, accounts or remote hosting.

## Commands

```powershell
# Windows (PowerShell), from the repo root
py -3.13 -m venv .venv
$env:PIP_CACHE_DIR = "$PWD\.cache\pip"
.venv\Scripts\python -m pip install -r requirements.txt

.\pbrgen.cmd serve --open                                   # web app on http://127.0.0.1:8765
.\pbrgen.cmd generate rock.jpg -p photo_rock -o out\rock --sheet
.venv\Scripts\python -m pytest -q tests                     # full test suite
.venv\Scripts\python scripts\ui_smoke.py                    # UI smoke test (headless Edge or Chrome)
.venv\Scripts\python scripts\make_macro_fixture.py          # after changing macros.py / macros.js
.venv\Scripts\python scripts\docs_reference.py              # after changing a parameter, CLI option or MCP tool
.venv\Scripts\python scripts\docs_images.py                 # comparison images of the docs site (no browser)
.\pbrgen.cmd mcp                                            # MCP server on stdin / stdout
.\pbrokkr.cmd                                               # the app window, as the released pbrokkr program
.\pbrokkr-cli.cmd --version                                 # the CLI under its released name

# Local build of the two programs (PyInstaller, build-time only; config and output stay in the repo)
$env:PYINSTALLER_CONFIG_DIR = "$PWD\.cache\pyinstaller"
.venv\Scripts\python -m pip install -r requirements-build.txt
.venv\Scripts\python -m PyInstaller --noconfirm --clean packaging\pbrokkr.spec   # -> dist\pbrokkr\

# Release (manual only, never on push): bumps, builds on 3 OSes, tags vX.Y.Z, publishes the GitHub release
gh workflow run release.yml -f bump=patch                   # or minor / major
```

```sh
# macOS / Linux
python3 -m venv .venv
PIP_CACHE_DIR="$PWD/.cache/pip" .venv/bin/python -m pip install -r requirements.txt
./pbrgen.sh serve --open
.venv/bin/python -m pytest -q tests
```

`scripts/` that read Driver2Driving sample textures look for a sibling checkout at
`../Driver2Driving/Driver2Driving`; set `PBRGEN_D2D_ROOT` to point elsewhere.

## What not to do

- Do not install anything globally or on C: (no `pip install --user`, no global npm packages). npm packages exist
  only in `docs/site/` (cache in `.cache/npm`); the app and the tests use none.
- Do not run two browser-driven scripts at once, and do not start a server in a test without `out_root` or
  `library` + `config_dir`.
- Do not commit `out/`, `.venv/`, `.cache/` or generated images other than `docs/images/` and the brand files made by
  `scripts/make_brand_assets.py` (from `docs/brand/source/`; edit the sources, never the outputs).
- Do not compute a map from anything but the final height (except the albedo, which is the seamless source).
- Do not add a code path that only the CLI or only the web app takes for the same result.
- Do not change `macros.py` without `web/macros.js` (and the fixture), or the reverse.
- Do not write parameter help in the UI code: it comes from `/api/params`.
- Do not change the default normal convention, the packed-channel defaults or the 16-bit height default without the
  owner: Unity materials depend on them.
- Do not edit `web/vendor/three/` except to upgrade three.js as a whole (keep its LICENSE).
- Do not leave a feature or fix without an OKF bundle and a CHANGELOG entry.
- Do not edit `__version__`, add a version section to the CHANGELOG or push a `v*` tag by hand: the release workflow
  does all three. Write changes under `## [Unreleased]`.
- Do not send anything over the network except the feedback relay (`pbrgen/feedback.py`), and never call the real
  feedback API from a test: point `PBROKKR_FEEDBACK_URL` at a local fake.
