# Library and files

The **library** is one folder on your computer where PBrokkR keeps what you make. You choose where it is.

## TL;DR

1. Save a material with `Ctrl+S` and give it a name and a **category**.
2. Open it again with a double click in the **Library** panel.
3. Find your files in `Documents/PBrokkR`; change the folder in **File > Preferences**.
4. Copy a material file to share it: it holds the parameters, with a copy of the image beside it.

## Where it is

The default is `Documents/PBrokkR`. Change it in **File > Preferences** (`Ctrl+,`), or start the app with `--library <folder>` for one session. Changing the folder does not move the files that are already in the old one.

```text
PBrokkR/
  materials/<category>/<name>.json          a saved material
  materials/<category>/<name>_source.png    the image it was made from (a copy)
  exports/<name>/                           exported maps
  layouts/<name>.json                       window layouts
  thumbnails/                               one small picture per material
  .cache/                                   temporary files; safe to delete
```

## Materials

A **material** is everything needed to make the maps again: all parameters, plus a copy of the input image. It is a plain JSON file, so it can be copied, shared and kept in version control. It never holds a path to a folder of your computer.

- **Save**: **File > Save material** (`Ctrl+S`). The dialog asks for a name and a **category**.
- **Open**: double-click a card in the **Library** panel, or **File > Open material…** (`Ctrl+Shift+O`).
- **Apply to what is open**: drag a card onto the 3D preview.

### Categories

A category is a sub-folder of `materials`. In the save dialog you can click a suggestion (`rock`, `ground`, `bark`, `foam`…) or type any name: a new name makes a new folder. Leave it empty to save without a category.

### Examples

The presets that come with PBrokkR are shown under **Examples**. They are read-only: opening one and saving it puts a copy in your library, and the original stays as it was.

### Thumbnails

A thumbnail is rendered when a material is saved, with the same lighting as the 3D preview. If a thumbnail is missing or older than its material, it is made again the next time the library is shown.

## Opening and saving files

PBrokkR has its own file dialog, the same on every system. It opens in the library, shows thumbnails for images and materials, and has a field where you can paste a full path. **Another folder…** in the save dialog lets a material go anywhere, not only into the library.

## Where exports go

The **Output folder** in the Export panel starts as `exports/<prefix>` in the library. **Choose…** picks another folder; the choice is kept for that material.

## Troubleshooting

| What you see | Why | Fix |
| --- | --- | --- |
| The library is empty after a change of folder | The files stay in the old folder | Move them yourself, or go back to the old folder |
| An example cannot be changed | Examples are read-only | Save it: the copy goes to your library |
| A thumbnail is missing | It was not made yet | Show the library again: it is made at that moment |

## Related

- [Your first material](first-material.md)
- [Files and manifest](../export/files.md)
- [Panels and layouts](panels-and-layouts.md)
