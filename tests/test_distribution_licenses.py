"""Check the notices delivered with the frozen applications and standalone integrations."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_desktop_notices():
    spec = (ROOT / "packaging" / "pbrokkr.spec").read_text(encoding="utf-8")
    for name in ("LICENSE", "SOURCE.md"):
        assert f'(os.path.join(ROOT, "{name}"), ".")' in spec
    assert "Version 3, 29 June 2007" in (ROOT / "LICENSE").read_text(encoding="utf-8")
    assert "https://github.com/SimStm/PBrokkR/releases" in (ROOT / "SOURCE.md").read_text(encoding="utf-8")
