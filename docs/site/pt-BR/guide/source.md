# A partir do código-fonte

Com o Git instalado, clone o projeto e entre na pasta.

```sh
git clone https://github.com/SimStm/PBrokkR.git
cd PBrokkR
```

Para desenvolvimento, ou em um sistema sem download. Você precisa do **Python 3.10 ou mais novo** (o 3.13 é a versão
com que ele é testado) e de duas bibliotecas, numpy e Pillow, instaladas dentro da pasta do projeto. Nada vai para o
Python do seu sistema.

::: code-group

```powershell [Windows]
py -3.13 -m venv .venv
$env:PIP_CACHE_DIR = "$PWD\.cache\pip"
.venv\Scripts\python -m pip install -r requirements.txt
.\pbrokkr.cmd                   # a janela do app
.\pbrokkr-cli.cmd --help        # a linha de comando
```

```sh [macOS / Linux]
python3 -m venv .venv
PIP_CACHE_DIR="$PWD/.cache/pip" .venv/bin/python -m pip install -r requirements.txt
sh ./pbrokkr.sh                    # a janela do app
sh ./pbrokkr-cli.sh --help         # a linha de comando
```

:::

A partir do código, `pbrokkr-cli` neste site significa `.\pbrokkr-cli.cmd` (Windows) ou `./pbrokkr-cli.sh`. Os
lançadores antigos `pbrgen.cmd` / `pbrgen.sh` e `python -m pbrgen` continuam funcionando, com os mesmos comandos.

