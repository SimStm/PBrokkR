# OpenCode

Veja a [visão geral do MCP](/pt-BR/mcp/) para saber o que o servidor faz. Os exemplos rodam o PBrokkR a partir do código-fonte em `C:\Tools\PBRGenerator` (troque pela sua pasta).
Com o programa baixado, o comando é o `pbrokkr-cli` (`pbrokkr-cli.exe` no Windows) com o argumento `mcp`, e
sem `PYTHONPATH`: veja [o comando que o agente precisa iniciar](/pt-BR/mcp/#o-comando-que-o-agente-precisa-iniciar).

## Com o comando

Execute no projeto que deve usar o servidor:

::: code-group

```powershell [Windows]
opencode mcp add pbrokkr --env PYTHONPATH=C:\Tools\PBRGenerator -- C:\Tools\PBRGenerator\.venv\Scripts\python.exe -m pbrgen mcp
```

```sh [macOS / Linux]
opencode mcp add pbrokkr --env PYTHONPATH=/opt/PBRGenerator -- /opt/PBRGenerator/.venv/bin/python -m pbrgen mcp
```

:::

Acrescente `--global` para tê-lo em todos os projetos. Confira:

```sh
opencode mcp list
```

## Como arquivo

`opencode.json` (ou `opencode.jsonc`) no projeto, com o servidor em `mcp.servers`:

```json
{
  "$schema": "https://opencode.ai/config.json",
  "mcp": {
    "servers": {
      "pbrokkr": {
        "type": "local",
        "command": ["C:\\Tools\\PBRGenerator\\.venv\\Scripts\\python.exe", "-m", "pbrgen", "mcp"],
        "environment": { "PYTHONPATH": "C:\\Tools\\PBRGenerator" }
      }
    }
  }
}
```

Duas coisas diferem dos outros agentes: o comando e os argumentos formam **uma só lista**, e as variáveis ficam em
`environment`.

::: tip Versões antigas do OpenCode
Antes da versão 2 da configuração, o nome do servidor ficava direto em `mcp` (`"mcp": { "pbrokkr": { ... } }`). Se a
sua versão recusar `servers`, use essa forma.
:::

Dentro do OpenCode, `/mcps` mostra o servidor e permite conectá-lo ou desconectá-lo.

## Experimente

> Com o pbrokkr, gere o preset `proc_ropes` em 1024 com o perfil do Godot.
