# Engine profiles

An **engine profile** writes the file set one engine expects: its file names, its channel packing, its normal convention and its height format. It also writes a note that says how to import each file.

## TL;DR

1. Choose the engine in **3 · Export**, or add `--profile` to the command.
2. Export, and copy the files into your project.
3. Follow `<prefix>_IMPORT_NOTES.md` for the settings of each texture.
4. In **Maps**, choose **Profile files** to see them before you export.

## The profiles {#list}

| Profile | Files | Normal | Packed channels |
| --- | --- | --- | --- |
| **Standalone** | The loose maps you tick | Your choice | Your choice (`pack_*`) |
| **Unity 6 URP (Lit)** | `_BaseMap`, `_Normal`, `_MetallicSmoothness`, `_Occlusion`, `_Height` | OpenGL | R metallic, A smoothness |
| **Unity 6 HDRP (Lit)** | `_BaseColor`, `_Normal`, `_MaskMap`, `_Height` | OpenGL | R metallic, G AO, B detail mask, A smoothness |
| **Unreal Engine 5** | `T_<name>_BC`, `_N`, `_ORM`, `_H` | DirectX | R AO, G roughness, B metallic |
| **Godot 4 (ORMMaterial3D)** | `_albedo`, `_normal`, `_orm`, `_height` (EXR) | OpenGL | R AO, G roughness, B metallic |

When a profile is chosen, the settings it fixes (convention, maps, height bits) are locked in the panel, with a line that says so.

## Import notes

Every profile export includes `<prefix>_IMPORT_NOTES.md`: for each file, whether it is sRGB or linear, the texture type to pick, and where it goes in the material. Follow it once and the material looks like the preview.

## Seeing the profile's files

In the **Maps** panel of the Material area (`1`), switch from **Pipeline maps** to **Profile files** to see the files as they will be written, packed channels included.

## Command line

```powershell
pbrokkr-cli generate rock.jpg -p photo_rock --profile unreal -o out\rock
```

## In Unity

- Set the normal file's **Texture Type** to *Normal map*.
- Untick **sRGB** on every map except the colour (BaseMap / BaseColor).
- Import the height as a 16-bit single-channel texture (R16) to avoid terraces.

## Troubleshooting

| What you see | Why | Fix |
| --- | --- | --- |
| The relief looks inside out in the engine | The normal map of another profile was used | Export again with the profile of that engine |
| Colours or roughness look washed out | A grey map was imported as sRGB | Untick **sRGB** on every map except the colour |
| A setting is locked | The profile fixes it | Choose *Standalone* to set it yourself |

## Related

- [Exporting](index.md)
- [Files and manifest](files.md)
- [Parameters: Export](../params/export.md)
- [Parameters: Channel packing](../params/pack.md)
