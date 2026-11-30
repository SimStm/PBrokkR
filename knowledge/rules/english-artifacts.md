---
type: Playbook
title: English artifacts, bilingual UI
description: Code and durable docs are in English; the web UI and parameter help are in pt-BR and English.
tags: [agents, rules, language, i18n]
---

# English artifacts, bilingual UI

- Do write code, identifiers, comments, docstrings, commit messages, `README.md`, `CHANGELOG.md` and
  `knowledge/` in English.
- Do keep every user-facing UI string in both languages: `web/i18n.js` (`pt` is the default, `en` the other).
- Do keep parameter help bilingual: the English doc in `pbrgen/params.py`, the Portuguese help and both tips in
  `pbrgen/param_help.py`.
- Do not hard-code a UI string in `app.js` / `advanced.js` / `viewer.js`; add an i18n key.
- Do not translate parameter keys, preset names, macro names or file suffixes: they are part of the CLI and of
  the saved JSON.
