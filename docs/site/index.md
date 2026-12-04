---
layout: home

hero:
  name: PBrokkR
  image:
    src: /brand/pbrokkr-icon.png
    alt: PBrokkR
  text: Forge a material from one image.
  tagline: A height-first generator of tileable PBR maps. One photo, height map or normal map (or no image at all) becomes height, normal, AO, curvature, cavity, roughness and a packed texture, ready for Unity, Unreal, Godot and AskrGarden.
  actions:
    - theme: brand
      text: Get started
      link: /guide/
    - theme: alt
      text: Your first material
      link: /guide/first-material
    - theme: alt
      text: Use it from an AI agent
      link: /mcp/

features:
  - title: Height is the master map
    details: Every other map is derived from the final height with wrap-around filters, so a height that tiles gives a set that tiles.
    link: /maps/
  - title: Four ways in
    details: A height map, a photo, a normal map, or a procedural generator (bubbles, ropes, billows and their mixes) when you have no image.
    link: /inputs/
  - title: One pipeline, four front ends
    details: The app, the command line, the Python API and the MCP server run the same code. The same parameters write the same bytes.
    link: /reference/cli
  - title: Ready for engines
    details: File sets for Unity URP and HDRP, Unreal Engine 5 and Godot 4, and a one-file texture pack that AskrGarden imports.
    link: /export/
---
