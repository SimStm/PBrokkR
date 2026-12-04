# Antigravity

Veja a [visão geral do MCP](/pt-BR/mcp/) para saber o que o servidor faz. Troque `C:\Tools\PBRGenerator` pela pasta do
seu PBrokkR.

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

A configuração fica em `mcp_config.json`, em `~/.gemini/antigravity/` (no Windows,
`C:\Users\<você>\.gemini\antigravity\mcp_config.json`). Você pode editá-lo direto, com qualquer editor.

## Experimente

> Com o pbrokkr, salve o preset `proc_foam_mix` como um material chamado "sea foam" na categoria "foam".
