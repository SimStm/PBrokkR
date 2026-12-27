# A partir do código-fonte

Rode o PBrokkR pelo código-fonte para desenvolver, ou em um sistema que não tem download.

## TL;DR

1. Instale o Git e o Python 3.10 ou mais novo, e clone o repositório.
2. Crie o `.venv` e instale o `requirements.txt` dentro da pasta.
3. Inicie o app com `.\pbrokkr.cmd` (Windows) ou `sh ./pbrokkr.sh`.
4. Use `.\pbrokkr-cli.cmd` ou `sh ./pbrokkr-cli.sh` para a linha de comando.

## Obter o código {#get}

Com o Git instalado, clone o projeto e entre na pasta.

```sh
git clone https://github.com/SimStm/PBrokkR.git
cd PBrokkR
```

## Instalar {#install}

Você precisa do **Python 3.10 ou mais novo** (o 3.13 é a versão com que ele é testado) e de duas bibliotecas, numpy e Pillow, instaladas dentro da pasta do projeto. Nada vai para o Python do seu sistema.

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

A partir do código, `pbrokkr-cli` neste site significa `.\pbrokkr-cli.cmd` (Windows) ou `./pbrokkr-cli.sh`. Os lançadores antigos `pbrgen.cmd` / `pbrgen.sh` e `python -m pbrgen` continuam funcionando, com os mesmos comandos.

## Solução de problemas

| O que você vê | Por quê | Solução |
| --- | --- | --- |
| `py` não é encontrado | O Python foi instalado sem o atalho | Use `python` no lugar de `py -3.13` |
| Outro app do Forge não aceita a pasta | Ela não tem o `.venv` | Crie-o com os comandos acima |

## Relacionados

- [Instalar e executar](install.md)
- [API Python](../reference/python.md)
- [Trabalhando com outros apps do Forge](../export/forge-apps.md)
