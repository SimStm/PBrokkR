"""The documentation site (docs/site) stays in step with the code: generated reference pages are current, both
languages have the same structure, and every image and internal link a page names exists."""
import os
import re
import shutil
import subprocess
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, "docs", "site")
SKIP = {"node_modules", ".astro", "src", "dist", ".vitepress", "public", "scripts"}


def pages():
    out = []
    for folder, dirs, files in os.walk(SITE):
        dirs[:] = [d for d in dirs if d not in SKIP]
        out += [os.path.join(folder, f) for f in files if f.endswith(".md")]
    return sorted(out)


def test_generated_reference_pages_are_current():
    result = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "docs_reference.py"), "--check"],
                            capture_output=True, text=True)
    assert result.returncode == 0, result.stdout + result.stderr


def test_both_languages_have_the_same_structure():
    node = shutil.which("node")
    if not node:
        pytest.skip("Node is not installed")
    result = subprocess.run([node, os.path.join(SITE, "scripts", "check-locales.mjs")], capture_output=True, text=True)
    assert result.returncode == 0, result.stdout + result.stderr


def test_every_image_and_internal_link_exists():
    missing = []
    for page in pages():
        with open(page, encoding="utf-8") as fh:
            text = re.sub(r"```.*?```", "", fh.read(), flags=re.S)
        for image in re.findall(r"!\[[^\]]*\]\(([^)\s]+)\)", text):
            if image.startswith("/") and not os.path.isfile(os.path.join(SITE, "public", image.lstrip("/"))):
                missing.append(f"{os.path.relpath(page, SITE)}: image {image}")
        for link in re.findall(r"(?<!!)\[[^\]]*\]\((/[^)\s#]*)(?:#[^)\s]*)?\)", text) + re.findall(r"^\s*link: (/\S*)", text, flags=re.M):
            target = os.path.join(SITE, link.strip("/").replace("/", os.sep))
            if not (os.path.isfile(target + ".md") or os.path.isfile(os.path.join(target, "index.md"))):
                missing.append(f"{os.path.relpath(page, SITE)}: link {link}")
    assert not missing, "\n".join(missing)


def test_every_mcp_tool_and_parameter_is_documented():
    from pbrgen import mcp_server
    from pbrgen.params import describe

    for folder in (SITE, os.path.join(SITE, "pt-BR")):
        with open(os.path.join(folder, "mcp", "tools.md"), encoding="utf-8") as fh:
            tools = fh.read()
        with open(os.path.join(folder, "reference", "params.md"), encoding="utf-8") as fh:
            params = fh.read()
        assert all(f"## {tool['name']}\n" in tools for tool in mcp_server.TOOLS)
        assert all(f"| `{key}` |" in params for key in describe())
