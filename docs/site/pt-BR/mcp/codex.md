# Codex

Veja a [visão geral do MCP](./index.md) para saber o que o servidor faz. Os exemplos rodam o PBrokkR a partir do código-fonte em `C:\Tools\PBRGenerator` (troque pela sua pasta). Com o programa baixado, o comando é o `pbrokkr-cli` (`pbrokkr-cli.exe` no Windows) com o argumento `mcp`, e sem `PYTHONPATH`: veja [o comando que o agente precisa iniciar](./index.md#o-comando-que-o-agente-precisa-iniciar).

## TL;DR

1. Rode `codex mcp add pbrokkr` com o caminho completo do programa depois do `--`.
2. Ou escreva o servidor em `~/.codex/config.toml`, com o caminho entre aspas simples.
3. Confira com `codex mcp list`.

## Com o comando

::: code-group

```powershell [Windows]
codex mcp add pbrokkr --env PYTHONPATH=C:\Tools\PBRGenerator -- C:\Tools\PBRGenerator\.venv\Scripts\python.exe -m pbrgen mcp
```

```sh [macOS / Linux]
codex mcp add pbrokkr --env PYTHONPATH=/opt/PBRGenerator -- /opt/PBRGenerator/.venv/bin/python -m pbrgen mcp
```

:::

Confira:

```sh
codex mcp list
```

## Como arquivo

O Codex guarda os servidores em `~/.codex/config.toml` (no Windows, `C:\Users\<você>\.codex\config.toml`):

```toml
[mcp_servers.pbrokkr]
command = 'C:\Tools\PBRGenerator\.venv\Scripts\python.exe'
args = ["-m", "pbrgen", "mcp"]

[mcp_servers.pbrokkr.env]
PYTHONPATH = 'C:\Tools\PBRGenerator'
```

Aspas simples mantêm as barras invertidas de um caminho do Windows como estão. A extensão do Codex para editores lê o mesmo arquivo.

## Experimente

> Use o pbrokkr para descrever o parâmetro `normal_strength`, em português.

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
