"""Renders the comparison images of the documentation site (docs/site/public/images/cmp_*.jpg) with the pipeline
itself: no browser, no server. Labels are parameter names and values, so one image serves both languages.

    .venv/Scripts/python scripts/docs_images.py

The rock photo and the foam height come from the Driver2Driving sibling checkout (PBRGEN_D2D_ROOT); without it the
images that need them are skipped and the procedural ones are still written.
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from pbrgen import cli, io, pipeline  # noqa: E402
from pbrgen.sheet import _font, lit_preview  # noqa: E402

D2D = os.environ.get("PBRGEN_D2D_ROOT", os.path.join(os.path.dirname(ROOT), "Driver2Driving", "Driver2Driving"))
AWP = os.path.join(D2D, "Assets", "ArcadeWeatherPhysics")
ROCK = os.path.join(AWP, "Samples", "Demo", "Reef", "Textures", "AWPReef_Rock_Source.png")
FOAM = os.path.join(AWP, "Defaults", "Textures", "AWPFoamMatHeight.png")
OUT = os.path.join(ROOT, "docs", "site", "public", "images")
SIZE = 512   # the pipeline runs at this size
TILE = 300   # each picture in a strip
GAP, LABEL = 6, 26


def run(preset, image=None, **overrides):
    macros = overrides.pop("macros", None)
    params = cli.build_params(preset, {"resize": SIZE, **overrides}, macros=macros)
    extras = {}
    maps = pipeline.run_array(params, image, extras=extras)
    maps["source"] = extras.get("seamless_source", extras.get("source"))
    maps["params"] = params
    return maps


def lit(maps, tiles=2, colour=True):
    albedo = maps["source"] if colour and maps["source"] is not None and maps["source"].ndim == 3 else None
    return lit_preview(maps["normal"], maps["ao"], albedo, maps["params"].normal_convention, tiles=tiles)


def picture(array):
    data = np.clip(array, 0.0, 1.0)
    if data.ndim == 2:
        data = np.repeat(data[..., None], 3, axis=-1)
    return Image.fromarray((data[..., :3] * 255.0 + 0.5).astype(np.uint8), "RGB").resize((TILE, TILE), Image.LANCZOS)


def strip(name, rows):
    """rows: [[(label, array), ...], ...]; every row has the same number of pictures."""
    columns = len(rows[0])
    width = GAP + columns * (TILE + GAP)
    sheet = Image.new("RGB", (width, GAP + len(rows) * (TILE + LABEL + GAP)), (22, 24, 29))
    draw, font = ImageDraw.Draw(sheet), _font(15)
    for r, row in enumerate(rows):
        for c, (label, array) in enumerate(row):
            x, y = GAP + c * (TILE + GAP), GAP + r * (TILE + LABEL + GAP)
            draw.text((x + 2, y + 4), label, fill=(232, 234, 240), font=font)
            sheet.paste(picture(array), (x, y + LABEL))
    path = os.path.join(OUT, f"cmp_{name}.jpg")
    sheet.save(path, quality=84, optimize=True)
    print(f"{os.path.relpath(path, ROOT)}  {os.path.getsize(path) // 1000} KB")


def procedural():
    presets = ("proc_bubbles", "proc_ropes", "proc_billows", "proc_foam_mix")
    runs = [run(p) for p in presets]
    strip("procedural", [[(p, m["height"]) for p, m in zip(presets, runs)],
                         [("lit, tiled 2x2", lit(m)) for m in runs]])
    seeds = [run("proc_bubbles", proc_seed=s) for s in (1, 2, 3, 4)]
    strip("proc_seed", [[(f"proc_seed = {s}", m["height"]) for s, m in zip((1, 2, 3, 4), seeds)]])


def maps_of(rock):
    m = run("photo_rock", rock)
    strip("maps", [[("albedo (seamless source)", m["source"]), ("height", m["height"]), ("normal", m["normal"]),
                    ("ao", m["ao"])],
                   [("curvature", m["curvature"]), ("cavity", m["cavity"]), ("roughness", m["roughness"]),
                    ("packed (mask map)", m["packed"])]])
    dx = run("photo_rock", rock, normal_convention="directx")
    strip("normal_convention", [[("normal, opengl (green = up)", m["normal"]), ("normal, directx (green = down)", dx["normal"]),
                                 ("lit from the upper left", lit(m, tiles=1, colour=False)),
                                 ("opengl map read as directx", lit_preview(m["normal"], m["ao"], None, "directx", tiles=1))]])
    return m


def input_kinds(rock, foam, rock_maps):
    height = run("foam_mat", foam)
    from_normal = run("from_normal", rock_maps["normal"])
    proc = run("proc_foam_mix")
    strip("input_kinds", [
        [("height: the input", io.resize(foam, SIZE)), ("photo: the input", io.resize(rock, SIZE)),
         ("normal: the input", rock_maps["normal"]), ("procedural: no input", np.full((8, 8), 0.12, np.float32))],
        [("height", height["height"]), ("height", rock_maps["height"]), ("height", from_normal["height"]),
         ("height", proc["height"])],
        [("lit", lit(height, 1)), ("lit", lit(rock_maps, 1)), ("lit", lit(from_normal, 1, colour=False)), ("lit", lit(proc, 1))]])


def seamless(rock):
    modes = ("none", "offset_blend", "histogram_preserving", "periodic", "mirror")
    runs = [run("photo_rock", rock, seam_mode=mode) for mode in modes]
    strip("seamless", [[(f"seam_mode = {mode}", np.tile(m["source"], (2, 2, 1))) for mode, m in zip(modes, runs)],
                       [("lit, tiled 2x2", lit(m, colour=False)) for m in runs]])


def macros(rock):
    cases = {"relief_depth": (0.4, 1.0, 2.2), "detail_scale": (-1.0, 0.0, 1.0), "smooth": (0.0, 0.5, 1.0),
             "ao_amount": (0.0, 1.0, 2.0), "crevices": (0.0, 1.0, 2.0)}
    for name, values in cases.items():
        runs = [run("photo_rock", rock, macros={name: v}) for v in values]
        strip(f"macro_{name}", [[(f"{name} = {v}", lit(m, 1)) for v, m in zip(values, runs)]])
    values = (-1.0, 0.0, 1.0)
    runs = [run("photo_rock", rock, macros={"roughness": v}) for v in values]
    strip("macro_roughness", [[(f"roughness = {v}: roughness map", m["roughness"]) for v, m in zip(values, runs)]])
    runs = [run("photo_rock", rock, macros={"invert": v}) for v in (False, True)]
    strip("macro_invert", [[(f"invert = {'on' if v else 'off'}: height", m["height"]) for v, m in zip((False, True), runs)]
                           + [(f"invert = {'on' if v else 'off'}: lit", lit(m, 1)) for v, m in zip((False, True), runs)]])


def advanced(rock):
    values = (2.0, 6.0, 14.0)
    runs = [run("photo_rock", rock, normal_strength=v) for v in values]
    strip("normal_strength", [[(f"normal_strength = {v}", m["normal"]) for v, m in zip(values, runs)]])
    values = (1.0, 3.0, 8.0)
    runs = [run("photo_rock", rock, ao_strength=v) for v in values]
    strip("ao_strength", [[(f"ao_strength = {v}", m["ao"]) for v, m in zip(values, runs)]])


def main():
    os.makedirs(OUT, exist_ok=True)
    procedural()
    if not (os.path.isfile(ROCK) and os.path.isfile(FOAM)):
        print(f"sample textures not found under {D2D}: only the procedural images were written")
        return 0
    rock, foam = io.load_image(ROCK), io.load_image(FOAM)
    rock_maps = maps_of(rock)
    input_kinds(rock, foam, rock_maps)
    seamless(rock)
    macros(rock)
    advanced(rock)
    return 0


if __name__ == "__main__":
    sys.exit(main())
