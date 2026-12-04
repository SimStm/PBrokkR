# Claude Code e Claude Desktop

Veja a [visão geral do MCP](/pt-BR/mcp/) para saber o que o servidor faz. Os exemplos rodam o PBrokkR a partir do código-fonte em `C:\Tools\PBRGenerator` (troque pela sua pasta).
Com o programa baixado, o comando é o `pbrokkr-cli` (`pbrokkr-cli.exe` no Windows) com o argumento `mcp`, e
sem `PYTHONPATH`: veja [o comando que o agente precisa iniciar](/pt-BR/mcp/#o-comando-que-o-agente-precisa-iniciar).

## Claude Code

Um comando, em um terminal:

::: code-group

```powershell [Windows]
claude mcp add pbrokkr --env PYTHONPATH=C:\Tools\PBRGenerator -- C:\Tools\PBRGenerator\.venv\Scripts\python.exe -m pbrgen mcp
```

```sh [macOS / Linux]
claude mcp add pbrokkr --env PYTHONPATH=/opt/PBRGenerator -- /opt/PBRGenerator/.venv/bin/python -m pbrgen mcp
```

:::

Por padrão, o servidor é adicionado só para você, no projeto atual. Acrescente `--scope user` para tê-lo em todos os
projetos, ou `--scope project` para gravá-lo em um arquivo `.mcp.json` que a equipe toda compartilha.

Confira:

```sh
claude mcp list
```

Dentro do Claude Code, `/mcp` mostra o servidor e as ferramentas dele.

### Como arquivo

`.mcp.json` na raiz de um projeto:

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

Em JSON, cada barra invertida de um caminho do Windows é escrita duas vezes.

## Claude Desktop

1. Abra **Settings > Developer > Edit Config**. Isso abre o `claude_desktop_config.json`.
2. Adicione o servidor em `mcpServers` (o mesmo bloco de cima):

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

3. Feche o Claude Desktop por completo e abra de novo. As ferramentas aparecem no menu de ferramentas da caixa de
   mensagem.

## Experimente

> Liste os presets do PBrokkR e depois me mostre uma prévia iluminada do `proc_bubbles`.
