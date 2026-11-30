"""Runs presets foam_mat (seam_mode none) and foam_mat_seam (offset_blend) on AWPFoamMatHeight.png (read only).

Writes out/awp_foam_variants/{noseam,seam}/ (16-bit height at source size + normal/AO for reference), copies the two
heights and a lit side-by-side JPG to Driver2Driving/Captures/pbrgen/foam_variants/, and prints stats as JSON.

    .venv/Scripts/python scripts/foam_variants.py
"""
import json
import os
import shutil
import sys

import numpy as np
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from pbrgen import io, pipeline  # noqa: E402
from pbrgen.params import Params, load_json, save_json  # noqa: E402
from pbrgen.sheet import lit_preview  # noqa: E402
from pbrgen import derive  # noqa: E402

# Sample textures and capture folders come from the Driver2Driving project (a sibling checkout by default).
D2D = os.environ.get("PBRGEN_D2D_ROOT", os.path.join(os.path.dirname(ROOT), "Driver2Driving", "Driver2Driving"))
ASSET = os.path.join(D2D, r"Assets\ArcadeWeatherPhysics\Defaults\Textures\AWPFoamMatHeight.png")
CAPTURES = os.path.join(D2D, r"Captures\pbrgen\foam_variants")
OUT = os.path.join(ROOT, "out", "awp_foam_variants")
VARIANTS = (("noseam", "foam_mat"), ("seam", "foam_mat_seam"))


def stats(u16):
    return {"mean": round(float(u16.mean()), 1), "std": round(float(u16.std()), 1),
            "min": int(u16.min()), "max": int(u16.max())}


def main():
    original = Image.open(ASSET)
    original_u16 = np.asarray(original)
    original_f = io.load_image(ASSET)
    report = {"original": dict(path=ASSET, mode=original.mode, size=list(original.size), **stats(original_u16))}
    lit = [lit_preview(*_reference_maps(original_f))]
    os.makedirs(CAPTURES, exist_ok=True)
    for name, preset in VARIANTS:
        params = Params(**dict(load_json(os.path.join(ROOT, "presets", preset + ".json")).to_dict(),
                               output_prefix="AWPFoamMatHeight", resize=0, height_bits=16,
                               curvature_enabled=False, cavity_enabled=False, roughness_enabled=False,
                               pack_enabled=False))
        maps = pipeline.run_array(params, original_f)
        out_dir = os.path.join(OUT, name)
        written = pipeline.write_outputs(maps, out_dir, params)
        save_json(params, os.path.join(out_dir, "AWPFoamMatHeight_params.json"))
        copy = os.path.join(CAPTURES, f"AWPFoamMatHeight_{name}.png")
        shutil.copyfile(written["height"], copy)
        saved = Image.open(written["height"])
        saved_u16 = np.asarray(saved)
        diff = saved_u16.astype(np.int32) - original_u16.astype(np.int32)
        report[name] = dict(path=written["height"], capture=copy, preset=preset, mode=saved.mode,
                            size=list(saved.size), **stats(saved_u16),
                            byte_identical=bool(np.array_equal(saved_u16, original_u16)),
                            max_abs_diff=int(np.abs(diff).max()), mean_abs_diff=round(float(np.abs(diff).mean()), 1),
                            corr_vs_original=round(float(np.corrcoef(saved_u16.ravel(), original_u16.ravel())[0, 1]), 5))
        lit.append(lit_preview(maps["normal"], maps["ao"]))
    tile = 512
    panels = [Image.fromarray((p * 255 + 0.5).astype(np.uint8)).resize((tile, tile), Image.LANCZOS) for p in lit]
    sheet = Image.new("RGB", (tile * 3 + 16, tile + 8), (24, 24, 24))
    for i, panel in enumerate(panels):
        sheet.paste(panel, (4 + i * (tile + 4), 4))
    draw = ImageDraw.Draw(sheet)
    for i, label in enumerate(("original", "noseam (foam_mat)", "seam (foam_mat_seam)")):
        x = 4 + i * (tile + 4)
        draw.rectangle((x, 4, x + 8 + 8 * len(label), 24), fill=(0, 0, 0))
        draw.text((x + 4, 8), label, fill=(255, 220, 120))
    compare = os.path.join(CAPTURES, "foam_variants_compare.jpg")
    sheet.save(compare, quality=85)
    report["compare"] = compare
    with open(os.path.join(OUT, "report.json"), "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2)
    print(json.dumps(report, indent=2))


def _reference_maps(height):
    """Normal + AO of the untouched original with the foam_mat derive settings, for the left panel."""
    p = load_json(os.path.join(ROOT, "presets", "foam_mat.json"))
    scale = p.pixel_scale(height.shape[1])
    normal = derive.normal_map(height, p.normal_strength, p.normal_convention, p.normal_method, p.reference_size)
    ao = derive.ambient_occlusion(height, [r * scale for r in p.ao_radii], p.ao_strength, p.ao_power)
    return normal, ao


if __name__ == "__main__":
    main()
