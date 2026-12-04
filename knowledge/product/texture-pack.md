---
type: Reference
title: Texture pack (.pbrpack)
description: The one-file texture pack PBrokkR writes for AskrGarden; format version 1, parameters, writer, parity.
tags: [product, export, texture-pack, askrgarden]
---

# Texture pack (`.pbrpack`)

One file that AskrGarden (sibling repository `TreeGenerator`, package `treegen`) imports into a PBR Material node.
The authoritative copy of the format is the "Texture pack" section of
`TreeGenerator/knowledge/product/textures-and-materials.md` (reader: `treegen/texpack.py`). If the two differ,
AskrGarden's wins and this file is updated.

## Format, version 1

A zip with a flat member list:

| Member | Content |
| --- | --- |
| `pbrpack.json` | `{"format": "pbrpack", "pack_version": 1, "generator", "name", "kind", "manifest", "material"?}` |
| `<prefix>_manifest.json` | the export's manifest, byte for byte |
| every PNG the manifest lists | the maps |

`kind` is `generic`, `bark`, `leaf` or `ground` and only selects the importer's material defaults. The optional
`material` block carries what was set away from `auto`: `alpha_mode`, `alpha_cutoff`, `double_sided`, `atlas` (leaf
regions, `[u0, v0, u1, v1]` with v down), `translucency`.

## Writer (`pbrgen/pack.py`)

- `pack.write(manifest_path, params)` is called by `pipeline.export` when `texpack_enabled`; it is part of the one
  pipeline, so the CLI (`--pack [KIND]`), the web export and the MCP `generate` tool (`pack`) write the same bytes.
- Deterministic: sorted members, 1980-01-01 time stamps, fixed attributes and compression level.
- `pack.check(params)` refuses, before any file is written, a set the reader cannot use (for example EXR heights:
  the pack holds PNGs only).
- Parameters: `texpack_enabled`, `texpack_kind`, `texpack_name`, `texpack_alpha_mode`, `texpack_alpha_cutoff`,
  `texpack_double_sided`, `texpack_atlas`, `texpack_translucency` (group "Texture pack").

## Tests

`tests/test_pack.py`: member layout and descriptor, determinism, CLI / web byte parity, refusal cases, and, when the
`TreeGenerator` checkout is next to this one, AskrGarden's own reader accepting the pack.

## Contract with AskrGarden's "Make with PBrokkR" dialog

AskrGarden's editor runs this CLI through its own server (`TreeGenerator/treegen/pbrgen.py`). It relies on three
things, pinned by `tests/test_askrgarden_contract.py`; change them only together with the AskrGarden side:

1. `pbrgen params --json`: each parameter keeps `default`, `choices`, `range`, `help_*` and `tip_*`.
2. `pbrgen generate ... --pack KIND --set texpack_name=NAME`.
3. The `<prefix>_manifest.json` output (its `files` entries: `map`, `file`, `channels`, `bit_depth`, `color_space`).

Asked by that side, not done (owner decision, roadmap item `cli-progress-and-cancel`): progress lines on stdout
(`--json-progress`) and a cancel signal.
