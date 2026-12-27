# Antigravity

Veja a [visão geral do MCP](./index.md) para saber o que o servidor faz. Os exemplos rodam o PBrokkR a partir do código-fonte em `C:\Tools\PBRGenerator` (troque pela sua pasta). Com o programa baixado, o comando é o `pbrokkr-cli` (`pbrokkr-cli.exe` no Windows) com o argumento `mcp`, e sem `PYTHONPATH`: veja [o comando que o agente precisa iniciar](./index.md#o-comando-que-o-agente-precisa-iniciar).

## TL;DR

1. Abra **MCP Servers > Manage MCP Servers > View raw config** no painel do agente.
2. Adicione o servidor e salve o arquivo.
3. Aperte **Refresh**: o servidor aparece com as ferramentas.

## Pela interface

1. No painel do agente, abra o menu `…` e escolha **MCP Servers**.
2. Escolha **Manage MCP Servers** e depois **View raw config**. Isso abre o `mcp_config.json`.
3. Adicione o servidor e salve:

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

4. De volta em **Manage MCP Servers**, clique em **Refresh**. O servidor aparece com as ferramentas dele.

## O arquivo

A configuração fica em `mcp_config.json`, em `~/.gemini/antigravity/` (no Windows, `C:\Users\<você>\.gemini\antigravity\mcp_config.json`). Você pode editá-lo direto, com qualquer editor.

## Experimente

> Com o pbrokkr, salve o preset `proc_foam_mix` como um material chamado "sea foam" na categoria "foam".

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
