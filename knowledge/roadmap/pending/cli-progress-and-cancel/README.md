---
type: Concept
title: "CLI progress lines and cancel"
description: "Machine-readable progress on stdout and a clean cancel for pbrgen generate, for programs that run it (AskrGarden's dialog)."
tags: [roadmap, cli-progress-and-cancel, cli, askrgarden]
---

# CLI progress lines and cancel

**Status:** proposed · **Priority:** 11 · **Created:** 2026-12-04 · **Updated:** 2026-12-04 · **Depends on:** — · **Origin:** request from the AskrGarden session, 2026-12-04 (its "Make with PBrokkR…" dialog shows the log tail of `pbrgen generate`)

## Goal

A program that starts `pbrgen generate` can show real progress and stop the run.

## What exists today

`pbrgen/cli.py` prints the written files at the end; `pipeline.run_array` fills a `timings` dict per stage but
reports nothing while it runs. Killing the process is the only way to cancel and can leave a partial file set.

## Proposal

- `--json-progress`: one JSON line per stage on stdout (`{"step": 3, "of": 8, "stage": "estimate_height"}`), through
  an optional `progress` callback of `pipeline.run_array` / `export` (so the web app and the MCP server can use it too).
- Cancel: on SIGINT / CTRL_BREAK, stop between stages, remove the files written by this run, exit code 130.

## Open questions

- Does the owner want it? It adds a callback to the one pipeline; the result must stay byte-identical.
- Should the default (human) output also show steps?

## Draft acceptance

- With the flag, stdout holds only JSON lines and the last one lists the files; without it, output is unchanged.
- A cancelled run leaves no partial set.
