# Cursor e Grok Build

Veja a [visão geral do MCP](./index.md) para saber o que o servidor faz. Os exemplos rodam o PBrokkR a partir do código-fonte em `C:\Tools\PBRGenerator` (troque pela sua pasta). Com o programa baixado, o comando é o `pbrokkr-cli` (`pbrokkr-cli.exe` no Windows) com o argumento `mcp`, e sem `PYTHONPATH`: veja [o comando que o agente precisa iniciar](./index.md#o-comando-que-o-agente-precisa-iniciar).

## TL;DR

1. No Cursor, escreva o servidor em `.cursor/mcp.json`, ou em `~/.cursor/mcp.json` para todos os projetos.
2. Abra **Settings > MCP** e procure o ponto verde.
3. No Grok Build, rode `grok mcp add pbrokkr` e depois `grok mcp list`.

## Cursor

O Cursor lê o `mcp.json`: `.cursor/mcp.json` em um projeto, ou `~/.cursor/mcp.json` para todos os projetos (no Windows, `C:\Users\<você>\.cursor\mcp.json`).

```json
{
  "mcpServers": {
    "pbrokkr": {
      "command": "C:\\Tools\\PBRGenerator\\.venv\\Scripts\\python.exe",
      "args": ["-m", "pbrgen", "mcp"],
      "env": { "PYTHONPATH": "C:\\Tools\\PBRGenerator" }
    }
  }
}
```

Você também pode adicionar pela interface: **Settings > MCP > Add new MCP server**, que abre o mesmo arquivo.

Depois de salvar, abra **Settings > MCP**: o servidor deve mostrar uma bolinha verde e as doze ferramentas dele. Se mostrar um erro, clique nele para ler a mensagem.

## Grok Build

Com o comando:

::: code-group

```powershell [Windows]
grok mcp add pbrokkr --env PYTHONPATH=C:\Tools\PBRGenerator -- C:\Tools\PBRGenerator\.venv\Scripts\python.exe -m pbrgen mcp
```

```sh [macOS / Linux]
grok mcp add pbrokkr --env PYTHONPATH=/opt/PBRGenerator -- /opt/PBRGenerator/.venv/bin/python -m pbrgen mcp
```

:::

Se a sua versão não aceitar `--env`, escreva-o no arquivo de configuração, em TOML:

```toml
[mcp_servers.pbrokkr]
command = 'C:\Tools\PBRGenerator\.venv\Scripts\python.exe'
args = ["-m", "pbrgen", "mcp"]
env = { PYTHONPATH = 'C:\Tools\PBRGenerator' }
```

Confira:

```sh
grok mcp list
grok mcp doctor
```

## Experimente

> Use o pbrokkr para listar os perfis de exportação de engine e os arquivos que cada um grava.

## Solução de problemas

| O que você vê | Por quê | Solução |
| --- | --- | --- |
| O servidor não inicia | O caminho do programa está errado ou incompleto | Use o caminho completo; no JSON, escreva cada barra invertida duas vezes |
| `No module named pbrgen` | O `PYTHONPATH` falta ou aponta para outra pasta (só a partir do código-fonte) | Aponte-o para a pasta do código |
| O agente não mostra as ferramentas | Ele lê as configurações só ao iniciar | Feche-o por completo e abra de novo |

## Relacionados

- [Servidor MCP para agentes de IA](index.md)
- [Referência das ferramentas](tools.md)
- [Qualquer cliente stdio](generic.md)
