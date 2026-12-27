"""The documentation site (docs/site) stays in step with the code: generated reference pages are current, both
languages follow the documentation style, and every image and link of a page exists (check-locales.mjs)."""
import os
import shutil
import subprocess
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, "docs", "site")


def test_generated_reference_pages_are_current():
    result = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "docs_reference.py"), "--check"],
                            capture_output=True, text=True)
    assert result.returncode == 0, result.stdout + result.stderr


def test_pages_follow_the_style_in_both_languages():
    node = shutil.which("node")
    if not node:
        pytest.skip("Node is not installed")
    result = subprocess.run([node, os.path.join(SITE, "scripts", "check-locales.mjs")], capture_output=True, text=True)
    assert result.returncode == 0, result.stdout + result.stderr


def test_every_mcp_tool_and_parameter_is_documented():
    from pbrgen import mcp_server
    from pbrgen.params import describe

    for folder in (SITE, os.path.join(SITE, "pt-BR")):
        with open(os.path.join(folder, "mcp", "tools.md"), encoding="utf-8") as fh:
            tools = fh.read()
        params = ""
        for name in os.listdir(os.path.join(folder, "params")):
            with open(os.path.join(folder, "params", name), encoding="utf-8") as fh:
                params += fh.read()
        assert all(f"## {tool['name']}\n" in tools for tool in mcp_server.TOOLS)
        assert all(f"| `{key}` |" in params for key in describe())
