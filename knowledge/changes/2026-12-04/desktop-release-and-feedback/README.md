---
type: Change
title: "Desktop programs, GitHub Actions release and in-app feedback"
description: "pbrokkr / pbrokkr-cli executables with PyInstaller, a manual patch/minor/major release workflow that versions the app, and Help > Leave your feedback relayed to the author's API."
tags: [desktop-app, release, github-actions, pyinstaller, feedback, pbrokkr-cli]
---

# Desktop programs, GitHub Actions release and in-app feedback

**Date:** 2026-12-04 · **Origin:** owner request in chat (two tasks: feedback feature; roadmap item `desktop-app`
with GitHub Actions builds) · **Repositories:** PBRGenerator (this one). The same feature set for AskrGarden uses the
same bundle name there.

## Tasks

| Task | Result |
| --- | --- |
| Help > "Deixe seu Feedback" modal: name, e-mail, kind, comments, 1-5 stars, optional liked / disliked | `web/feedback.js`, command `feedback`, strings in `web/i18n.js` |
| Send to the owner's feedback API | `pbrgen/feedback.py`, `POST /api/feedback` relay; contract in `knowledge/product/feedback.md` |
| Build two executables with PyInstaller: `pbrokkr` (GUI) and `pbrokkr-cli` | `packaging/pbrokkr.spec`, `pbrgen/desktop.py` |
| Docs and "Copy CLI" use `pbrokkr-cli` | README, docs site (en + pt-BR), `web/app.js`, argparse `prog`, MCP tool texts |
| Version only on a manual run choosing patch / minor / major; tag + release with the zips | `.github/workflows/release.yml`, `scripts/release.py` |
| The generated version goes into the app before the build | `release.py apply` in every build job |
| First version 1.0.0, release it and follow the run | first run: see "Release" below |

## Decisions

- **Relay, not a browser fetch:** the page posts to the local server, which calls the API. No CORS setup on the API,
  and only the API's keys can leave the computer. `PBROKKR_FEEDBACK_URL` points tests at a fake API.
- **Idempotency key per logical submission**, kept across retries after offline / 429 / 5xx, renewed after a 400.
- **Name required in the form** although the API accepts none (owner: "O usuário deve informar o Nome").
- **Comments required in the form**; the API would accept liked or disliked alone.
- **Window instead of webview:** `pbrokkr` keeps the Edge / Chrome app-mode window; lifecycle by heartbeat.
- **First release rule:** without any `v*` tag the release is the version in the code (1.0.0), whatever the bump;
  1.0.0 already had its CHANGELOG section, so this change set was added to it.
- **Release commit on main** by `github-actions[bot]` only after all three builds pass; nothing is tagged on failure.
- **macOS and Linux** builds are produced and smoke-tested in CI; tests run on Windows and Linux only.

## Verification

- `python -m pytest -q tests`: 192 passed (with `test_feedback.py`, `test_release.py`).
- `scripts/ui_smoke.py`: 25/25, one headless browser, no Edge process left.
- Local PyInstaller build (Windows): 69 MB folder; `pbrokkr-cli --version` = `PBrokkR 1.0.0`; seven maps of
  `proc_bubbles` byte-identical to the source run; `pbrokkr-cli serve --exit-when-closed` stopped 12 s after
  `/api/bye`; windowed `pbrokkr --help` writes to `pbrokkr.log` instead of crashing.
- Docs: `scripts/docs_reference.py` regenerated 4 pages; `npm run docs:build` (locale check + VitePress) passed.
- The real feedback API was only probed once with an invalid rating (400, nothing stored).

## Release

First run 2026-12-04 (`gh workflow run release.yml -f bump=patch`, run 47289967438): no tag existed, so the version
was 1.0.0; all three builds passed; tag `v1.0.0` on b103df2 (no release commit was needed: the code and the CHANGELOG
already said 1.0.0); release "PBrokkR 1.0.0" with `pbrokkr-1.0.0-windows-x64.zip` (33 MB), `-linux-x64.zip` (54 MB),
`-macos-arm64.zip` (25 MB) and `SHA256SUMS.txt`. The Windows zip was downloaded, its checksum matched and its
`pbrokkr-cli --version` printed `PBrokkR 1.0.0`.

Follow-up: the run warns that `actions/checkout@v4`, `setup-python@v5`, `upload-artifact@v4` and
`download-artifact@v4` target the deprecated Node.js 20; move them to their Node 24 majors.
