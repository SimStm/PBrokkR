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

## Follow-up 1: AskrGarden's look, feedback dialog, user README in the zip

Owner review of v1.0.0 (same day): the shell differed from AskrGarden's (menus, About, Preferences, the top bar
style, some menu entries); the feedback dialog scrolled sideways and named the API host; the release zip carried the
repository README (install from source, licence), which must not leave a private repository.

- Top bar after AskrGarden's title bar (`web/index.html`, `web/style.css`): 48 px, brand, menus, icon buttons
  (open image, open material, save), centred file info, Simple / Advanced, "Command palette" field, one EN / PT
  button, Export with an icon. Copy CLI lives in File. Responsive steps drop text first, as in AskrGarden.
- Icons: `web/icons.js`, the Lucide path data AskrGarden uses (ISC), so the page keeps no npm dependency.
- Menus (`web/shell.js`, `web/workspace.js`): an icon or check column, `kbd` shortcuts, AskrGarden's order;
  View > Reset to the default layout and one language toggle; Help > palette, shortcuts (`F1`), feedback, About.
- Preferences: Files (library: Change, Use the default, Open folder, applied at once; what the library holds) and
  General (language, adjustment mode, reset layout); footer "changes apply at once" + Close.
- About: name and slogan, what it does, offline note, the name's origin, creator (Lucas Sims, sims.dev.br,
  github.com/simstm, the Sims.dev logos copied to `web/brand/` from AskrGarden), version and library folder.
  PBrokkR has no logo image yet: the gradient mark and a gradient wordmark stand in.
- Dialog chrome as AskrGarden's modal; `openDialog` accepts a footer note and no buttons.
- Feedback: the dialog is 560 px and the form shrinks to it (no sideways scroll); the privacy line with the host is
  removed. The UI smoke test checks both.
- Kept PBrokkR's blue accent; AskrGarden's theme / accent / density preferences were not ported (PBrokkR has one
  dark theme).
- Release zip: `packaging/README.md` (users only, en + pt-BR) replaces the repository README; `tests/test_release.py`
  keeps source, build and licence words out of it.

Verification: pytest 193 passed; `ui_smoke.py` 25/25 (one headless browser, none left); README screenshots
refreshed with `app_screenshots.py --docs`.

## Follow-up 2: the PBrokkR logo and the PATH scripts

Owner request (same day): use the logo made with AI (anvil emblem 1:1, runic wordmark with lightning, full logo) for
the app and the programs, transparent and as drawn (no outline or background added: owner's decision); and a way to
put the CLI on the PATH on Windows and macOS (and Linux).

- `docs/brand/source/` keeps the originals; `scripts/make_brand_assets.py` (after AskrGarden's) writes
  `docs/brand/` (README), `web/favicon.ico`, `icon-192/512.png`, `apple-touch-icon.png`, `web/brand/` (top bar
  icon 34 px + wordmark 26 px, About logo), `docs/site/public/brand/` (docs favicon, nav and home hero) and
  `packaging/pbrokkr.ico` / `.icns` (`icon=` of both programs in `packaging/pbrokkr.spec`; Linux has none).
- `packaging/path/`: `add-to-path.ps1` + `add-to-path.cmd` / `remove-from-path.cmd` (Windows) edit the user PATH
  in `HKCU\Environment`, reading it unexpanded and writing it back as `REG_EXPAND_SZ` so `%VARIABLES%` in other
  entries survive, then broadcast `WM_SETTINGCHANGE`; `add-to-path.sh` (macOS / Linux) writes `pbrokkr-cli` /
  `pbrokkr` launchers to `~/.local/bin` and, if that folder is not on the PATH, one marked line to the shell's rc
  file; `--remove` undoes both. Launcher scripts rather than symlinks: they keep working whatever the bootloader
  does with symlinked paths. The release workflow copies the right scripts into each zip.
- Tests: `tests/test_release.py` (workflow copies them; the Windows script on a scratch registry key via
  `PBROKKR_PATH_KEY`; the POSIX script in a scratch `HOME` on Linux CI).

Verification: pytest 195 passed, 1 skipped (POSIX script test, Windows host; the script was run by hand under Git
Bash); `ui_smoke.py` 25/25; README screenshots refreshed; docs build passed.

Follow-up: the run warns that `actions/checkout@v4`, `setup-python@v5`, `upload-artifact@v4` and
`download-artifact@v4` target the deprecated Node.js 20; move them to their Node 24 majors.

## Follow-up 3: installers, and the PATH scripts standardised on AskrGarden's

Owner request (same day): make Windows and macOS installers too, not only the zips; and add the CLI to the PATH the
way AskrGarden does, to standardise the two programs.

- `packaging/pbrokkr.iss` (Inno Setup 6), ported from AskrGarden's `askrgarden.iss` with its own fixed `AppId`
  `{E3B57020-1102-4BF9-BE35-CD7F77E35F55}` (never change it): per-user install by default, Start menu, optional
  desktop icon, the `addtopath` task ticked by default (Pascal `[Code]`: user PATH, or system PATH for all users;
  removed on uninstall or when unticked on upgrade), English / Portuguese wizard.
- `packaging/pbrokkr.spec` also wraps the folder as `dist/PBrokkR.app` on macOS (`BUNDLE`, `LSUIElement`, the version
  read from `pbrgen/__init__.py`); the workflow makes `pbrokkr-<v>-macos-arm64.dmg` with the app, an `Applications`
  link and *Add pbrokkr-cli to PATH.command*.
- The PATH scripts of follow-up 2 (`packaging/path/`: a `.ps1` with two `.cmd` wrappers, `~/.local/bin` launchers)
  are replaced by AskrGarden's pair: `packaging/add-to-path.cmd` (`/remove`) and `packaging/add-to-path.sh`
  (`--remove`, one marked line in the shell start-up files, finds `PBrokkR.app` in `/Applications`).
- `release.yml` gains the "Windows installer" step (build, silent install, installed `--version` + `generate`, PATH
  entry present, uninstall, PATH entry gone, then `add-to-path.cmd` add / remove) and the "macOS disk image" step
  (build the dmg, mount it, run the CLI from it, the `.command` with a fake home), as AskrGarden's; the release
  publishes `release/*`.
- Tests: `tests/test_release.py` ported from AskrGarden's (`test_installers_match_the_workflow`,
  `test_downloads_carry_the_path_scripts`, `test_add_to_path_sh_adds_and_removes_one_line`, which now runs on Windows
  too under Git Bash).
- Docs: `packaging/README.md` (both languages), `docs/site/guide/install.md` (en, pt-BR), `README.md`, `AGENTS.md`,
  `knowledge/product/desktop-release.md`, roadmap `recheck-in-future/desktop-app`.

Inno Setup is not installed on the development machine (nothing goes on C:), so the installer is built and
exercised only on the runner.

Release 1.0.2: run 47405362995. The first attempt lost the macOS job (GitHub: "not acquired by Runner ... capacity
constraints" for macOS arm64, after 15 min with no step); `gh run rerun --failed` ran it and published. All checks
passed on the runners: Windows installed `pbrokkr-cli --version` = `PBrokkR 1.0.2`, PATH entry added and removed,
`add-to-path.cmd` added and removed; macOS ran the CLI from the mounted dmg and the `.command` PATH script. Assets: the
three zips, `pbrokkr-1.0.2-windows-x64-setup.exe` (22 MB), `pbrokkr-1.0.2-macos-arm64.dmg` (30 MB), `SHA256SUMS.txt`
(the setup's checksum verified after download).
