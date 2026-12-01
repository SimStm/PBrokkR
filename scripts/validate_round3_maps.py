"""Round 3, step 4 validation: tone and slope maps, and the physical-scale normal at two tile sizes.

    .venv\\Scripts\\python scripts\\validate_round3_maps.py

1. Foam photo (photo_foam_topdown + tone + slope): height, tone, the AWP bake's tone (AWPFoamMatDetail G) and their
   correlation, slope R / G (decoded around 0.5), the lit 2x2.
2. Rock photo (photo_rock) with the physical scale, 5 cm of relief on a 1 m tile and on a 4 m tile: normal and lit
   2x2 of each; the derived normal strength is in the labels.

Writes out/round3/maps/*.png and JPGs (q85, at most 1600 px) to <Driver2Driving>/Captures/pbrgen/round3/.
"""
import json
import os
import sys

import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from pbrgen import cli, io, pipeline  # noqa: E402
from pbrgen.sheet import contact_sheet, lit_preview  # noqa: E402

D2D = os.environ.get("PBRGEN_D2D_ROOT", os.path.join(os.path.dirname(ROOT), "Driver2Driving", "Driver2Driving"))
AWP = os.path.join(D2D, "Assets", "ArcadeWeatherPhysics")
ROCK = os.path.join(AWP, "Samples", "Demo", "Reef", "Textures", "AWPReef_Rock_Source.png")
FOAM_PHOTO = os.path.join(AWP, "Tools~", "foam", "source", "foam_mat_photo_seedream55.png")
FOAM_DETAIL = os.path.join(AWP, "Defaults", "Textures", "AWPFoamMatDetail.png")
OUT = os.path.join(ROOT, "out", "round3", "maps")
CAPTURES = os.path.join(D2D, "Captures", "pbrgen", "round3")


def correlation(a, b):
    a, b = a - a.mean(), b - b.mean()
    return float((a * b).mean() / (a.std() * b.std()))


def save_jpg(png, name):
    image = Image.open(png).convert("RGB")
    if image.width > 1600:
        image = image.resize((1600, round(image.height * 1600 / image.width)), Image.LANCZOS)
    path = os.path.join(CAPTURES, name)
    image.save(path, quality=85)
    return path


def main():
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(CAPTURES, exist_ok=True)
    report = {}

    foam = io.load_image(FOAM_PHOTO)
    params = cli.build_params("photo_foam_topdown", {"tone_enabled": True, "slope_enabled": True})
    extras = {}
    maps = pipeline.run_array(params, foam, extras=extras)
    awp_tone = io.load_image(FOAM_DETAIL)[..., 1]
    report["foam_tone_correlation_with_awp"] = round(correlation(maps["tone"], awp_tone), 4)
    columns = ("height", "tone (pbrgen)", "tone (AWP bake, G)", "slope R = dH/dx", "slope G = dH/dv", "lit 2x2")
    tiles = {"height": maps["height"], "tone (pbrgen)": maps["tone"], "tone (AWP bake, G)": awp_tone,
             "slope R = dH/dx": maps["slope"][..., 0], "slope G = dH/dv": maps["slope"][..., 1],
             "lit 2x2": lit_preview(maps["normal"], maps["ao"], extras["seamless_source"] * maps["tone"][..., None])}
    label = (f"photo_foam_topdown + tone + slope  |  tone corr with AWP {report['foam_tone_correlation_with_awp']:.3f}"
             f"  |  lit uses albedo x tone")
    contact_sheet([(label, tiles)], os.path.join(OUT, "foam_tone_slope.png"), columns=columns)
    report["foam_jpg"] = save_jpg(os.path.join(OUT, "foam_tone_slope.png"), "maps_foam_tone_slope.jpg")

    rock = io.load_image(ROCK)
    rows = []
    for tile in (1.0, 4.0):
        p = cli.build_params("photo_rock", {"tile_size_m": tile, "height_range_m": 0.05})
        extras = {}
        m = pipeline.run_array(p, rock, extras=extras)
        strength = p.effective_normal_strength(m["height"].shape[1])
        report[f"rock_tile_{tile:g}m_normal_strength"] = round(strength, 3)
        rows.append((f"photo_rock, 5 cm of relief on a {tile:g} m tile  |  derived normal_strength {strength:.1f}",
                     {"height": m["height"], "normal": m["normal"],
                      "lit 2x2": lit_preview(m["normal"], m["ao"], extras["seamless_source"])}))
    contact_sheet(rows, os.path.join(OUT, "rock_physical_scale.png"), columns=("height", "normal", "lit 2x2"))
    report["rock_jpg"] = save_jpg(os.path.join(OUT, "rock_physical_scale.png"), "maps_rock_physical_1m_vs_4m.jpg")
    with open(os.path.join(OUT, "report.json"), "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2)
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
