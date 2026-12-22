---
type: Concept
title: "Uploads that survive a server restart"
description: "Uploads that survive a server restart."
tags: [roadmap, persistent-uploads]
---

# Uploads that survive a server restart

**Status:** recheck-in-future · **Priority:** — · **Created:** 2026-11-30 · **Updated:** 2026-12-22 · **Depends on:** — · **Origin:** README "Known limitations" at the 2026-11-30 bootstrap

## Delivered (2026-12-22)

`AppState.upload` finds an unknown id in `<library>/.cache/session/`, checks the hash of the bytes and registers it
again; the automatic draft and old `?upload=<id>` addresses keep their image after a restart
(`tests/test_library.py`, `scripts/ui_smoke.py`). Change:
[`forge-look-welcome-areas`](../../../changes/2026-12-22/forge-look-welcome-areas/README.md).

## Leftovers

- Nothing prunes the session folder: decide a limit by age or size.

## What existed before

`AppState.uploads` is an in-memory dict; the files are written to `out/app/session/` but the index is lost on restart, so an old `?upload=<id>` link answers 404 and the user must upload again.

## Proposal

On `GET /api/uploads/<id>` (and run/export), fall back to scanning `out/app/session/` for `*_<id[:8]>.*` and re-register it (the id is the content SHA-1 prefix). Optionally cap the session folder size.

## Open questions

- Keep the session folder forever, or prune by age / size?

## Draft acceptance

- A link with `?upload=<id>` still works after restarting `pbrgen serve`, tested in `test_server.py`.

## Note (2026-12-04)

Since PBrokkR 1.0.0 a **saved material** keeps a copy of its input image in the library, so reopening a material works after a
restart. What is still lost is an image that was only opened (session cache, `<library>/.cache/session/`) and old
`?upload=<id>` links. The item is narrower now, not closed.
