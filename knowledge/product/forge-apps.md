---
type: Concept
title: Working with the other Forge apps
description: The Forge app contract PBrokkR answers (manifest, call), the registry entry it writes so AskrGarden finds it installed or from source, and how it would find another app.
tags: [product, interop, cli, forge]
---

# Working with the other Forge apps

Code: `pbrgen/interop.py` (the twin of AskrGarden's `treegen/interop.py`, both adapted from the Forge app boilerplate's
`forgeapp/interop.py`, contract version 1). User page: `docs/site/export/forge-apps.md` (en + pt-BR). Tests:
`tests/test_interop.py`.

## The contract

| Command | Answer (JSON on stdout, UTF-8) |
| --- | --- |
| `pbrokkr-cli manifest` | `{format: "forge-app-manifest", version: 1, slug: "pbrokkr", name, app_version, kind, root, features: [{name, command, group, title{en,pt}, summary{en,pt}, input_schema, read_only}]}` |
| `pbrokkr-cli call <feature> --args JSON` | the feature's result, exit 0; `{"error", "status"}` and exit 1 on failure. `--args @file.json` reads a file |
| `pbrokkr-cli --version` | `PBrokkR <version>` (how apps probe a PBrokkR older than the contract) |

The features **are the MCP tools** (`mcp_server.TOOLS` / `HANDLERS`): `call_feature` sends a `tools/call` through
`mcp_server.handle`, so argument checks and results are those of the MCP server. A tool's JSON text becomes the result
object; images (`preview`) come back as `images: [{mimeType, data}]` (base64 PNG). `read_only` is false for
`generate`, `batch` and `save_material`. `call` takes `--library DIR` like `mcp`.

## Registry

Every CLI command (`cli.main`) and every `serve` (the app window included) calls `interop.register_self(library)`,
which writes `<registry>/pbrokkr.json` when something changed:

```json
{"format": "forge-app-registration", "version": 1, "slug": "pbrokkr", "name": "PBrokkR", "app_version": "1.1.1",
 "kind": "installed", "root": ".../Programs/PBrokkR", "cli": [".../pbrokkr-cli.exe"], "gui": [".../pbrokkr.exe"],
 "contract": true, "home": ".../Documents/PBrokkR", "updated": "..."}
```

`<registry>`: `%APPDATA%/SIMSDEV Forge/apps`, `~/Library/Application Support/SIMSDEV Forge/apps` or
`$XDG_CONFIG_HOME/simsdev-forge/apps`; `FORGE_APPS_DIR` overrides it (tests: `tests/conftest.py` points it at a temp
folder), `FORGE_APPS_REGISTER=0` turns writing off. A checkout registers `kind: source` with
`cli: [<.venv python>, -m, pbrgen]`; the frozen programs register `pbrokkr-cli[.exe]` beside `sys.executable`.

## Finding another app

`interop.search(slug)`: registry → `<slug>-cli` on PATH → install folders (`%LOCALAPPDATA%/Programs/<Name>`,
`%ProgramFiles%/<Name>`, `/Applications/<Name>.app`, `~/.local/share/<slug>`, `/opt/<slug>`) → sibling checkouts.
`interop.recognise(path)` accepts a program folder, `<slug>-cli` itself, a launcher or a source folder (package with
`__main__.py` + `.venv`). PBrokkR does not call another app yet; the module is there so it can, the same way.
**Preferences > Forge apps** lists what it finds and links a folder by hand (`apps` in `settings.json`, routes in
[`library.md`](./library.md)); a linked folder wins over the search.
