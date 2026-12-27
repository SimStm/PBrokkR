# Welcome window and draft

PBrokkR opens with a window that gets you to work in one click, and it keeps a draft of what you have not saved yet.

![The welcome window: four ways to start, your recent materials and the examples](/images/app_welcome.jpg)

## TL;DR

1. Click **Open an image** or **Start without an image** to make something new.
2. Click **Continue** to go back to the last material you opened or saved.
3. Click **Recover the draft** to bring back work that was not saved.
4. Look for **unsaved** beside the file name; `Ctrl+S` saves the material.
5. Open the window again any time with **File > Welcome window…**.

## Ways to start

| Button | What it does |
| --- | --- |
| **Open an image** | Opens the file dialog: a photo, a height map or a normal map. |
| **Start without an image** | Starts a [procedural height](../inputs/procedural.md): bubbles, ropes or billows. |
| **Continue** | Opens the last material you opened or saved. Its name is under the button. |
| **Recover the draft** | Brings back unsaved work. The name and the time of the draft are under the button. |

Below the buttons are the six materials you saved most recently and six of the bundled examples. Click a card to open it, or **See all** to go to the **Library** area. An example without a picture is a set of adjustments for a photo or a height map: open it, then give it an image. **Tutorials** opens this documentation.

## Turning the window off

Untick **Show when the app opens** at the bottom of the window, or in **File > Preferences…**. **File > Welcome window…** still opens it. The window also stays out of the way when you reload a page that already has an image open.

## The automatic draft

When something on screen is not in a material file, the title bar shows **unsaved** beside the file name. Four seconds after your last change, and also when you close the window, PBrokkR writes a draft with every adjustment and the image that was open.

To bring it back, use **Recover the draft** in the welcome window or **File > Recover the draft**. After a page reload, a notice offers the same thing.

- Saving the material removes the draft, because nothing is left to recover.
- Opening another material keeps the draft until you change something in it, so a wrong click loses nothing.
- There is one draft per library. With two windows open, the last one you edited is the one that is kept.

The draft is a safety net, not a place to keep work. It lives in the `.cache` folder of your [library](library.md), and deleting that folder deletes it too.

## Troubleshooting

| What you see | Why | Fix |
| --- | --- | --- |
| **Recover the draft** is grey | There is no draft: the last work was saved, or nothing was changed | Open the material from **Your recent materials** |
| The settings came back without the image | The copy of the image is no longer in the `.cache` folder | Open the image again: the adjustments stay |
| A notice says the draft could not be written | The library folder is full, read-only or not connected | Save the material to another folder, then check the library in **File > Preferences…** |
| The window does not open at the start | It was turned off | **File > Welcome window…**, then tick **Show when the app opens** |

## Related

- [Your first material](first-material.md)
- [Library and files](library.md)
- [Preferences](preferences.md)
