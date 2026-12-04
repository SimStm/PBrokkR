---
type: Concept
title: "MCP server for AI agents"
description: "pbrgen mcp: the CLI and app features as MCP tools over stdio; delivered, to be tried in real agents."
tags: [roadmap, mcp-server, agents, cli]
---

# MCP server for AI agents

**Status:** recheck-in-future · **Priority:** — · **Created:** 2026-12-04 · **Updated:** 2026-12-04 · **Depends on:** — · **Origin:** owner request 2026-12-04

## Goal

An AI agent (Claude, Codex, OpenCode, Cursor, Grok Build, Antigravity or any MCP client) can do what the CLI and the
app do: generate, batch, preview, read parameter help, list presets, macros and profiles, use the library.

## Delivered (2026-12-04)

`pbrgen/mcp_server.py` (standard library, JSON-RPC 2.0 over stdio, twelve tools, each documented in its description
and argument schema), `pbrgen mcp [--library DIR]`, `tests/test_mcp.py` (protocol, byte parity with the CLI, a real
subprocess over stdio). Product doc: `knowledge/product/mcp-server.md`. User docs: `docs/site/mcp/` (setup per agent,
generated tool reference). Change bundle:
`knowledge/changes/2026-12-04/pbrokkr-desktop-shell-library-mcp-docs/`.

## Leftovers

- Not tried inside any real agent: only the test client and a hand-sent `initialize` spoke to it. Add it to Claude
  Code, Codex, OpenCode, Cursor and Antigravity with the documented configuration and run one `preview` and one
  `generate` in each.
- The setup pages were written from each agent's public documentation on 2026-12-04; `grok mcp add --env` and the
  Antigravity menu path were not run.
- No tool deletes or renames a library material, and none manages layouts: decide whether an agent should.
- `preview` returns a PNG up to 1024 px; check that every agent shows image content.
