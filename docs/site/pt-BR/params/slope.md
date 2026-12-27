<!-- Gerado por scripts/docs_reference.py: edite o código e rode o script. -->

# Parâmetros: Inclinação

Um mapa opcional de 16 bits com a inclinação da altura, para shaders que a leem direto.

## TL;DR

1. Escolha **Avançado** e abra **Inclinação** em **2 · Ajustes**.
2. Comece por `slope_enabled` e `slope_scale`.
3. Acompanhe o painel **Mapas**: este grupo muda slope.
4. Para voltar atrás, use o botão ao lado de um parâmetro diferente do preset.

## Como usar

No app, escolha **Avançado** e abra **Inclinação** em **2 · Ajustes**; o `?` de cada parâmetro mostra a mesma ajuda. Na linha de comando, escreva `--set slope_enabled=<valor>`, e repita `--set` para cada parâmetro.

## Todos os parâmetros

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| `slope_enabled` | `false` | — | Grava &lt;prefixo&gt;_Slope.png: a inclinação dH/dx (R) e dH/dv (G, v para cima), com sinal, 16 bits, codificada 0,5 + 0,5 * inclinação / slope_scale. O shader lê isto em vez de derivar na tela uma altura filtrada. Unidade: altura por tile, ou metro por metro com a escala física. *Dica:* A lição da espuma: derivadas de tela de uma altura bilinear desenham facetas e degraus. *Afeta:* slope. |
| `slope_scale` | `0.0` | 0.0 … 200.0 | Inclinação que vira 0 / 1 no mapa. 0 = automático (a maior inclinação, arredondada para cima); o valor usado vai no manifesto. *Dica:* Fixe um valor quando vários tiles precisam da mesma escala no shader. *Afeta:* slope. |
| `slope_pack_height` | `false` | — | Também grava &lt;prefixo&gt;_SlopeHeight.png, RGBA de 16 bits: R e G inclinação, B e A altura. *Dica:* Uma textura RGBA64 com tudo que o shader precisa para o relevo. *Afeta:* slope. |

## Relacionados

- [Escala física, tone e slope](../maps/physical-scale.md)
- [Parâmetros](../reference/params.md)
