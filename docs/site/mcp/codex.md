# Codex

See [MCP overview](./index.md) for what the server does. The examples run PBrokkR from the source code in `C:\Tools\PBRGenerator` (replace it with your folder). With the downloaded program, the command is `pbrokkr-cli` (`pbrokkr-cli.exe` on Windows) with the argument `mcp`, and no `PYTHONPATH`: see [the command an agent must start](./index.md#the-command-an-agent-must-start).

## TL;DR

1. Run `codex mcp add pbrokkr` with the full path of the program after `--`.
2. Or write the server in `~/.codex/config.toml`, with the path between single quotes.
3. Check it with `codex mcp list`.

## With the command

::: code-group

```powershell [Windows]
codex mcp add pbrokkr --env PYTHONPATH=C:\Tools\PBRGenerator -- C:\Tools\PBRGenerator\.venv\Scripts\python.exe -m pbrgen mcp
```

```sh [macOS / Linux]
codex mcp add pbrokkr --env PYTHONPATH=/opt/PBRGenerator -- /opt/PBRGenerator/.venv/bin/python -m pbrgen mcp
```

:::

Check it:

```sh
codex mcp list
```

## As a file

Codex keeps its servers in `~/.codex/config.toml` (on Windows, `C:\Users\<you>\.codex\config.toml`):

```toml
[mcp_servers.pbrokkr]
command = 'C:\Tools\PBRGenerator\.venv\Scripts\python.exe'
args = ["-m", "pbrgen", "mcp"]

[mcp_servers.pbrokkr.env]
PYTHONPATH = 'C:\Tools\PBRGenerator'
```

Single quotes keep the backslashes of a Windows path as they are. The Codex extension for editors reads the same file.

## Try it

> Use pbrokkr to describe the parameter `normal_strength`, in Portuguese.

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
