---
type: Playbook
title: One pipeline for every front end
description: CLI, web preview, web export and the Python API run the same pipeline and write the same bytes.
tags: [agents, rules, pipeline, parity, tests]
---

# One pipeline for every front end

- Do route every run through `pipeline.run_array` (or `run`) and every write through `pipeline.write_outputs`.
- Do resolve parameters the same way everywhere: defaults, preset, `--set`, macros, `--set` again
  (`macros.effective_params`, `cli.build_params`).
- Do keep `tests/test_server.py::test_export_matches_cli_byte_for_byte` passing; extend it when a new output or
  option appears.
- Do keep the stage cache a pure optimisation: results with and without `cache` are identical.
- Do not add preview-only maths that changes the look (a lower preview size is the only allowed difference).
- See also: `knowledge/product/architecture.md`.
