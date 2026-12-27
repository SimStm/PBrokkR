# From the source code

Run PBrokkR from its source code to develop it, or on a system that has no download.

## TL;DR

1. Install Git and Python 3.10 or newer, then clone the repository.
2. Create the `.venv` and install `requirements.txt` inside the folder.
3. Start the app with `.\pbrokkr.cmd` (Windows) or `sh ./pbrokkr.sh`.
4. Use `.\pbrokkr-cli.cmd` or `sh ./pbrokkr-cli.sh` for the command line.

## Get the code {#get}

Install Git, then clone the project and enter the checkout.

```sh
git clone https://github.com/SimStm/PBrokkR.git
cd PBrokkR
```

## Install {#install}

You need **Python 3.10 or newer** (3.13 is what it is tested with) and two libraries, numpy and Pillow, installed inside the project folder; nothing goes into your system Python.

::: code-group

```powershell [Windows]
py -3.13 -m venv .venv
$env:PIP_CACHE_DIR = "$PWD\.cache\pip"
.venv\Scripts\python -m pip install -r requirements.txt
.\pbrokkr.cmd                   # the app window
.\pbrokkr-cli.cmd --help        # the command line
```

```sh [macOS / Linux]
python3 -m venv .venv
PIP_CACHE_DIR="$PWD/.cache/pip" .venv/bin/python -m pip install -r requirements.txt
sh ./pbrokkr.sh                    # the app window
sh ./pbrokkr-cli.sh --help         # the command line
```

:::

From source, `pbrokkr-cli` in this site means `.\pbrokkr-cli.cmd` (Windows) or `./pbrokkr-cli.sh`. The older launchers `pbrgen.cmd` / `pbrgen.sh` and `python -m pbrgen` still work and take the same commands.

## Troubleshooting

| What you see | Why | Fix |
| --- | --- | --- |
| `py` is not found | Python was installed without its launcher | Use `python` instead of `py -3.13` |
| Another Forge app does not accept the folder | It has no `.venv` | Create it with the commands above |

## Related

- [Install and run](install.md)
- [Python API](../reference/python.md)
- [Working with other Forge apps](../export/forge-apps.md)
