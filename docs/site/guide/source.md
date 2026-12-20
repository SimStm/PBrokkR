# From the source code

Install Git, then clone the project and enter the checkout.

```sh
git clone https://github.com/SimStm/PBrokkR.git
cd PBrokkR
```

For development, or on a system without a download. You need **Python 3.10 or newer** (3.13 is what it is tested
with) and two libraries, numpy and Pillow, installed inside the project folder; nothing goes into your system Python.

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

From source, `pbrokkr-cli` in this site means `.\pbrokkr-cli.cmd` (Windows) or `./pbrokkr-cli.sh`. The older
launchers `pbrgen.cmd` / `pbrgen.sh` and `python -m pbrgen` still work and take the same commands.

