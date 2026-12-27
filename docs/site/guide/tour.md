# Tour of the app

The app has three areas: one to make a material, one for your library and one to export. This page says what each part is for.

![The app in English](/images/app_english.jpg)

## TL;DR

1. Work in the **Material** area: **1 · Input**, then **2 · Adjust**.
2. Press `1`, `2` and `3` to go to the **Material**, **Library** and **Export** areas.
3. Judge the result in the **3D preview**, and each map in **Maps**.
4. Stay in **Simple** for eight controls, or choose **Advanced** for every parameter.
5. Press `Ctrl+K` and type to find any command.
6. Click the `?` of a parameter to read what it does.

## The three areas {#areas}

The buttons **Material**, **Library** and **Export** in the top bar change the panels on screen. The material is the same in all three, so you can go back and forth without losing anything.

| Area | Key | What it shows |
| --- | --- | --- |
| **Material** | `1` | The input and the adjustments, the 3D preview and the maps. |
| **Library** | `2` | Your saved materials and the examples, with the 3D preview beside them. |
| **Export** | `3` | The export options, the 3D preview and the log. |

![The Library area in the light theme](/images/app_library_light.jpg)

The keys do nothing while you type in a field. The areas are also in the **View** menu.

## Top bar

| Part | What it does |
| --- | --- |
| **File, Edit, View, Help** | The menus. Every action of the app is in one of them. |
| **Material, Library, Export** | The three areas (`1`, `2`, `3`). |
| Open image, open material, save | The three icon buttons after the areas (`Ctrl+O`, `Ctrl+Shift+O`, `Ctrl+S`). |
| File name | The image or material that is open, with its size. **unsaved** beside it means that a change is not in a material file yet: see [the automatic draft](welcome.md). |
| **Simple / Advanced** | Eight plain controls, or every parameter. |
| **Command palette** (`Ctrl+K`) | Type a few letters of what you want. |
| Sun or moon | Switches between the light and the dark theme. |
| **EN** / **PT** | Switches the language of the interface and of the parameter help. |
| The blue **Export** button | Writes the files (`Ctrl+E`), from any area. |

**File > Copy the command line (CLI)** copies the command that gives the same result. **File > Preferences…** (`Ctrl+,`) sets the look, the library folder and more: see [Preferences](preferences.md). **Help** has the shortcuts (`F1`), **Leave your feedback** and **About**.

## The panels

| Panel | What is in it |
| --- | --- |
| **1 · Input** | The image, the kind of input, and the procedural generator. |
| **2 · Adjust** | The controls: simple or advanced. |
| **3 · Export** | Engine, maps, size, folder, texture pack, the files that will be written. |
| **3D preview** | The material on a mesh, with tiling, displacement and a movable light. |
| **Maps** | Every map of the pipeline, or the files of the chosen engine profile, and warnings about the input. |
| **Library** | Your saved materials by category, and the bundled examples. |
| **Log** | What the last export wrote, and the time each stage took. |

Panels can be moved, resized, stacked as tabs and closed: see [Panels and layouts](./panels-and-layouts.md).

## Notices

A small card at the bottom right says what was just done: a material saved, files exported, a layout imported. It leaves by itself after a few seconds, and stays while the pointer is over it. After a save or an export it has an **Open folder** button. A red card with an error stays until the problem is gone.

## The command palette

![The command palette](/images/app_command_palette.jpg)

Press `Ctrl+K`, type part of a command name ("exp", "layout", "sphere"), and press `Enter`. Each line shows the shortcut when there is one, so the palette is also where you learn them.

## Keyboard shortcuts

| Shortcut | Action |
| --- | --- |
| `1`, `2`, `3` | Go to the Material, Library or Export area |
| `Ctrl+K` | Find a command |
| `Ctrl+O` | Open image |
| `Ctrl+Shift+O` | Open material |
| `Ctrl+S` | Save material |
| `Ctrl+Shift+S` | Save material as |
| `Ctrl+E` | Export maps |
| `Ctrl+,` | Preferences |
| `F1` | Keyboard shortcuts |

**Help > Keyboard shortcuts** shows the current list.

## Help on every parameter

In Advanced mode each parameter has a `?` button. It opens a short explanation, a practical tip, the typical range and the maps the parameter changes. The texts are the same as in [Parameters](../reference/params.md) and in `pbrokkr-cli params`.

![Advanced mode with the help of the normal strength open](/images/app_advanced_help.jpg)

## After a reload

The open image, the language and the mode are kept in the address of the page, so they are still there after a reload. The adjustments that were not saved are in the [automatic draft](welcome.md): a notice offers to recover them.

## Troubleshooting

| What you see | Why | Fix |
| --- | --- | --- |
| A panel is not there | It belongs to another area, or it was closed | Press `1`, `2` or `3`, or use **View > Panels** |
| A photo parameter has no effect | The input is not a photo | Choose the right kind in **1 · Input** |
| An export looks wrong | The input may have a problem | Read the warnings below the maps, in **Maps** |

## Related

- [Welcome window and draft](welcome.md)
- [Your first material](first-material.md)
- [Panels and layouts](panels-and-layouts.md)
- [Simple mode (macros)](../maps/simple-mode.md)
- [Advanced mode](../maps/advanced-mode.md)
