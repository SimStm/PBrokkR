---
type: Reference
title: MCP server
description: pbrgen mcp: a stdio MCP server exposing the CLI and app features as twelve documented tools.
tags: [product, mcp, agents, cli]
---

# MCP server (`pbrgen mcp`)

`pbrgen/mcp_server.py`, standard library only. JSON-RPC 2.0 over stdio, one message per line; protocol versions
`2025-06-18`, `2025-03-26`, `2024-11-05`; capability `tools`. While serving, `sys.stdout` is pointed at stderr so a
stray `print` cannot corrupt the protocol stream.

## Tools

| Tool | Same as |
| --- | --- |
| `generate` | `pbrgen generate` (input or procedural, preset or material, params, macros, size, profile, pack, sheet) |
| `batch` | `pbrgen batch` |
| `preview` | the app's preview: returns a PNG (lit and tiled 2x2, a contact sheet, or one map), writes nothing |
| `list_params`, `describe_param` | `pbrgen params` / the `?` help (`params.describe()`, en or pt) |
| `list_presets`, `get_preset` | `/api/presets` |
| `list_macros` | `pbrgen macros`, with the parameters each macro moves |
| `list_profiles` | `/api/profiles` |
| `get_library`, `list_materials`, `save_material` | the Library panel |

## Rules it keeps

- **One pipeline**: tools call `cli.build_params` and `cli.generate_one`; `generate` writes the same bytes as the
  CLI (`tests/test_mcp.py`).
- **One help source**: descriptions of parameters come from `params.describe()`. Tool and argument descriptions
  live in `TOOLS` in the module and are what an agent reads; `scripts/docs_reference.py` copies them into the
  docs site.
- **Local**: no network, no deletion tool. `generate` without `out_dir` writes to `<library>/exports/<prefix>`.
- A tool failure is a normal result with `isError: true` and a message that says what to change; unknown methods
  answer `-32601` (clients that probe newer protocol revisions fall back cleanly).

## Launch

`<repo>/.venv python -m pbrgen mcp [--library DIR]` with `PYTHONPATH=<repo>`, or the launchers
(`pbrgen.cmd mcp`, `pbrgen.sh mcp`). Per-agent setup: `docs/site/mcp/`.
