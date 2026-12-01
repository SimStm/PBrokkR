"""Round 3, step 3 validation: photo -> height with the foam lessons.

    .venv\\Scripts\\python scripts\\validate_round3_photo.py [OLD_PHOTO_ROCK_PRESET.json]

1. Rock photo: the photo_rock preset before step 3 (offset_blend + percentile; pass its JSON, e.g. from
   `git show c545b44:presets/photo_rock.json`) against the new one (periodic + tanh): source, height, normal and a
   lit 2x2, with the seam ratio of the normal and the half-offset correlation (duplicated content) in the labels.
2. Foam photo: photo_foam_topdown against the AWP bake (make_foam_mat_height.py output AWPFoamMatHeight.png) from
   the same photo, with their correlation.

Writes out/round3/photo/*.png and JPGs (q85, at most 1600 px) to <Driver2Driving>/Captures/pbrgen/round3/.
"""
import json
import os
import sys

import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from pbrgen import cli, filters, io, pipeline  # noqa: E402
from pbrgen.params import Params  # noqa: E402
from pbrgen.sheet import contact_sheet, lit_preview  # noqa: E402

D2D = os.environ.get("PBRGEN_D2D_ROOT", os.path.join(os.path.dirname(ROOT), "Driver2Driving", "Driver2Driving"))
AWP = os.path.join(D2D, "Assets", "ArcadeWeatherPhysics")
ROCK = os.path.join(AWP, "Samples", "Demo", "Reef", "Textures", "AWPReef_Rock_Source.png")
FOAM_PHOTO = os.path.join(AWP, "Tools~", "foam", "source", "foam_mat_photo_seedream55.png")
FOAM_AWP = os.path.join(AWP, "Defaults", "Textures", "AWPFoamMatHeight.png")
OUT = os.path.join(ROOT, "out", "round3", "photo")
CAPTURES = os.path.join(D2D, "Captures", "pbrgen", "round3")
COLUMNS = ("source", "height", "normal", "lit 2x2")


def half_offset_correlation(a):
    b = np.roll(np.roll(a, a.shape[0] // 2, axis=0), a.shape[1] // 2, axis=1)
    a, b = a - a.mean(), b - b.mean()
    return float((a * b).mean() / (a.std() * b.std()))


def correlation(a, b):
    a, b = a - a.mean(), b - b.mean()
    return float((a * b).mean() / (a.std() * b.std()))


def normal_seam(normal):
    return max(filters.seam_ratio(normal[..., 0]), filters.seam_ratio(normal[..., 1]))


def row(label, params, image):
    extras = {}
    maps = pipeline.run_array(params, image, extras=extras)
    albedo = extras["seamless_source"] if extras["seamless_source"].ndim == 3 else None
    stats = {"normal_seam": round(normal_seam(maps["normal"]), 3),
             "half_offset_corr": round(half_offset_correlation(maps["height"]), 3)}
    text = f"{label}  |  normal seam {stats['normal_seam']:.2f}, half-offset corr {stats['half_offset_corr']:+.2f}"
    tiles = {"source": extras["seamless_source"], "height": maps["height"], "normal": maps["normal"],
             "lit 2x2": lit_preview(maps["normal"], maps.get("ao"), albedo, params.normal_convention)}
    return (text, tiles), maps, stats


def save_jpg(png, name):
    image = Image.open(png).convert("RGB")
    if image.width > 1600:
        image = image.resize((1600, round(image.height * 1600 / image.width)), Image.LANCZOS)
    path = os.path.join(CAPTURES, name)
    image.save(path, quality=85)
    return path


def main(argv):
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(CAPTURES, exist_ok=True)
    report = {}
    rock = io.load_image(ROCK)
    rows = []
    if argv:
        with open(argv[0], encoding="utf-8") as fh:
            old = Params.from_dict({k: v for k, v in json.load(fh).items() if not k.startswith("$")})
        sheet_row, _, report["rock_before"] = row("photo_rock before step 3 (offset_blend, percentile)", old, rock)
        rows.append(sheet_row)
    new = cli.build_params("photo_rock")
    sheet_row, _, report["rock_after"] = row("photo_rock after step 3 (periodic, tanh)", new, rock)
    rows.append(sheet_row)
    contact_sheet(rows, os.path.join(OUT, "rock_before_after.png"), columns=COLUMNS)
    report["rock_jpg"] = save_jpg(os.path.join(OUT, "rock_before_after.png"), "photo_rock_before_after.jpg")

    foam = io.load_image(FOAM_PHOTO)
    awp = io.load_image(FOAM_AWP)
    params = cli.build_params("photo_foam_topdown")
    (text, tiles), maps, stats = row("photo_foam_topdown (pbrgen)", params, foam)
    stats["correlation_with_awp"] = round(correlation(maps["height"], awp), 4)
    report["foam"] = stats
    awp_params = Params(normal_strength=params.normal_strength, ao_radii=params.ao_radii,
                        ao_strength=params.ao_strength, height_normalize="none")
    awp_row, awp_maps, report["foam_awp"] = row("AWP make_foam_mat_height.py (AWPFoamMatHeight)", awp_params, awp)
    awp_row[1]["source"] = tiles["source"]  # the same photo lights both rows
    awp_row[1]["lit 2x2"] = lit_preview(awp_maps["normal"], awp_maps.get("ao"), tiles["source"])
    rows = [(f"{text}  |  corr with AWP {stats['correlation_with_awp']:.3f}", tiles), awp_row]
    contact_sheet(rows, os.path.join(OUT, "foam_recipe.png"), columns=COLUMNS)
    report["foam_jpg"] = save_jpg(os.path.join(OUT, "foam_recipe.png"), "photo_foam_recipe_vs_awp.jpg")
    with open(os.path.join(OUT, "report.json"), "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2)
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
