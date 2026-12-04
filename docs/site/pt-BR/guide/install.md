# Instalar e executar

O PBrokkR precisa do **Python 3.10 ou mais novo** (o 3.13 é a versão com que ele é testado) e de duas bibliotecas,
numpy e Pillow. Tudo é instalado dentro da pasta do projeto. Nada vai para o Python do seu sistema.

## 1. Baixe o código

Baixe ou clone o repositório e abra um terminal na pasta dele.

## 2. Crie o ambiente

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

## 3. Abra o app

::: code-group

```powershell [Windows]
.\pbrgen.cmd serve --app
```

```sh [macOS / Linux]
./pbrgen.sh serve --app
```

:::

`--app` abre o PBrokkR em uma janela própria (ele usa o Edge ou o Chrome em modo app). Use `--open` para abrir uma aba
normal do navegador, ou nenhum dos dois e vá você mesmo a `http://127.0.0.1:8765`.

O servidor só escuta no seu próprio computador (`127.0.0.1`). Feche o terminal, ou pressione `Ctrl+C` nele, para
parar o servidor.

## Opções úteis

| Opção | O que faz |
| --- | --- |
| `--port 9000` | Usa outra porta quando a 8765 está ocupada. |
| `--library D:\Textures\PBrokkR` | Guarda seus materiais, exports e layouts nesta pasta durante esta sessão. |

Sem `--library`, a biblioteca é a pasta definida em **Arquivo > Preferências…**, e antes de você definir uma ela é
`Documents/PBrokkR`. Veja [Biblioteca e arquivos](/pt-BR/guide/library).

## Confira se funciona

```powershell
.\pbrgen.cmd generate --kind procedural -p proc_bubbles -o out\bubbles --sheet
```

Este comando não precisa de imagem de entrada. Ele grava em `out\bubbles` os mapas de um padrão de bolhas, junto com
uma folha de contato (`*_sheet.png`) que mostra todos lado a lado.
