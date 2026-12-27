# Exporting

Exporting writes the maps at full resolution, with the names and packing your target expects.

![The export panel](/images/app_export_profiles.jpg)

## TL;DR

1. Press `3` for the **Export** area and choose the engine, or *Standalone* for loose maps.
2. Set the size, the file prefix and the folder.
3. Check the list **Files to be written**.
4. Press **Export full resolution** (`Ctrl+E`).

## The steps

1. **Engine / target**: an engine profile, or *Standalone* for loose maps you choose yourself. See [Engine profiles](./profiles.md).
2. **Maps to write** (Standalone only; a profile decides this for you).
3. **Size**: the size of the input, or a fixed one (512, 1024, 2048, 4096).
4. **File prefix**: the name every file starts with.
5. **Output folder**: `exports/<prefix>` in your library, or any folder you choose.
6. Optional: **Texture pack**, one file for AskrGarden. See [Texture pack](./texture-pack.md).
7. Press **Export full resolution** (`Ctrl+E`).

**Files to be written** always shows the exact list before you export.

Other Forge apps (AskrGarden) can also run PBrokkR for you: see [Working with other Forge apps](./forge-apps.md).

## The button knows when there is nothing to do

After an export the button is grey: the files on disk match what is on screen. Change any parameter, the folder or the prefix and it lights up again. This also holds after you close and reopen the app.

## The preview is smaller than the export

While you move sliders, the app works on a reduced copy (the **Preview resolution**) to stay fast. The export always runs at the full size. Because every size in PBrokkR scales with the image, the full-size result looks like the preview, with more detail.

## From the command line

```powershell
pbrokkr-cli generate rock.jpg -p photo_rock --profile unity_hdrp --size 2048 -o out\rock
```

An export from the app and this command with the same parameters write the same bytes.

## What gets written

See [Files and manifest](./files.md).

## Troubleshooting

| What you see | Why | Fix |
| --- | --- | --- |
| The button is grey | The files on disk already match what is on screen | Change a parameter, the folder or the prefix |
| The export has more detail than the preview | The preview runs on a reduced copy | Raise **Preview resolution** to judge fine detail |
| A large export is slow or stops | 8192 pixels need several gigabytes of memory | Export at 4096 |

## Related

- [Engine profiles](profiles.md)
- [Files and manifest](files.md)
- [Texture pack (.pbrpack)](texture-pack.md)
