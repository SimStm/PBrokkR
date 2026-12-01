"""Writes tests/fixtures/macro_cases.json: macro inputs with the results of pbrgen/macros.py.

tests/test_macros.py checks Python and web/macros.js (with Node) against it; scripts/ui_smoke.py checks the copy of
macros.js the browser loads. Run it again after changing a macro, in both files.

    .venv/Scripts/python scripts/make_macro_fixture.py
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from pbrgen.macros import effective_params  # noqa: E402
from pbrgen.params import Params, load_json  # noqa: E402

CASES = [
    ("defaults, deeper relief", None, {}, {"relief_depth": 1.75}),
    ("defaults, odd fractions", None, {}, {"relief_depth": 0.35, "detail_scale": 0.15, "smooth": 0.05,
                                            "ao_amount": 1.15, "roughness": 0.1}),
    ("foam_mat, every macro", "foam_mat", {}, {"relief_depth": 1.3, "detail_scale": 0.4, "smooth": 0.25,
                                               "ao_amount": 0.7, "roughness": -0.35, "crevices": 1.0,
                                               "seamless": True, "invert": True}),
    ("photo_rock, fine grain and cracks", "photo_rock", {}, {"detail_scale": -0.6, "smooth": 0.35,
                                                             "crevices": 1.2, "roughness": 0.55, "ao_amount": 1.3}),
    ("photo_rock, large forms, clamped roughness, seam off", "photo_rock", {},
     {"detail_scale": 0.8, "roughness": -1.0, "seamless": False}),
    ("from_normal, crevices are photo only", "from_normal", {}, {"crevices": 1.0, "relief_depth": 0.0}),
    ("seamless on: periodic for a photo", None, {"input_kind": "photo"}, {"seamless": True}),
    ("seamless on: offset_blend for a normal map", None, {"input_kind": "normal"}, {"seamless": True}),
    ("overrides win over macros and set the kind", None, {"input_kind": "photo", "normal_strength": 7.0},
     {"relief_depth": 2.0, "crevices": 0.5, "invert": False}),
]


def main():
    cases = []
    for name, preset, overrides, macros in CASES:
        base = (load_json(os.path.join(ROOT, "presets", preset + ".json")) if preset else Params()).to_dict()
        cases.append({"name": name, "base": base, "overrides": overrides, "macros": macros,
                      "expected": effective_params(base, overrides, macros)})
    path = os.path.join(ROOT, "tests", "fixtures", "macro_cases.json")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump({"cases": cases}, fh, indent=1)
        fh.write("\n")
    print(path, len(cases), "cases")


if __name__ == "__main__":
    main()
