<!-- Gerado por scripts/docs_reference.py: edite o código e rode o script. -->

# Parâmetros: Altura

A forma da altura, de onde saem todos os outros mapas, e o formato do arquivo dela.

![O efeito do grupo Altura](/images/cmp_macro_smooth.jpg)

## TL;DR

1. Escolha **Avançado** e abra **Altura** em **2 · Ajustes**.
2. Comece por `height_blur`, `height_highpass` e `height_contrast`.
3. Acompanhe o painel **Mapas**: este grupo muda height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed, files.
4. Para voltar atrás, use o botão ao lado de um parâmetro diferente do preset.

## Como usar

No app, escolha **Avançado** e abra **Altura** em **2 · Ajustes**; o `?` de cada parâmetro mostra a mesma ajuda. Na linha de comando, escreva `--set height_blur=<valor>`, e repita `--set` para cada parâmetro.

## Todos os parâmetros

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| `height_invert` | `false` | — | Escuro é alto (ex.: furos ou frestas numa superfície clara). *Dica:* Use se o relevo sair ao contrário (buracos viram morros). *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed. |
| `height_highpass` | `0.0` | 0.0 … 512.0 | Remove formas maiores que este sigma gaussiano (px), como a luz irregular de uma foto. 0 = desligado. *Dica:* De 64 a 128 achata uma rampa ou degradê que não deveria ser relevo. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed. |
| `height_blur` | `0.0` | 0.0 … 16.0 | Sigma (px) do desfoque gaussiano que suaviza a altura. 0 = desligado. *Dica:* De 0,5 a 1,5 tira serrilhado e ruído sem perder a forma. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed. |
| `height_dequantize_blur` | `0.0` | 0.0 … 4.0 | Sigma (px) de um desfoque gaussiano aplicado à altura bruta, antes da cadeia da altura, para esconder os degraus de uma fonte de 8 bits no normal e nas inclinações. 0 = desligado. *Dica:* Altura de 8 bits fazendo curvas de nível no normal? Comece com o valor que o aviso sugere (perto de 1); o ideal é uma fonte de 16 bits. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed. |
| `height_bandpass_low_sigma` | `0.0` | 0.0 … 128.0 | Corte espectral seco dos comprimentos de onda maiores que 2 pi sigma (px): tira redemoinhos e manchas de baixa frequência e mantém todo o resto, ao contrário do height_highpass, que é suave. 0 = desligado. *Dica:* Redemoinhos ou manchas grandes viraram relevo? De 16 a 48 (corta formas acima de 100 a 300 px). *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed. |
| `height_normalize` | `"percentile"` | `percentile`, `tanh`, `equalize`, `none` | Mapeamento do intervalo: esticar por percentil, tanh (corte suave em média ± height_soft_k desvios, sem platôs), equalizar o histograma ou nenhum. *Dica:* none mantém a altura original byte a byte (com levels, contrast e gamma neutros). *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed. |
| `height_soft_k` | `1.8` | 0.5 … 5.0 | height_normalize = tanh: os z-scores passam por tanh(z / k) e depois são esticados para 0 a 1. k menor achata mais os extremos; de 1,5 a 2,5. *Dica:* 1,8 é a receita da espuma do AWP (tanh de 0,55 z). *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed. |
| `height_low_percentile` | `0.5` | 0.0 … 20.0 | Percentil que vira 0 quando height_normalize = percentile. *Dica:* Suba se poucos pixels muito escuros achatam o resto. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed. |
| `height_high_percentile` | `99.5` | 80.0 … 100.0 | Percentil que vira 1 quando height_normalize = percentile. *Dica:* Abaixe se poucos pixels muito claros achatam o resto. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed. |
| `height_levels_low` | `0.0` | 0.0 … 1.0 | Ponto preto de entrada (levels), depois da normalização. *Dica:* Suba para afundar os vales e aplainar o fundo. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed. |
| `height_levels_high` | `1.0` | 0.0 … 1.0 | Ponto branco de entrada (levels), depois da normalização. *Dica:* Abaixe para achatar os picos num platô. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed. |
| `height_contrast` | `1.0` | 0.1 … 4.0 | Contraste em torno de 0,5. 1 = sem mudança. *Dica:* Acima de 1 deixa o relevo mais marcado; abaixo, mais suave. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed. |
| `height_gamma` | `1.0` | 0.2 … 4.0 | Gama (altura ** gama). Acima de 1 afina os picos e alarga os vales. *Dica:* 1,5 dá calombos arredondados; 0,7 dá platôs com frestas finas. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed. |
| `height_bits` | `16` | `8`, `16` | Profundidade de bits da altura gravada. 8 bits criam degraus em rampas suaves. *Dica:* Mantenha 16 para displacement e parallax. *Afeta:* height. |
| `height_format` | `"png"` | `png`, `exr_float`, `exr_half` | Formato do arquivo da altura (standalone): png (height_bits), exr_float (OpenEXR float de 32 bits, ZIP) ou exr_half (float de 16 bits). O Godot importa PNG de 16 bits como 8 bits; EXR, com precisão total. *Dica:* Altura para o Godot ou para deslocamento forte: exr_float. *Afeta:* height, files. |

## Relacionados

- [Modo avançado](../maps/advanced-mode.md)
- [Os mapas](../maps/index.md)
- [Parâmetros](../reference/params.md)
