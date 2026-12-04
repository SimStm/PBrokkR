# Panels and layouts

The window is made of panels that you arrange like in a desktop program.

## Moving things

| To do this | Do this |
| --- | --- |
| Make a panel wider or taller | Drag the border between two panels. The neighbours give way: when the one next to it reaches its minimum, the next one shrinks. |
| Stack two panels as tabs | Drag a tab onto the tab bar of another group. |
| Put a panel beside another | Drag its tab to the left, right, top or bottom half of that panel. |
| Give a panel a whole side of the window | Drag its tab to the very edge of the window. The blue area shows where it will land. |
| See one panel alone | Double-click its tab. Double-click again to go back. |
| Close a panel | Click the `×` on its tab. |
| Bring a closed panel back | **View > Panels**, or the command palette ("Panel: …"). |

The arrangement is remembered when you close the app.

## Ready-made layouts

**View > Layout** has three:

| Layout | Use it when |
| --- | --- |
| **Default** | Everyday work: steps on the left, the preview in the middle, maps on the right, the library below. |
| **Classic** | You prefer the earlier arrangement: one column of steps and a large preview. |
| **Compare** | You want the preview and one large map side by side. |

| Classic | Compare |
| --- | --- |
| ![The classic layout](/images/app_layout_classic.jpg) | ![The compare layout](/images/app_layout_compare.jpg) |

## Your own layouts

1. Arrange the panels.
2. **View > Layout > Save layout as…** and give it a name.

It now appears in **View > Layout** and in the command palette. **Manage layouts…** renames and deletes them.

A layout is a small JSON file in the `layouts` folder of your library. **Export layout…** writes the current one to
any folder; **Import layout…** reads one from any folder, so a layout can be copied to another computer or shared.

```json
{
  "format": "pbrgen-layout",
  "version": 1,
  "name": "Wide preview",
  "layout": { "kind": "split", "dir": "row", "sizes": [25, 75], "children": [] }
}
```

A file that names panels that do not exist, or that was written by a newer version, is refused with a message that
says why; your current layout is left as it was.
