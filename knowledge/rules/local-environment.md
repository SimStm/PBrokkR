---
type: Playbook
title: Local environment stays inside the repo
description: No installs on C:; the venv and the pip cache live in the repo and are git-ignored.
tags: [agents, rules, environment, windows, macos]
---

# Local environment stays inside the repo

- Do use the repo venv: `.venv\Scripts\python` (Windows) or `.venv/bin/python` (macOS, Linux).
- Do set `PIP_CACHE_DIR` to `.cache/pip` inside the repo before any `pip install`.
- Do keep generated files under `out/` (git-ignored).
- Do not install packages globally, with `--user`, or anywhere on C:. Do not add npm packages (Node is only used
  to run `tests/js/check_macros.mjs`).
- Do not add a dependency beyond numpy and Pillow (pytest for tests) without the owner's agreement.
- Do keep `pbrgen.cmd` (CRLF) and `pbrgen.sh` (LF) working on Windows and macOS (`.gitattributes`).
