"""scripts/release.py: the version rule and the CHANGELOG rewrite of the release workflow."""
import os
import subprocess
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))

import release  # noqa: E402

from pbrgen import __version__  # noqa: E402

LOG = "# Changelog\n\nIntro.\n\n## [Unreleased]\n\n### Added\n\n- Feedback.\n\n## [1.0.0] - 2026-12-04\n\nFirst.\n"


@pytest.mark.parametrize("part, expected", [("patch", "1.4.3"), ("minor", "1.5.0"), ("major", "2.0.0")])
def test_bump(part, expected):
    assert release.bump("1.4.2", part) == expected


def test_first_release_is_the_version_in_the_code():
    assert release.next_version("minor", existing=[], current="1.0.0") == "1.0.0"


def test_next_bumps_the_highest_tag_numerically():
    assert release.next_version("patch", existing=["v1.9.0", "v1.10.0", "v1.2.7"]) == "1.10.1"


def test_bad_version_is_refused():
    with pytest.raises(SystemExit):
        release.parse("1.2")


def test_changelog_moves_unreleased_notes():
    text = release.changelog_with(LOG, "1.1.0", "2026-12-05")
    assert "## [Unreleased]\n\nNothing yet.\n\n## [1.1.0] - 2026-12-05\n\n### Added\n\n- Feedback.\n\n## [1.0.0]" in text
    assert release.notes("1.1.0", text) == "### Added\n\n- Feedback."


def test_changelog_keeps_an_existing_section_and_marks_empty_releases():
    assert release.changelog_with(LOG, "1.0.0", "2026-12-05") == LOG
    empty = LOG.replace("### Added\n\n- Feedback.", "Nothing yet.")
    assert "## [1.0.1] - 2026-12-05\n\nMaintenance release" in release.changelog_with(empty, "1.0.1", "2026-12-05")


def test_notes_of_the_current_version_exist():
    assert release.notes(__version__).strip()


def test_notes_have_no_bundle_links_and_no_broken_paragraphs():
    text = LOG.replace("First.", """OKF: [`a`](knowledge/changes/2026-12-25/a/README.md) — why
it was done

- First line
  goes on. ([a](knowledge/changes/2026-12-25/a/README.md), [b](knowledge/changes/2026-12-25/b/README.md))
- See [the site](https://example.com).""")
    assert release.notes("1.0.0", text) == "- First line goes on.\n- See [the site](https://example.com)."


def test_changelog_has_one_line_per_paragraph_and_bundles_after_the_items():
    with open(release.CHANGELOG, encoding="utf-8") as fh:
        text = fh.read()
    assert release.unwrap(text) == text.rstrip(" ")
    assert not [line for line in text.split("\n") if line.startswith(("OKF:", "Details:"))]


def test_cli_next_runs():
    out = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "release.py"), "next", "--bump", "patch"],
                         capture_output=True, text=True, check=True).stdout.strip()
    release.parse(out)


def test_release_zip_gets_the_user_readme_only():
    """The zip carries packaging/README.md (how to use the programs), never the repository README: the repository is
    private, so no source checkout, build or licence notes go out with a release."""
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    with open(os.path.join(root, ".github", "workflows", "release.yml"), encoding="utf-8") as fh:
        workflow = fh.read()
    assert 'cp packaging/README.md "dist/${name}/README.md"' in workflow
    assert "cp README.md" not in workflow and "LICENSE" not in workflow
    with open(os.path.join(root, "packaging", "README.md"), encoding="utf-8") as fh:
        text = fh.read().lower()
    for word in ("git clone", "pip install", "pyinstaller", "venv", "license", "licença", "github.com", "pytest"):
        assert word not in text, word
    assert "pbrokkr-cli" in text and "pbrokkr.exe" in text


def _read(*parts):
    with open(os.path.join(ROOT, *parts), encoding="utf-8") as f:
        return f.read()


def test_installers_match_the_workflow():
    """The Windows installer script, the macOS bundle in the spec and the workflow agree on names and versions."""
    iss = _read("packaging", "pbrokkr.iss")
    spec = _read("packaging", "pbrokkr.spec")
    workflow = _read(".github", "workflows", "release.yml")
    # The AppId must never change: Windows finds the installed program by it on upgrade and uninstall.
    assert "AppId={{E3B57020-1102-4BF9-BE35-CD7F77E35F55}" in iss
    assert "OutputBaseFilename=pbrokkr-{#AppVersion}-windows-x64-setup" in iss
    assert r"release\pbrokkr-$env:VERSION-windows-x64-setup.exe" in workflow
    assert r"packaging\pbrokkr.iss" in workflow
    assert 'name="PBrokkR.app"' in spec and "VERSION" in spec
    assert "release/pbrokkr-${VERSION}-macos-arm64.dmg" in workflow
    assert "path: release/*\n" in workflow and 'gh release create "v${VERSION}" release/*' in workflow


def test_downloads_carry_the_path_scripts():
    """The zips get the add-to-PATH script, the installer has the PATH task, the dmg has the script as a .command
    (the same scheme as AskrGarden)."""
    workflow = _read(".github", "workflows", "release.yml")
    iss = _read("packaging", "pbrokkr.iss")
    assert "add-to-path" in _read("packaging", "README.md")
    assert 'Name: "addtopath"' in iss and "ChangesEnvironment=yes" in iss and "usPostUninstall" in iss
    assert "Flags: unchecked" not in iss.split('Name: "addtopath"')[1].splitlines()[0]  # ticked by default
    assert 'cp packaging/add-to-path.sh "dmg/Add pbrokkr-cli to PATH.command"' in workflow
    assert "cp packaging/add-to-path.cmd" in workflow and "cp packaging/add-to-path.sh" in workflow
    with open(os.path.join(ROOT, "packaging", "add-to-path.cmd"), "rb") as f:
        assert b"\r\n" in f.read()  # cmd.exe needs CRLF


def test_add_to_path_sh_adds_and_removes_one_line(tmp_path):
    import shutil

    sh = shutil.which("sh")
    if not sh:
        pytest.skip("no sh")
    app = tmp_path / "app"
    app.mkdir()
    shutil.copy(os.path.join(ROOT, "packaging", "add-to-path.sh"), app)
    (app / "pbrokkr-cli").write_text("#!/bin/sh\necho ok\n", newline="\n")
    os.chmod(app / "pbrokkr-cli", 0o755)
    home = tmp_path / "home"
    home.mkdir()
    (home / ".bashrc").write_text("keep me", newline="\n")
    env = {**os.environ, "HOME": str(home)}
    for _ in range(2):
        subprocess.run([sh, str(app / "add-to-path.sh")], env=env, check=True, capture_output=True)
    rc = (home / ".bashrc").read_text()
    assert rc.startswith("keep me\n") and rc.count("added by PBrokkR") == 1
    subprocess.run([sh, str(app / "add-to-path.sh"), "--remove"], env=env, check=True, capture_output=True)
    assert (home / ".bashrc").read_text() == "keep me\n"
