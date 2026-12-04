# PyInstaller build of PBrokkR: two programs in one folder (dist/pbrokkr/), sharing one copy of Python, numpy and
# Pillow.
#   pbrokkr      the app: local server + its window, no console (pbrgen/desktop.py gui_main)
#   pbrokkr-cli  the command line, `pbrgen` under its release name (pbrgen/desktop.py cli_main)
# web/ and presets/ travel as data next to the pbrgen package, so pbrgen finds them the way it does from source.
#
#   python -m PyInstaller --noconfirm --clean packaging/pbrokkr.spec
# Used by .github/workflows/release.yml; see knowledge/product/desktop-release.md.
import os
import sys

ROOT = os.path.dirname(SPECPATH)  # noqa: F821 - defined by PyInstaller
EXCLUDES = ["tkinter", "pytest", "unittest", "pydoc_data", "test", "lib2to3", "IPython", "matplotlib", "scipy"]
ICON = {"win32": os.path.join(SPECPATH, "pbrokkr.ico"),  # noqa: F821 - from scripts/make_brand_assets.py
        "darwin": os.path.join(SPECPATH, "pbrokkr.icns")}.get(sys.platform)  # noqa: F821
DATAS = [(os.path.join(ROOT, "web"), "web"), (os.path.join(ROOT, "presets"), "presets")]


def analysis(script):
    return Analysis(  # noqa: F821
        [os.path.join(SPECPATH, script)], pathex=[ROOT], datas=DATAS, excludes=EXCLUDES,  # noqa: F821
        hiddenimports=["pbrgen.procedural"], noarchive=False)


gui = analysis("pbrokkr_gui.py")
cli = analysis("pbrokkr_cli.py")
gui_exe = EXE(  # noqa: F821
    PYZ(gui.pure), gui.scripts, [], exclude_binaries=True, name="pbrokkr", console=False,  # noqa: F821
    icon=ICON, upx=False, contents_directory="_internal")
cli_exe = EXE(  # noqa: F821
    PYZ(cli.pure), cli.scripts, [], exclude_binaries=True, name="pbrokkr-cli", console=True,  # noqa: F821
    icon=ICON, upx=False, contents_directory="_internal")
COLLECT(  # noqa: F821
    gui_exe, cli_exe, gui.binaries, gui.datas, cli.binaries, cli.datas, name="pbrokkr", upx=False)
