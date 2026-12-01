"""Maps derived from a height field. All neighbour lookups wrap around, so tileable height gives tileable maps.

Conventions
  - Image axes: x grows to the right (columns), "row" grows downwards. Texture v grows upwards (row 0 is the top
    of the texture, v = 1), which is how Unity, Blender and Substance sample a PNG.
  - Normal maps are tangent space, encoded as n * 0.5 + 0.5. OpenGL (Unity, Blender): green = +v (up).
    DirectX (Unreal, 3ds Max): green = -v, i.e. the green channel is flipped.
  - Height is in [0, 1]. "strength" turns height units into slope; slopes are measured per pixel at
    reference_size pixels across, so the same strength gives the same look at any resolution.
"""
import numpy as np

from . import filters


def _roll(a, rows, cols):
    return np.roll(np.roll(a, rows, axis=0), cols, axis=1)


def gradients(height, method="sobel"):
    """Periodic slopes (dh/dx, dh/drow) in height units per pixel.

    method: "sobel" (3x3, smoother, less noise) or "central" (central differences, sharper).
    """
    right = lambda a: _roll(a, 0, -1)  # value of the pixel to the right
    left = lambda a: _roll(a, 0, 1)
    down = lambda a: _roll(a, -1, 0)   # value of the pixel below
    up = lambda a: _roll(a, 1, 0)
    if method == "central":
        return (right(height) - left(height)) * 0.5, (down(height) - up(height)) * 0.5
    if method == "sobel":
        # Smooth across the other axis with [1 2 1] / 4, then central difference.
        smooth_rows = (up(height) + 2.0 * height + down(height)) * 0.25
        smooth_cols = (left(height) + 2.0 * height + right(height)) * 0.25
        return (right(smooth_rows) - left(smooth_rows)) * 0.5, (down(smooth_cols) - up(smooth_cols)) * 0.5
    raise ValueError(f"unknown gradient method '{method}' (sobel, central)")


def normal_map(height, strength=4.0, convention="opengl", method="sobel", reference_size=1024):
    """Tangent-space normal map, (H, W, 3) encoded in [0, 1]. Flat height gives (0.5, 0.5, 1.0)."""
    dx, drow = gradients(height, method)
    scale = strength * height.shape[1] / float(reference_size) if reference_size else strength
    # Surface z = h(u, v): n = (-dh/du, -dh/dv, 1). With v pointing up, dh/dv = -dh/drow.
    nx = -dx * scale
    ny = drow * scale
    if convention == "directx":
        ny = -ny
    elif convention != "opengl":
        raise ValueError(f"unknown normal convention '{convention}' (opengl, directx)")
    nz = np.ones_like(height)
    inv_length = 1.0 / np.sqrt(nx * nx + ny * ny + nz * nz)
    return (np.stack([nx, ny, nz], axis=-1) * inv_length[..., None] * 0.5 + 0.5).astype(np.float32)


def ambient_occlusion(height, radii=(2.0, 6.0, 16.0), strength=3.0, power=1.0):
    """Height-difference AO: how far each pixel sits below its blurred neighbourhood, averaged over several radii.

    Cheap and tileable, not a ray-traced horizon. 1 = unoccluded (flat height gives exactly 1).
    """
    occlusion = np.zeros_like(height, dtype=np.float32)
    for blurred in filters.gaussian_blur_many(height, radii):
        occlusion += np.clip(blurred - height, 0.0, None)
    occlusion /= max(len(radii), 1)
    ao = np.clip(1.0 - occlusion * strength, 0.0, 1.0)
    return filters.gamma(ao.astype(np.float32), power)


def laplacian(height):
    return (_roll(height, 1, 0) + _roll(height, -1, 0) + _roll(height, 0, 1) + _roll(height, 0, -1)
            - 4.0 * height).astype(np.float32)


def convexity(height, radii=(1.0,)):
    """Signed curvature: > 0 on convex shapes (ridges, bumps), < 0 in concave ones (crevices).

    Scale-normalised Laplacian of the blurred height (sigma^2 * L), averaged over radii, so radii of different
    size contribute comparably.
    """
    total = np.zeros_like(height, dtype=np.float32)
    for radius, blurred in zip(radii, filters.gaussian_blur_many(height, radii)):
        sigma = max(float(radius), 1.0)
        total += -laplacian(blurred) * sigma * sigma
    return total / max(len(radii), 1)


def curvature_map(height, radii=(1.0, 4.0), strength=8.0):
    """Curvature encoded around mid grey: 0.5 flat, brighter convex, darker concave (Substance-style)."""
    return np.clip(0.5 + convexity(height, radii) * strength, 0.0, 1.0).astype(np.float32)


def cavity_map(height, radius=1.0, strength=8.0):
    """Cavity: white everywhere, darkening only in concave crevices. Meant to multiply albedo or AO."""
    concave = np.clip(-convexity(height, (radius,)), 0.0, None)
    return np.clip(1.0 - concave * strength, 0.0, 1.0).astype(np.float32)


def roughness_map(cavity=None, curvature=None, height=None, cavity_weight=1.0, curvature_weight=0.5,
                  height_weight=0.0, minimum=0.35, maximum=0.85, contrast=1.0):
    """Simple derived roughness: crevices (dirt) rougher, convex edges (worn, polished) smoother.

    Each source gives a 0..1 "rough" term (1 - cavity, 1 - curvature, 1 - height); their weighted mean, after
    contrast around 0.5, is mapped to [minimum, maximum]. Sources with weight 0 or None are ignored.
    """
    terms, weights = [], []
    for source, weight in ((cavity, cavity_weight), (curvature, curvature_weight), (height, height_weight)):
        if source is not None and weight > 0:
            terms.append((1.0 - source) * weight)
            weights.append(weight)
    if not terms:
        raise ValueError("roughness needs at least one source with a weight > 0")
    t = sum(terms) / sum(weights)
    t = filters.contrast(t.astype(np.float32), contrast)
    return (minimum + t * (maximum - minimum)).astype(np.float32)


def threshold_mask(height, coverage=0.5, softness=0.02):
    """Anti-aliased mask with a share `coverage` of the area white (the highest parts of the height)."""
    level = np.quantile(height, 1.0 - coverage)
    return np.clip((height - level) / max(softness, 1e-4) + 0.5, 0.0, 1.0).astype(np.float32)


def resolve_channel(maps, source, shape):
    """Resolves one channel-pack source.

    source: a constant ("0", "1", "0.5"), a map name ("ao"), a component ("normal.x", "normal.y", "normal.z"),
    and optionally "1-" in front to invert ("1-roughness").
    """
    source = source.strip()
    if source.startswith("1-"):
        return (1.0 - resolve_channel(maps, source[2:], shape)).astype(np.float32)
    try:
        return np.full(shape, float(source), dtype=np.float32)
    except ValueError:
        pass
    if "." in source:
        name, component = source.split(".", 1)
        return maps[name][..., "xyzw".index(component) if component in "xyzw" else "rgba".index(component)]
    if source not in maps:
        raise KeyError(f"channel pack source '{source}' is not one of the maps: {sorted(maps)}")
    data = maps[source]
    if data.ndim != 2:
        raise ValueError(f"'{source}' has {data.shape[-1]} channels; pick one, e.g. '{source}.x'")
    return data


def pack_channels(maps, spec):
    """Packs single-channel sources into one RGBA image.

    spec: {"R": "metallic", "G": "ao", "B": "detail", "A": "smoothness"} (a Unity HDRP / URP mask map).
    Missing channels default to 1.
    """
    shape = next(iter(maps.values())).shape[:2]
    channels = [np.clip(resolve_channel(maps, spec.get(c, "1"), shape), 0.0, 1.0) for c in "RGBA"]
    return np.stack(channels, axis=-1).astype(np.float32)


def tone_map(height, luminance, scale=1.0, height_weight=0.55, band_weight=0.30, grain_weight=0.15, k=1.0 / 0.55):
    """Band-limited brightness variation (the AWP foam mat detail G): the height's own shading (height minus a
    40 px blur), the source's clump-scale variation (luminance minus a 24 px blur) and its fine grain (luminance
    minus a 2 px blur, tanh of 0.8 z), each soft-normalised, mixed and soft-normalised again. Nothing larger than
    about 40 px survives, so the tone never forms large blotches. Sizes are px at reference, times scale."""
    detail = filters.soft_normalize(height - filters.gaussian_blur(height, 40.0 * scale), k)
    band = filters.soft_normalize(luminance - filters.gaussian_blur(luminance, 24.0 * scale), k)
    fine = luminance - filters.gaussian_blur(luminance, 2.0 * scale)
    grain = np.tanh(fine / max(float(fine.std()), 1e-9) * 0.8)
    mixed = height_weight * detail + band_weight * band + grain_weight * (grain * 0.5 + 0.5)
    return filters.soft_normalize(mixed, k)


def slopes(height, method="sobel", factor=1.0):
    """(dH/dx, dH/dv) in height units per tile (x right, v up), times factor (height_range_m / tile_size_m turns
    them into metres per metre)."""
    dx, drow = gradients(height, method)
    h, w = height.shape
    return (dx * w * factor).astype(np.float32), (-drow * h * factor).astype(np.float32)


def nice_ceiling(value):
    """The value rounded up to two significant figures (an automatic slope_scale that reads well in a shader)."""
    if value <= 0:
        return 1.0
    magnitude = 10.0 ** np.floor(np.log10(value) - 1.0)
    return float(np.ceil(value / magnitude - 1e-9) * magnitude)


def slope_map(slope_x, slope_v, scale):
    """Signed slopes encoded 0.5 + 0.5 * slope / scale (clipped): R = dH/dx, G = dH/dv, B = 0."""
    encode = lambda s: np.clip(0.5 + 0.5 * s / scale, 0.0, 1.0)
    return np.stack([encode(slope_x), encode(slope_v), np.zeros_like(slope_x)], axis=-1).astype(np.float32)
