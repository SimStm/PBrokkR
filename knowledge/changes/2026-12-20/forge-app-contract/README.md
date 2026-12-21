---
type: Change
title: Forge app contract (manifest, call, registry)
description: PBrokkR answers `pbrokkr-cli manifest` and `call`, and registers itself so AskrGarden finds the installed program as well as a checkout.
tags: [interop, cli, forge, askrgarden]
---

# Forge app contract (manifest, call, registry)

- Task: owner's hub thread `askrgarden-e-pbrokkr-adotar-o-contrato-de-apps-do-forge-acei` (2026-12-20).
- Repositories: PBRGenerator (this one) and TreeGenerator (AskrGarden), same bundle name in both.
- Contract source: the Forge app boilerplate 0.2.0 (`forgeapp/interop.py`, `knowledge/product/interop.md`).

## What changed

- `pbrgen/interop.py`: registry entry (`register_self`), manifest, and the discovery / recognition / call helpers of
  the boilerplate, standard library only.
- `pbrokkr-cli manifest` and `pbrokkr-cli call <feature> --args JSON|@file` (`pbrgen/cli.py`), backed by
  `mcp_server.feature_manifest` / `call_feature`: the features are the MCP tools.
- Every CLI run and every `serve` (the window) writes `<registry>/pbrokkr.json`.
- Docs: `docs/site/export/forge-apps.md` (en + pt-BR), generated CLI reference, README, `knowledge/product/forge-apps.md`.

## Why

AskrGarden 1.5.0 only found PBrokkR as a source checkout (`.venv` + `pbrgen` package) and refused the installed
program folder (`%LOCALAPPDATA%/Programs/PBrokkR` with `pbrokkr-cli.exe`). With the registry entry AskrGarden finds
PBrokkR wherever it is, without a setting.

## Checks

- `tests/test_interop.py`: manifest = MCP tools, `call` results and errors (404 unknown, 400 bad arguments, non-object
  `--args`), `generate` through `call`, the registry entry is written once, this checkout recognised and called through
  the contract by `interop`.
- Full suite: 202 + 5 new tests pass.
