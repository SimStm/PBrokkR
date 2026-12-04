# Instalar e executar

O PBrokkR vem como dois programas em uma pasta:

| Programa | O que é |
| --- | --- |
| `pbrokkr` | O app. Dê dois cliques: ele abre a janela do PBrokkR e para quando você fecha a janela. |
| `pbrokkr-cli` | A linha de comando (`pbrokkr-cli generate`, `batch`, `params`, `mcp`…), para scripts, lotes e agentes de IA. |

## Baixar (sem Python)

1. Abra a página **Releases** do repositório e baixe o zip do seu sistema: `pbrokkr-<versão>-windows-x64.zip`,
   `pbrokkr-<versão>-linux-x64.zip` ou `pbrokkr-<versão>-macos-arm64.zip`. O `SHA256SUMS.txt` traz os checksums.
2. Descompacte onde quiser, por exemplo `C:\Tools\PBrokkR`. Nada é gravado nessa pasta: seu trabalho vai para a
   [biblioteca](/pt-BR/guide/library).
3. Dê dois cliques em `pbrokkr` (`pbrokkr.exe` no Windows).

A janela usa o Edge ou o Chrome em modo app; sem nenhum dos dois, o PBrokkR abre no navegador padrão. Abrir o
`pbrokkr` de novo enquanto ele roda abre outra janela no mesmo app. Os programas ainda não são assinados: o SmartScreen
do Windows pode pedir confirmação na primeira vez (**Mais informações > Executar assim mesmo**), e o macOS pode pedir
**clique direito > Abrir**.

Para usar a linha de comando de qualquer pasta, rode uma vez o script da pasta do PBrokkR (só para o seu usuário, sem
administrador) e abra um terminal novo:

- **Windows**: dois cliques em `add-to-path.cmd` (o `remove-from-path.cmd` desfaz).
- **macOS / Linux**: `sh add-to-path.sh` nessa pasta. Ele grava atalhos em `~/.local/bin` e, se preciso, coloca essa
  pasta no `PATH` pelo `~/.zshrc` / `~/.bashrc`; `--remove` desfaz. Se o macOS bloquear o `pbrokkr-cli` no
  terminal, rode uma vez `xattr -dr com.apple.quarantine <pasta>`.

Ou chame pelo caminho completo:

```powershell
C:\Tools\PBrokkR\pbrokkr-cli.exe generate rock.jpg -p photo_rock -o out\rock
```

## A partir do código-fonte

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
./pbrokkr.sh                    # a janela do app
./pbrokkr-cli.sh --help         # a linha de comando
```

:::

A partir do código, `pbrokkr-cli` neste site significa `.\pbrokkr-cli.cmd` (Windows) ou `./pbrokkr-cli.sh`. Os
lançadores antigos `pbrgen.cmd` / `pbrgen.sh` e `python -m pbrgen` continuam funcionando, com os mesmos comandos.

## O servidor pela linha de comando

```powershell
pbrokkr-cli serve --app
```

`--app` abre o PBrokkR em uma janela própria. Use `--open` para abrir uma aba normal do navegador, ou nenhum dos dois e
vá você mesmo a `http://127.0.0.1:8765`. O servidor só escuta no seu próprio computador (`127.0.0.1`). Pressione
`Ctrl+C` para pará-lo, ou acrescente `--exit-when-closed` para pará-lo quando a janela fechar (o que o `pbrokkr` faz).

| Opção | O que faz |
| --- | --- |
| `--port 9000` | Usa outra porta quando a 8765 está ocupada. |
| `--library D:\Textures\PBrokkR` | Guarda seus materiais, exports e layouts nesta pasta durante esta sessão. |

O `pbrokkr` também aceita `--port` e `--library`. Sem `--library`, a biblioteca é a pasta definida em
**Arquivo > Preferências…**, e antes de você definir uma ela é `Documents/PBrokkR`. Veja
[Biblioteca e arquivos](/pt-BR/guide/library).

## Confira se funciona

```powershell
pbrokkr-cli generate --kind procedural -p proc_bubbles -o out\bubbles --sheet
```

Este comando não precisa de imagem de entrada. Ele grava em `out\bubbles` os mapas de um padrão de bolhas, junto com
uma folha de contato (`*_sheet.png`) que mostra todos lado a lado.

## Feedback

**Ajuda > Deixe seu Feedback** envia uma nota e comentários ao autor. É a única coisa que o PBrokkR envia pela
internet, e só quando você clica em **Enviar**.
