# Install and run

PBrokkR comes as two programs in one folder: the app and the command line.

## TL;DR

1. Open the [Releases](https://github.com/SimStm/PBrokkR/releases/latest) page and download the file for your system.
2. Run the installer (Windows), drag the app onto `Applications` (macOS) or unzip the folder.
3. Double-click `pbrokkr`. The system may ask once, because the programs are not signed.
4. For scripts, use `pbrokkr-cli`: the Windows installer puts it on the PATH.
5. Check it with `pbrokkr-cli generate --kind procedural -p proc_bubbles -o out\bubbles --sheet`.

## The two programs {#programs}

| Program | What it is |
| --- | --- |
| `pbrokkr` | The app. Double-click it: it opens the PBrokkR window and stops when you close the window. |
| `pbrokkr-cli` | The command line (`pbrokkr-cli generate`, `batch`, `params`, `mcp`…), for scripts, batches and AI agents. |

## Download (no Python needed)

Open the [Releases](https://github.com/SimStm/PBrokkR/releases/latest) page of the repository and download the file of your system (`SHA256SUMS.txt` holds the checksums of all of them):

| System | Installer | Or the zip (no install) |
| --- | --- | --- |
| Windows | `pbrokkr-<version>-windows-x64-setup.exe` | `pbrokkr-<version>-windows-x64.zip` |
| macOS (Apple silicon) | `pbrokkr-<version>-macos-arm64.dmg` | `pbrokkr-<version>-macos-arm64.zip` |
| Linux | | `pbrokkr-<version>-linux-x64.zip` |

- **Windows installer**: installs for your user (no administrator; the first page offers "all users"), adds PBrokkR to the Start menu (and, if ticked, the desktop), and **puts `pbrokkr-cli` on the PATH** (ticked by default). A newer installer replaces the old version; uninstall from *Settings > Apps*, which also takes it off the PATH.
- **macOS disk image**: open it and drag `PBrokkR.app` onto `Applications`. To use the command line, double-click *Add pbrokkr-cli to PATH.command* in the image afterwards.
- **Zip**: unzip it anywhere, for example `C:\Tools\PBrokkR`, and double-click `pbrokkr` (`pbrokkr.exe`).

The program folder is never written to: your work goes to the [library](./library.md), and installing or uninstalling never touches it.

The window uses Edge or Chrome in app mode; without either, PBrokkR opens in your default browser. Starting `pbrokkr` again while it runs opens another window on the same app. The programs are not signed yet: Windows SmartScreen may ask you to confirm the first start (**More info > Run anyway**), and macOS may need **right-click > Open**.

To use the command line from any folder with the zip, run its script once (current user only, no administrator), then open a new terminal and try `pbrokkr-cli --version`:

- **Windows**: double-click `add-to-path.cmd` (`add-to-path.cmd /remove` undoes it).
- **macOS / Linux**: `./add-to-path.sh` in that folder (`./add-to-path.sh --remove` undoes it). It adds one marked line to your shell start-up file (`~/.zprofile` on macOS, `~/.profile` on Linux). Run it again if you move the folder.

Or call it by its full path:

```powershell
C:\Tools\PBrokkR\pbrokkr-cli.exe generate rock.jpg -p photo_rock -o out\rock
```

On Linux, extract the ZIP and open a terminal in the folder containing the executables. Run `./pbrokkr`.

[Run from source](./source.md)

## The server from the command line

```powershell
pbrokkr-cli serve --app
```

`--app` opens PBrokkR in its own window. Use `--open` instead to open a normal browser tab, or neither and go to `http://127.0.0.1:8765` yourself. The server only listens on your own computer (`127.0.0.1`). Press `Ctrl+C` to stop it, or add `--exit-when-closed` to stop it when the window is closed (what `pbrokkr` does).

| Option | What it does |
| --- | --- |
| `--port 9000` | Use another port when 8765 is taken. |
| `--library D:\Textures\PBrokkR` | Keep your materials, exports and layouts in this folder for this session. |

`pbrokkr` takes `--port` and `--library` too. Without `--library`, the library is the folder set in **File > Preferences**, and before you set one it is `Documents/PBrokkR`. See [Library and files](./library.md).

## Check that it works

```powershell
pbrokkr-cli generate --kind procedural -p proc_bubbles -o out\bubbles --sheet
```

This needs no input image. It writes the maps of a bubble pattern to `out\bubbles`, with a contact sheet (`*_sheet.png`) that shows them side by side.

## Feedback

**Help > Leave your feedback** sends a rating and comments to the author. It is the only thing PBrokkR ever sends over the internet, and only when you click **Send**.

## Troubleshooting

| What you see | Why | Fix |
| --- | --- | --- |
| Windows SmartScreen stops the program | It is not signed yet | **More info > Run anyway** |
| macOS refuses to open it | It is not signed yet | **Right-click > Open** |
| `pbrokkr-cli` is not found | It is not on the PATH, or the terminal was already open | Run `add-to-path` in the folder and open a new terminal |
| Port 8765 is in use | Another program uses it | Start with `--port 9000` |
| PBrokkR opens in a browser tab | Edge or Chrome was not found | Use the tab: it works the same |

## Related

- [Your first material](first-material.md)
- [Library and files](library.md)
- [From the source code](source.md)
- [Command line](../reference/cli.md)
