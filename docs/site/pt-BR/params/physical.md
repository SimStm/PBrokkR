<!-- Gerado por scripts/docs_reference.py: edite o código e rode o script. -->

# Parâmetros: Escala física

O tamanho real da superfície, para inclinações medidas em vez de escolhidas no olho.

## TL;DR

1. Escolha **Avançado** e abra **Escala física** em **2 · Ajustes**.
2. Comece por `tile_size_m` e `height_range_m`.
3. Acompanhe o painel **Mapas**: este grupo muda normal, slope.
4. Para voltar atrás, use o botão ao lado de um parâmetro diferente do preset.

## Como usar

No app, escolha **Avançado** e abra **Escala física** em **2 · Ajustes**; o `?` de cada parâmetro mostra a mesma ajuda. Na linha de comando, escreva `--set tile_size_m=<valor>`, e repita `--set` para cada parâmetro.

## Todos os parâmetros

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| `tile_size_m` | `0.0` | 0.0 … 20.0 | Tamanho real de um tile em metros. Junto com height_range_m, o normal e a inclinação ficam físicos (o normal_strength é calculado e ignorado). 0 = desligado. *Dica:* Um piso de pedra de 2 m: 2. Mude o tamanho e o relevo continua com a mesma altura real. *Afeta:* normal, slope. |
| `height_range_m` | `0.0` | 0.0 … 1.0 | Diferença de altura em metros entre o branco e o preto da altura. Usado com tile_size_m. 0 = desligado. *Dica:* Rocha: de 0,02 a 0,1; espuma: de 0,01 a 0,05. *Afeta:* normal, slope. |

## Relacionados

- [Escala física, tone e slope](../maps/physical-scale.md)
- [Parâmetros](../reference/params.md)
