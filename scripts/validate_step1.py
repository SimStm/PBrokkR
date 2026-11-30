"""Step 1 validation: runs the pipeline on a synthetic height and on a real height map, writes every map and a
labelled contact sheet to out/step1/, and prints timings.

    .venv\\Scripts\\python scripts\\validate_step1.py [extra_height.png ...]
"""
import json
import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from pbrgen import filters, io, pipeline, synthetic  # noqa: E402
from pbrgen.params import Params, load_json  # noqa: E402
from pbrgen.sheet import contact_sheet  # noqa: E402

# Sample textures and capture folders come from the Driver2Driving project (a sibling checkout by default).
D2D = os.environ.get("PBRGEN_D2D_ROOT", os.path.join(os.path.dirname(ROOT), "Driver2Driving", "Driver2Driving"))
DEFAULT_REAL = os.path.join(D2D, "Assets", "ArcadeWeatherPhysics", "Defaults", "Textures",
                            "AWPFoamMatHeight.png")


def process(label, image, params, out_dir):
    timings = {}
    start = time.perf_counter()
    maps = pipeline.run_array(params, image, timings)
    derive_seconds = time.perf_counter() - start
    start = time.perf_counter()
    written = pipeline.write_outputs(maps, out_dir, params)
    write_seconds = time.perf_counter() - start
    seams = {name: round(filters.seam_ratio(a if a.ndim == 2 else a[..., 0]), 3) for name, a in maps.items()
             if (a if a.ndim == 2 else a[..., 0]).std() > 1e-6}
    report = {
        "label": label,
        "size": list(maps["height"].shape),
        "derive_s": round(derive_seconds, 3),
        "write_s": round(write_seconds, 3),
        "steps_s": {k: round(v, 3) for k, v in timings.items()},
        "seam_ratio": seams,
        "files": sorted(os.path.basename(p) for p in written.values()),
    }
    print(json.dumps(report, indent=2))
    return maps, report


def main():
    out_dir = os.path.join(ROOT, "out", "step1")
    os.makedirs(out_dir, exist_ok=True)
    rows, reports = [], []

    synthetic_height = synthetic.bumps_and_noise(1024, seed=7)
    io.save_png(os.path.join(out_dir, "Synthetic_Source.png"), synthetic_height, 16)
    maps, report = process("synthetic 1024 (bumps + noise)", synthetic_height,
                           load_json(os.path.join(ROOT, "presets", "synthetic_smooth.json")), out_dir)
    rows.append((report["label"], maps))
    reports.append(report)

    for path in sys.argv[1:] or [DEFAULT_REAL]:
        start = time.perf_counter()
        image = io.load_image(path)
        load_seconds = time.perf_counter() - start
        name = os.path.splitext(os.path.basename(path))[0]
        maps, report = process(f"{name} {image.shape[1]}x{image.shape[0]}", image,
                               Params(**dict(load_json(os.path.join(ROOT, "presets", "default.json")).to_dict(),
                                             output_prefix=name)), out_dir)
        report["load_s"] = round(load_seconds, 3)
        rows.append((report["label"], maps))
        reports.append(report)

    sheet_path = contact_sheet(rows, os.path.join(out_dir, "sheet.png"))
    with open(os.path.join(out_dir, "report.json"), "w", encoding="utf-8") as fh:
        json.dump(reports, fh, indent=2)
    print("sheet:", os.path.abspath(sheet_path))


if __name__ == "__main__":
    main()
