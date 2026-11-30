"""pbrgen: derives tileable PBR maps (normal, AO, curvature, cavity, roughness, packed masks) from a height map.

Height is the master map: every other map is computed from it with wrap-around filters, so if the height tiles,
everything tiles. The height comes from a height map, a photo / albedo (pbrgen/height_from_photo.py) or a normal
map (Frankot-Chellappa integration), after the input is optionally made tileable (pbrgen/seamless.py).

Command line: pbrgen/cli.py (`python -m pbrgen`, or pbrgen.cmd / pbrgen.sh at the project root).

Not yet implemented (later steps):
  - web app                           (TODO hook: not created yet)
"""

__version__ = "0.3.0"
