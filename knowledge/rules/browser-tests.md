---
type: Playbook
title: One browser at a time, and never the user's library
description: Browser-driven scripts run one instance at a time and clean up; tests never write to the user's real library folder.
tags: [agents, rules, testing, browser, library]
---

# One browser at a time, and never the user's library

- Do run at most **one** headless browser at a time: never start `scripts/ui_smoke.py` and
  `scripts/app_screenshots.py` together, in parallel shells or in a retry loop. Both take the lock file
  `%TEMP%/pbrgen-ui-browser.lock` and refuse to start while it is held.
- Do stop the browser with `ui_smoke.stop_browser(process)` (kills the whole process tree) in a `finally`, and check
  that no `msedge` / `chrome` process started by the script is left. Origin: on 2026-12-04 leftover Edge processes
  from repeated runs froze the owner's computer.
- Do prefer a pure test (pytest, `tests/js/*.mjs` under Node) over a browser run when the logic can be tested
  without a page; keep the browser for what only a page shows.
- Do not write debugging scripts that open their own browser; extend `ui_smoke.py` or use its helpers.
- Do not start a server in a test or script without `out_root`, or `library` + `config_dir`: the default library is
  the user's `<Documents>/PBrokkR` and their settings file.
