# Advanced mode

Advanced mode shows every parameter of the pipeline, in the order the pipeline runs. Use it when a macro gets you close and one detail is still wrong.

![Advanced mode with the help of a parameter open](/images/app_advanced_help.jpg)

## TL;DR

1. Choose **Advanced** at the top.
2. Search for the parameter by name, or open its group.
3. Click `?` to read what it does and which maps it changes.
4. Change one thing at a time, and use the button beside it to go back to the preset.
5. From Simple mode, **See in advanced** jumps to what a control moved.

## Finding your way

- The parameters are in **groups** that follow the pipeline: Input, Seam, Photo, Height, Normal, AO, Curvature, Cavity, Roughness, Mask, Pack, Export.
- The **search** field filters by name.
- A parameter that differs from the preset is marked, and has a button to put it back.
- The `?` button of each parameter explains it, gives a tip, and lists the maps it changes.

In Simple mode, **See in advanced** under a control jumps to the parameters that control moved.

## The ones worth knowing

### Normal strength

`normal_strength` multiplies the slopes. It changes how strong the lighting reacts, not the height itself.

![Normal strength at 2, 6 and 14](/images/cmp_normal_strength.jpg)

### AO strength

`ao_strength` sets how dark a given depth gets; `ao_power` bends the result.

![AO strength at 1, 3 and 8](/images/cmp_ao_strength.jpg)

### Shaping the height

| Parameter | Effect |
| --- | --- |
| `height_highpass` | Removes shapes larger than this size: fixes uneven lighting in a photo |
| `height_blur` | Softens |
| `height_normalize` | How the range is stretched: `percentile` (default), `tanh` (no flat plateaus), `equalize`, `none` |
| `height_contrast`, `height_gamma` | Contrast, and sharper peaks or wider valleys |
| `height_levels_low`, `height_levels_high` | Cut the darkest or brightest part |

### Photo to height

The `photo_*` group controls how a photo becomes a height: how strongly the lighting is removed, the weight of each size of detail, and the cracks. Start from the `photo_rock` preset and change one thing at a time.

## The full list

Every parameter, with its default, range and help: [Parameters](../reference/params.md).

## Resetting

**Edit > Reset every parameter** goes back to the preset. **Edit > Reset the simple adjustments** puts only the macros back to neutral.

## Troubleshooting

| What you see | Why | Fix |
| --- | --- | --- |
| A parameter is not in the list | The search field still has text | Clear it |
| A photo parameter has no effect | The input is not a photo | Choose **Photo** in **1 · Input** |
| You lost your way | Too many parameters changed | **Edit > Reset every parameter** |

## Related

- [Parameters](../reference/params.md)
- [Simple mode (macros)](simple-mode.md)
- [The maps](index.md)
