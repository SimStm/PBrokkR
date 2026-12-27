# Physical scale, tone and slope

These are optional. Leave them alone until you need them.

## TL;DR

1. Leave these off for a normal material.
2. For true slopes, set both `tile_size_m` and `height_range_m`.
3. Turn on `tone_enabled` to bring relief and grain into a flat colour.
4. Turn on `slope_enabled` when a shader reads the slope directly.
5. Use `height_format` `exr_float` or `exr_half` for displacement in float.

## Physical scale

By default the normal strength is a look, not a measurement. If you know the real size of the surface, PBrokkR can compute the true slopes.

| Parameter | Meaning |
| --- | --- |
| `tile_size_m` | How many metres one repeat of the texture covers |
| `height_range_m` | The height difference, in metres, between black and white |

With both set, the normal map shows the real steepness of that surface, and the values are written in the manifest so an engine or a shader can use the same numbers for displacement.

```powershell
pbrokkr-cli generate foam.png -p foam_mat --set tile_size_m=4 --set height_range_m=0.12 -o out\foam
```

## Tone map

`tone_enabled` writes `<prefix>_Tone.png`: a grey map of brightness variation that a shader multiplies into a flat colour, so a surface with one colour still shows its relief and grain. It mixes three things, each with a weight:

| Parameter | What it adds |
| --- | --- |
| `tone_height_weight` | The shading of the height itself |
| `tone_band_weight` | Clump-sized variation of the source image |
| `tone_grain_weight` | The fine grain of the source image |

## Slope map

`slope_enabled` writes `<prefix>_Slope.png`: the slope of the height in X (red) and Y (green), signed, in 16 bits. A shader can read the slope directly instead of sampling the height several times.

- `slope_scale` is the slope that maps to the ends of the range. `0` picks it automatically and writes the value used in the manifest.
- `slope_pack_height` also writes `<prefix>_SlopeHeight.png`, with the slope in R and G and the height in B and A.

## Two-channel packing

`pack_channels = rg` writes a packed texture with only R and G, for the BC5 format: two channels at high quality.

## Float heights (EXR)

`height_format` can be `exr_float` or `exr_half` instead of PNG. The Godot profile uses it, and it suits displacement in renderers that read float images.

## Troubleshooting

| What you see | Why | Fix |
| --- | --- | --- |
| The physical scale changes nothing | Only one of the two values is set | Set `tile_size_m` and `height_range_m` |
| `normal_strength` changes nothing | With a physical scale, the strength comes from the measures | Set one of the two values to 0 to choose the strength by eye |
| A texture pack cannot be written | The height is EXR, and a pack holds PNG only | Set `height_format` to `png` |

## Related

- [Parameters: Physical scale](../params/physical.md)
- [Parameters: Tone](../params/tone.md)
- [Parameters: Slope](../params/slope.md)
- [The maps](index.md)
