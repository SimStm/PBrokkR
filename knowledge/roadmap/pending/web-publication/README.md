---
type: Concept
title: "Web publication (design notes)"
description: "What it would take to offer PBrokkR on a public web page; design notes only, nothing decided."
tags: [roadmap, web-publication, hosting, design-notes]
---

# Web publication (design notes)

**Status:** proposed · **Priority:** 10 · **Created:** 2026-12-04 · **Updated:** 2026-12-04 · **Depends on:** `persistent-uploads`, `concurrent-preview-and-export` · **Origin:** owner request 2026-12-04; filed as design notes, no implementation asked

## Goal

Decide whether, and how, PBrokkR could be used from a public address without installing anything.

## What exists today

- The server (`pbrgen/server.py`) is single-user by rule: it binds 127.0.0.1, has no accounts, keeps the upload index
  in memory, runs one pipeline call at a time, and its file dialog (`/api/browse`) reads the local disk. `AGENTS.md`
  forbids adding auth or remote hosting to it.
- The pipeline is numpy (FFT) + Pillow: about 5 s for a 2048 px export on a desktop CPU.
- The user documentation is a static VitePress site (`docs/site/`), which can be published as it is.

## Options

| Option | How | Cost / risk |
| --- | --- | --- |
| A. Docs only | Publish `docs/site` (GitHub Pages or similar); the app stays a download | Nearly none; no rule changes |
| B. Pipeline in the browser | Run the Python pipeline with Pyodide (numpy + Pillow exist there) in a Web Worker; the page becomes fully static | 10 to 15 MB first load; 2 to 4 times slower; memory limit near 2 GB caps the size around 2048 px; the library becomes browser storage or the File System Access API; byte parity with the CLI must be re-proved |
| C. Hosted server | A separate multi-user service around `pipeline.run_array` (job queue, per-user storage, limits) | A new product: accounts, abuse, storage cost, privacy of uploaded photos; the local server must not become this |
| D. Rewrite the maths for the GPU (WebGL / WebGPU) | Fast and static | Two implementations of every filter; breaks "one pipeline" unless the Python side is dropped |

## Notes

- Option A is independent and can be done at any time; it is the only one that needs no owner decision on rules.
- Option B keeps "one pipeline" (the same Python files run in the browser) and keeps photos on the user's machine,
  which is the property people expect from this tool. The local-only pieces to replace are the file dialogs
  (`/api/browse`, `/api/reveal`), the library folder and the export folder (a zip download instead).
- Options C and D contradict current rules (`one-pipeline`, the local single-user server) and would need them
  rewritten first.

## Open questions

- Is the wish "people can try it without installing" (B fits) or "a service with accounts" (C)?
- Is a 2048 px ceiling in the browser acceptable?
- Who hosts and pays, and under which licence is the app published?

## Draft acceptance (for option B, if chosen)

- A static page loads the pipeline, opens a photo, previews and exports a zip, with no request leaving the machine
  after the first load.
- The exported bytes equal the CLI's for the test presets at 512 and 1024 px.
