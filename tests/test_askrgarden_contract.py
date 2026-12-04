"""What AskrGarden's "Make with PBrokkR" dialog (TreeGenerator, treegen/pbrgen.py) relies on. Changing any of these
breaks that dialog: agree it with the AskrGarden side first (knowledge/product/texture-pack.md)."""
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def run(*args):
    env = dict(os.environ, PYTHONPATH=ROOT)
    return subprocess.run([sys.executable, "-m", "pbrgen", *args], capture_output=True, text=True, env=env, cwd=ROOT)


def test_params_json_keeps_the_fields_the_dialog_is_built_from():
    result = run("params", "--json")
    assert result.returncode == 0, result.stderr
    info = json.loads(result.stdout)
    for key in ("normal_strength", "seam_mode", "texpack_kind", "texpack_name"):
        assert {"default", "choices", "range", "help_en", "help_pt", "tip_en", "tip_pt"} <= set(info[key])


def test_generate_takes_pack_kind_and_name_and_writes_the_manifest(tmp_path):
    result = run("generate", "--kind", "procedural", "-p", "proc_ropes", "--size", "64", "--pack", "bark",
                 "--set", "texpack_name=oak_bark", "-o", str(tmp_path))
    assert result.returncode == 0, result.stderr
    names = os.listdir(tmp_path)
    manifest = [n for n in names if n.endswith("_manifest.json")]
    assert len(manifest) == 1 and any(n.endswith(".pbrpack") for n in names)
    with open(tmp_path / manifest[0], encoding="utf-8") as fh:
        data = json.load(fh)
    assert data["files"] and {"map", "file", "channels", "bit_depth", "color_space"} <= set(data["files"][0])
