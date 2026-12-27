# Your first material

Ten minutes, from a photo to files in your engine. Open the app first ([Install and run](./install.md)).

## TL;DR

1. Drop a picture on **1 · Input** and check the kind that PBrokkR guessed.
2. In the **3D preview**, set the tiling to 2 or 3 repeats and look for a seam.
3. In **2 · Adjust**, change **Relief depth** first; turn on **Make tileable** if you see a seam.
4. Save with `Ctrl+S`.
5. In **3 · Export**, choose the engine and press **Export full resolution** (`Ctrl+E`).

## 1. Give it an image

Go to the **1 · Input** panel and drop a picture on it, or use **File > Open image…** (`Ctrl+O`).

PBrokkR looks at the image and guesses what it is: a **height map** (grey, white is high), a **photo**, or a **normal map** (the blue-purple kind). The guess is shown as a selected card. If it is wrong, click the right card.

No image at hand? Click the **Generate (procedural)** card and you get a height made from nothing. See [Procedural heights](../inputs/procedural.md).

Watch the relief change on the plane and the light move across the sphere. Compare the highlights along the edges of the rocks.

<video controls muted playsinline preload="metadata" width="100%" src="/pbrokkr/docs/relief.mp4"></video>

## 2. Look at it

The **3D preview** shows the material on a plane, lit by a light you can move.

- Drag to turn the view, use the wheel to zoom, `Shift` + drag to move the light.
- **Mesh & tiling** changes the shape (plane, sphere, cube, cylinder) and how many times the texture repeats. Set it to 2 or 3 repeats: this is how you spot a seam.

The **Maps** panel on the right shows every map. Click one to see it large.

## 3. Adjust

Open **2 · Adjust**. In **Simple** mode there are eight controls, each named for what you see:

![Three values of the relief depth control](/images/cmp_macro_relief_depth.jpg)

Start with **Relief depth**, then **Fine grain × large forms**. If the texture shows a seam when it repeats, turn on **Make tileable**. Each control is explained in [Simple mode](../maps/simple-mode.md).

Need more? Switch to **Advanced** at the top: every parameter is there, each with a `?` button that explains it.

## 4. Save it

**File > Save material** (`Ctrl+S`) asks for a name and a category, and stores the material in your library with a thumbnail. It appears in the **Library** panel, and you can open it again any time with a double click.

![The save dialog: name, category with suggestions, and where the file will go](/images/app_save_material.jpg)

## 5. Export

Open **3 · Export**.

1. Choose the **Engine / target**: Unity URP, Unity HDRP, Unreal Engine 5, Godot 4, or *Standalone* for loose maps.
2. Check the list **Files to be written**.
3. Press **Export full resolution** (`Ctrl+E`).

![The export panel with the Unreal Engine 5 profile and the list of files](/images/app_export_profiles.jpg)

The files go to `exports/<name>` in your library unless you choose another folder. Next to the maps you get `*_IMPORT_NOTES.md`, which says how to set up each texture in that engine.

The export button turns grey after an export and stays grey until you change something: there is nothing new to write.

## The same thing on the command line

**File > Copy the command line (CLI)** puts the equivalent command on the clipboard. A typical one:

```powershell
pbrokkr-cli generate rock.jpg -p photo_rock --macro relief_depth=1.4 --profile unreal -o out\rock
```

## Troubleshooting

| What you see | Why | Fix |
| --- | --- | --- |
| The relief looks inside out | Dark means high in your image, or a normal map was read in the wrong convention | Turn on **Invert relief**, or change `input_normal_convention` |
| There is a line where the texture repeats | The input does not tile | Turn on **Make tileable** |
| The surface shows terraces | The height is an 8-bit image | Use a 16-bit PNG, or raise `height_dequantize_blur` to about 0.5 |
| The export button is grey | Nothing changed since the last export | Change something, or use the files that are already there |

## Related

- [Simple mode (macros)](../maps/simple-mode.md)
- [Making it tile](../inputs/seamless.md)
- [Engine profiles](../export/profiles.md)
- [Library and files](library.md)
