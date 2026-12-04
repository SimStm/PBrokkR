# Tour of the app

![The app in English](/images/app_english.jpg)

## Top bar

| Part | What it does |
| --- | --- |
| **File, Edit, View, Help** | The menus. Every action of the app is in one of them. |
| File name | The image or material that is open, with its size. |
| **Commands** (`Ctrl+K`) | The command palette: type a few letters of what you want. |
| **Simple / Advanced** | Eight plain controls, or every parameter. |
| **PT / EN** | The language of the interface and of the parameter help. |
| **Copy CLI** | Copies the command line that gives the same result. |
| **Export** | Writes the files (`Ctrl+E`). |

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

Panels can be moved, resized, stacked as tabs and closed: see [Panels and layouts](/guide/panels-and-layouts).

## The command palette

![The command palette](/images/app_command_palette.jpg)

Press `Ctrl+K`, type part of a command name ("exp", "layout", "sphere"), and press `Enter`. Each line shows the
shortcut when there is one, so the palette is also where you learn them.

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

In Advanced mode each parameter has a `?` button. It opens a short explanation, a practical tip, the typical range and
the maps the parameter changes. The texts are the same as in [Parameters](/reference/params) and in `pbrokkr-cli params`.

![Advanced mode with the help of the normal strength open](/images/app_advanced_help.jpg)

## The address bar keeps the state

Mode, language, mesh, tiling, preset and macro values are kept in the URL. Reload the page and you are where you
were; copy the address to come back to the same view later.
