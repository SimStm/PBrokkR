"""Round 3 validation: export the rock photo (photo_rock preset) with every export profile and draw one labelled
contact sheet per profile from the files on disk (so the sheet shows what an engine would import).

    .venv\\Scripts\\python scripts\\validate_round3_profiles.py

Writes out/round3/profiles/<profile>/ (the export) and out/round3/profiles/<profile>_sheet.png, and copies a JPG of
each sheet (q85, at most 1600 px wide) to <Driver2Driving>/Captures/pbrgen/round3/.
"""
import json
import os
import sys

import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from pbrgen import cli, exr, io, pipeline, profiles  # noqa: E402
from pbrgen.sheet import contact_sheet, lit_preview  # noqa: E402

D2D = os.environ.get("PBRGEN_D2D_ROOT", os.path.join(os.path.dirname(ROOT), "Driver2Driving", "Driver2Driving"))
PHOTO = os.path.join(D2D, "Assets", "ArcadeWeatherPhysics", "Samples", "Demo", "Reef", "Textures",
                     "AWPReef_Rock_Source.png")
OUT = os.path.join(ROOT, "out", "round3", "profiles")
CAPTURES = os.path.join(D2D, "Captures", "pbrgen", "round3")


def tiles_for(rows, out_dir):
    """Sheet columns from the written files: RGB(A) as RGB, alpha as its own tile, then a lit 2x2 check."""
    columns, maps = [], {}
    normal = ao = albedo = None
    convention = "opengl"
    for row in rows:
        path = os.path.join(out_dir, row["file"])
        data = exr.read_exr(path) if path.endswith(".exr") else io.load_image(path)
        suffix = os.path.splitext(row["file"])[0].split("_")[-1] + (" EXR" if path.endswith(".exr") else "")
        tag = f"{row['bit_depth']}b {'sRGB' if row['color_space'] == 'sRGB' else 'lin'}"
        if isinstance(row["channels"], dict):  # a packed file: the RGB, then every channel with its source
            label = f"{suffix} RGB {tag}"
            columns.append(label)
            maps[label] = data[..., :3]
            for index, (channel, source) in enumerate(row["channels"].items()):
                name = f"{suffix}.{channel} = {source}"
                columns.append(name)
                maps[name] = data[..., index]
        else:
            short = {"opengl": " GL", "directx": " DX"}.get(row.get("normal_convention"), "")
            label = f"{suffix} {tag}{short}"
            columns.append(label)
            maps[label] = data
        if row["map"] == "normal":
            normal, convention = data, row.get("normal_convention", "opengl")
        elif row["map"] in ("ao", "occlusion"):
            ao = data
        elif row["map"] in ("orm",):
            ao = data[..., 0]
        elif row["map"] == "mask_map":
            ao = data[..., 1]
        elif row["map"] in ("albedo", "base_color"):
            albedo = data
    if normal is not None:
        columns.append("lit 2x2 (as imported)")
        maps["lit 2x2 (as imported)"] = lit_preview(normal, ao, albedo, convention)
    return columns, maps


def main():
    os.makedirs(CAPTURES, exist_ok=True)
    report = {}
    for key in profiles.PROFILE_KEYS:
        params = cli.build_params("photo_rock", {"export_profile": key}, default_prefix="Rock")
        out_dir = os.path.join(OUT, key)
        warnings = []
        maps = pipeline.run(params, PHOTO, warnings=warnings)
        written = pipeline.export(maps, out_dir, params)
        with open(written["manifest"], encoding="utf-8") as fh:
            rows = json.load(fh)["files"]
        columns, sheet_maps = tiles_for(rows, out_dir)
        profile = profiles.get(key)
        label = (f"{key}: {profile.label_en}  |  Rock photo, photo_rock preset, {maps['height'].shape[1]} px  |  "
                 f"normal {profiles.output_convention(params)}")
        sheet_path = os.path.join(OUT, f"{key}_sheet.png")
        contact_sheet([(label, sheet_maps)], sheet_path, columns=columns, max_width=2048)
        jpg = os.path.join(CAPTURES, f"profile_{key}.jpg")
        image = Image.open(sheet_path).convert("RGB")
        if image.width > 1600:
            image = image.resize((1600, round(image.height * 1600 / image.width)), Image.LANCZOS)
        image.save(jpg, quality=85)
        report[key] = {"files": [os.path.basename(p) for p in written.values()], "sheet": sheet_path, "jpg": jpg,
                       "warnings": [w["code"] for w in warnings]}
        print(f"{key:<11} {len(rows)} maps -> {out_dir}\n            sheet {jpg}")
    with open(os.path.join(OUT, "report.json"), "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2)
    return 0


if __name__ == "__main__":
    sys.exit(main())
