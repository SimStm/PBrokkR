---
type: Concept
title: "Feedback (Help > Leave your feedback)"
description: "The feedback dialog, the local relay to the author's feedback API, idempotency, errors and privacy."
tags: [feedback, web-app, api, privacy]
---

# Feedback

**Help > Leave your feedback** (`Ajuda > Deixe seu Feedback`, command `feedback`) opens `web/feedback.js`:

| Field | Rule |
| --- | --- |
| Name | required in the form, up to 120 characters; remembered in localStorage with the e-mail |
| E-mail | required, checked locally; trimmed and lowercased by the server |
| Kind | `general`, `bug`, `feature`, `suggestion`, `complaint`, `other` (Geral, Reportar bug, Sugerir funcionalidade, Outras sugestões, Reclamações, Outros) |
| Rating | 1 to 5 stars, required |
| Comments | required in the form, up to 2000 characters |
| Liked / Disliked | optional, behind "I want to fill in optional fields", up to 1000 characters each |

The page posts the form to the local server (`POST /api/feedback`). `pbrgen/feedback.py` validates it the way the API
does (so a form error costs no request) and relays it with urllib to `https://api.zapbot.sims.dev.br/feedbacks`
(`PBROKKR_FEEDBACK_URL` overrides it). Relaying from the server avoids CORS on the API and guarantees that only the
accepted keys leave the computer:

```json
{"origin": "pbrokkr", "type": "...", "rating": 1, "email": "...", "name": "...", "comment": "...",
 "liked": "...", "disliked": "...", "client": {"platform": "windows|macos|linux", "appVersion": "<__version__>", "locale": "pt-BR|en"}}
```

Never sent: user ids, IP or network metadata, the library path, any file.

## Idempotency and errors

The dialog makes one UUID v4 per logical submission and sends it as `Idempotency-Key`. A retry after offline, 429 or
5xx reuses it (the API answers 200 if it already stored it, which counts as success); after a 400 nothing was stored
and the next try gets a new key.

| API answer | Local answer (`error` code, shown translated as `feedback.error.<code>`) |
| --- | --- |
| 201 / 200 | 201 `{status, id}`; the status bar thanks the user ("already sent" for 200) |
| 400, 413 | 400 `rejected`, with the API's message as detail |
| 429 | 429 `rateLimited`, `retry_after` from `Retry-After` (limits: 3 per e-mail or IP per 10 min, 10 per day) |
| 5xx | 502 `server` |
| no connection / timeout (20 s) | 502 `offline` |
| local validation | 400 `type`, `rating`, `email`, `comment`, `tooLong` (detail = field) or `key` |

The text stays in the form after any error.

## Privacy

This is the only network request PBrokkR makes, and only on **Send**. The About dialog says the app is offline except
for feedback. The dialog itself does not name the API host (owner's decision, 2026-12-04): the form is a 560 px dialog
that must not scroll sideways (both checked by the UI smoke test).

Tests: `tests/test_feedback.py` (fake API: headers, allowed keys, error mapping, the route); `scripts/ui_smoke.py`
check "feedback" (dialog, validation, a send to a fake API). No test calls the real API.
