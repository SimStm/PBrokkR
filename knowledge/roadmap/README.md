---
type: Reference
title: Roadmap
description: Index of future work, by status folder.
tags: [roadmap, index]
---

# Roadmap

Rule: [`../rules/roadmap.md`](../rules/roadmap.md). The folder an item sits in is its status.

## Pending

| Priority | Item | Goal | Status |
| --- | --- | --- | --- |
| 1 | [`input-kind-auto-detect`](./pending/input-kind-auto-detect/README.md) | Better input-kind auto-detection | proposed |
| 3 | [`concurrent-preview-and-export`](./pending/concurrent-preview-and-export/README.md) | Preview stays responsive during an export | proposed |
| 4 | [`rectangular-inputs`](./pending/rectangular-inputs/README.md) | Rectangular inputs without a square crop | proposed |
| 5 | [`color-png-16bit`](./pending/color-png-16bit/README.md) | 16-bit colour PNG output | proposed |
| 6 | [`ao-roughness-accuracy`](./pending/ao-roughness-accuracy/README.md) | More faithful AO and roughness | proposed |
| 7 | [`ui-smoke-coverage`](./pending/ui-smoke-coverage/README.md) | UI smoke test covers every control | proposed |
| 8 | [`procedural-layer-params`](./pending/procedural-layer-params/README.md) | Per-layer parameters for procedural mixes | proposed |
| 10 | [`web-publication`](./pending/web-publication/README.md) | Design notes: PBrokkR on a public web page | proposed |
| 11 | [`cli-progress-and-cancel`](./pending/cli-progress-and-cancel/README.md) | Progress lines and a clean cancel for programs that run the CLI | proposed |

Priorities are a first proposal; the owner reorders them.

## In progress

None.

## In validation

None.

## Recheck in future

| Item | Goal | Leftovers |
| --- | --- | --- |
| [`export-profiles`](./recheck-in-future/export-profiles/README.md) | Engine export profiles | import each set in Unity URP / HDRP, UE5, Godot 4 and check the notes |
| [`texture-pack-export`](./recheck-in-future/texture-pack-export/README.md) | `.pbrpack` that AskrGarden imports | import one in AskrGarden's editor and look at it; a real leaf atlas |
| [`desktop-shell-and-library`](./recheck-in-future/desktop-shell-and-library/README.md) | Menu bar, palette, dock layouts, user library | preferences and layout dialogs and card drag not seen in a browser; three owner decisions |
| [`mcp-server`](./recheck-in-future/mcp-server/README.md) | `pbrgen mcp` tools for AI agents | try it inside each real agent |
| [`desktop-app`](./recheck-in-future/desktop-app/README.md) | `pbrokkr` / `pbrokkr-cli` programs and the manual release | double-click on a PC without Python; Linux / macOS on a desktop; signing |
| [`persistent-uploads`](./recheck-in-future/persistent-uploads/README.md) | Uploads that survive a server restart | prune the session folder by age or size |
| [`docs-site`](./recheck-in-future/docs-site/README.md) | VitePress user docs, en + pt-BR | publish; owner proof-reads the Portuguese; logo |

## Done

None filed yet (work before 2026-11-30 is in `git log` and the CHANGELOG).
