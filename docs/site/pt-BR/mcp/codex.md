# Codex

Veja a [visão geral do MCP](/pt-BR/mcp/) para saber o que o servidor faz. Os exemplos rodam o PBrokkR a partir do código-fonte em `C:\Tools\PBRGenerator` (troque pela sua pasta).
Com o programa baixado, o comando é o `pbrokkr-cli` (`pbrokkr-cli.exe` no Windows) com o argumento `mcp`, e
sem `PYTHONPATH`: veja [o comando que o agente precisa iniciar](/pt-BR/mcp/#o-comando-que-o-agente-precisa-iniciar).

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

Aspas simples mantêm as barras invertidas de um caminho do Windows como estão. A extensão do Codex para editores lê o
mesmo arquivo.

## Experimente

> Use o pbrokkr para descrever o parâmetro `normal_strength`, em português.
