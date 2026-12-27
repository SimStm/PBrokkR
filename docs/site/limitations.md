# Limitations

What PBrokkR does not do, so you can plan around it.

## TL;DR

1. Use a height map or a scan when the relief must be exact: a photo only gives a plausible one.
2. Set the metallic value yourself. PBrokkR does not find metal in a photo.
3. Give it one material per image, and save the material to keep a copy of the input.
4. Expect 8192-pixel exports to need several gigabytes of memory.

## Current limits {#limits}

- **A photo gives a plausible relief, not a measured one.** Brightness is not height. Hard shadows, perspective and mixed materials in the photo produce false relief. A real height map or a scan is always better.
- **No metallic map.** The metallic channel of a packed texture is a constant you set; PBrokkR does not tell metal from non-metal in a photo.
- **One material per image.** There is no painting, masking by region or layering of several sources.
- **The app is for one person on one computer.** The server listens on `127.0.0.1` only, with no accounts.
- **Images opened in the app are session files.** A saved material keeps its own copy of the input; an image you only opened is a copy in the `.cache` folder of the library. It is still there after a restart, but it is lost if you delete that folder.
- **Large sizes take time and memory.** 4096 pixels works; 8192 needs several gigabytes of RAM. The preview stays fast because it runs on a reduced copy.
- **The programs are not signed.** Windows SmartScreen and macOS may ask you to confirm the first start: see [Install and run](./guide/install.md).
- **The MCP server was tested with its own client.** It follows the protocol and passes its tests, but it has not been tried in every agent listed in these pages.

## Related

- [Input kinds](inputs/index.md)
- [The maps](maps/index.md)
- [Install and run](guide/install.md)
