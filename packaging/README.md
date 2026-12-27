# PBrokkR

Tileable PBR maps from one image. Give PBrokkR a height map, a photo of a surface or a normal map (or let it generate a
procedural height) and it makes the height and derives normal, ambient occlusion, curvature, cavity, roughness,
smoothness and a packed mask (Unity's mask map by default), all seamless.

*Português mais abaixo.*

## What is in this folder

| File | What it is |
| --- | --- |
| `pbrokkr` (`pbrokkr.exe` on Windows) | The app: double-click it. It opens PBrokkR in its own window and stops when you close it. |
| `pbrokkr-cli` (`pbrokkr-cli.exe`) | The same tool on the command line, for scripts and batches. |
| `add-to-path.cmd` (Windows) / `add-to-path.sh` (macOS, Linux) | Puts `pbrokkr-cli` on your PATH, so any terminal can run it. |
| `_internal/` | Files both programs need. Keep it next to them. |

Nothing is installed: the folder can live anywhere, and deleting it removes the program. Your library and settings
live outside it, so a new version can simply replace this folder.

## First start

- **Windows**: SmartScreen may say the app is unrecognised (it is not signed). Choose *More info* > *Run anyway*.
- **macOS**: right-click `pbrokkr` > *Open* the first time, then *Open* again in the dialog.
- **Linux**: run `./pbrokkr`. The window uses Edge, Chrome or Chromium when one is installed, otherwise your browser.

## Using the app

The app opens with a welcome window: open an image, start without one, continue the last material or recover the
automatic draft of unsaved work. The three areas in the title bar (keys `1` `2` `3`) are *Material*, *Library* and
*Export*.

1. **Input**: drop an image (PNG, JPG, TGA, TIFF, 8 or 16 bits) or pick *Generate (procedural)*, and say what it is:
   a photo, a height map or a normal map.
2. **Adjust**: *Simple* mode has a few sliders (relief depth, sharpness, roughness...); *Advanced* mode shows every
   parameter with its help. The 3D preview and the map thumbnails update as you go.
3. **Export**: choose the maps, the size and the engine profile (Unity URP / HDRP, Unreal, Godot or standalone) and
   press *Export*.

Your work lives in the **library folder** (`Documents/PBrokkR` by default; change it in *File > Preferences*):
saved materials, exports, layouts and thumbnails. The same window has a light theme. *Ctrl+K* finds any command; *F1* lists the shortcuts.

The app works offline. The only thing that ever leaves your computer is *Help > Leave your feedback*, and only when
you press *Send*.

## The command line on the PATH

- **Windows**: double-click `add-to-path.cmd` (or run `add-to-path.cmd /remove` to undo). It changes only your
  user's PATH. The Windows installer has the same option, ticked by default.
- **macOS and Linux**: run `./add-to-path.sh` in a terminal (`./add-to-path.sh --remove` to undo). It adds one line
  to your shell start-up file. The macOS disk image has the same script as *Add pbrokkr-cli to PATH.command*.

Then open a new terminal and run `pbrokkr-cli --version`. Run the script again if you move the folder.

## Command line

```
pbrokkr-cli generate rock.jpg -p photo_rock -o out/rock      # one image, with a preset
pbrokkr-cli batch "textures/*.png" -o out                    # a whole folder
pbrokkr-cli generate -p proc_bubbles -o out/foam            # a procedural height, no input image
pbrokkr-cli params                                          # every parameter, its default and its meaning
pbrokkr-cli --help                                          # all commands; <command> --help for each one
```

*Copy CLI* in the app writes the exact command for what is on screen. Every export also writes
`<prefix>_params.json`, which is itself a preset: `pbrokkr-cli generate other.png -p <prefix>_params.json`.

Bundled presets: `default`, `photo_rock`, `photo_foam_topdown`, `foam_mat`, `foam_mat_seam`, `from_normal`,
`synthetic_smooth`, `proc_bubbles`, `proc_ropes`, `proc_billows`, `proc_foam_mix`.

## AI agents (MCP)

`pbrokkr-cli mcp` runs an MCP server on stdin / stdout with tools to generate maps, preview, list parameters and
presets and use the library. Point your agent's MCP configuration at the full path of `pbrokkr-cli` with the
argument `mcp`.

## Good to know

- Normal maps are OpenGL style (green up: Unity, Blender, three.js) unless you choose DirectX or an engine profile.
- The height is written as a 16-bit PNG by default (EXR for the Godot profile).
- Settings: `%APPDATA%\PBrokkR` on Windows, `~/Library/Application Support/PBrokkR` on macOS, `~/.config/pbrokkr`
  on Linux. If the app window closes on its own, `pbrokkr.log` there says why.

---

# PBrokkR (português)

Mapas PBR repetíveis a partir de uma imagem: altura, foto ou normal map (ou uma altura procedural). O PBrokkR faz a
altura e deriva normal, oclusão de ambiente, curvatura, cavidade, roughness, smoothness e a máscara empacotada (o
mask map do Unity por padrão), todos sem emenda.

## O que tem nesta pasta

- `pbrokkr` (`pbrokkr.exe` no Windows): o app. Dê dois cliques: ele abre numa janela própria e fecha junto com ela.
- `pbrokkr-cli` (`pbrokkr-cli.exe`): a mesma ferramenta na linha de comando.
- `add-to-path.cmd` (Windows) / `add-to-path.sh` (macOS, Linux): coloca o `pbrokkr-cli` no PATH, para qualquer
  terminal rodá-lo.
- `_internal/`: arquivos dos dois programas. Deixe ao lado deles.

Nada é instalado: a pasta pode ficar onde você quiser, e apagá-la remove o programa. Sua biblioteca e suas
configurações ficam fora dela, então uma versão nova pode simplesmente substituir esta pasta.

## Na primeira vez

- **Windows**: o SmartScreen pode avisar que o app não é reconhecido (ele não é assinado). Clique em *Mais
  informações* > *Executar assim mesmo*.
- **macOS**: clique com o botão direito em `pbrokkr` > *Abrir*, e *Abrir* de novo no aviso.
- **Linux**: rode `./pbrokkr`.

## Usando o app

O app abre com uma janela de boas-vindas: abra uma imagem, comece sem imagem, continue o último material ou recupere o
rascunho automático do que não foi salvo. As três áreas da barra de título (teclas `1` `2` `3`) são *Material*,
*Biblioteca* e *Exportar*.

1. **Entrada**: arraste uma imagem ou escolha *Gerar (procedural)*, e diga o que ela é.
2. **Ajustes**: o modo *Simples* tem poucos controles; o *Avançado* mostra todos os parâmetros com ajuda.
3. **Exportar**: escolha os mapas, o tamanho e o perfil de engine, e clique em *Exportar*.

Seu trabalho fica na **pasta da biblioteca** (`Documentos/PBrokkR` por padrão; troque em *Arquivo > Preferências*, onde também fica o tema claro).
*Ctrl+K* busca qualquer comando; *F1* mostra os atalhos. O app funciona sem internet: só o *Ajuda > Deixe seu
Feedback* sai do computador, e só quando você clica em *Enviar*.

## Linha de comando no PATH

- **Windows**: dê dois cliques em `add-to-path.cmd` (ou rode `add-to-path.cmd /remove` para desfazer). Ele muda só o
  PATH do seu usuário. O instalador do Windows tem a mesma opção, já marcada.
- **macOS e Linux**: rode `./add-to-path.sh` num terminal (`./add-to-path.sh --remove` para desfazer). Ele acrescenta
  uma linha no arquivo de início do seu shell. A imagem de disco do macOS traz o mesmo script como *Add pbrokkr-cli
  to PATH.command*.

Depois abra um terminal novo e rode `pbrokkr-cli --version`. Rode o script de novo se mudar a pasta de lugar.

Os comandos da seção *Command line* acima valem igual (`pbrokkr-cli --help` lista todos).
