<!-- Gerado por scripts/docs_reference.py: edite o código e rode o script. -->

# Parâmetros: Máscara

Um mapa opcional em preto e branco das partes mais altas da superfície.

## TL;DR

1. Escolha **Avançado** e abra **Máscara** em **2 · Ajustes**.
2. Comece por `mask_enabled` e `mask_coverage`.
3. Acompanhe o painel **Mapas**: este grupo muda mask.
4. Para voltar atrás, use o botão ao lado de um parâmetro diferente do preset.

## Como usar

No app, escolha **Avançado** e abra **Máscara** em **2 · Ajustes**; o `?` de cada parâmetro mostra a mesma ajuda. Na linha de comando, escreva `--set mask_enabled=<valor>`, e repita `--set` para cada parâmetro.

## Todos os parâmetros

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| `mask_enabled` | `false` | — | Grava uma máscara de limiar das partes mais altas da altura. *Dica:* Útil para musgo, neve ou água nas partes altas ou baixas. *Afeta:* mask. |
| `mask_coverage` | `0.5` | 0.0 … 1.0 | Fração da área que fica branca. *Dica:* 0,3 cobre só os topos. *Afeta:* mask. |
| `mask_softness` | `0.02` | 0.001 … 0.2 | Largura do anti-aliasing, em unidades de altura. *Dica:* De 0,02 a 0,05 evita serrilhado. *Afeta:* mask. |

## Relacionados

- [Os mapas](../maps/index.md)
- [Parâmetros](../reference/params.md)
