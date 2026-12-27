# Instalar e executar

O PBrokkR vem como dois programas em uma pasta: o app e a linha de comando.

## TL;DR

1. Abra a página [Releases](https://github.com/SimStm/PBrokkR/releases/latest) e baixe o arquivo do seu sistema.
2. Rode o instalador (Windows), arraste o app para `Applications` (macOS) ou descompacte a pasta.
3. Dê dois cliques em `pbrokkr`. O sistema pode perguntar uma vez, porque os programas não são assinados.
4. Para scripts, use o `pbrokkr-cli`: o instalador do Windows o coloca no PATH.
5. Confira com `pbrokkr-cli generate --kind procedural -p proc_bubbles -o out\bubbles --sheet`.

## Os dois programas {#programs}

| Programa | O que é |
| --- | --- |
| `pbrokkr` | O app. Dê dois cliques: ele abre a janela do PBrokkR e para quando você fecha a janela. |
| `pbrokkr-cli` | A linha de comando (`pbrokkr-cli generate`, `batch`, `params`, `mcp`…), para scripts, lotes e agentes de IA. |

## Baixar (sem Python)

Abra a página [Releases](https://github.com/SimStm/PBrokkR/releases/latest) do repositório e baixe o arquivo do seu sistema (o `SHA256SUMS.txt` traz os checksums de todos):

| Sistema | Instalador | Ou o zip (sem instalar) |
| --- | --- | --- |
| Windows | `pbrokkr-<versão>-windows-x64-setup.exe` | `pbrokkr-<versão>-windows-x64.zip` |
| macOS (Apple silicon) | `pbrokkr-<versão>-macos-arm64.dmg` | `pbrokkr-<versão>-macos-arm64.zip` |
| Linux | | `pbrokkr-<versão>-linux-x64.zip` |

- **Instalador do Windows**: instala para o seu usuário (sem administrador; a primeira página oferece "todos os usuários"), coloca o PBrokkR no menu Iniciar (e, se marcado, na área de trabalho) e **coloca o `pbrokkr-cli` no PATH** (já marcado). Um instalador mais novo substitui a versão antiga; desinstale em *Configurações > Apps*, o que também tira ele do PATH.
- **Imagem de disco do macOS**: abra e arraste o `PBrokkR.app` para `Applications`. Para usar a linha de comando, dê dois cliques depois em *Add pbrokkr-cli to PATH.command* na imagem.
- **Zip**: descompacte onde quiser, por exemplo `C:\Tools\PBrokkR`, e dê dois cliques em `pbrokkr` (`pbrokkr.exe`).

Nada é gravado na pasta do programa: seu trabalho vai para a [biblioteca](./library.md), e instalar ou desinstalar nunca mexe nela.

A janela usa o Edge ou o Chrome em modo app; sem nenhum dos dois, o PBrokkR abre no navegador padrão. Abrir o `pbrokkr` de novo enquanto ele roda abre outra janela no mesmo app. Os programas ainda não são assinados: o SmartScreen do Windows pode pedir confirmação na primeira vez (**Mais informações > Executar assim mesmo**), e o macOS pode pedir **clique direito > Abrir**.

Para usar a linha de comando de qualquer pasta com o zip, rode uma vez o script dele (só para o seu usuário, sem administrador), abra um terminal novo e teste `pbrokkr-cli --version`:

- **Windows**: dois cliques em `add-to-path.cmd` (`add-to-path.cmd /remove` desfaz).
- **macOS / Linux**: `./add-to-path.sh` nessa pasta (`./add-to-path.sh --remove` desfaz). Ele acrescenta uma linha marcada no arquivo de início do seu shell (`~/.zprofile` no macOS, `~/.profile` no Linux). Rode de novo se mudar a pasta de lugar.

Ou chame pelo caminho completo:

```powershell
C:\Tools\PBrokkR\pbrokkr-cli.exe generate rock.jpg -p photo_rock -o out\rock
```

No Linux, extraia o ZIP e abra um terminal na pasta dos executáveis. Execute `./pbrokkr`.

[Executar pelo código-fonte](./source.md)

## O servidor pela linha de comando

```powershell
pbrokkr-cli serve --app
```

`--app` abre o PBrokkR em uma janela própria. Use `--open` para abrir uma aba normal do navegador, ou nenhum dos dois e vá você mesmo a `http://127.0.0.1:8765`. O servidor só escuta no seu próprio computador (`127.0.0.1`). Pressione `Ctrl+C` para pará-lo, ou acrescente `--exit-when-closed` para pará-lo quando a janela fechar (o que o `pbrokkr` faz).

| Opção | O que faz |
| --- | --- |
| `--port 9000` | Usa outra porta quando a 8765 está ocupada. |
| `--library D:\Textures\PBrokkR` | Guarda seus materiais, exports e layouts nesta pasta durante esta sessão. |

O `pbrokkr` também aceita `--port` e `--library`. Sem `--library`, a biblioteca é a pasta definida em **Arquivo > Preferências…**, e antes de você definir uma ela é `Documents/PBrokkR`. Veja [Biblioteca e arquivos](./library.md).

## Confira se funciona

```powershell
pbrokkr-cli generate --kind procedural -p proc_bubbles -o out\bubbles --sheet
```

Este comando não precisa de imagem de entrada. Ele grava em `out\bubbles` os mapas de um padrão de bolhas, junto com uma folha de contato (`*_sheet.png`) que mostra todos lado a lado.

## Feedback

**Ajuda > Deixe seu Feedback** envia uma nota e comentários ao autor. É a única coisa que o PBrokkR envia pela internet, e só quando você clica em **Enviar**.

## Solução de problemas

| O que você vê | Por quê | Solução |
| --- | --- | --- |
| O Windows SmartScreen barra o programa | Ele ainda não é assinado | **Mais informações > Executar assim mesmo** |
| O macOS se recusa a abrir | Ele ainda não é assinado | **Clique direito > Abrir** |
| `pbrokkr-cli` não é encontrado | Ele não está no PATH, ou o terminal já estava aberto | Rode o `add-to-path` da pasta e abra um terminal novo |
| A porta 8765 está em uso | Outro programa está usando | Inicie com `--port 9000` |
| O PBrokkR abre em uma aba do navegador | O Edge ou o Chrome não foi encontrado | Use a aba: funciona igual |

## Relacionados

- [Seu primeiro material](first-material.md)
- [Biblioteca e arquivos](library.md)
- [A partir do código-fonte](source.md)
- [Linha de comando](../reference/cli.md)
