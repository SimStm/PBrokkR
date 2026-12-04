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


def test_release_zip_gets_the_path_scripts():
    with open(os.path.join(ROOT, ".github", "workflows", "release.yml"), encoding="utf-8") as f:
        workflow = f.read()
    for name in ("add-to-path.ps1", "add-to-path.cmd", "remove-from-path.cmd", "add-to-path.sh"):
        assert os.path.isfile(os.path.join(ROOT, "packaging", "path", name))
        assert f"packaging/path/{name}" in workflow
    with open(os.path.join(ROOT, "packaging", "README.md"), encoding="utf-8") as f:
        assert "add-to-path.cmd" in f.read()


def _folder_with_cli(tmp_path, exe):
    folder = tmp_path / "PBrokkR 1.0"  # a space, as in "Program Files"
    folder.mkdir()
    cli = folder / exe
    cli.write_text("#!/bin/sh\necho cli\n")
    cli.chmod(0o755)
    return folder


@pytest.mark.skipif(os.name != "nt", reason="the Windows PATH script")
def test_windows_path_script_adds_and_removes_on_a_scratch_key(tmp_path):
    import shutil
    import winreg
    folder = _folder_with_cli(tmp_path, "pbrokkr-cli.exe")
    shutil.copy(os.path.join(ROOT, "packaging", "path", "add-to-path.ps1"), folder)
    key = r"Software\PBrokkR-test-path"
    env = dict(os.environ, PBROKKR_PATH_KEY=key)
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, key) as k:
        winreg.SetValueEx(k, "Path", 0, winreg.REG_EXPAND_SZ, r"%USERPROFILE%\bin;C:\Tools")

    def run(*extra):
        subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
                        str(folder / "add-to-path.ps1"), *extra], env=env, check=True, capture_output=True)
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, key) as k:
            return winreg.QueryValueEx(k, "Path")

    try:
        value, kind = run()
        assert kind == winreg.REG_EXPAND_SZ
        assert value == rf"%USERPROFILE%\bin;C:\Tools;{folder}"  # other entries kept unexpanded
        assert run()[0] == value  # twice adds once
        assert run("-Remove")[0] == r"%USERPROFILE%\bin;C:\Tools"
    finally:
        winreg.DeleteKey(winreg.HKEY_CURRENT_USER, key)


@pytest.mark.skipif(os.name == "nt", reason="the macOS / Linux PATH script")
def test_posix_path_script_writes_launchers_and_removes_them(tmp_path):
    import shutil
    folder = _folder_with_cli(tmp_path, "pbrokkr-cli")
    shutil.copy(os.path.join(ROOT, "packaging", "path", "add-to-path.sh"), folder)
    home = tmp_path / "home"
    home.mkdir()
    env = dict(os.environ, HOME=str(home), SHELL="/bin/zsh", PATH="/usr/bin:/bin")
    subprocess.run(["sh", str(folder / "add-to-path.sh")], env=env, check=True, capture_output=True)
    launcher = home / ".local" / "bin" / "pbrokkr-cli"
    assert subprocess.run([str(launcher)], capture_output=True, text=True).stdout == "cli\n"
    rc = (home / ".zshrc").read_text()
    assert rc.count("PBrokkR") == 1 and ".local/bin" in rc
    subprocess.run(["sh", str(folder / "add-to-path.sh")], env=env, check=True, capture_output=True)
    assert (home / ".zshrc").read_text().count("PBrokkR") == 1  # twice adds once
    subprocess.run(["sh", str(folder / "add-to-path.sh"), "--remove"], env=env, check=True, capture_output=True)
    assert not launcher.exists() and "PBrokkR" not in (home / ".zshrc").read_text()
