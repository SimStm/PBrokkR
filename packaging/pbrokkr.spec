# PyInstaller build of PBrokkR: two programs in one folder (dist/pbrokkr/), sharing one copy of Python, numpy and
# Pillow.
#   pbrokkr      the app: local server + its window, no console (pbrgen/desktop.py gui_main)
#   pbrokkr-cli  the command line, `pbrgen` under its release name (pbrgen/desktop.py cli_main)
# web/ and presets/ travel as data next to the pbrgen package, so pbrgen finds them the way it does from source.
#
#   python -m PyInstaller --noconfirm --clean packaging/pbrokkr.spec
# On macOS the same folder is also wrapped as dist/PBrokkR.app. Installers (packaging/pbrokkr.iss for Windows, a
# .dmg of the .app for macOS) are made from this output by the release workflow.
# Used by .github/workflows/release.yml; see knowledge/product/desktop-release.md.
import os
from PyInstaller.utils.hooks import copy_metadata
import sys

ROOT = os.path.dirname(SPECPATH)  # noqa: F821 - defined by PyInstaller
EXCLUDES = ["tkinter", "pytest", "unittest", "pydoc_data", "test", "lib2to3", "IPython", "matplotlib", "scipy"]
ICON = {"win32": os.path.join(SPECPATH, "pbrokkr.ico"),  # noqa: F821 - from scripts/make_brand_assets.py
        "darwin": os.path.join(SPECPATH, "pbrokkr.icns")}.get(sys.platform)  # noqa: F821
with open(os.path.join(ROOT, "pbrgen", "__init__.py"), encoding="utf-8") as f:
    VERSION = next(line.split('"')[1] for line in f if line.startswith("__version__"))
DATAS = [
    (os.path.join(ROOT, "LICENSE"), "."),
    (os.path.join(ROOT, "SOURCE.md"), "."),
    (os.path.join(ROOT, "web"), "web"), (os.path.join(ROOT, "presets"), "presets")]
DATAS += copy_metadata("numpy")
DATAS += copy_metadata("Pillow")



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
folder = COLLECT(  # noqa: F821
    gui_exe, cli_exe, gui.binaries, gui.datas, cli.binaries, cli.datas, name="pbrokkr", upx=False)

if sys.platform == "darwin":
    # macOS also gets dist/PBrokkR.app (the .dmg installer is made from it): the same folder as an app bundle.
    # LSUIElement keeps it out of the Dock: the program is a local server, and its window is the browser's.
    BUNDLE(  # noqa: F821
        folder, name="PBrokkR.app", icon=ICON, bundle_identifier="br.dev.sims.pbrokkr", version=VERSION,
        info_plist={"CFBundleName": "PBrokkR", "CFBundleDisplayName": "PBrokkR",
                    "CFBundleShortVersionString": VERSION, "LSUIElement": True, "NSHighResolutionCapable": True})
