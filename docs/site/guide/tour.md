# Tour of the app

The window has the steps, the 3D preview, the maps and your library. This page says what each part is for.

![The app in English](/images/app_english.jpg)

## TL;DR

1. Follow the panels in order: **1 · Input**, **2 · Adjust** and **3 · Export**.
2. Judge the result in the **3D preview**, and each map in **Maps**.
3. Stay in **Simple** for eight controls, or choose **Advanced** for every parameter.
4. Press `Ctrl+K` and type to find any command.
5. Click the `?` of a parameter to read what it does.

## Top bar

| Part | What it does |
| --- | --- |
| **File, Edit, View, Help** | The menus. Every action of the app is in one of them. |
| Open image, open material, save | The three icon buttons after the menus (`Ctrl+O`, `Ctrl+Shift+O`, `Ctrl+S`). |
| File name | The image or material that is open, with its size. |
| **Simple / Advanced** | Eight plain controls, or every parameter. |
| **Command palette** (`Ctrl+K`) | Type a few letters of what you want. |
| **EN** / **PT** | Switches the language of the interface and of the parameter help. |
| **Export** | Writes the files (`Ctrl+E`). |

**File > Copy the command line (CLI)** copies the command that gives the same result. **File > Preferences** (`Ctrl+,`) sets the library folder, the language and the adjustment mode; **Help** has the shortcuts (`F1`), **Leave your feedback** and **About**.

## The panels

| Panel | What is in it |
| --- | --- |
| **1 · Input** | The image, the kind of input, and the procedural generator. |
| **2 · Adjust** | The controls: simple or advanced. |
| **3 · Export** | Engine, maps, size, folder, texture pack, the files that will be written. |
| **3D preview** | The material on a mesh, with tiling, displacement and a movable light. |
| **Maps** | Every map of the pipeline, or the files of the chosen engine profile. |
| **Library** | Your saved materials by category, and the bundled examples. |
| **Log** | What the last export wrote, timings of each stage, and warnings about the input. |

Panels can be moved, resized, stacked as tabs and closed: see [Panels and layouts](./panels-and-layouts.md).

## The command palette

![The command palette](/images/app_command_palette.jpg)

Press `Ctrl+K`, type part of a command name ("exp", "layout", "sphere"), and press `Enter`. Each line shows the shortcut when there is one, so the palette is also where you learn them.

## Keyboard shortcuts

| Shortcut | Action |
| --- | --- |
| `Ctrl+K` | Find a command |
| `Ctrl+O` | Open image |
| `Ctrl+Shift+O` | Open material |
| `Ctrl+S` | Save material |
| `Ctrl+Shift+S` | Save material as |
| `Ctrl+E` | Export maps |
| `Ctrl+,` | Preferences |

**Help > Keyboard shortcuts** shows the current list.

## Help on every parameter

In Advanced mode each parameter has a `?` button. It opens a short explanation, a practical tip, the typical range and the maps the parameter changes. The texts are the same as in [Parameters](../reference/params.md) and in `pbrokkr-cli params`.

![Advanced mode with the help of the normal strength open](/images/app_advanced_help.jpg)

## The address bar keeps the state

Mode, language, mesh, tiling, preset and macro values are kept in the URL. Reload the page and you are where you were; copy the address to come back to the same view later.

## Troubleshooting

| What you see | Why | Fix |
| --- | --- | --- |
| A panel is not there | It was closed | **View > Panels** |
| A photo parameter has no effect | The input is not a photo | Choose the right kind in **1 · Input** |
| An export looks wrong | The input may have a problem | Read the warnings in **Log** |

## Related

- [Your first material](first-material.md)
- [Panels and layouts](panels-and-layouts.md)
- [Simple mode (macros)](../maps/simple-mode.md)
- [Advanced mode](../maps/advanced-mode.md)
