<!-- Gerado por scripts/docs_reference.py: edite o código e rode o script. -->

# Parâmetros: Emenda (repetição)

Como uma entrada que não se repete passa a repetir sem emenda.

![O efeito do grupo Emenda (repetição)](/images/cmp_seamless.jpg)

## TL;DR

1. Escolha **Avançado** e abra **Emenda (repetição)** em **2 · Ajustes**.
2. Comece por `seam_mode` e `seam_blend_width`.
3. Acompanhe o painel **Mapas**: este grupo muda height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed, albedo.
4. Para voltar atrás, use o botão ao lado de um parâmetro diferente do preset.

## Como usar

No app, escolha **Avançado** e abra **Emenda (repetição)** em **2 · Ajustes**; o `?` de cada parâmetro mostra a mesma ajuda. Na linha de comando, escreva `--set seam_mode=<valor>`, e repita `--set` para cada parâmetro.

## Todos os parâmetros

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| `seam_mode` | `"none"` | `none`, `offset_blend`, `histogram_preserving`, `periodic`, `periodic_blend`, `mirror` | Como uma entrada que não repete passa a repetir. none supõe que ela já repete. periodic (Moisan) para fotos: não duplica nada, e a estimativa da altura suaviza a quebra da inclinação. periodic_blend para heightmaps: Moisan mais uma mistura estreita só do detalhe fino. offset_blend esconde qualquer emenda, mas duplica conteúdo (aglomerados fantasmas). *Dica:* Se a imagem já repete (como o heightmap da espuma do AWP), deixe none: o offset_blend cria aglomerados fantasmas. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed, albedo. |
| `seam_target` | `"source"` | `source`, `height` | Aplica na imagem de origem antes de estimar a altura, ou só na altura estimada (a cor fica como está). *Dica:* source é o normal; height preserva a cor original quando o albedo não importa. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed, albedo. |
| `seam_blend_width` | `0.25` | 0.0 … 0.5 | Largura da faixa nas bordas onde a cópia deslocada assume, como fração do tamanho (0 a 0,5). 0 = sem efeito. *Dica:* De 0,2 a 0,3 esconde bem a emenda; mais largo mistura mais e borra os detalhes. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed, albedo. |
| `seam_mask_softness` | `1.0` | 0.0 … 1.0 | Quanto da faixa é uma rampa suave (0 a 1). 0 = troca seca. *Dica:* Deixe em 1 para altura; abaixe só se aparecer duplicação na faixa. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed, albedo. |
| `seam_detail_sigma` | `4.0` | 0.5 … 32.0 | periodic_blend: o detalhe mais fino que este sigma gaussiano (px) é misturado nas bordas; as formas maiores ficam com a parte periódica de Moisan, sem mistura. *Dica:* 4 serve para quase tudo; suba se a emenda ainda aparecer no normal. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed, albedo. |
| `seam_detail_width` | `0.05` | 0.0 … 0.25 | periodic_blend: largura da faixa das bordas onde o detalhe é misturado, como fração do tamanho (0 a 0,5). Estreita = pouco detalhe duplicado. *Dica:* De 0,03 a 0,08. Mais larga esconde mais e duplica mais. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed, albedo. |

## Relacionados

- [Fazendo a textura repetir](../inputs/seamless.md)
- [Parâmetros](../reference/params.md)
