"""pbrgen: derives tileable PBR maps (normal, AO, curvature, cavity, roughness, packed masks) from a height map.

Height is the master map: every other map is computed from it with wrap-around filters, so if the height tiles,
everything tiles.

Step 1 scope: io, filters, derivation, parameter schema and the pipeline. Not yet implemented (later steps):
  - height-from-photo estimation      (TODO hook: pipeline.estimate_height_from_photo)
  - seamless tiling of the input      (TODO hook: pipeline.make_input_seamless)
  - command line interface            (TODO hook: pbrgen/cli.py, not created yet)
  - web app                           (TODO hook: not created yet)
"""

__version__ = "0.1.0"
