# Files and manifest

An export writes the maps and two JSON files: one to make the same maps again, and one that describes them.

## TL;DR

1. Keep `<prefix>_params.json` beside the textures: it is the recipe.
2. Run `pbrokkr-cli generate <image> -p <prefix>_params.json` to get the same files again.
3. Read `<prefix>_manifest.json` from a program to know what each file holds.
4. With an engine profile, follow `<prefix>_IMPORT_NOTES.md`.
5. Add `--sheet` to judge many exports at a glance.

## What an export writes {#list}

A Standalone export of `rock` writes:

```text
rock_Height.png        16-bit grey
rock_Normal.png
rock_AO.png
rock_Curvature.png
rock_Cavity.png
rock_Roughness.png
rock_MaskMap.png       packed RGBA
rock_Albedo.png        when the input is a photo
rock_manifest.json
rock_params.json
```

An engine profile changes the names and the set ([Engine profiles](./profiles.md)) and adds `rock_IMPORT_NOTES.md`.

## `_params.json`: the recipe

Every parameter used for this run, in one flat JSON object. It is itself a preset: give it back with `-p` and you get the same files again.

```powershell
pbrokkr-cli generate rock.jpg -p out\rock\rock_params.json -o out\rock_again
```

Keep it next to the textures. It is the answer to "how was this made?" six months later.

## `_manifest.json`: the description

What each file is, for programs that read the set: file name, the map it holds, channels, bit depth, colour space (sRGB or linear), the normal convention, and the physical scale when one was set.

```json
{
  "generator": "pbrgen 1.0.0",
  "profile": "standalone",
  "output_prefix": "rock",
  "size": [1024, 1024],
  "normal_convention": "opengl",
  "files": [
    { "map": "height", "file": "rock_Height.png", "channels": "gray", "bit_depth": 16, "color_space": "linear" },
    { "map": "normal", "file": "rock_Normal.png", "channels": "RGB", "bit_depth": 8, "color_space": "linear" }
  ]
}
```

The example is shortened; open a real manifest to see every field.

## Bit depth and formats

| File | Format |
| --- | --- |
| Height | 16-bit PNG by default; `height_bits = 8`, or `height_format = exr_float` / `exr_half` |
| Slope | 16-bit PNG |
| Everything else | 8-bit PNG |

## The contact sheet

`--sheet` on the command line adds `<prefix>_sheet.png`: every map side by side with labels, plus the lit result repeated 2 by 2. It is the fastest way to judge a batch without opening an engine.

## Troubleshooting

| What you see | Why | Fix |
| --- | --- | --- |
| There is no `_Albedo` file | The input is not a photo | Turn `albedo_enabled` on for a colour input |
| The height shows terraces in the engine | It was imported in 8 bits | Import it as a 16-bit, single-channel texture |
| The names differ from this list | An engine profile was chosen | See [Engine profiles](./profiles.md) |

## Related

- [Engine profiles](profiles.md)
- [Exporting](index.md)
- [Command line](../reference/cli.md)
