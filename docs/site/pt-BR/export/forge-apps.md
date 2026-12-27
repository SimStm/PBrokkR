# Trabalhando com outros apps do Forge

O PBrokkR é um dos apps do SIMSDEV Forge. Outros apps do Forge, como o **AskrGarden** (o gerador de árvores), usam o PBrokkR para fazer texturas. Eles o acham sozinhos, tanto se você **instalou** o PBrokkR quanto se o roda **pela pasta do código-fonte**.

## TL;DR

1. Instale o PBrokkR, ou prepare a pasta do código-fonte.
2. Abra-o uma vez, ou rode `pbrokkr-cli --version`.
3. Abra o outro app: ele acha o PBrokkR sozinho.
4. Se não achar, escolha a pasta nas **Preferências** desse app.

## Como os outros apps acham o PBrokkR

Cada vez que o PBrokkR roda (a janela, o `pbrokkr-cli` ou o servidor MCP), ele grava um arquivo pequeno dizendo onde está:

| Sistema | Arquivo |
| --- | --- |
| Windows | `%APPDATA%\SIMSDEV Forge\apps\pbrokkr.json` |
| macOS | `~/Library/Application Support/SIMSDEV Forge/apps/pbrokkr.json` |
| Linux | `~/.config/simsdev-forge/apps/pbrokkr.json` |

Então o caminho mais simples é:

1. Instale o PBrokkR (ou prepare a pasta do código, veja [A partir do código-fonte](../guide/source.md)).
2. Abra-o uma vez, ou rode `pbrokkr-cli --version`.
3. Abra o outro app: agora ele acha o PBrokkR.

Sem esse arquivo, os outros apps também procuram o `pbrokkr-cli` no PATH, nas pastas de instalação de costume (`%LOCALAPPDATA%\Programs\PBrokkR`, `%ProgramFiles%\PBrokkR`, `/Applications/PBrokkR.app`) e numa pasta `PBRGenerator` ao lado da pasta de código deles.

## Apontando um app para o PBrokkR à mão

Você sempre pode escolher a pasta (no AskrGarden: **Preferências**, pasta do PBrokkR). As duas pastas servem:

| O que você tem | Pasta a escolher | O que ela tem |
| --- | --- | --- |
| O programa instalado | `%LOCALAPPDATA%\Programs\PBrokkR` (Windows) ou `/Applications/PBrokkR.app` (macOS) | `pbrokkr.exe` e `pbrokkr-cli.exe` |
| A pasta do código | o checkout `PBRGenerator` | o pacote `pbrgen` e o seu `.venv` |

Também pode escolher o próprio `pbrokkr-cli.exe`. A pasta do código precisa do `.venv` (veja o README); sem ele, o app avisa.

## Vendo os outros apps pelo PBrokkR

**Arquivo > Preferências… > Apps do Forge** lista os outros apps do Forge que o PBrokkR achou neste computador, como o AskrGarden e o YmirLand. O PBrokkR procura nos mesmos lugares citados acima. **Ligar uma pasta…** aponta para um app em uma pasta fora do comum, instalado ou em código-fonte, e **Conferir versões** pergunta a cada app qual é a versão dele.

## O contrato dos apps do Forge

Os outros apps falam com o PBrokkR só pela linha de comando, com JSON na entrada e na saída:

```powershell
pbrokkr-cli manifest                                     # nome, versão e cada feature com seus argumentos
pbrokkr-cli call list_presets                            # roda uma feature e imprime o resultado em JSON
pbrokkr-cli call generate --args "{\"input\": \"C:/fotos/pedra.jpg\", \"preset\": \"photo_rock\"}"
pbrokkr-cli call generate --args @run.json               # os argumentos num arquivo
```

As features são as [tools do MCP](../mcp/tools.md): mesmos nomes, mesmos argumentos. Uma feature que falha imprime `{"error": "...", "status": 400}` e sai com código 1.

## Solução de problemas

| O que você vê | Por quê | Solução |
| --- | --- | --- |
| O outro app não acha o PBrokkR | O PBrokkR nunca rodou neste computador, ou foi movido | Abra-o uma vez, ou escolha a pasta à mão |
| Uma pasta de código-fonte é recusada | Ela não tem o `.venv` | Veja [A partir do código-fonte](../guide/source.md) |
| Uma chamada termina com código 1 | O recurso falhou | Leia `error` no JSON que ela imprime |

## Relacionados

- [Preferências](../guide/preferences.md)
- [Pacote de textura (.pbrpack)](texture-pack.md)
- [Referência das ferramentas](../mcp/tools.md)
- [A partir do código-fonte](../guide/source.md)
