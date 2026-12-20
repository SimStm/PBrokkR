# Servidor MCP para agentes de IA

O **Model Context Protocol** (MCP) permite que um agente de IA chame ferramentas oferecidas por um programa. O servidor
MCP do PBrokkR dá ao agente as mesmas coisas que você faz no app e na linha de comando: gerar os mapas de uma imagem,
ver uma prévia, ler a ajuda de um parâmetro, listar presets e salvar um material na sua biblioteca.

Você pede em palavras simples, por exemplo:

> Faça um material de rocha com musgo em 2K a partir de `D:\photos\rock.jpg`, para Unreal, repetível, com relevo mais
> profundo, e me mostre uma prévia antes de exportar.

e o agente chama `preview` e depois `generate`, com os parâmetros certos.

## O que o agente pode fazer

| Ferramenta | O que faz |
| --- | --- |
| `generate` | Grava os mapas de uma imagem, ou de uma altura procedural, como o `pbrokkr-cli generate` |
| `batch` | O mesmo para todas as imagens de uma pasta |
| `preview` | Devolve uma imagem pequena (iluminada, uma folha de contato ou um mapa) sem gravar arquivos |
| `list_params`, `describe_param` | Os parâmetros e a ajuda deles, em inglês ou português |
| `list_presets`, `get_preset` | Os presets e o que há dentro deles |
| `list_macros` | Os controles do modo simples e o que cada um move |
| `list_profiles` | Os perfis de exportação de engine e os arquivos deles |
| `get_library`, `list_materials`, `save_material` | A sua biblioteca: onde está, o que tem nela e como salvar um material novo |

Descrições e argumentos completos: [Referência das ferramentas](/pt-BR/mcp/tools).

O servidor roda o mesmo pipeline que todo o resto: uma chamada `generate` grava os mesmos bytes que a linha de comando
com os mesmos parâmetros.

## O comando que o agente precisa iniciar

O servidor conversa por **stdio**: o programa do agente o inicia e troca mensagens pela entrada e pela saída dele. Você
não o executa à mão. Você o adiciona à configuração do agente.

Com o programa baixado ([Instalar](/pt-BR/guide/install)), o agente inicia o `pbrokkr-cli` com o argumento `mcp`, e
nada mais é preciso. Troque `C:\Tools\PBrokkR` pela pasta que você descompactou:

::: code-group

```text [Windows]
command   C:\Tools\PBrokkR\pbrokkr-cli.exe
args      mcp
```

```text [macOS / Linux]
command   /opt/pbrokkr/pbrokkr-cli
args      mcp
```

:::

A partir do código-fonte, o agente inicia o Python do ambiente virtual do projeto, com três coisas. Troque
`C:\Tools\PBRGenerator` pela pasta do checkout. As páginas de cada agente abaixo mostram esta forma; para o programa
baixado, use o comando acima e deixe de fora o `PYTHONPATH`.

::: code-group

```text [Windows]
command   C:\Tools\PBRGenerator\.venv\Scripts\python.exe
args      -m pbrgen mcp
env       PYTHONPATH = C:\Tools\PBRGenerator
```

```text [macOS / Linux]
command   /opt/PBRGenerator/.venv/bin/python
args      -m pbrgen mcp
env       PYTHONPATH = /opt/PBRGenerator
```

:::

`PYTHONPATH` diz ao Python onde está o pacote `pbrgen`. Acrescente `--library <pasta>` aos argumentos para usar uma
pasta de biblioteca diferente da definida nas Preferências do app.

## Configure no seu agente

| Agente | Página |
| --- | --- |
| Claude Code, Claude Desktop | [Claude](/pt-BR/mcp/claude) |
| Codex | [Codex](/pt-BR/mcp/codex) |
| OpenCode | [OpenCode](/pt-BR/mcp/opencode) |
| Cursor, Grok Build | [Cursor e Grok Build](/pt-BR/mcp/cursor) |
| Antigravity | [Antigravity](/pt-BR/mcp/antigravity) |
| Qualquer outro que fale MCP por stdio | [Qualquer cliente stdio](/pt-BR/mcp/generic) |

## O que ele pode tocar

- Ele lê as imagens que você indicar e grava onde você disser, ou em `exports/` na sua biblioteca quando você não
  disser.
- Ele não abre conexões de rede e não tem nenhuma ferramenta que apague arquivos.
- O seu agente pede permissão antes de cada chamada de ferramenta, a menos que você tenha dito para não pedir. Leia a
  pasta de uma chamada `generate` antes de aprovar.

## Se não conectar

1. Execute o comando você mesmo em um terminal: ele deve imprimir uma linha que começa com `PBrokkR MCP` e depois
   esperar. Pressione `Ctrl+C` para parar.
2. `No module named pbrgen` (só na forma a partir do código): o `PYTHONPATH` está faltando ou aponta para a pasta errada.
3. O caminho tem espaços: mantenha-o como uma única string na configuração, sem aspas extras dentro.
4. Confira com o teste em [Qualquer cliente stdio](/pt-BR/mcp/generic#teste-manual).
