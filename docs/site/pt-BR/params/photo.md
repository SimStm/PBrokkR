<!-- Gerado por scripts/docs_reference.py: edite o código e rode o script. -->

# Parâmetros: Relevo da foto

Como uma foto vira altura: a iluminação a remover, os tamanhos de detalhe e as rachaduras.

![O efeito do grupo Relevo da foto](/images/cmp_macro_detail_scale.jpg)

## TL;DR

1. Escolha **Avançado** e abra **Relevo da foto** em **2 · Ajustes**.
2. Comece por `photo_delight_sigma`, `photo_weight_medium` e `photo_crevice_strength`.
3. Acompanhe o painel **Mapas**: este grupo muda height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed.
4. Para voltar atrás, use o botão ao lado de um parâmetro diferente do preset.

## Como usar

No app, escolha **Avançado** e abra **Relevo da foto** em **2 · Ajustes**; o `?` de cada parâmetro mostra a mesma ajuda. Na linha de comando, escreva `--set photo_delight_sigma=<valor>`, e repita `--set` para cada parâmetro.

## Todos os parâmetros

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| `photo_flatten_mode` | `"blur"` | `blur`, `plane`, `poly2` | Achatamento da luz da foto. blur: só a remoção de luz em log (photo_delight_sigma). plane / poly2: antes divide um plano ou uma quádrica ajustados ao log da luminância (um degradê de luz atravessando a foto), antes da emenda, e depois remove a luz. *Dica:* Foto mais clara de um lado? Use plane; com o centro mais claro (vinheta), poly2. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed. |
| `photo_delight_sigma` | `128.0` | 0.0 … 512.0 | Remove a iluminação maior que este sigma (px), por razão. 0 = desligado. *Dica:* Foto com sombra grande ou vinheta? Diminua para 64. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed. |
| `photo_local_contrast_sigma` | `32.0` | 2.0 … 256.0 | Vizinhança (px) da normalização de contraste local. *Dica:* Perto do tamanho das formas que devem ficar com o mesmo contraste. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed. |
| `photo_local_contrast` | `0.0` | 0.0 … 1.0 | Quanto de normalização de contraste local (0 a 1). Iguala regiões lisas e regiões cheias de detalhe. *Dica:* De 0,3 a 0,5 quando um lado da foto é muito mais escuro. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed. |
| `photo_octaves` | `6` | 1 … 10 | Número de bandas de diferença de gaussianas; o sigma dobra a cada banda. *Dica:* 6 cobre de 1 a 64 px; aumente para fotos 4K com formas grandes. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed. |
| `photo_base_sigma` | `1.0` | 0.5 … 8.0 | Sigma (px) da divisão da banda mais fina. *Dica:* Aumente se o ruído do sensor virar relevo. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed. |
| `photo_weight_micro` | `0.25` | 0.0 … 2.0 | Peso das bandas até 1 px: grão, ruído do sensor. *Dica:* Abaixe para tirar o chiado; 0 deixa a superfície limpa. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed. |
| `photo_weight_fine` | `0.6` | 0.0 … 2.0 | Peso das bandas de 1 a 4 px: poros pequenos, grãos de areia. *Dica:* Suba para areia e concreto; abaixe para pedras lisas. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed. |
| `photo_weight_medium` | `1.0` | 0.0 … 2.0 | Peso das bandas de 4 a 16 px: pedriscos, rachaduras, calombos. *Dica:* É a banda que mais dá a cara do material: comece por ela. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed. |
| `photo_weight_large` | `0.6` | 0.0 … 2.0 | Peso das bandas acima de 16 px e do resíduo: a forma geral. *Dica:* Suba para pedras grandes; abaixe se a luz da foto virar relevo. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed. |
| `photo_crevice_strength` | `0.0` | 0.0 … 3.0 | Afunda, como rachaduras, os traços escuros e estreitos (0 = desligado; de 0,5 a 2). *Dica:* Ótimo para rejunte, rachaduras e frestas entre pedras. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed. |
| `photo_crevice_radius` | `3.0` | 1.0 … 12.0 | Meia largura (px) do que conta como estreito ao destacar rachaduras. *Dica:* Perto da largura das rachaduras na foto. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed. |

## Relacionados

- [Tipos de entrada](../inputs/index.md)
- [Modo avançado](../maps/advanced-mode.md)
- [Parâmetros](../reference/params.md)
