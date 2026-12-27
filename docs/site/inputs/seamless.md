# Making it tile

A texture **tiles** when its left edge continues into its right edge and its top into its bottom, so repeating it shows no line. A photo almost never does. PBrokkR can fix that before it makes the maps.

![The five seam modes, each shown repeated 2 by 2: the colour above, the lit relief below](/images/cmp_seamless.jpg)

## TL;DR

1. In the **3D preview**, set the tiling to 2 or 3 and look where the copies meet.
2. If there is a line, turn on **Make tileable**.
3. For another look, choose the method in `seam_mode`; `offset_blend` suits even, grainy surfaces.
4. Widen or narrow the blended band with `seam_blend_width`.

## The quick way

In Simple mode, turn on **Make tileable**. In the 3D preview set **Tiling** to 2 or 3 and look where the copies meet.

## The modes

`seam_mode` chooses the method.

| Mode | How it works | Use it for | Watch out for |
| --- | --- | --- | --- |
| `none` | Nothing: the input is assumed to tile | Inputs that already tile, and procedural heights | A visible line if it did not |
| `offset_blend` | Shifts the image by half and blends the old borders away, keeping the contrast | Even, grainy surfaces: rock, sand, concrete | Large distinct shapes get doubled |
| `histogram_preserving` | Blends like `offset_blend` but keeps the exact spread of tones | Surfaces where a washed-out blend would show | Slower |
| `periodic` | Removes only the smooth difference between opposite borders | Inputs that almost tile, or have a light gradient | Does not hide strong borders |
| `mirror` | Mirrors the image in both directions | Anything, guaranteed to tile | The symmetry is easy to spot |

`seam_blend_width` sets how wide the blended band is. `seam_target` chooses what is made seamless: the **source** image (the default, so the albedo tiles too) or the estimated **height**.

## Why the other maps need no fix

Every filter after this step wraps around the border, as if the image were already repeated. So once the height tiles, the normal, AO, curvature and the rest tile too, with no extra work.

## Check it

- In the app: **Tiling** at 2 or more in the 3D preview, and **Zoom 2x2** under the large map.
- On the command line: `--sheet` writes a contact sheet that includes the lit result repeated 2 by 2.

## Troubleshooting

| What you see | Why | Fix |
| --- | --- | --- |
| A line is still visible | `periodic` does not hide strong borders, and `none` does nothing | Use `offset_blend` or `histogram_preserving` |
| Large shapes appear twice | `offset_blend` doubles distinct shapes | Lower `seam_blend_width`, or use an image without large objects |
| The symmetry is easy to see | The mode is `mirror` | Choose another mode |
| The height tiles but the colour does not | `seam_target` is the height | Set it to the source |

## Related

- [Parameters: Seam (tiling)](../params/seam.md)
- [Simple mode (macros)](../maps/simple-mode.md)
- [Input kinds](index.md)
