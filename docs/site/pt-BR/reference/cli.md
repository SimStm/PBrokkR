<!-- Gerado por scripts/docs_reference.py: edite o código e rode o script. -->

# Linha de comando

O `pbrgen` roda da pasta do repositório pelo atalho: `.\pbrgen.cmd` no Windows, `./pbrgen.sh` no macOS e no Linux. Cada comando abaixo é o atalho seguido das palavras mostradas.

Códigos de saída: `0` deu certo, `1` a execução falhou, `2` uso errado (parâmetro desconhecido, valor inválido, entrada faltando).

## pbrgen generate

Gera os mapas de uma imagem (ou de um gerador procedural).

**Uso**

```text
pbrokkr-cli generate [-h] [-p PRESET] [-o OUT] [--set KEY=VALUE] [--macro NAME=VALUE] [--kind {height,photo,normal,procedural}] [--size SIZE] [--profile {standalone,unity_urp,unity_hdrp,unreal,godot}] [--pack [KIND]] [--sheet] [input]
```

**Opções**

| Opção | O que faz |
| --- | --- |
| `input` | imagem de entrada (deixe de fora com --kind procedural) |
| `-p, --preset` | caminho de um preset JSON ou nome de um em presets/ |
| `-o, --out` | pasta de saída (generate: padrão out/&lt;nome da entrada&gt;) |
| `--set` | muda um parâmetro; pode repetir; listas como números separados por vírgula |
| `--macro` | aplica um macro do modo simples (veja `pbrgen macros`); pode repetir |
| `--kind` | atalho para --set input_kind=... (`height`, `photo`, `normal`, `procedural`) |
| `--size` | atalho para --set resize=N |
| `--profile` | perfil de exportação (conjunto de arquivos da engine), atalho para --set export_profile=... (`standalone`, `unity_urp`, `unity_hdrp`, `unreal`, `godot`) |
| `--pack` | grava também &lt;prefixo&gt;.pbrpack, um pacote de textura para o AskrGarden; TIPO é generic (padrão), bark, leaf ou ground (`generic`, `bark`, `leaf`, `ground`) |
| `--sheet` | grava também uma folha de contato com legendas |

## pbrgen batch

Gera os mapas de todas as imagens de uma pasta ou padrão.

**Uso**

```text
pbrokkr-cli batch [-h] -p PRESET [-o OUT] [--set KEY=VALUE] [--macro NAME=VALUE] [--kind {height,photo,normal,procedural}] [--size SIZE] [--profile {standalone,unity_urp,unity_hdrp,unreal,godot}] [--pack [KIND]] [--sheet] inputs
```

**Opções**

| Opção | O que faz |
| --- | --- |
| `inputs` | pasta, ou padrão como 'texturas/*_Albedo.jpg' |
| `-p, --preset` | caminho de um preset JSON ou nome de um em presets/ |
| `-o, --out` | pasta de saída (generate: padrão out/&lt;nome da entrada&gt;) |
| `--set` | muda um parâmetro; pode repetir; listas como números separados por vírgula |
| `--macro` | aplica um macro do modo simples (veja `pbrgen macros`); pode repetir |
| `--kind` | atalho para --set input_kind=... (`height`, `photo`, `normal`, `procedural`) |
| `--size` | atalho para --set resize=N |
| `--profile` | perfil de exportação (conjunto de arquivos da engine), atalho para --set export_profile=... (`standalone`, `unity_urp`, `unity_hdrp`, `unreal`, `godot`) |
| `--pack` | grava também &lt;prefixo&gt;.pbrpack, um pacote de textura para o AskrGarden; TIPO é generic (padrão), bark, leaf ou ground (`generic`, `bark`, `leaf`, `ground`) |
| `--sheet` | grava também uma folha de contato com legendas |

## pbrgen params

Lista todos os parâmetros com padrão, opções e ajuda.

**Uso**

```text
pbrokkr-cli params [-h] [--json] [--lang {en,pt}]
```

**Opções**

| Opção | O que faz |
| --- | --- |
| `--json` | saída em JSON |
| `--lang` | idioma da ajuda (`en`, `pt`) |

## pbrgen macros

Lista os macros do modo simples (--macro NOME=VALOR).

**Uso**

```text
pbrokkr-cli macros [-h]
```

## pbrgen preset new

Grava presets/NOME.json.

**Uso**

```text
pbrokkr-cli preset new [-h] [--from FROM_PRESET] [--set KEY=VALUE] [--macro NAME=VALUE] [--force] name
```

**Opções**

| Opção | O que faz |
| --- | --- |
| `name` | nome do preset |
| `--from` | parte deste preset em vez dos padrões |
| `--set` | muda um parâmetro; pode repetir; listas como números separados por vírgula |
| `--macro` | aplica um macro do modo simples (veja `pbrgen macros`); pode repetir |
| `--force` | substitui um preset que já existe |

## pbrgen serve

Abre o app web local (http://127.0.0.1:PORTA).

**Uso**

```text
pbrokkr-cli serve [-h] [--port PORT] [--open] [--app] [--exit-when-closed] [--library DIR]
```

**Opções**

| Opção | O que faz |
| --- | --- |
| `--port` | porta do servidor (padrão 8765) |
| `--open` | abre o navegador |
| `--app` | abre em janela própria (modo app do Edge ou do Chrome; o navegador padrão se nenhum for achado) |
| `--exit-when-closed` | stop the server when its window or tab is closed (what the pbrokkr program does) |
| `--library` | pasta dos materiais salvos, exportações e layouts (padrão: a preferência salva, senão &lt;Documentos&gt;/PBrokkR) |

## pbrgen mcp

Roda o servidor MCP em stdin / stdout (ferramentas para agentes de IA).

**Uso**

```text
pbrokkr-cli mcp [-h] [--library DIR]
```

**Opções**

| Opção | O que faz |
| --- | --- |
| `--library` | pasta dos materiais salvos, exportações e layouts (padrão: a preferência salva, senão &lt;Documentos&gt;/PBrokkR) |

## pbrgen manifest

Print this app's manifest: name, version and features (Forge app contract).

**Uso**

```text
pbrokkr-cli manifest [-h]
```

## pbrgen call

Run one feature (an MCP tool) with JSON arguments and print its JSON result (Forge app contract).

**Uso**

```text
pbrokkr-cli call [-h] [--args JSON] [--library DIR] name
```

**Opções**

| Opção | O que faz |
| --- | --- |
| `name` | nome do preset |
| `--args` | arguments as a JSON object, or @file.json |
| `--library` | pasta dos materiais salvos, exportações e layouts (padrão: a preferência salva, senão &lt;Documentos&gt;/PBrokkR) |

## Macros (`--macro NOME=VALOR`)

Os controles do modo simples do app. Cada um move vários parâmetros de uma vez.

| Macro | Faixa | Neutro |
| --- | --- | --- |
| `relief_depth` | 0.0 .. 3.0 | `1.0` |
| `detail_scale` | -1.0 .. 1.0 | `0.0` |
| `smooth` | 0.0 .. 1.0 | `0.0` |
| `ao_amount` | 0.0 .. 2.0 | `1.0` |
| `roughness` | -1.0 .. 1.0 | `0.0` |
| `crevices` | 0.0 .. 2.0 | `0.0` |
| `seamless` | liga / desliga | `null` |
| `invert` | liga / desliga | `false` |

## Exemplos

```powershell
# One image, a preset, an output folder and a contact sheet
.\pbrgen.cmd generate rock.jpg -p photo_rock -o out\rock --sheet

# Override parameters and apply simple-mode macros
.\pbrgen.cmd generate rock.jpg -p photo_rock --set normal_strength=12 --macro relief_depth=1.6 --macro seamless=on

# A procedural height (no input image), 2048 px, with the Unity URP file set
.\pbrgen.cmd generate --kind procedural -p proc_bubbles --size 2048 --profile unity_urp -o out\bubbles

# The same, plus a texture pack that AskrGarden imports as a bark material
.\pbrgen.cmd generate --kind procedural -p proc_ropes --pack bark -o out\bark

# Every image of a folder
.\pbrgen.cmd batch textures -p photo_rock -o out\batch

# Reproduce a run exactly from the file it wrote
.\pbrgen.cmd generate rock.jpg -p out\rock\rock_params.json -o out\rock_again

# The web app in its own window, with the library in another folder
.\pbrgen.cmd serve --app --library D:\Textures\PBrokkR
```
