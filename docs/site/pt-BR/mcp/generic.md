# Qualquer cliente stdio

Qualquer programa que consiga iniciar um servidor MCP por stdio pode usar o PBrokkR. Veja a [visão geral do MCP](./index.md) para saber o que o servidor faz. Os exemplos rodam o PBrokkR a partir do código-fonte em `C:\Tools\PBRGenerator` (troque pela sua pasta). Com o programa baixado, o comando é o `pbrokkr-cli` (`pbrokkr-cli.exe` no Windows) com o argumento `mcp`, e sem `PYTHONPATH`: veja [o comando que o agente precisa iniciar](./index.md#o-comando-que-o-agente-precisa-iniciar).

## TL;DR

1. Dê ao seu cliente o comando, os argumentos e, a partir do código-fonte, o `PYTHONPATH`.
2. Escolha **stdio** como transporte.
3. Envie uma mensagem `initialize` à mão para testar o servidor.
4. Use o MCP Inspector para experimentar cada ferramenta em uma janela.

## A forma JSON comum

A maioria dos clientes usa este formato, geralmente em um arquivo chamado `mcp.json` ou em uma seção `mcpServers` das configurações deles:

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

Se o seu cliente pedir as três partes separadas:

| Campo | Valor |
| --- | --- |
| Transport | `stdio` |
| Command | o Python do ambiente virtual do PBrokkR |
| Arguments | `-m pbrgen mcp` (opcionalmente `--library <pasta>`) |
| Environment | `PYTHONPATH` = a pasta do PBrokkR |

Nenhum cliente seu aceita variáveis de ambiente? Use o launcher, que define o caminho sozinho: `C:\Tools\PBRGenerator\pbrgen.cmd mcp` no Windows, `/opt/PBRGenerator/pbrgen.sh mcp` nos outros sistemas. No Windows, alguns clientes não conseguem iniciar um arquivo `.cmd` diretamente. Nesse caso o comando é `cmd` e os argumentos são `/c C:\Tools\PBRGenerator\pbrgen.cmd mcp`.

## O que o servidor fala

| | |
| --- | --- |
| Protocolo | JSON-RPC 2.0, uma mensagem por linha, UTF-8 |
| Versões do MCP | `2025-06-18`, `2025-03-26`, `2024-11-05` |
| Capacidades | `tools` |
| Saída | mensagens do protocolo só no stdout; a única linha de status e qualquer erro vão para o stderr |

## Teste manual

Envie uma mensagem `initialize` e leia a resposta:

::: code-group

```powershell [Windows]
$env:PYTHONPATH = "C:\Tools\PBRGenerator"
'{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-06-18","capabilities":{},"clientInfo":{"name":"test","version":"0"}}}' | C:\Tools\PBRGenerator\.venv\Scripts\python.exe -m pbrgen mcp
```

```sh [macOS / Linux]
echo '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-06-18","capabilities":{},"clientInfo":{"name":"test","version":"0"}}}' | PYTHONPATH=/opt/PBRGenerator /opt/PBRGenerator/.venv/bin/python -m pbrgen mcp
```

:::

Um servidor funcionando responde com uma linha de JSON que contém `"serverInfo": {"name": "pbrgen", ...}`.

O **MCP Inspector** oficial é um cliente pronto, com janela, bom para testar cada ferramenta à mão. Dê a ele o mesmo comando, os mesmos argumentos e o mesmo ambiente.

## Escrevendo o seu próprio cliente

1. Inicie o processo e mantenha o stdin e o stdout dele abertos.
2. Envie `initialize`, leia o resultado e depois envie a notificação `notifications/initialized`.
3. `tools/list` devolve as doze ferramentas com os esquemas dos argumentos.
4. `tools/call` com `{"name": "...", "arguments": {...}}` executa uma. Uma chamada que falha devolve um resultado com `"isError": true` e uma mensagem que diz o que mudar.

## Solução de problemas

| O que você vê | Por quê | Solução |
| --- | --- | --- |
| O servidor não inicia | O caminho do programa está errado ou incompleto | Use o caminho completo; no JSON, escreva cada barra invertida duas vezes |
| `No module named pbrgen` | O `PYTHONPATH` falta ou aponta para outra pasta (só a partir do código-fonte) | Aponte-o para a pasta do código |
| O cliente não inicia um arquivo `.cmd` | Alguns clientes no Windows só iniciam programas | Use `cmd` com `/c <caminho>\pbrgen.cmd mcp` |
| Uma chamada devolve `"isError": true` | Um argumento está errado | Leia a mensagem: ela diz o que mudar |

## Relacionados

- [Servidor MCP para agentes de IA](index.md)
- [Referência das ferramentas](tools.md)
