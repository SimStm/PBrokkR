---
type: Playbook
title: Normal convention and Unity defaults
description: OpenGL normals, Unity mask map packing and 16-bit heights are the defaults; change them only with the owner.
tags: [agents, rules, unity, normal-map]
---

# Normal convention and Unity defaults

- Do keep `normal_convention = "opengl"` (green = +Y, Unity / Blender / three.js) as the default.
- Do keep the default pack as a Unity HDRP/URP mask map: R metallic, G AO, B detail mask (1), A smoothness
  (`1-roughness`), suffix `MaskMap`.
- Do keep `height_bits = 16` by default (8 bits terrace smooth slopes).
- Do flip DirectX maps only for display in the viewer, and say so in the UI.
- Do not change these defaults without the owner's agreement: existing Unity materials depend on them.
