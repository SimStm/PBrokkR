# Install and run

PBrokkR needs **Python 3.10 or newer** (3.13 is what it is tested with) and two libraries, numpy and Pillow. Everything
is installed inside the project folder; nothing goes into your system Python.

## 1. Get the code

Download or clone the repository and open a terminal in its folder.

## 2. Create the environment

::: code-group

```powershell [Windows]
py -3.13 -m venv .venv
$env:PIP_CACHE_DIR = "$PWD\.cache\pip"
.venv\Scripts\python -m pip install -r requirements.txt
```

```sh [macOS / Linux]
python3 -m venv .venv
PIP_CACHE_DIR="$PWD/.cache/pip" .venv/bin/python -m pip install -r requirements.txt
```

:::

## 3. Open the app

::: code-group

```powershell [Windows]
.\pbrgen.cmd serve --app
```

```sh [macOS / Linux]
./pbrgen.sh serve --app
```

:::

`--app` opens PBrokkR in its own window (it uses Edge or Chrome in app mode). Use `--open` instead to open a normal
browser tab, or neither and go to `http://127.0.0.1:8765` yourself.

The server only listens on your own computer (`127.0.0.1`). Close the terminal, or press `Ctrl+C` in it, to stop it.

## Useful options

| Option | What it does |
| --- | --- |
| `--port 9000` | Use another port when 8765 is taken. |
| `--library D:\Textures\PBrokkR` | Keep your materials, exports and layouts in this folder for this session. |

Without `--library`, the library is the folder set in **File > Preferences**, and before you set one it is
`Documents/PBrokkR`. See [Library and files](/guide/library).

## Check that it works

```powershell
.\pbrgen.cmd generate --kind procedural -p proc_bubbles -o out\bubbles --sheet
```

This needs no input image. It writes the maps of a bubble pattern to `out\bubbles`, with a contact sheet
(`*_sheet.png`) that shows them side by side.
