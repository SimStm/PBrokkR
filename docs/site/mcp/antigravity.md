# Antigravity

See [MCP overview](./index.md) for what the server does. The examples run PBrokkR from the source code in `C:\Tools\PBRGenerator` (replace it with your folder). With the downloaded program, the command is `pbrokkr-cli` (`pbrokkr-cli.exe` on Windows) with the argument `mcp`, and no `PYTHONPATH`: see [the command an agent must start](./index.md#the-command-an-agent-must-start).

## TL;DR

1. Open **MCP Servers > Manage MCP Servers > View raw config** in the agent panel.
2. Add the server and save the file.
3. Press **Refresh**: the server appears with its tools.

## From the interface

1. In the agent panel, open the `…` menu and choose **MCP Servers**.
2. Choose **Manage MCP Servers**, then **View raw config**. It opens `mcp_config.json`.
3. Add the server and save:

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

4. Back in **Manage MCP Servers**, press **Refresh**. The server appears with its tools.

## The file

The configuration is `mcp_config.json` in `~/.gemini/antigravity/` (on Windows, `C:\Users\<you>\.gemini\antigravity\mcp_config.json`). You can edit it directly with any editor.

## Try it

> With pbrokkr, save the `proc_foam_mix` preset as a material named "sea foam" in the category "foam".

## Troubleshooting

| What you see | Why | Fix |
| --- | --- | --- |
| The server does not start | The path of the program is wrong or not complete | Use the full path; in JSON, write each backslash twice |
| `No module named pbrgen` | `PYTHONPATH` is missing or points to another folder (source code only) | Set it to the folder of the checkout |
| The agent does not show the tools | It reads its settings only when it starts | Close it completely and open it again |

## Related

- [MCP server for AI agents](index.md)
- [Tool reference](tools.md)
- [Any stdio client](generic.md)
