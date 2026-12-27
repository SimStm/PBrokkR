# Working with other Forge apps

PBrokkR is one of the SIMSDEV Forge apps. Other Forge apps, such as **AskrGarden** (the tree generator), use PBrokkR to make textures. They find it by themselves, whether you **installed** PBrokkR or run it **from its source folder**.

## TL;DR

1. Install PBrokkR, or set up its source folder.
2. Open it once, or run `pbrokkr-cli --version`.
3. Open the other app: it finds PBrokkR by itself.
4. If it does not, choose the folder in the **Preferences** of that app.

## How other apps find PBrokkR

Every time PBrokkR runs (the window, `pbrokkr-cli` or the MCP server), it writes a small file that says where it is:

| System | File |
| --- | --- |
| Windows | `%APPDATA%\SIMSDEV Forge\apps\pbrokkr.json` |
| macOS | `~/Library/Application Support/SIMSDEV Forge/apps/pbrokkr.json` |
| Linux | `~/.config/simsdev-forge/apps/pbrokkr.json` |

So the simplest way is:

1. Install PBrokkR (or set up its source folder, see [From the source code](../guide/source.md)).
2. Open it once, or run `pbrokkr-cli --version`.
3. Open the other app: it now finds PBrokkR.

When that file is missing, the other apps also look for `pbrokkr-cli` on the PATH, in the usual install folders (`%LOCALAPPDATA%\Programs\PBrokkR`, `%ProgramFiles%\PBrokkR`, `/Applications/PBrokkR.app`) and in a `PBRGenerator` folder beside their own source folder.

## Pointing an app at PBrokkR by hand

You can always choose the folder yourself (in AskrGarden: **Preferences**, PBrokkR folder). Both folders work:

| What you have | Folder to choose | What it holds |
| --- | --- | --- |
| The installed program | `%LOCALAPPDATA%\Programs\PBrokkR` (Windows) or `/Applications/PBrokkR.app` (macOS) | `pbrokkr.exe` and `pbrokkr-cli.exe` |
| The source folder | the `PBRGenerator` checkout | the `pbrgen` package and its `.venv` |

You may also pick `pbrokkr-cli.exe` itself. A source folder needs its `.venv` (see the README); without it the app says so.

## Seeing the other apps from PBrokkR

**File > Preferences… > Forge apps** lists the other Forge apps that PBrokkR found on this computer, such as AskrGarden and YmirLand. PBrokkR looks in the same places as above. **Link a folder…** points it at an app in an unusual folder, installed or from source, and **Check versions** asks each app which version it is.

## The Forge app contract

Other apps talk to PBrokkR only through its command line, with JSON in and out:

```powershell
pbrokkr-cli manifest                                     # name, version and every feature with its arguments
pbrokkr-cli call list_presets                            # run one feature, print its JSON result
pbrokkr-cli call generate --args "{\"input\": \"C:/photos/rock.jpg\", \"preset\": \"photo_rock\"}"
pbrokkr-cli call generate --args @run.json               # the arguments from a file
```

The features are the [MCP tools](../mcp/tools.md): same names, same arguments. A feature that fails prints `{"error": "...", "status": 400}` and exits with code 1.

## Troubleshooting

| What you see | Why | Fix |
| --- | --- | --- |
| The other app does not find PBrokkR | PBrokkR never ran on this computer, or was moved | Open it once, or choose the folder by hand |
| A source folder is refused | It has no `.venv` | See [From the source code](../guide/source.md) |
| A call exits with code 1 | The feature failed | Read `error` in the JSON it prints |

## Related

- [Preferences](../guide/preferences.md)
- [Texture pack (.pbrpack)](texture-pack.md)
- [Tool reference](../mcp/tools.md)
- [From the source code](../guide/source.md)
