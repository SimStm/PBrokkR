"""The user's library (pbrgen/library.py) and its routes: settings, file dialog, materials, thumbnails, layouts,
the export folder and the "export is up to date" status."""
import io as std_io
import json
import os
import sys
import tempfile

import numpy as np
import pytest
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from pbrgen import cli, interop, library, server, thumbnail  # noqa: E402
from test_server import get_json, request, running_server, upload_synthetic  # noqa: E402


def test_library_folder_setting_and_default():
    with tempfile.TemporaryDirectory() as tmp:
        lib = library.Library(config_dir=os.path.join(tmp, "config"))
        assert lib.root == lib.default_root and lib.root.endswith("PBrokkR")
        assert not os.path.exists(os.path.join(tmp, "config"))  # reading the default writes nothing
        target = os.path.join(tmp, "my library")
        lib.set_root(target)
        assert os.path.isdir(target)
        again = library.Library(config_dir=os.path.join(tmp, "config"))
        assert os.path.normcase(again.root) == os.path.normcase(target)
        with pytest.raises(library.LibraryError):
            lib.set_root("relative/folder")
        fixed = library.Library(os.path.join(tmp, "fixed"), os.path.join(tmp, "config"))
        assert fixed.describe()["library_fixed"] and fixed.root.endswith("fixed")  # --library wins over the setting


def test_draft_is_kept_read_and_cleared():
    with running_server() as (base, tmp):
        assert get_json(base, "/api/draft") == (200, {"exists": False})
        document = {"overrides": {"normal_strength": 9}, "upload_id": None}
        status, kept = get_json(base, "/api/draft", {"document": document, "name": "rock", "project": None})
        assert status == 200 and kept["exists"] and kept["name"] == "rock" and "document" not in kept
        assert get_json(base, "/api/draft")[1] == kept
        assert get_json(base, "/api/draft?doc=1")[1]["document"] == document
        assert get_json(base, "/api/library")[1]["categories"] == []  # a draft is not a material
        for bad in ({}, {"document": []}, {"document": "x"}):
            assert get_json(base, "/api/draft", bad)[0] == 400
        for _ in range(2):  # clearing twice is fine
            assert get_json(base, "/api/draft", {"clear": True}) == (200, {"exists": False})
        path = os.path.join(tmp, "app", "library", ".cache", "draft.json")
        for text in ("{half", "[]", '{"format": "pbrgen-draft", "version": 99, "document": {"a": 1}}'):
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(text)
            assert get_json(base, "/api/draft?doc=1") == (200, {"exists": False})


def test_an_opened_image_survives_a_server_restart():
    with running_server() as (base, tmp):
        _, info = upload_synthetic(base, tmp)
        again = server.make_server(0, out_root=os.path.join(tmp, "app"))  # a new server on the same library
        try:
            assert again.state.uploads == {}
            back = again.state.upload_info(info["id"])
            assert {k: back[k] for k in ("id", "stem", "path", "width", "guess_kind")} == \
                {k: info[k] for k in ("id", "stem", "path", "width", "guess_kind")}
            for unknown in ("0" * 16, info["id"][:8] + "0" * 8, "../../secret", "", None):
                with pytest.raises(server.ApiError):
                    again.state.upload_info(unknown)
        finally:
            again.server_close()


def test_forge_apps_are_listed_linked_and_unlinked(tmp_path, monkeypatch):
    garden = tmp_path / "AskrGarden"
    (garden / "treegen").mkdir(parents=True)
    monkeypatch.setattr(interop, "search", lambda slug: None)
    monkeypatch.setattr(interop, "probe", lambda app: app)
    found = interop.App("askrgarden", "AskrGarden", "source", garden.as_posix(), ["askrgarden-cli"])
    monkeypatch.setattr(interop, "recognise", lambda path: found)
    with running_server() as (base, _):
        assert get_json(base, "/api/apps")[1]["apps"] == []
        status, listing = get_json(base, "/api/apps", {"link": garden.as_posix()})
        assert status == 200 and listing["added"]["slug"] == "askrgarden"
        assert listing["linked"] == {"askrgarden": garden.as_posix()} and listing["apps"][0]["found_by"] == "linked"
        assert get_json(base, "/api/apps", {"unlink": "askrgarden"})[1]["linked"] == {}
        assert get_json(base, "/api/apps", {})[0] == 400


def test_names_are_made_safe():
    assert library.safe_name("  my rock. ") == "my rock"
    assert library.safe_name('a<b>:c"d') == "abcd"
    for bad in ("", "..", "con", "nul.json", None, "///"):
        with pytest.raises(library.LibraryError):
            library.safe_name(bad)
    lib = library.Library("X:/lib", "X:/cfg")
    assert lib.material_path("rock", "cliff").replace("\\", "/").endswith("lib/materials/rock/cliff.json")
    assert lib.material_path("", "cliff").replace("\\", "/").endswith("lib/materials/cliff.json")
    assert lib.thumb_path("X:/lib/materials/rock/cliff.json").replace("\\", "/").endswith(
        "lib/thumbnails/materials/rock/cliff.png")
    assert lib.thumb_path("X:/elsewhere/cliff.json") is None


def test_settings_and_browse_routes():
    with running_server() as (base, tmp):
        status, info = get_json(base, "/api/settings")
        assert status == 200 and info["name"] == "PBrokkR" and info["library_fixed"]
        assert info["library"].endswith("/app/library") and not info["library_exists"]  # nothing created yet
        os.makedirs(os.path.join(tmp, "pics", "sub"))
        Image.new("L", (4, 4)).save(os.path.join(tmp, "pics", "a.png"))
        open(os.path.join(tmp, "pics", "notes.txt"), "w").close()
        folder = os.path.join(tmp, "pics").replace("\\", "/")
        status, listing = get_json(base, f"/api/browse?dir={folder}&ext=.png,.jpg")
        assert status == 200 and listing["dirs"] == ["sub"] and [f["name"] for f in listing["files"]] == ["a.png"]
        assert listing["parent"] and listing["places"][0]["id"] == "library"
        assert any(p["id"] == "examples" for p in listing["places"])
        # A folder that does not exist yet answers its nearest parent and says so.
        status, missing = get_json(base, f"/api/browse?dir={folder}/nope/deeper")
        assert status == 200 and missing["dir"] == folder and missing["missing"].endswith("/nope/deeper")
        assert get_json(base, "/api/browse?dir=relative")[0] == 400
        # Changing the library creates the folder and is remembered by this server.
        target = os.path.join(tmp, "other").replace("\\", "/")
        status, changed = get_json(base, "/api/settings", {"library": target})
        assert status == 200 and changed["library"] == target and not changed["library_fixed"]
        assert os.path.isdir(target) and changed["settings_file"].endswith("/app/config/settings.json")
        assert os.path.isfile(changed["settings_file"])  # the test server keeps its settings in its own folder


def test_requests_from_other_sites_are_refused():
    with running_server() as (base, _):
        assert get_json(base, "/api/settings", headers={"Origin": "https://example.com"})[0] == 403
        assert get_json(base, "/api/settings", headers={"Host": "evil.example"})[0] == 403
        assert get_json(base, "/api/settings", headers={"Origin": base})[0] == 200


def test_save_and_open_a_material_with_category_source_and_thumbnail():
    with running_server() as (base, tmp):
        _, info = upload_synthetic(base, tmp)
        body = {"category": "rock", "name": "cliff face", "upload_id": info["id"],
                "params": {"normal_strength": 9.0, "output_prefix": "bumps"}}
        status, saved = get_json(base, "/api/materials/save", body)
        assert status == 200, saved
        lib = os.path.join(tmp, "app", "library")
        path = os.path.join(lib, "materials", "rock", "cliff face.json")
        assert os.path.normcase(saved["path"]) == os.path.normcase(path.replace("\\", "/")) and saved["in_library"]
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
        assert data["$material"] == {"format": "pbrgen-material", "version": 1, "name": "cliff face",
                                     "source": "cliff face_source.png"}
        assert data["normal_strength"] == 9.0 and "output_prefix" not in data  # named after the input: not saved
        assert os.path.isfile(os.path.join(lib, "materials", "rock", "cliff face_source.png"))
        assert saved["thumbnail"] and os.path.isfile(os.path.join(lib, "thumbnails", "materials", "rock", "cliff face.png"))
        assert get_json(base, "/api/materials/save", body)[0] == 409  # no silent overwrite
        assert get_json(base, "/api/materials/save", dict(body, overwrite=True))[0] == 200
        # The file is a preset: the CLI runs it with the copied source image.
        out = os.path.join(tmp, "cli")
        assert cli.main(["generate", os.path.join(lib, "materials", "rock", "cliff face_source.png"), "-p", path,
                         "-o", out, "--size", "64"]) == 0
        # The library lists it under its category, with the suggestions and the read-only examples.
        listing = get_json(base, "/api/library")[1]
        assert [(c["name"], [m["name"] for m in c["materials"]]) for c in listing["categories"]] == \
            [("rock", ["cliff face"])]
        assert "bark" in listing["suggestions"] and listing["examples"] == ["default", "foam_mat"]
        # Opening it gives the parameters back and its own image as an upload.
        status, opened = get_json(base, "/api/materials/open", {"path": saved["path"]})
        assert status == 200 and opened["params"]["normal_strength"] == 9.0 and not opened["example"]
        assert opened["upload"]["width"] == 128 and opened["upload"]["id"] == info["id"]  # same bytes, same upload
        status, png = request(base, "/api/thumb?path=" + saved["path"].replace(" ", "%20"))
        assert status == 200 and Image.open(std_io.BytesIO(png)).size == (thumbnail.SIZE, thumbnail.SIZE)
        # Anywhere else on the computer works too (a full path from the save dialog); no thumbnail is written there.
        elsewhere = os.path.join(tmp, "desk", "mine.json").replace("\\", "/")
        status, outside = get_json(base, "/api/materials/save", dict(body, path=elsewhere, category=None))
        assert status == 200 and not outside["in_library"] and not outside["thumbnail"]
        assert sorted(os.listdir(os.path.join(tmp, "desk"))) == ["mine.json", "mine_source.png"]
        # The examples are read-only, and an example opens without an image.
        blocked = os.path.join(tmp, "presets", "x.json").replace("\\", "/")
        assert get_json(base, "/api/materials/save", dict(body, path=blocked))[0] == 403
        status, example = get_json(base, "/api/materials/open", {"example": "foam_mat"})
        assert status == 200 and example["example"] and example["upload"] is None
        assert get_json(base, "/api/materials/open", {"path": "relative.json"})[0] == 400
        not_material = os.path.join(tmp, "desk", "bad.json")
        with open(not_material, "w", encoding="utf-8") as fh:
            json.dump({"hello": 1}, fh)
        assert get_json(base, "/api/materials/open", {"path": not_material.replace("\\", "/")})[0] == 400


def test_procedural_material_and_example_thumbnails():
    with running_server() as (base, tmp):
        params = {"input_kind": "procedural", "proc_generator": "billows", "resize": 128}
        status, saved = get_json(base, "/api/materials/save", {"category": "", "name": "clouds", "params": params})
        assert status == 200 and saved["source"] is None and saved["thumbnail"], saved
        opened = get_json(base, "/api/materials/open", {"path": saved["path"]})[1]
        assert opened["upload"] is None and opened["params"]["proc_generator"] == "billows"
        assert get_json(base, "/api/library")[1]["categories"][0]["name"] == ""  # saved without a category
        # A height preset has no image of its own: no thumbnail. (foam_mat is a height preset.)
        assert request(base, "/api/thumb?example=foam_mat")[0] == 404
        assert request(base, "/api/thumb?example=..%2Fx")[0] == 400


def test_thumbnail_is_a_lit_swatch():
    height = np.zeros((32, 32), dtype=np.float32)
    flat = np.dstack([np.full((32, 32), 0.5), np.full((32, 32), 0.5), np.ones((32, 32))]).astype(np.float32)
    tilted = flat.copy()
    tilted[..., 1] = 0.9  # facing up, toward the light
    dark, lit = thumbnail.shade({"height": height, "normal": flat}), thumbnail.shade({"height": height, "normal": tilted})
    assert lit.mean() > dark.mean()
    assert thumbnail.shade({"height": height, "normal": tilted}, convention="directx").mean() < dark.mean()
    red = np.zeros((32, 32, 3), dtype=np.float32)
    red[..., 0] = 1.0
    shaded = thumbnail.shade({"height": height, "normal": flat, "ao": np.ones_like(height)}, red)
    assert shaded[..., 0].mean() > 0.5 and shaded[..., 1].max() == 0.0
    assert thumbnail.png_bytes({"height": height}, size=64).startswith(b"\x89PNG")


def test_layout_files():
    with running_server() as (base, tmp):
        assert get_json(base, "/api/layouts")[1]["layouts"] == []
        document = {"format": "pbrgen-layout", "version": 1, "name": "Wide maps", "layout": {"kind": "tabs"}}
        status, saved = get_json(base, "/api/layouts", {"name": "Wide maps", "layout": document})
        assert status == 200 and saved["created"] and saved["file"].endswith("/layouts/Wide maps.json")
        assert get_json(base, "/api/layouts", {"name": "Wide maps", "layout": document})[1]["created"] is False
        listed = get_json(base, "/api/layouts")[1]["layouts"]
        assert [(item["name"], item["data"]["format"]) for item in listed] == [("Wide maps", "pbrgen-layout")]
        assert get_json(base, "/api/layouts", {"name": "../x", "layout": document})[1].get("name") == "x"
        assert get_json(base, "/api/layouts", {"name": "con", "layout": document})[0] == 400
        assert get_json(base, "/api/layouts", {"name": "ok", "layout": "text"})[0] == 400
        status, renamed = get_json(base, "/api/layouts/rename", {"name": "Wide maps", "to": "Maps"})
        assert status == 200 and renamed["name"] == "Maps"
        assert get_json(base, "/api/layouts/rename", {"name": "Maps", "to": "x"})[0] == 409
        names = {item["name"]: item["data"]["name"] for item in get_json(base, "/api/layouts")[1]["layouts"]}
        assert names["Maps"] == "Maps"  # the name inside the file follows the file
        assert get_json(base, "/api/layouts/delete", {"name": "Maps"})[0] == 200
        assert get_json(base, "/api/layouts/delete", {"name": "Maps"})[0] == 404


def test_layout_export_and_import_anywhere():
    with running_server() as (base, tmp):
        document = {"format": "pbrgen-layout", "version": 1, "name": "Mine", "layout": {"kind": "tabs"}}
        target = os.path.join(tmp, "elsewhere", "mine.json").replace("\\", "/")
        status, written = get_json(base, "/api/layouts/export", {"path": target, "layout": document})
        assert status == 200 and written["file"] == target and os.path.isfile(target)
        status, read = get_json(base, "/api/layouts/import", {"path": target})
        assert status == 200 and read["data"] == document
        assert get_json(base, "/api/layouts/export", {"path": "relative.json", "layout": document})[0] == 400
        assert get_json(base, "/api/layouts/export", {"path": target[:-5] + ".txt", "layout": document})[0] == 400
        assert get_json(base, "/api/layouts/import", {"path": target[:-5] + "_missing.json"})[0] == 404
        with open(target, "w", encoding="utf-8") as fh:
            fh.write("not json")
        assert get_json(base, "/api/layouts/import", {"path": target})[0] == 400


def test_export_folder_and_up_to_date_status():
    with running_server() as (base, tmp):
        _, info = upload_synthetic(base, tmp)
        body = {"upload_id": info["id"], "params": {"normal_strength": 5.0}}
        assert get_json(base, "/api/export/status", body)[1]["fresh"] is False
        status, exported = get_json(base, "/api/export", body)
        assert status == 200 and exported["out_dir"].replace("\\", "/").endswith("/library/exports/bumps")
        assert get_json(base, "/api/export/status", body)[1]["fresh"] is True
        # Any parameter change makes it stale; going back makes it fresh again without a new export.
        changed = dict(body, params={"normal_strength": 6.0})
        assert get_json(base, "/api/export/status", changed)[1]["fresh"] is False
        assert get_json(base, "/api/export/status", body)[1]["fresh"] is True
        # A deleted file makes it stale.
        os.remove(exported["files"]["normal"])
        assert get_json(base, "/api/export/status", body)[1]["fresh"] is False
        # Another folder (chosen in the file dialog) is its own export.
        elsewhere = os.path.join(tmp, "game", "textures").replace("\\", "/")
        chosen = dict(body, out_dir=elsewhere)
        assert get_json(base, "/api/export/status", chosen)[1]["fresh"] is False
        status, second = get_json(base, "/api/export", chosen)
        assert status == 200 and os.path.isfile(os.path.join(elsewhere, "bumps_Normal.png"))
        assert get_json(base, "/api/export/status", chosen)[1]["fresh"] is True
        assert get_json(base, "/api/export", dict(body, out_dir="relative"))[0] == 400


def test_open_image_from_a_path():
    with running_server() as (base, tmp):
        path, uploaded = upload_synthetic(base, tmp)
        status, info = get_json(base, "/api/open-image", {"path": path.replace("\\", "/")})
        assert status == 200 and info["id"] == uploaded["id"] and info["name"] == "bumps.png"
        assert get_json(base, "/api/open-image", {"path": "bumps.png"})[0] == 400
        assert get_json(base, "/api/open-image", {"path": path + ".missing.png"})[0] == 404
        assert get_json(base, "/api/open-image", {"path": os.path.join(tmp, "presets", "default.json")})[0] == 400
