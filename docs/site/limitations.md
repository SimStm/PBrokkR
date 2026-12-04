# Limitations

What PBrokkR does not do, so you can plan around it.

- **A photo gives a plausible relief, not a measured one.** Brightness is not height. Hard shadows, perspective and
  mixed materials in the photo produce false relief. A real height map or a scan is always better.
- **No metallic map.** The metallic channel of a packed texture is a constant you set; PBrokkR does not tell metal
  from non-metal in a photo.
- **One material per image.** There is no painting, masking by region or layering of several sources.
- **The app is for one person on one computer.** The server listens on `127.0.0.1` only, with no accounts.
- **Images opened in the app are session files.** A saved material keeps its own copy of the input; an image you
  only opened is forgotten when the session's cache is cleared.
- **Large sizes take time and memory.** 4096 pixels works; 8192 needs several gigabytes of RAM. The preview stays
  fast because it runs on a reduced copy.
- **The desktop window still needs the terminal.** `serve --app` opens a window of its own, but the program is started
  from the launcher. A double-click installer is planned.
- **The MCP server was tested with its own client.** It follows the protocol and passes its tests, but it has not
  been tried in every agent listed in these pages.
