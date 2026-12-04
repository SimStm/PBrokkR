---
type: Reference
title: Always-on agent rules
description: Short, agent-agnostic rules. Load every file in this directory before implementing.
tags: [agents, rules]
---

# Always-on rules

`AGENTS.md` tells agents to read every `*.md` here (except this README) at the start of a task. Keep each rule
short and enforceable; depth goes to `knowledge/product/`.

| File | Topic |
| --- | --- |
| [`english-artifacts.md`](./english-artifacts.md) | English code and docs; pt-BR + EN user interface |
| [`height-is-master.md`](./height-is-master.md) | every map derives from the final height, with wrap-around filters |
| [`one-pipeline.md`](./one-pipeline.md) | CLI, web app and Python API share one pipeline; byte parity |
| [`macros-mirror.md`](./macros-mirror.md) | `macros.py` and `macros.js` stay line-for-line twins |
| [`parameter-help.md`](./parameter-help.md) | `params.py` + `param_help.py` are the only source of parameter help |
| [`normal-convention.md`](./normal-convention.md) | OpenGL normals by default; Unity output defaults |
| [`local-environment.md`](./local-environment.md) | nothing installed on C:; venv and pip cache inside the repo |
| [`roadmap.md`](./roadmap.md) | how roadmap items are filed and moved |
| [`procedural.md`](./procedural.md) | procedural generators stay tileable, seeded and resolution independent |
| [`browser-tests.md`](./browser-tests.md) | one headless browser at a time; tests never touch the user's library |
