# Changelog

All notable changes to **PBRGenerator (pbrgen)** are documented here (English, macro view, newest first).

Deep detail lives in OKF bundles under `knowledge/changes/<yyyy-MM-dd>/<feature-or-fix-name>/`.
Format inspired by [Keep a Changelog](https://keepachangelog.com/).

## [Unreleased]

### Added

- Agent docs and knowledge system: `AGENTS.md`, `CLAUDE.md`, `knowledge/` (rules, product, changes, roadmap),
  this changelog, a complete README with screenshots, a wider `.gitignore`. Scripts read the Driver2Driving
  sample path from `PBRGEN_D2D_ROOT` (default: a sibling checkout) instead of a hard-coded drive path.
  OKF: [`knowledge/changes/2026-11-30/agents-knowledge-bootstrap/`](knowledge/changes/2026-11-30/agents-knowledge-bootstrap/README.md)

## [1.0.0] - 2026-11-29

History before the knowledge system (see `git log`), summarised:

### Added

- Core library: wrap-around filters, height chain, normal / AO / curvature / cavity / roughness / mask / channel
  packing, 8- and 16-bit PNG I/O, contact sheets.
- Seamless input (offset_blend, histogram_preserving, periodic, mirror); height from a photo (de-lighting, DoG
  bands, crevices); height from a normal map (Frankot-Chellappa).
- CLI (`generate`, `batch`, `params`, `macros`, `preset new`, `serve`) and presets (`default`, `photo_rock`,
  `foam_mat`, `foam_mat_seam`, `from_normal`, `synthetic_smooth`).
- Local web app with a three.js preview, stage cache and byte-identical export.
- Web UI v2: pt-BR / English, step-by-step input / adjust / export, simple mode with macros mirrored in Python and
  JavaScript, advanced mode with bilingual help per parameter, URL state, UI smoke test.
