"""Engine export profiles (pbrgen/profiles.py): channel order, normal Y sign, names, colour spaces, notes, parity."""
import contextlib
import io as std_io
import json
import os
import sys
import tempfile

import numpy as np
import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from pbrgen import cli, exr, io, pipeline, profiles  # noqa: E402
from pbrgen.params import Params, load_json  # noqa: E402
from test_server import get_json, running_server  # noqa: E402

ENGINES = ("unity_urp", "unity_hdrp", "unreal", "godot")
# File names per profile for prefix "Rock" with a photo input (the spec of the round 3 plan).
EXPECTED_FILES = {
    "unity_urp": ["Rock_BaseMap.png", "Rock_Normal.png", "Rock_MetallicSmoothness.png", "Rock_Occlusion.png",
                  "Rock_Height.png"],
    "unity_hdrp": ["Rock_BaseColor.png", "Rock_Normal.png", "Rock_MaskMap.png", "Rock_Height.png"],
    "unreal": ["T_Rock_BC.png", "T_Rock_N.png", "T_Rock_ORM.png", "T_Rock_H.png"],
    "godot": ["Rock_albedo.png", "Rock_normal.png", "Rock_orm.png", "Rock_height.exr"],
}
AO, ROUGH, METAL = 0.2, 0.6, 0.8


def dome(size=64):
    y, x = np.mgrid[0:size, 0:size] / float(size) - 0.5
    return np.clip(1.0 - 4.0 * (x * x + y * y), 0.0, 1.0).astype(np.float32)


def constant_maps(size=32):
    """Maps with known constants, as the pipeline would hand them to the export layer."""
    height = dome(size)
    flat_normal = np.dstack([np.full((size, size), 0.5), np.full((size, size), 0.5), np.ones((size, size))])
    return {"height": height, "normal": flat_normal.astype(np.float32),
            "ao": np.full((size, size), AO, np.float32), "roughness": np.full((size, size), ROUGH, np.float32),
            "albedo": np.full((size, size, 3), 0.25, np.float32)}


def _written(profile, tmp, maps=None, **extra):
    p = Params(output_prefix="Rock", export_profile=profile, metallic=METAL, input_kind="photo", **extra)
    return p, pipeline.write_outputs(maps or constant_maps(), tmp, p)


@pytest.mark.parametrize("profile", ENGINES)
def test_files_are_named_as_specified(profile):
    with tempfile.TemporaryDirectory() as tmp:
        _, written = _written(profile, tmp)
        files = [os.path.basename(path) for key, path in written.items() if key not in ("manifest", "notes")]
        assert files == EXPECTED_FILES[profile]
        assert os.path.basename(written["notes"]) == "Rock_IMPORT_NOTES.md"
        assert os.path.basename(written["manifest"]) == "Rock_manifest.json"


def _pixel(path):
    data = io.load_image(path)
    return data[3, 5] if data.ndim == 3 else np.array([data[3, 5]])


@pytest.mark.parametrize("profile, role, expected", [
    ("unity_urp", "metallic_smoothness", (METAL, 0.0, 0.0, 1.0 - ROUGH)),
    ("unity_urp", "occlusion", (AO,)),
    ("unity_hdrp", "mask_map", (METAL, AO, 1.0, 1.0 - ROUGH)),
    ("unreal", "orm", (AO, ROUGH, METAL)),
    ("godot", "orm", (AO, ROUGH, METAL)),
])
def test_channel_order_matches_the_spec(profile, role, expected):
    with tempfile.TemporaryDirectory() as tmp:
        _, written = _written(profile, tmp)
        assert np.allclose(_pixel(written[role]), expected, atol=0.6 / 255.0), (profile, role)


@pytest.mark.parametrize("profile, green_up", [("standalone", True), ("unity_urp", True), ("unity_hdrp", True),
                                               ("unreal", False), ("godot", True)])
def test_normal_green_sign_per_engine(profile, green_up):
    """A dome: above its centre the surface faces up the texture (+v). OpenGL stores that as green > 0.5,
    DirectX as green < 0.5. The source normals are OpenGL; Unreal's export flips them."""
    with tempfile.TemporaryDirectory() as tmp:
        p = Params(output_prefix="Rock", export_profile=profile, reference_size=0, normal_strength=40.0)
        written = pipeline.write_outputs(pipeline.run_array(p, dome(64)), tmp, p)
        normal = io.load_image(written["normal"])
        green = normal[16, 32, 1]  # a quarter from the top, centred: the slope faces up the texture
        assert (green > 0.55) == green_up and (green < 0.45) == (not green_up), (profile, green)
        with open(written["manifest"], encoding="utf-8") as fh:
            manifest = json.load(fh)
        assert manifest["normal_convention"] == ("opengl" if green_up else "directx")


@pytest.mark.parametrize("profile", ENGINES)
def test_manifest_records_colour_space_bits_and_import_settings(profile):
    with tempfile.TemporaryDirectory() as tmp:
        p, written = _written(profile, tmp)
        with open(written["manifest"], encoding="utf-8") as fh:
            manifest = json.load(fh)
        assert manifest["profile"] == profile
        rows = {row["map"]: row for row in manifest["files"]}
        assert rows["base_color"]["color_space"] == "sRGB"
        for role, row in rows.items():
            if role != "base_color":
                assert row["color_space"] == "linear", (profile, role)
            assert row["import"]["compression"] and row["import"]["material_slot"]
        if profile == "godot":  # Godot imports a 16-bit PNG as 8 bits: the height is a float EXR
            assert rows["height"]["bit_depth"] == 32
            assert np.allclose(exr.read_exr(written["height"]), constant_maps()["height"])
        else:
            assert rows["height"]["bit_depth"] == 16
            from PIL import Image
            assert Image.open(written["height"]).mode.startswith("I;16")  # 16-bit even if height_bits were 8
        assert rows["normal"]["normal_convention"] == profiles.output_convention(p)


@pytest.mark.parametrize("profile", ENGINES)
def test_import_notes_list_every_file_and_the_settings(profile):
    with tempfile.TemporaryDirectory() as tmp:
        _, written = _written(profile, tmp)
        with open(written["notes"], encoding="utf-8") as fh:
            notes = fh.read()
        for name in EXPECTED_FILES[profile]:
            assert f"`{name}`" in notes
        assert "sRGB" in notes and "linear" in notes and "## Material" in notes
        convention = "directx" if profile == "unreal" else "opengl"
        assert f"Normal convention: **{convention}**" in notes


def test_height_input_has_no_base_colour_and_says_so():
    with tempfile.TemporaryDirectory() as tmp:
        p = Params(output_prefix="Foam", export_profile="unity_hdrp", ao_enabled=False, roughness_enabled=False)
        written = pipeline.write_outputs(pipeline.run_array(p, dome(32)), tmp, p)
        assert "base_color" not in written and {"normal", "mask_map", "height"} <= set(written)
        with open(written["notes"], encoding="utf-8") as fh:
            assert "No base colour file" in fh.read()


def test_engine_profiles_ignore_the_standalone_switches():
    maps = pipeline.run_array(Params(export_profile="godot", normal_enabled=False, ao_enabled=False,
                                     roughness_enabled=False, input_kind="photo"),
                              np.random.default_rng(2).random((32, 32, 3)).astype(np.float32))
    assert {"normal", "ao", "roughness", "albedo", "height"} <= set(maps)


def test_planned_files_match_what_is_written():
    with tempfile.TemporaryDirectory() as tmp:
        for profile in ("standalone",) + ENGINES:
            p = Params(output_prefix="Rock", export_profile=profile, input_kind="photo")
            maps = pipeline.run_array(p, np.random.default_rng(3).random((32, 32, 3)).astype(np.float32))
            planned = pipeline.planned_files(maps, p)
            written = pipeline.export(maps, os.path.join(tmp, profile), p)
            assert planned == [os.path.basename(path) for path in written.values()], profile


def test_cli_profile_flag_and_params_notes():
    with tempfile.TemporaryDirectory() as tmp:
        source = os.path.join(tmp, "dome.png")
        io.save_png(source, dome(64), 16)
        with contextlib.redirect_stdout(std_io.StringIO()):
            assert cli.main(["generate", source, "-o", tmp, "--profile", "unreal"]) == 0
        assert os.path.isfile(os.path.join(tmp, "T_dome_N.png")) and os.path.isfile(os.path.join(tmp, "T_dome_H.png"))
        with open(os.path.join(tmp, "dome_params.json"), encoding="utf-8") as fh:
            meta = json.load(fh)["$output"]
        assert meta["profile"] == "unreal" and meta["normal_convention"].startswith("directx")
        assert load_json(os.path.join(tmp, "dome_params.json")).export_profile == "unreal"


def test_profiles_endpoint_and_planned_files_in_run():
    with running_server() as (base, tmp):
        status, listing = get_json(base, "/api/profiles")
        assert status == 200 and list(listing) == list(profiles.PROFILE_KEYS)
        assert listing["unreal"]["normal_convention"] == "directx" and listing["godot"]["summary_pt"]
        path = os.path.join(tmp, "dome.png")
        io.save_png(path, dome(64), 16)
        with open(path, "rb") as fh:
            info = get_json(base, "/api/upload", fh.read(), headers={"X-Filename": "dome.png"})[1]
        result = get_json(base, "/api/run", {"upload_id": info["id"], "params": {"export_profile": "unity_urp"},
                                             "preview_size": 32})[1]
        assert result["files"][:2] == ["dome_Normal.png", "dome_MetallicSmoothness.png"]
        assert result["files"][-3:] == ["dome_manifest.json", "dome_IMPORT_NOTES.md", "dome_params.json"]


@pytest.mark.parametrize("profile", ENGINES)
def test_export_matches_cli_byte_for_byte_per_profile(profile):
    with running_server() as (base, tmp):
        source = os.path.join(tmp, "photo.png")
        io.save_png(source, np.random.default_rng(7).random((96, 96, 3)), 8)
        with open(source, "rb") as fh:
            info = get_json(base, "/api/upload", fh.read(), headers={"X-Filename": "photo.png"})[1]
        params = {"input_kind": "photo", "seam_mode": "offset_blend", "export_profile": profile, "metallic": 0.3}
        status, exported = get_json(base, "/api/export", {"upload_id": info["id"], "params": params})
        assert status == 200, exported
        cli_out = os.path.join(tmp, "cli")
        with contextlib.redirect_stdout(std_io.StringIO()):
            assert cli.main(["generate", source, "-o", cli_out, "-p", exported["files"]["params"]]) == 0
        assert set(os.listdir(cli_out)) == {os.path.basename(p) for p in exported["files"].values()}
        for name, path in exported["files"].items():
            with open(path, "rb") as a, open(os.path.join(cli_out, os.path.basename(path)), "rb") as b:
                assert a.read() == b.read(), (profile, name)
