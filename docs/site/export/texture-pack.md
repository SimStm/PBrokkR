# Texture pack (.pbrpack)

A **texture pack** is one file that holds a whole material: the maps, the manifest that describes them, and a small descriptor. AskrGarden (the tree generator) imports it in one step and fills every slot of a PBR material node, with the right colour space and normal convention.

## TL;DR

1. In **3 · Export**, tick **Write the pack**.
2. Choose the **Kind**: generic, bark, leaf or ground.
3. Export: `<prefix>.pbrpack` appears beside the maps.
4. In AskrGarden, import it on a PBR material node.

## Making one

In the Export panel, tick **Write the pack** and choose a **Kind**:

| Kind | For | What the importer assumes |
| --- | --- | --- |
| **generic** | Anything | Opaque, one-sided |
| **bark** | Trunks and branches | Opaque, one-sided |
| **leaf** | Leaves and fronds | Cut-out by the albedo's alpha, two-sided |
| **ground** | Soil, rock, terrain | Opaque, one-sided |

The pack is written next to the maps as `<prefix>.pbrpack`. The loose files are written too. A pack holds PNG maps only, so it is not available with the Godot profile or with an EXR height.

```powershell
pbrokkr-cli generate --kind procedural -p proc_ropes --pack bark -o out\bark
```

## Options

| Parameter | Meaning |
| --- | --- |
| `texpack_name` | Name of the material and of the folder the pack unpacks into. Empty = the file prefix. |
| `texpack_alpha_mode` | `auto` (what the kind says), `opaque` or `mask` |
| `texpack_alpha_cutoff` | Alpha below this is cut away in `mask` mode |
| `texpack_double_sided` | `auto`, `on` or `off` |
| `texpack_atlas` | Leaf atlas regions, when one image holds several leaves: `u0, v0, u1, v1` rectangles separated by `;` |
| `texpack_translucency` | How much light passes through (leaves), 0 to 1 |

## What is inside

A pack is an ordinary zip with a flat list of files:

```text
bark.pbrpack
  pbrpack.json            what the set is for, alpha and two-sided settings
  bark_manifest.json      every map: file, channels, bit depth, colour space
  bark_Height.png
  bark_Normal.png
  ...
```

```json
{
  "format": "pbrpack",
  "pack_version": 1,
  "generator": "pbrgen 1.0.0",
  "name": "bark",
  "kind": "bark",
  "manifest": "bark_manifest.json"
}
```

The same parameters always produce the same pack, byte for byte, so a pack can be kept in version control and compared.

## Troubleshooting

| What you see | Why | Fix |
| --- | --- | --- |
| The pack is not available | The Godot profile, or an EXR height, is chosen | Choose another profile, or a PNG height |
| Leaves are solid rectangles | The kind is not leaf, or the albedo has no alpha | Choose **Leaf** and use an image with a transparent background |
| Leaves are seen from one side only | `texpack_double_sided` is off | Set it to `on` or `auto` |

## Related

- [Parameters: Texture pack](../params/texture-pack.md)
- [Working with other Forge apps](forge-apps.md)
- [Exporting](index.md)
