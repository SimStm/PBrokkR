---
type: Reference
title: Agents and knowledge bootstrap
description: AGENTS.md, CLAUDE.md, knowledge/ tree, CHANGELOG, full README and the first publication of the repository.
tags: [change, okf, agents, docs]
---

# Agents and knowledge bootstrap

## Summary

- Added `AGENTS.md` (with `CLAUDE.md` importing it), `knowledge/` (rules, product, changes, roadmap) and
  `CHANGELOG.md`, following the bootstrap-agents-knowledge skill and the conventions of the Arcade Weather
  Physics package.
- Rewrote `README.md` as a complete manual with screenshots in `docs/images/`.
- Widened `.gitignore` (venv, caches, outputs, logs, editors, OS files).
- `scripts/` no longer hard-code a drive path to Driver2Driving: `PBRGEN_D2D_ROOT`, defaulting to a sibling
  checkout.
- Filed the known limitations as roadmap items in `knowledge/roadmap/pending/`.
- Published as a private GitHub repository.

## Issues / tasks

| Id | URL |
| --- | --- |
| — | owner request in the Driver2Driving project thread (2026-11-30) |

## Affected repositories

- `SimStm/PBRGenerator`

## Product knowledge

- [`architecture.md`](../../../product/architecture.md), [`pipeline-and-maps.md`](../../../product/pipeline-and-maps.md),
  [`web-app.md`](../../../product/web-app.md), [`testing.md`](../../../product/testing.md)
