# O que é o PBrokkR

O PBrokkR transforma **uma imagem em um conjunto completo de mapas PBR que repetem sem emenda visível**. Você entrega um mapa de altura, uma foto, um mapa de normal ou nada, e ele grava as texturas que o material de uma engine precisa.

![O app com uma foto de rocha: ajustes à esquerda, a visualização 3D no meio, os mapas à direita](/images/app_simple_rock_photo.jpg)

## TL;DR

1. Entregue ao PBrokkR um mapa de altura, uma foto, um mapa de normal ou nada.
2. Ele faz uma altura que repete sem emenda, e todos os outros mapas a partir dela.
3. Ajuste no app, ou use a linha de comando, o Python ou um agente de IA: todos dão os mesmos arquivos.
4. Exporte com os nomes e o empacotamento da sua engine.

## O que ele gera

| Mapa | Para que serve |
| --- | --- |
| **Height** (altura) | A altura de cada ponto da superfície. Todo o resto vem dele. |
| **Normal** | A direção para onde a superfície aponta, para que a luz reaja a relevos que não estão na malha. |
| **AO** (oclusão ambiente) | Sombra suave em frestas e vales. |
| **Curvature** e **cavity** | Quinas e buracos, usados para desgaste, sujeira e máscaras. |
| **Roughness** / smoothness | Quão fosco ou brilhante é cada ponto. |
| **Textura empacotada** | Vários mapas cinza nos canais de um só arquivo (por padrão, um mask map do Unity). |
| **Albedo** | A cor, sem emenda, quando a entrada é uma foto. |

Veja [Os mapas](../maps/index.md) para uma imagem de cada um.

## A ideia para guardar

**A altura é o mapa mestre.** O PBrokkR primeiro faz uma altura boa e repetível, e depois deriva todos os outros mapas dela, com filtros que dão a volta na borda. Duas consequências:

- Se a altura repete, todos os mapas repetem. Você corrige a emenda em um lugar só.
- Os mapas sempre concordam entre si: a normal, o AO e a roughness descrevem a mesma superfície.

## Quatro jeitos de usar

| Interface | Boa para | Comece aqui |
| --- | --- | --- |
| **O app** (roda no seu navegador, só no seu computador) | Ver o resultado enquanto você mexe nos controles | [Seu primeiro material](./first-material.md) |
| **Linha de comando** | Lotes, scripts, etapas de build | [Linha de comando](../reference/cli.md) |
| **API Python** | Chamar o pipeline a partir das suas próprias ferramentas | [API Python](../reference/python.md) |
| **Servidor MCP** | Deixar um agente de IA (Claude, Codex, Cursor e outros) fazer materiais para você | [MCP](../mcp/index.md) |

As quatro rodam o mesmo pipeline: os mesmos parâmetros gravam os mesmos bytes, não importa qual você use.

## Sobre o nome

Na mitologia nórdica, Brokkr é o anão ferreiro que forjou o Mjölnir. O PBrokkR forja materiais PBR: as letras maiúsculas **P**, **B** e **R** formam o que ele produz. O comando e o pacote Python mantêm o nome curto `pbrgen`.

## O que ele não é

- Não é um pacote do Unity: ele grava arquivos de imagem comuns que qualquer engine importa.
- Não é um editor de nós: há um único pipeline com parâmetros, não um grafo.
- Não é um serviço online: nada é enviado para a internet, e ele funciona sem conexão.

## Relacionados

- [Seu primeiro material](first-material.md)
- [Os mapas](../maps/index.md)
- [Limitações](../limitations.md)
