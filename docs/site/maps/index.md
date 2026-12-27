# The maps

PBrokkR writes up to ten maps from one height. This page says what each one holds and how engines read them.

## TL;DR

1. Look at the height first: every other map comes from it.
2. Check the normal convention: OpenGL for Unity, Blender and Godot, DirectX for Unreal.
3. Use the packed texture when the engine reads several grey maps from one file.
4. Choose an engine profile and all of this is set for you.

## What each map holds {#list}

![Every map of a rock photo](/images/cmp_maps.jpg)

| Map | File suffix | What it holds | Derived from |
| --- | --- | --- | --- |
| **Albedo** | `_Albedo` | The colour of the surface, made seamless | The source photo |
| **Height** | `_Height` | Elevation, white = high. 16-bit by default | The input |
| **Normal** | `_Normal` | Surface direction, for lighting | The slopes of the height |
| **AO** | `_AO` | How enclosed each point is: dark in pits | Height against its blurred surroundings |
| **Curvature** | `_Curvature` | Grey = flat, white = ridge, dark = groove | The second derivative of the height |
| **Cavity** | `_Cavity` | Small pits only | Fine-scale curvature |
| **Roughness** | `_Roughness` | White = matte, black = mirror | A base value shaped by height, AO and cavity |
| **Smoothness** | `_Smoothness` | The inverse of roughness (Unity) | Roughness |
| **Mask** | `_Mask` | Black or white by a threshold on any map | The map you choose |
| **Packed** | `_MaskMap` | Up to four grey maps in R, G, B and A | The maps you choose |

Two more maps are off by default: **tone** and **slope**, described in [Physical scale, tone and slope](./physical-scale.md).

## Normal convention

There are two ways to store a normal map. They differ only in the green channel.

![OpenGL and DirectX normals, and what happens when one is read as the other](/images/cmp_normal_convention.jpg)

| Convention | Green points | Used by |
| --- | --- | --- |
| **OpenGL** (default) | up | Unity, Blender, Godot, three.js |
| **DirectX** | down | Unreal Engine |

Read with the wrong convention, the relief looks pressed in instead of raised, as if the light came from below. An engine profile sets the right one for you ([Engine profiles](../export/profiles.md)).

## The packed texture

Engines read several grey maps from one file to save memory. `pack_r`, `pack_g`, `pack_b` and `pack_a` say what goes in each channel: a map name, a number like `0.5`, or `1-roughness` for the inverse.

The default is a Unity mask map: R metallic, G AO, B detail mask, A smoothness. The engine profiles set their own packing (URP MetallicSmoothness, Unreal and Godot ORM).

## Sizes follow the image

Radii, blurs and the normal strength are defined for a 1024-pixel image and scale with the real size. A material looks the same exported at 512 and at 4096; the larger one only has more detail.

## Troubleshooting

| What you see | Why | Fix |
| --- | --- | --- |
| The relief looks pressed in | The normal map is read in the other convention | Choose the engine profile, or change `normal_convention` |
| There is no albedo | The input is not a photo, or the map is off | Turn `albedo_enabled` on for a colour input |
| Metal looks like plastic | `metallic` is a constant, 0 by default | Set it to 1 for a metal |

## Related

- [Simple mode (macros)](simple-mode.md)
- [Physical scale, tone and slope](physical-scale.md)
- [Engine profiles](../export/profiles.md)
- [Parameters](../reference/params.md)
