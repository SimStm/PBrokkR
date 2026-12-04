"""The dock layout rules of web/layout.js (resize that pushes, edge docking, drop targets, layout files), checked in
Node by tests/js/check_layout.mjs. scripts/ui_smoke.py checks the same rules with real pointer drags in a browser."""
import os
import shutil
import subprocess

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def test_js_layout_rules():
    node = shutil.which("node")
    if not node:
        pytest.skip("Node.js not installed: scripts/ui_smoke.py drives the dock in the browser instead")
    result = subprocess.run([node, os.path.join(ROOT, "tests", "js", "check_layout.mjs")], capture_output=True,
                            text=True, timeout=60)
    assert result.returncode == 0, result.stdout + result.stderr


def test_every_panel_and_ui_string_exists_in_both_languages():
    """A panel the layout names needs an element in index.html, and every UI string exists in pt and en."""
    import re
    with open(os.path.join(ROOT, "web", "layout.js"), encoding="utf-8") as fh:
        panels = re.findall(r'"(\w+)"', re.search(r"export const PANELS = \[(.*?)\]", fh.read()).group(1))
    with open(os.path.join(ROOT, "web", "workspace.js"), encoding="utf-8") as fh:
        elements = dict(re.findall(r'(\w+): "([\w-]+)"', re.search(r"PANEL_ELEMENTS = \{(.*?)\}", fh.read(), re.S).group(1)))
    with open(os.path.join(ROOT, "web", "index.html"), encoding="utf-8") as fh:
        html = fh.read()
    assert sorted(elements) == sorted(panels)
    for panel in panels:
        assert f'id="{elements[panel]}"' in html, panel
    with open(os.path.join(ROOT, "web", "i18n.js"), encoding="utf-8") as fh:
        source = fh.read()
    pt, en = source.split("\n  en: {", 1)
    keys = lambda block: set(re.findall(r'^\s*"([^"]+)":', block, re.M))  # noqa: E731
    assert keys(pt) == keys(en)
    for panel in panels:
        assert f'"panel.{panel}"' in pt
    # Every literal t("key") of the UI code, and every data-i18n key of the page, has a string.
    used = set(re.findall(r'data-i18n(?:-[a-z]+)?="([^"]+)"', html))
    for name in os.listdir(os.path.join(ROOT, "web")):
        if name.endswith(".js") and name != "i18n.js":
            with open(os.path.join(ROOT, "web", name), encoding="utf-8") as fh:
                used |= set(re.findall(r'\bt\(\s*"([^"]+)"', fh.read()))
    assert not used - keys(pt), sorted(used - keys(pt))
