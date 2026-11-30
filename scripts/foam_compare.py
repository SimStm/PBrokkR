"""Compares AWP's own foam-mat recipe with pbrgen on the same inputs. Writes out/step5/foam_compare.png.

Reads the AWP files read-only. Its reference outputs must already be in out/step5/awp_ref/ (made by running AWP's
scripts with that folder as the output):
  AWPFoamMatHeight.png, AWPFoamMatDetail.png   Tools~/foam/make_foam_mat_height.py on its source photo
  DeriveMaps_Normal.png, DeriveMaps_AO.png     Tools~/textures/derive_maps.py on an 8-bit copy of that height
                                               (derive_maps reads a 16-bit PNG as all zeros, see the README)

    .venv\\Scripts\\python scripts\\foam_compare.py
"""
import json
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from pbrgen import io, pipeline  # noqa: E402
from pbrgen.params import Params, load_json  # noqa: E402
from pbrgen.sheet import contact_sheet, lit_preview  # noqa: E402

# Sample textures and capture folders come from the Driver2Driving project (a sibling checkout by default).
D2D = os.environ.get("PBRGEN_D2D_ROOT", os.path.join(os.path.dirname(ROOT), "Driver2Driving", "Driver2Driving"))
AWP = os.path.join(D2D, "Assets", "ArcadeWeatherPhysics")
ASSET = os.path.join(AWP, r"Defaults\Textures\AWPFoamMatHeight.png")
PHOTO = os.path.join(AWP, r"Tools~\foam\source\foam_mat_photo_seedream55.png")
REF = os.path.join(ROOT, "out", "step5", "awp_ref")
COLUMNS = ("height", "normal", "ao", "lit 2x2")


def corr(a, b):
    a, b = a.ravel() - a.mean(), b.ravel() - b.mean()
    return float((a @ b) / np.sqrt((a @ a) * (b @ b)))


def main():
    out_dir = os.path.join(ROOT, "out", "step5")
    preset = load_json(os.path.join(ROOT, "presets", "foam_mat.json")).to_dict()

    awp_height = io.load_image(os.path.join(REF, "AWPFoamMatHeight.png"))
    awp_asset = io.load_image(ASSET)
    awp_normal = io.load_image(os.path.join(REF, "DeriveMaps_Normal.png"))
    awp_ao = io.load_image(os.path.join(REF, "AWPFoamMatDetail.png"))[..., 0]
    rows = [("AWP recipe: make_foam_mat_height (height, baked AO) + derive_maps normal, lit as Unity reads it",
             {"height": awp_height, "normal": awp_normal, "ao": awp_ao,
              "lit 2x2": lit_preview(awp_normal, awp_ao, None, "opengl")})]

    on_height = pipeline.run_array(Params(**dict(preset, output_prefix="FoamMat")), awp_asset)
    pipeline.write_outputs(on_height, os.path.join(out_dir, "pbrgen_on_awp_height"), Params(output_prefix="FoamMat"))
    rows.append(("pbrgen foam_mat on AWPFoamMatHeight.png (seam_mode none, OpenGL)",
                 {"height": on_height["height"], "normal": on_height["normal"], "ao": on_height["ao"],
                  "lit 2x2": lit_preview(on_height["normal"], on_height["ao"])}))

    photo_params = Params(**dict(preset, output_prefix="FoamMatFromPhoto", input_kind="photo", resize=1024))
    from_photo = pipeline.run_array(photo_params, io.load_image(PHOTO))
    pipeline.write_outputs(from_photo, os.path.join(out_dir, "pbrgen_from_photo"), photo_params)
    rows.append(("pbrgen foam_mat with input_kind=photo on AWP's source photo (same photo as row 1)",
                 {"height": from_photo["height"], "normal": from_photo["normal"], "ao": from_photo["ao"],
                  "lit 2x2": lit_preview(from_photo["normal"], from_photo["ao"])}))

    # Numbers: like for like, without the seam blend (the AWP height already tiles).
    plain = pipeline.run_array(Params(**dict(preset, seam_mode="none")), awp_asset)
    numbers = {
        "asset_equals_rebuilt": bool(np.array_equal(awp_asset, awp_height)),
        "normal_red_corr_pbrgen_vs_derive_maps": round(corr(plain["normal"][..., 0], awp_normal[..., 0]), 3),
        "normal_green_corr_pbrgen_vs_derive_maps": round(corr(plain["normal"][..., 1], awp_normal[..., 1]), 3),
        "ao_corr_pbrgen_vs_awp_baked": round(corr(plain["ao"], awp_ao), 3),
        "ao_mean_awp": round(float(awp_ao.mean()), 3),
        "ao_mean_pbrgen": round(float(plain["ao"].mean()), 3),
        "height_corr_photo_estimate_vs_awp": round(corr(from_photo["height"], awp_height), 3),
    }
    contact_sheet(rows, os.path.join(out_dir, "foam_compare.png"), columns=COLUMNS, max_width=1600)
    with open(os.path.join(out_dir, "foam_compare.json"), "w", encoding="utf-8") as fh:
        json.dump(numbers, fh, indent=2)
    print(json.dumps(numbers, indent=2))
    print("sheet:", os.path.join(out_dir, "foam_compare.png"))


if __name__ == "__main__":
    main()
