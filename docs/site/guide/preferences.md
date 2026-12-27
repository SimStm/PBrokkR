# Preferences

**File > Preferences…** (`Ctrl+,`) sets the look of the app, the folder of your library, the other Forge apps and the panels.

![Preferences, open on the General tab](/images/app_preferences.jpg)

## TL;DR

1. Press `Ctrl+,` and choose a tab: **General**, **Library**, **Forge apps** or **Panels**.
2. In **General**, choose the language, the theme and the density.
3. In **Library**, choose the folder that holds your materials and exports.
4. In **Forge apps**, see which other Forge apps were found on this computer.
5. Close the window: every change applies at once.

## General

| Setting | Default | What it does |
| --- | --- | --- |
| **Language** | Português | The language of the interface and of the parameter help. |
| **Theme** | **Dark** | **Dark**, **Light**, or **System** to follow the setting of your computer. |
| **Density** | **Normal** | **Compact** makes the bars, buttons and rows smaller, so more fits on a small screen. |
| **Adjustment mode** | **Simple** | Eight plain controls (**Simple**) or every parameter (**Advanced**). |
| **Welcome** | On | Shows the [welcome window](welcome.md) when the app opens. |

The language, the theme and the mode also have a button in the top bar. The sun or moon button switches between light and dark.

## Library

**Library folder** is where your materials, exports, layouts and thumbnails are kept. **Change…** picks another folder, **Use the default** goes back to `Documents/PBrokkR`, and **Open folder** shows it in the file manager. Files that are already in the old folder stay there. See [Library and files](library.md).

## Forge apps

This tab lists the other SIMSDEV Forge apps on this computer, such as AskrGarden and YmirLand, with their folder and how each one was found. If an app is in an unusual place, **Link a folder…** points PBrokkR at it, and **Unlink** undoes that. **Check versions** asks each app which version it is. See [Working with other Forge apps](../export/forge-apps.md).

## Panels

**Reset this area's panels** puts the open area back to its original arrangement and leaves the other areas alone. **Manage layouts…** opens the list of layouts you saved. See [Panels and layouts](panels-and-layouts.md).

## Where the choices are kept

The library folder and the linked apps are in the settings file of PBrokkR. The look, the language, the mode and the panels are kept by the browser that draws the window, for the address of the app. If you start PBrokkR on another port, those begin again with the defaults.

## Troubleshooting

| What you see | Why | Fix |
| --- | --- | --- |
| The library folder goes back after a restart | The app was started with `--library`, which holds for one session | Start it without `--library`, then change the folder |
| The theme and the language went back to the defaults | The app opened on another port or in another browser | Set them again, or start on the usual port |
| A Forge app is not in the list | It never ran on this computer, or it is in an unusual folder | Open that app once, or use **Link a folder…** |

## Related

- [Tour of the app](tour.md)
- [Library and files](library.md)
- [Panels and layouts](panels-and-layouts.md)
- [Working with other Forge apps](../export/forge-apps.md)
