"""Simple-mode macros: one plain control that moves several real parameters, the same way in the CLI and the UI.

    params = apply_macros(params_dict, {"relief_depth": 1.5, "seamless": True})

web/macros.js is a line-for-line mirror of this file. Both use only + - * / and Math.floor, which IEEE 754 makes
bit-identical in Python and JavaScript, so a simple-mode run is reproducible with `pbrgen generate --macro`.
tests/test_macros.py checks both against tests/fixtures/macro_cases.json.

Macros are relative to the parameters they start from (defaults <- preset <- --set): at its neutral value a macro
changes nothing, so a preset keeps its look until a macro moves. Order: preset, --set, macros, then --set again,
so an explicit --set always wins over a macro.
"""
import math

# name: (type, min, max, neutral). Applied in this order.
MACROS = {
    "relief_depth": ("float", 0.0, 3.0, 1.0),   # Profundidade do relevo
    "detail_scale": ("float", -1.0, 1.0, 0.0),  # Grão fino (-1) x formas grandes (+1)
    "smooth": ("float", 0.0, 1.0, 0.0),         # Suavizar
    "ao_amount": ("float", 0.0, 2.0, 1.0),      # Sombra nas frestas (AO)
    "roughness": ("float", -1.0, 1.0, 0.0),     # Aspereza: brilhante (-1) x fosco (+1)
    "crevices": ("float", 0.0, 2.0, 0.0),       # Destacar rachaduras (photo input only)
    "seamless": ("bool", None, None, None),     # Tornar repetível (None = keep the preset's seam_mode)
    "invert": ("bool", None, None, False),      # Inverter relevo
}


def r4(x):
    """Rounds to 4 decimals the same way in Python and JavaScript (Math.floor(x * 10000 + 0.5) / 10000)."""
    return math.floor(x * 10000 + 0.5) / 10000


def _clamp01(x):
    return 0.0 if x < 0.0 else 1.0 if x > 1.0 else x


def _relief_depth(p, v):
    k = (1 + v) / 2
    p["normal_strength"] = r4(p["normal_strength"] * v)
    p["ao_strength"] = r4(p["ao_strength"] * k)
    p["cavity_strength"] = r4(p["cavity_strength"] * k)
    p["curvature_strength"] = r4(p["curvature_strength"] * k)


def _detail_scale(p, v):
    f = 1 + 0.5 * v
    p["ao_radii"] = [r4(r * f) for r in p["ao_radii"]]
    p["curvature_radii"] = [r4(r * f) for r in p["curvature_radii"]]
    p["cavity_radius"] = r4(p["cavity_radius"] * f)
    if p["input_kind"] == "photo":
        p["photo_weight_micro"] = r4(p["photo_weight_micro"] * (1 - v))
        p["photo_weight_fine"] = r4(p["photo_weight_fine"] * (1 - 0.5 * v))
        p["photo_weight_large"] = r4(p["photo_weight_large"] * (1 + v))


def _smooth(p, v):
    p["height_blur"] = r4(p["height_blur"] + 3 * v)
    if p["input_kind"] == "photo":
        p["photo_weight_micro"] = r4(p["photo_weight_micro"] * (1 - v))


def _ao_amount(p, v):
    p["ao_strength"] = r4(p["ao_strength"] * v)
    p["cavity_strength"] = r4(p["cavity_strength"] * v)


def _roughness(p, v):
    p["roughness_min"] = r4(_clamp01(p["roughness_min"] + 0.4 * v))
    p["roughness_max"] = r4(_clamp01(p["roughness_max"] + 0.4 * v))


def _crevices(p, v):
    if p["input_kind"] != "photo":
        return
    p["photo_crevice_strength"] = r4(p["photo_crevice_strength"] + v)
    p["cavity_strength"] = r4(p["cavity_strength"] * (1 + 0.5 * v))


def _seamless(p, on):
    # On: the mode that passed the seam tests for the kind (periodic: no duplicated content).
    if not on:
        p["seam_mode"] = "none"
    elif p["seam_mode"] == "none":
        if p["input_kind"] == "photo":
            p["seam_mode"] = "periodic"
        elif p["input_kind"] == "height":
            p["seam_mode"] = "periodic_blend"
        else:
            p["seam_mode"] = "offset_blend"


def _invert(p, on):
    if on:
        p["height_invert"] = not p["height_invert"]


_APPLY = {"relief_depth": _relief_depth, "detail_scale": _detail_scale, "smooth": _smooth, "ao_amount": _ao_amount,
          "roughness": _roughness, "crevices": _crevices, "seamless": _seamless, "invert": _invert}


def parse_value(name, text):
    """Parses a --macro value: a number in the macro's range, or on/off for the toggles."""
    if name not in MACROS:
        raise ValueError(f"unknown macro '{name}' (one of {', '.join(MACROS)})")
    kind, low, high, _ = MACROS[name]
    lowered = str(text).strip().lower()
    if kind == "bool":
        if lowered in ("1", "true", "yes", "on"):
            return True
        if lowered in ("0", "false", "no", "off"):
            return False
        raise ValueError(f"macro {name} expects on/off, got '{text}'")
    try:
        value = float(lowered)
    except ValueError:
        raise ValueError(f"macro {name} expects a number, got '{text}'") from None
    if not low <= value <= high:
        raise ValueError(f"macro {name} = {value} is outside [{low}, {high}]")
    return value


def apply_macros(params, macros):
    """Returns a copy of the full parameter dict `params` with the macros applied, in MACROS order.

    macros: {name: value}; a missing name or None leaves its parameters alone.
    """
    p = {key: list(value) if isinstance(value, list) else value for key, value in params.items()}
    for name in macros or {}:
        if name not in MACROS:
            raise ValueError(f"unknown macro '{name}' (one of {', '.join(MACROS)})")
    for name, apply in _APPLY.items():
        value = (macros or {}).get(name)
        if value is not None:
            apply(p, value)
    return p


def effective_params(base, overrides, macros):
    """base <- overrides <- macros <- overrides again (web/macros.js effectiveParams does the same)."""
    merged = dict(base, **(overrides or {}))
    return dict(apply_macros(merged, macros), **{k: list(v) if isinstance(v, list) else v
                                                 for k, v in (overrides or {}).items()})
