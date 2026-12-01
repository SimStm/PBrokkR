"""Packed bubbles / cells, the recipe of Arcade Weather Physics Tools~/foam/make_foam_bubbles.py.

Dart throwing on a periodic tile, largest first: radii follow the inverse-cubic number density of foam bubbles
(p(r) ~ r^-3 between min and max radius, the distribution the AWP script takes from Weta, SIGGRAPH 2022: many small
bubbles, few large ones, each size band holding a similar share of the area), sorted from large to small; each
candidate is kept when it does not press into a placed one deeper than `overlap` times the smaller radius. Kept discs are drawn 1.22 times larger (pressed together: the gaps close to narrow creases), each with
a slightly wobbling outline (radius modulated by the angle) and its own height (0.75 to 1). Placement stops when the
covered area reaches `coverage` (or the candidates run out). Positions and radii are in tile units, so a seed gives
the same layout at every resolution.

Profiles: hemisphere sqrt(1 - d^2) (a spherical cap), dome 1 - d^2 (softer), flat smoothstep plateau (cells).
"""
import numpy as np

DRAW_SCALE = 1.22


def place(seed, min_radius, max_radius, coverage, overlap, max_candidates=60000):
    """[(x, y, r)] in tile units (0..1), largest first."""
    rng = np.random.default_rng([int(seed), 101])
    min_radius, max_radius = sorted((max(min_radius, 1e-4), max(max_radius, 1e-4)))
    # Inverse CDF of p(r) ~ r^-3 on [min, max]; E[r^2] = 2 ln(max / min) / (min^-2 - max^-2).
    lo, hi = min_radius ** -2, max_radius ** -2
    mean_area = np.pi * 2.0 * np.log(max_radius / min_radius) / max(lo - hi, 1e-12)
    count = int(min(max_candidates, max(16, 6 * coverage / (mean_area * DRAW_SCALE ** 2))))
    radii = np.sort((lo - rng.uniform(0.0, 1.0, count) * (lo - hi)) ** -0.5)[::-1]
    positions = rng.uniform(0.0, 1.0, (count, 2))
    cell = 2.0 * max_radius
    cells_per_side = max(1, int(1.0 / cell))
    grid = {}
    placed = []
    covered = 0.0
    target = coverage
    for (x, y), r in zip(positions, radii):
        cx, cy = int(x * cells_per_side), int(y * cells_per_side)
        ok = True
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for bx, by, br in grid.get(((cx + dx) % cells_per_side, (cy + dy) % cells_per_side), ()):
                    ddx = (x - bx + 0.5) % 1.0 - 0.5
                    ddy = (y - by + 0.5) % 1.0 - 0.5
                    if ddx * ddx + ddy * ddy < (r + br - overlap * min(r, br)) ** 2:
                        ok = False
                        break
                if not ok:
                    break
            if not ok:
                break
        if not ok:
            continue
        placed.append((float(x), float(y), float(r)))
        grid.setdefault((cx, cy), []).append((x, y, r))
        # Coverage of the drawn discs, discounting the share pressed into neighbours.
        covered += np.pi * (r * DRAW_SCALE) ** 2 * (1.0 - 0.5 * overlap)
        if covered >= target:
            break
    return placed


def _profile(d, profile):
    if profile == "dome":
        return np.clip(1.0 - d * d, 0.0, 1.0)
    if profile == "flat":
        t = np.clip((1.0 - d) * 4.0, 0.0, 1.0)
        return t * t * (3.0 - 2.0 * t)
    return np.sqrt(np.clip(1.0 - d * d, 0.0, 1.0))


def rasterise(placed, size, seed, profile="hemisphere"):
    """Height (size x size, 0..1): the maximum of the bubble caps, drawn with wrap-around."""
    rng = np.random.default_rng([int(seed), 202])
    height = np.zeros((size, size), dtype=np.float64)
    coords = (np.arange(size) + 0.5) / size
    for x, y, r in placed:
        radius = r * DRAW_SCALE
        reach = int(np.ceil(radius * 1.15 * size)) + 1
        ci, cj = int(x * size), int(y * size)
        cols = np.arange(ci - reach, ci + reach + 1) % size
        rows = np.arange(cj - reach, cj + reach + 1) % size
        gx = (coords[cols] - x + 0.5) % 1.0 - 0.5
        gy = (coords[rows] - y + 0.5) % 1.0 - 0.5
        dx, dy = np.meshgrid(gx, gy, indexing="xy")
        angle = np.arctan2(dy, dx)
        phase = rng.uniform(0.0, 2.0 * np.pi, 3)
        peak = rng.uniform(0.75, 1.0)
        wobble = (1.0 + 0.06 * np.sin(2 * angle + phase[0]) + 0.04 * np.sin(3 * angle + phase[1])
                  + 0.03 * np.sin(5 * angle + phase[2]))
        d = np.hypot(dx, dy) / (radius * wobble)
        cap = _profile(d, profile) * peak
        block = np.ix_(rows, cols)
        height[block] = np.maximum(height[block], cap)
    return height.astype(np.float32)


def make_bubbles(size, seed, min_radius, max_radius, coverage, overlap, profile):
    """Raw bubble height. min_radius / max_radius in tile units."""
    return rasterise(place(seed, min_radius, max_radius, coverage, overlap), size, seed, profile)
