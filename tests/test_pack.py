"""Texture packs (.pbrpack, pbrgen/pack.py): container, descriptor, determinism, and the import in AskrGarden."""
import contextlib
import io as std_io
import json
import os
import subprocess
import sys
import tempfile
import zipfile

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from pbrgen import __version__, cli, pack  # noqa: E402
from pbrgen.params import Params  # noqa: E402

# AskrGarden (package treegen) lives in a sibling checkout; PBRGEN_TREEGEN_ROOT points elsewhere.
TREEGEN = os.environ.get("PBRGEN_TREEGEN_ROOT", os.path.join(os.path.dirname(ROOT), "TreeGenerator"))
TREEGEN_PYTHON = os.path.join(TREEGEN, ".venv", "Scripts" if os.name == "nt" else "bin",
                              "python.exe" if os.name == "nt" else "python")


def generate(out_dir, *extra):
    sink = std_io.StringIO()
    with contextlib.redirect_stdout(sink), contextlib.redirect_stderr(sink):
        code = cli.main(["generate", "--kind", "procedural", "-p", "proc_ropes", "--size", "128", "-o", out_dir,
                         "--set", "output_prefix=bark_ropes", *extra])
    return code, sink.getvalue()


def test_pack_holds_the_manifest_the_maps_and_a_descriptor():
    with tempfile.TemporaryDirectory() as tmp:
        code, text = generate(tmp, "--pack", "bark", "--set", "tile_size_m=0.8")
        assert code == 0, text
        path = os.path.join(tmp, "bark_ropes.pbrpack")
        with zipfile.ZipFile(path) as archive:
            infos = archive.infolist()
            names = [i.filename for i in infos]
            with open(os.path.join(tmp, "bark_ropes_manifest.json"), "rb") as fh:
                on_disk = fh.read()
            assert archive.read("bark_ropes_manifest.json") == on_disk  # byte for byte, nothing added
            manifest = json.loads(on_disk)
            descriptor = json.loads(archive.read("pbrpack.json"))
            for row in manifest["files"]:
                assert archive.read(row["file"]).startswith(pack.PNG_SIGNATURE), row["file"]
        assert names == sorted(names) and all("/" not in n and "\\" not in n for n in names)  # flat and sorted
        assert set(names) == {"pbrpack.json", "bark_ropes_manifest.json"} | {r["file"] for r in manifest["files"]}
        assert all(i.date_time == (1980, 1, 1, 0, 0, 0) for i in infos)
        assert descriptor == {"format": "pbrpack", "pack_version": 1, "generator": f"pbrgen {__version__}",
                              "name": "bark_ropes", "kind": "bark", "manifest": "bark_ropes_manifest.json",
                              "material": {"tile_size_m": 0.8}}
        # The run is reproducible from its own params file, pack included.
        with open(os.path.join(tmp, "bark_ropes_params.json"), encoding="utf-8") as fh:
            saved = json.load(fh)
        assert saved["texpack_enabled"] is True and saved["texpack_kind"] == "bark"


def test_pack_is_deterministic_and_off_by_default():
    with tempfile.TemporaryDirectory() as tmp:
        a, b, c = (os.path.join(tmp, n) for n in "abc")
        assert generate(a, "--pack", "ground")[0] == 0 and generate(b, "--pack", "ground")[0] == 0
        with open(os.path.join(a, "bark_ropes.pbrpack"), "rb") as fa, open(os.path.join(b, "bark_ropes.pbrpack"), "rb") as fb:
            assert fa.read() == fb.read()
        assert generate(c)[0] == 0 and not os.path.exists(os.path.join(c, "bark_ropes.pbrpack"))


def test_material_block_and_atlas():
    leaf = Params.from_dict({"texpack_enabled": True, "texpack_kind": "leaf", "texpack_translucency": 0.4,
                             "texpack_atlas": "0,0,0.5,1; 0.5 0 1 1", "texpack_name": "oak.leaf"})
    assert pack.material_block(leaf) == {"alpha_cutoff": 0.5, "atlas": [[0.0, 0.0, 0.5, 1.0], [0.5, 0.0, 1.0, 1.0]],
                                         "translucency_factor": 0.4}  # mask and two-sided come from the kind
    assert pack.descriptor(leaf, "x_manifest.json")["name"] == "oak.leaf"
    forced = Params.from_dict({"texpack_alpha_mode": "mask", "texpack_alpha_cutoff": 0.3,
                               "texpack_double_sided": "on"})
    assert pack.material_block(forced) == {"alpha_mode": "mask", "alpha_cutoff": 0.3, "double_sided": True}
    assert pack.material_block(Params()) == {}
    for bad in ({"texpack_atlas": "0,0,1"}, {"texpack_atlas": "0.5,0,0.2,1"}, {"texpack_name": "a/b"},
                {"height_format": "exr_float"}, {"export_profile": "godot"}, {"texpack_alpha_cutoff": 2.0}):
        with pytest.raises(ValueError):
            Params.from_dict({"texpack_enabled": True, **bad})
    assert Params.from_dict({"height_format": "exr_float"}).texpack_enabled is False  # only checked for a pack


def test_cli_refuses_a_pack_of_non_png_maps():
    with tempfile.TemporaryDirectory() as tmp:
        code, _ = generate(tmp, "--pack", "--set", "height_format=exr_half")
        assert code == 2 and not os.listdir(tmp)


@pytest.mark.skipif(not os.path.isfile(TREEGEN_PYTHON), reason="no AskrGarden (TreeGenerator) checkout with a venv")
def test_pack_imports_in_askrgarden():
    """The acceptance test of the roadmap item: a pack exported here is read by AskrGarden's own importer."""
    with tempfile.TemporaryDirectory() as tmp:
        assert generate(tmp, "--pack", "bark", "--set", "tile_size_m=0.8")[0] == 0
        done = subprocess.run([TREEGEN_PYTHON, "-m", "treegen", "import", os.path.join(tmp, "bark_ropes.pbrpack")],
                              cwd=TREEGEN, capture_output=True, text=True, timeout=120)
        assert done.returncode == 0, done.stderr
        info = json.loads(done.stdout)
        assert info["kind"] == "bark" and info["pack_version"] == 1 and info["generator"] == f"pbrgen {__version__}"
        assert info["notes"] == [] and info["skipped"] == []
        assert info["params"] == {"name": "bark_ropes", "alpha_mode": "opaque", "double_sided": False,
                                  "tile_size_m": 0.8, "tile_size_from_manifest": False}
        slots = info["slots"]
        assert {"height", "normal", "occlusion", "roughness"} <= set(slots)
        assert slots["normal"]["normal_convention"] == "opengl"
        assert all(slot["color_space"] == "linear" for slot in slots.values())  # no albedo in a procedural set
