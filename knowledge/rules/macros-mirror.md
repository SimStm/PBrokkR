---
type: Playbook
title: Simple-mode macros are mirrored
description: pbrgen/macros.py and web/macros.js are line-for-line twins checked against one shared fixture.
tags: [agents, rules, macros, parity, javascript]
---

# Simple-mode macros are mirrored

- Do change `pbrgen/macros.py` and `web/macros.js` in the same change, line for line, same order and names.
- Do use only `+ - * /`, `floor` and comparisons in macro code, so IEEE 754 gives bit-identical results in Python
  and JavaScript. Round with `r4` (4 decimals) where the existing code does.
- Do rebuild `tests/fixtures/macro_cases.json` with `scripts/make_macro_fixture.py` and run
  `tests/test_macros.py` (Node check runs when Node is installed) and `scripts/ui_smoke.py` (browser check).
- Do keep macros relative: at its neutral value a macro changes nothing.
- Do not use `pow`, `exp`, `round`, `Math.round` or string formatting in macros.
