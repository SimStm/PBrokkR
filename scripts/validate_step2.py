"""Step 2 validation: seamless input, height from a photo, height from a normal map.

Writes every map to out/step2/<case>/, a labelled contact sheet to out/step2/sheet.png, timings at 1024 and 2048
to out/step2/report.json, and prints the report.

    .venv\\Scripts\\python scripts\\validate_step2.py
"""
import json
import os
import sys
import time

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from pbrgen import filters, io, pipeline  # noqa: E402
from pbrgen.params import Params  # noqa: E402
from pbrgen.sheet import contact_sheet, lit_preview  # noqa: E402

# Sample textures and capture folders come from the Driver2Driving project (a sibling checkout by default).
D2D = os.environ.get("PBRGEN_D2D_ROOT", os.path.join(os.path.dirname(ROOT), "Driver2Driving", "Driver2Driving"))
AWP = os.path.join(D2D, "Assets", "ArcadeWeatherPhysics")
PHOTO = os.path.join(AWP, r"Samples\Demo\Reef\Textures\AWPReef_Rock_Source.png")
HEIGHT = os.path.join(AWP, r"Defaults\Textures\AWPFoamMatHeight.png")
COLUMNS = ("source", "seamless source", "estimated height", "normal", "ao", "lit 2x2")


def corr(a, b):
    a, b = a.ravel() - a.mean(), b.ravel() - b.mean()
    return float((a @ b) / np.sqrt((a @ a) * (b @ b)))


def run_case(name, image, params, out_dir):
    timings, extras = {}, {}
    start = time.perf_counter()
    maps = pipeline.run_array(params, image, timings, extras)
    seconds = time.perf_counter() - start
    pipeline.write_outputs(maps, os.path.join(out_dir, name), params)
    albedo = extras["seamless_source"] if params.input_kind == "photo" and image.ndim == 3 else None
    row = {
        "source": extras["source"],
        "seamless source": extras["seamless_source"],
        "estimated height": maps["height"],
        "normal": maps["normal"],
        "ao": maps["ao"],
        "lit 2x2": lit_preview(maps["normal"], maps["ao"], albedo, params.normal_convention),
    }
    source_gray = io.to_gray(extras["source"]) if extras["source"].ndim == 3 else extras["source"]
    report = {
        "case": name,
        "size": maps["height"].shape[1],
        "total_s": round(seconds, 3),
        "steps_s": {k: round(v, 3) for k, v in timings.items()},
        "seam_ratio_source": round(filters.seam_ratio(source_gray), 3),
        "seam_ratio_height": round(filters.seam_ratio(maps["height"]), 3),
        "seam_ratio_normal_x": round(filters.seam_ratio(maps["normal"][..., 0]), 3),
    }
    return maps, row, report


def main():
    out_dir = os.path.join(ROOT, "out", "step2")
    os.makedirs(out_dir, exist_ok=True)
    rows, reports = [], []

    photo = io.load_image(PHOTO)
    photo_params = Params(output_prefix="Rock", input_kind="photo", seam_mode="offset_blend", albedo_enabled=True,
                          photo_crevice_strength=0.3, normal_strength=8.0, ao_strength=1.5,
                          height_low_percentile=1.0, height_high_percentile=99.0)
    photo_maps, row, report = run_case("photo_rock", photo, photo_params, out_dir)
    rows.append(("photo (AWPReef_Rock_Source) -> estimated height, offset_blend", row))
    reports.append(report)

    height = io.load_image(HEIGHT)
    height_params = Params(output_prefix="Foam", input_kind="height", seam_mode="offset_blend")
    _, row, report = run_case("height_foam", height, height_params, out_dir)
    rows.append(("height (AWPFoamMatHeight) + offset_blend", row))
    reports.append(report)

    normal_params = Params(**dict(photo_params.to_dict(), output_prefix="RockFromNormal", input_kind="normal",
                                  seam_mode="none", albedo_enabled=False))
    normal_maps, row, report = run_case("normal_roundtrip", photo_maps["normal"], normal_params, out_dir)
    report["corr_with_photo_height"] = round(corr(normal_maps["height"], photo_maps["height"]), 4)
    report["normal_mean_abs_diff"] = round(float(np.abs(normal_maps["normal"] - photo_maps["normal"]).mean()), 4)
    rows.append((f"normal of row 1 -> integrated height (corr {report['corr_with_photo_height']:.3f})", row))
    reports.append(report)

    # Same cases at 2048, timings only.
    for name, image, p in (("photo_rock", photo, photo_params), ("height_foam", height, height_params)):
        p2 = Params(**dict(p.to_dict(), resize=2048))
        timings = {}
        start = time.perf_counter()
        pipeline.run_array(p2, image, timings)
        reports.append({"case": name, "size": 2048, "total_s": round(time.perf_counter() - start, 3),
                        "steps_s": {k: round(v, 3) for k, v in timings.items()}})

    sheet = contact_sheet(rows, os.path.join(out_dir, "sheet.png"), columns=COLUMNS)
    with open(os.path.join(out_dir, "report.json"), "w", encoding="utf-8") as fh:
        json.dump(reports, fh, indent=2)
    print(json.dumps(reports, indent=2))
    print("sheet:", os.path.abspath(sheet))


if __name__ == "__main__":
    main()
