<!-- Gerado por scripts/docs_reference.py: edite o código e rode o script. -->

# Parâmetros: Tom

Um mapa cinza opcional de variação de brilho, para multiplicar em uma cor lisa.

## TL;DR

1. Escolha **Avançado** e abra **Tom** em **2 · Ajustes**.
2. Comece por `tone_enabled` e `tone_height_weight`.
3. Acompanhe o painel **Mapas**: este grupo muda tone, packed.
4. Para voltar atrás, use o botão ao lado de um parâmetro diferente do preset.

## Como usar

No app, escolha **Avançado** e abra **Tom** em **2 · Ajustes**; o `?` de cada parâmetro mostra a mesma ajuda. Na linha de comando, escreva `--set tone_enabled=<valor>`, e repita `--set` para cada parâmetro.

## Todos os parâmetros

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| `tone_enabled` | `false` | — | Grava &lt;prefixo&gt;_Tone.png: variação de brilho para o albedo, do sombreado da própria altura mais a variação na escala dos aglomerados e o grão fino da origem (o G do detalhe da espuma do AWP). Linear, de banda limitada: sem manchas grandes. *Dica:* Multiplique o albedo por ele, ou empacote com o AO num BC5 (pack_channels = rg). *Afeta:* tone, packed. |
| `tone_height_weight` | `0.55` | 0.0 … 1.0 | Peso do detalhe da altura (altura menos um desfoque de 40 px) no tom. *Dica:* É o que faz cada aglomerado ter o próprio sombreado. *Afeta:* tone, packed. |
| `tone_band_weight` | `0.3` | 0.0 … 1.0 | Peso da variação da origem na escala dos aglomerados (luminância menos um desfoque de 24 px). *Dica:* Suba para a cor seguir mais a foto. *Afeta:* tone, packed. |
| `tone_grain_weight` | `0.15` | 0.0 … 1.0 | Peso do grão fino da origem (luminância menos um desfoque de 2 px). *Dica:* Grão de bolhas ou de areia; abaixe se virar chiado. *Afeta:* tone, packed. |

## Relacionados

- [Escala física, tone e slope](../maps/physical-scale.md)
- [Parâmetros](../reference/params.md)
