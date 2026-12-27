# Simple mode (macros)

Simple mode has eight controls. Each one is a **macro**: it moves several parameters together, the way a person who knows the pipeline would. Under each control the app lists the maps it changes and has a link to the parameters behind it in Advanced mode.

A macro at its neutral value changes nothing, so the preset you started from stays as it was.

## TL;DR

1. Start with **Relief depth**: most materials need only this.
2. Balance **Fine grain × large forms** for the distance the surface is seen from.
3. For a photo, use **Emphasise cracks** and a little **Smooth**.
4. Turn on **Make tileable** if a seam shows.
5. Put a control back to its neutral value to undo it.

## Relief depth

How deep the relief looks under light. It raises the normal strength and, with it, the AO.

![Relief depth at 0.4, 1 and 2.2](/images/cmp_macro_relief_depth.jpg)

Range 0 to 3, neutral 1. Use it first: most materials need only this.

## Fine grain × large forms

Which sizes of detail count. To the left, pores and grain; to the right, the large shapes.

![Detail scale at -1, 0 and 1](/images/cmp_macro_detail_scale.jpg)

Range -1 to 1, neutral 0. Go right for surfaces seen from far away, left for close-ups.

## Smooth

Blurs the height and removes the noise of a photo.

![Smooth at 0, 0.5 and 1](/images/cmp_macro_smooth.jpg)

Range 0 to 1. A little goes a long way: too much and the material looks like wax.

## Shadow in the gaps (AO)

How dark crevices and valleys get.

![AO amount at 0, 1 and 2](/images/cmp_macro_ao_amount.jpg)

Range 0 to 2, neutral 1. At 0 there is no baked shadow, which is right when the engine computes its own.

## Roughness

Glossy to the left, matte to the right. It shifts the roughness map as a whole.

![The roughness map at -1, 0 and 1](/images/cmp_macro_roughness.jpg)

Range -1 to 1, neutral 0.

## Emphasise cracks

Pushes thin dark lines of a photo down, as cracks and joints. Photo input only.

![Crevices at 0, 1 and 2](/images/cmp_macro_crevices.jpg)

Range 0 to 2.

## Make tileable

On or off. Removes the seam of an input that does not repeat. See [Making it tile](../inputs/seamless.md).

## Invert relief

On or off. Swaps high and low, for images where dark is high.

![Invert off and on: the height and the lit result](/images/cmp_macro_invert.jpg)

## On the command line

```powershell
pbrokkr-cli generate rock.jpg -p photo_rock --macro relief_depth=1.6 --macro seamless=on
```

`pbrokkr-cli macros` lists them with their ranges. The app and the command line compute macros with the same arithmetic, so the same values give the same files.

## Troubleshooting

| What you see | Why | Fix |
| --- | --- | --- |
| The material looks like wax | **Smooth** is too high | Lower it |
| **Emphasise cracks** does nothing | It works on a photo only | Check the kind in **1 · Input** |
| The gaps look too dark in the engine | The engine adds its own shadow to the baked one | Lower **Shadow in the gaps (AO)**, down to 0 |

## Related

- [Advanced mode](advanced-mode.md)
- [Making it tile](../inputs/seamless.md)
- [Your first material](../guide/first-material.md)
