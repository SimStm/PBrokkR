"""Round 3, step 5 validation: one labelled sheet per procedural preset (proc_bubbles, proc_ropes, proc_billows,
proc_foam_mix): height, normal, AO and a lit 2x2, plus timings.

    .venv\\Scripts\\python scripts\\validate_round3_procedural.py

Writes out/round3/procedural/<preset>.png and JPGs (q85, at most 1600 px) to <Driver2Driving>/Captures/pbrgen/round3/.
"""
import json
import os
import sys
import time

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from pbrgen import cli, filters, pipeline  # noqa: E402
from pbrgen.sheet import contact_sheet, lit_preview  # noqa: E402

D2D = os.environ.get("PBRGEN_D2D_ROOT", os.path.join(os.path.dirname(ROOT), "Driver2Driving", "Driver2Driving"))
OUT = os.path.join(ROOT, "out", "round3", "procedural")
CAPTURES = os.path.join(D2D, "Captures", "pbrgen", "round3")
PRESETS = ("proc_bubbles", "proc_ropes", "proc_billows", "proc_foam_mix")


def main():
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(CAPTURES, exist_ok=True)
    report = {}
    for name in PRESETS:
        params = cli.build_params(name)
        timings = {}
        start = time.perf_counter()
        maps = pipeline.run_array(params, None, timings)
        seconds = time.perf_counter() - start
        normal = maps["normal"]
        seam = max(filters.seam_ratio(normal[..., 0]), filters.seam_ratio(normal[..., 1]))
        what = params.proc_layers or params.proc_generator
        label = (f"{name}: {what}, seed {params.proc_seed}, {maps['height'].shape[1]} px  |  "
                 f"generate {timings.get('procedural', 0):.2f} s, total {seconds:.2f} s  |  normal seam {seam:.2f}")
        tiles = {"height": maps["height"], "normal": normal, "ao": maps["ao"],
                 "lit 2x2": lit_preview(normal, maps["ao"])}
        path = os.path.join(OUT, f"{name}.png")
        contact_sheet([(label, tiles)], path, columns=("height", "normal", "ao", "lit 2x2"))
        image = Image.open(path).convert("RGB")
        if image.width > 1600:
            image = image.resize((1600, round(image.height * 1600 / image.width)), Image.LANCZOS)
        jpg = os.path.join(CAPTURES, f"procedural_{name}.jpg")
        image.save(jpg, quality=85)
        report[name] = {"generate_s": round(timings.get("procedural", 0), 3), "total_s": round(seconds, 3),
                        "normal_seam": round(seam, 3), "jpg": jpg}
    with open(os.path.join(OUT, "report.json"), "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2)
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
