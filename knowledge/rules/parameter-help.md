---
type: Playbook
title: One source of parameter help
description: params.py and param_help.py are the only home of parameter docs, served by params.describe().
tags: [agents, rules, params, help]
---

# One source of parameter help

- Do add every parameter in `pbrgen/params.py` (field, default, English doc, choices) and in
  `pbrgen/param_help.py` (`HELP`: pt help, pt tip, en tip; `AFFECTS` when it differs from its group).
- Do give it a group in `params.GROUPS` and, if numeric, a slider range in `params.RANGES`.
- Do read help through `params.describe()` (CLI `pbrgen params`, web `/api/params`).
- Do not duplicate help text in the web UI or in the CLI.
- `tests/test_macros.py::test_every_param_has_help_in_both_languages` fails on a missing entry.
