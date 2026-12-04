<!-- Gerado por scripts/docs_reference.py: edite o código e rode o script. -->

# Parâmetros

Todos os parâmetros do pipeline, por grupo. São os mesmos textos dos botões `?` do app, do `pbrgen params --lang pt` e das ferramentas MCP `list_params` / `describe_param`: vêm de uma fonte só.

Um parâmetro é definido com `--set nome=valor` na linha de comando, no **Modo avançado** do app, num arquivo de preset (um objeto JSON simples) ou no argumento `params` de uma ferramenta MCP. Raios, desfoques e a força do normal são definidos em `reference_size` (1024) pixels e acompanham o tamanho da imagem, então um preset dá o mesmo resultado em 512 e em 4096.

## General

3 parâmetros

| Parâmetro | Padrão | Faixa típica / opções | Descrição |
| --- | --- | --- | --- |
| `reference_size` | `1024` | 0 .. 4096 | Largura (px) em que os parâmetros em pixels e a força do normal são definidos. 0 desliga a escala (parâmetros em pixels brutos). *Dica:* Deixe em 1024: o mesmo preset dá o mesmo visual em 512, 1024 ou 4096. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed. |
| `resize` | `0` | 0 .. 4096 | Recorta o centro num quadrado e redimensiona para este tamanho antes de processar. 0 mantém o tamanho da entrada. *Dica:* Use 1024 ou 2048 para fotos enormes: fica muito mais rápido. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed, albedo. |
| `output_prefix` | `"Texture"` |  | Prefixo dos arquivos: &lt;prefixo&gt;_Height.png, &lt;prefixo&gt;_Normal.png, ... *Dica:* Vazio ou 'Texture' usa o nome do arquivo de entrada. *Afeta:* files. |

## Input

4 parâmetros

| Parâmetro | Padrão | Faixa típica / opções | Descrição |
| --- | --- | --- | --- |
| `input_kind` | `"height"` | `height`, `photo`, `normal`, `procedural` | O que é a entrada: um heightmap, uma foto/albedo (a altura é estimada) ou um normal map em tangent space (a altura é integrada). *Dica:* Tons de cinza com claro = alto é heightmap; roxo/azul é normal map; o resto é foto. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed. |
| `input_channel` | `"luma"` | `luma`, `average`, `r`, `g`, `b`, `a` | Como uma entrada colorida vira um canal só (entradas height e photo). *Dica:* luma serve para quase tudo; use r/g/b/a se a altura estiver num canal específico. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed. |
| `input_normal_convention` | `"opengl"` | `opengl`, `directx` | Convenção do verde de um normal map de entrada. *Dica:* Normal map do Unreal ou do Substance (DirectX)? Escolha directx. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed. |
| `albedo_enabled` | `false` |  | Também grava a entrada colorida (já repetível) como &lt;prefixo&gt;_Albedo.png. *Dica:* Útil com foto + Tornar repetível: o albedo sai com a mesma emenda dos outros mapas. *Afeta:* albedo. |

## Procedural

18 parâmetros

| Parâmetro | Padrão | Faixa típica / opções | Descrição |
| --- | --- | --- | --- |
| `proc_generator` | `"bubbles"` | `bubbles`, `ropes`, `billows` | Gerador da altura procedural (pbrgen/procedural/): bolhas ou células empacotadas, cordas / cristas orientadas, ou ondulações suaves em várias escalas. *Dica:* Espuma: bubbles; correnteza: ropes; nuvem ou espuma grossa: billows. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed. |
| `proc_seed` | `1` | 0 .. 9999 | Semente: a mesma semente dá a mesma altura em qualquer tamanho. *Dica:* Não gostou do arranjo? Sorteie outra semente. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed. |
| `proc_layers` | `""` |  | Mistura de geradores no lugar do proc_generator: itens 'gerador:modo:peso' separados por vírgula, modo add / max / multiply, ex.: 'billows:add:1, bubbles:max:0.7'. A camada i usa a semente proc_seed + i. Vazio = só o proc_generator. *Dica:* max põe bolhas por cima das ondulações; multiply recorta uma camada com a outra. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed. |
| `proc_bubble_min_radius` | `6.0` | 1.0 .. 64.0 | Raio da menor bolha (px). *Dica:* Bolhas pequenas enchem os vãos entre as grandes. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed. |
| `proc_bubble_max_radius` | `36.0` | 2.0 .. 128.0 | Raio da maior bolha (px). Os raios entre os dois seguem a densidade cúbica inversa da espuma (muitas pequenas, poucas grandes), colocadas das maiores para as menores. *Dica:* A razão máx./mín. dá a variedade: 6 a 36 parece espuma. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed. |
| `proc_bubble_coverage` | `0.8` | 0.1 .. 1.0 | Fração da área coberta pelas bolhas (0 a 1); o lançamento para aí ou quando nenhuma candidata cabe mais. *Dica:* Menos de 0,6 deixa água aparecendo entre as bolhas. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed. |
| `proc_bubble_overlap` | `0.3` | 0.0 .. 0.9 | Quanto duas bolhas podem se apertar, como fração do raio da menor (0 = só encostam). *Dica:* 0,3 é a espuma do AWP: as frestas viram vincos estreitos. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed. |
| `proc_bubble_profile` | `"hemisphere"` | `hemisphere`, `dome`, `flat` | Perfil de uma bolha: hemisphere (calota esférica), dome (parábola mais suave) ou flat (platô: células, pedras). *Dica:* flat com overlap baixo dá calçamento de pedras. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed. |
| `proc_rope_direction` | `0.0` | -180.0 .. 180.0 | Direção em que as cordas correm, graus anti-horários a partir de +x (v para cima). *Dica:* Alinhe com a correnteza do rio. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed. |
| `proc_rope_jitter` | `0.0` | 0.0 .. 90.0 | Quanto a direção varia pelo tile, em graus (0 = reto). *Dica:* De 10 a 25 deixa o fluxo natural. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed. |
| `proc_rope_wavelength` | `48.0` | 4.0 .. 256.0 | Distância entre cordas vizinhas (px). *Dica:* É o espaçamento visível entre as cristas. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed. |
| `proc_rope_length` | `192.0` | 8.0 .. 1024.0 | Quanto uma corda corre antes de se partir (px). *Dica:* Comprida = listras; curta = pedaços alongados. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed. |
| `proc_rope_sharpness` | `0.5` | 0.0 .. 1.0 | 0 = ondas suaves, 1 = cristas afiadas com vales redondos. *Dica:* Dunas e espuma esticada: de 0,4 a 0,7. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed. |
| `proc_billow_scale` | `256.0` | 16.0 .. 1024.0 | Tamanho das maiores ondulações (px). *Dica:* Perto de 1/4 do tile dá massas grandes. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed. |
| `proc_billow_octaves` | `5` | 1 .. 8 | Número de escalas, cada uma lacunarity vezes mais fina. *Dica:* Mais oitavas = mais detalhe miúdo. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed. |
| `proc_billow_persistence` | `0.5` | 0.1 .. 0.9 | Amplitude de cada escala mais fina em relação à anterior. *Dica:* 0,5 é o clássico; suba para mais textura. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed. |
| `proc_billow_lacunarity` | `2.0` | 1.5 .. 3.0 | Passo de frequência entre escalas (valores não inteiros também repetem). *Dica:* 2 é o clássico; 1,8 a 2,2 evita repetição visível entre escalas. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed. |
| `proc_billow_softness` | `0.5` | 0.0 .. 4.0 | Moldagem tanh da soma: maior = massas de algodão, menor = vincado. *Dica:* Espuma grossa: de 0,4 a 1; acima disso os topos viram platôs. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed. |

## Seam

6 parâmetros

| Parâmetro | Padrão | Faixa típica / opções | Descrição |
| --- | --- | --- | --- |
| `seam_mode` | `"none"` | `none`, `offset_blend`, `histogram_preserving`, `periodic`, `periodic_blend`, `mirror` | Como uma entrada que não repete passa a repetir. none supõe que ela já repete. periodic (Moisan) para fotos: não duplica nada, e a estimativa da altura suaviza a quebra da inclinação. periodic_blend para heightmaps: Moisan mais uma mistura estreita só do detalhe fino. offset_blend esconde qualquer emenda, mas duplica conteúdo (aglomerados fantasmas). *Dica:* Se a imagem já repete (como o heightmap da espuma do AWP), deixe none: o offset_blend cria aglomerados fantasmas. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed, albedo. |
| `seam_target` | `"source"` | `source`, `height` | Aplica na imagem de origem antes de estimar a altura, ou só na altura estimada (a cor fica como está). *Dica:* source é o normal; height preserva a cor original quando o albedo não importa. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed, albedo. |
| `seam_blend_width` | `0.25` | 0.0 .. 0.5 | Largura da faixa nas bordas onde a cópia deslocada assume, como fração do tamanho (0 a 0,5). 0 = sem efeito. *Dica:* De 0,2 a 0,3 esconde bem a emenda; mais largo mistura mais e borra os detalhes. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed, albedo. |
| `seam_mask_softness` | `1.0` | 0.0 .. 1.0 | Quanto da faixa é uma rampa suave (0 a 1). 0 = troca seca. *Dica:* Deixe em 1 para altura; abaixe só se aparecer duplicação na faixa. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed, albedo. |
| `seam_detail_sigma` | `4.0` | 0.5 .. 32.0 | periodic_blend: o detalhe mais fino que este sigma gaussiano (px) é misturado nas bordas; as formas maiores ficam com a parte periódica de Moisan, sem mistura. *Dica:* 4 serve para quase tudo; suba se a emenda ainda aparecer no normal. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed, albedo. |
| `seam_detail_width` | `0.05` | 0.0 .. 0.25 | periodic_blend: largura da faixa das bordas onde o detalhe é misturado, como fração do tamanho (0 a 0,5). Estreita = pouco detalhe duplicado. *Dica:* De 0,03 a 0,08. Mais larga esconde mais e duplica mais. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed, albedo. |

## Photo

12 parâmetros

| Parâmetro | Padrão | Faixa típica / opções | Descrição |
| --- | --- | --- | --- |
| `photo_flatten_mode` | `"blur"` | `blur`, `plane`, `poly2` | Achatamento da luz da foto. blur: só a remoção de luz em log (photo_delight_sigma). plane / poly2: antes divide um plano ou uma quádrica ajustados ao log da luminância (um degradê de luz atravessando a foto), antes da emenda, e depois remove a luz. *Dica:* Foto mais clara de um lado? Use plane; com o centro mais claro (vinheta), poly2. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed. |
| `photo_delight_sigma` | `128.0` | 0.0 .. 512.0 | Remove a iluminação maior que este sigma (px), por razão. 0 = desligado. *Dica:* Foto com sombra grande ou vinheta? Diminua para 64. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed. |
| `photo_local_contrast_sigma` | `32.0` | 2.0 .. 256.0 | Vizinhança (px) da normalização de contraste local. *Dica:* Perto do tamanho das formas que devem ficar com o mesmo contraste. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed. |
| `photo_local_contrast` | `0.0` | 0.0 .. 1.0 | Quanto de normalização de contraste local (0 a 1). Iguala regiões lisas e regiões cheias de detalhe. *Dica:* De 0,3 a 0,5 quando um lado da foto é muito mais escuro. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed. |
| `photo_octaves` | `6` | 1 .. 10 | Número de bandas de diferença de gaussianas; o sigma dobra a cada banda. *Dica:* 6 cobre de 1 a 64 px; aumente para fotos 4K com formas grandes. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed. |
| `photo_base_sigma` | `1.0` | 0.5 .. 8.0 | Sigma (px) da divisão da banda mais fina. *Dica:* Aumente se o ruído do sensor virar relevo. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed. |
| `photo_weight_micro` | `0.25` | 0.0 .. 2.0 | Peso das bandas até 1 px: grão, ruído do sensor. *Dica:* Abaixe para tirar o chiado; 0 deixa a superfície limpa. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed. |
| `photo_weight_fine` | `0.6` | 0.0 .. 2.0 | Peso das bandas de 1 a 4 px: poros pequenos, grãos de areia. *Dica:* Suba para areia e concreto; abaixe para pedras lisas. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed. |
| `photo_weight_medium` | `1.0` | 0.0 .. 2.0 | Peso das bandas de 4 a 16 px: pedriscos, rachaduras, calombos. *Dica:* É a banda que mais dá a cara do material: comece por ela. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed. |
| `photo_weight_large` | `0.6` | 0.0 .. 2.0 | Peso das bandas acima de 16 px e do resíduo: a forma geral. *Dica:* Suba para pedras grandes; abaixe se a luz da foto virar relevo. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed. |
| `photo_crevice_strength` | `0.0` | 0.0 .. 3.0 | Afunda, como rachaduras, os traços escuros e estreitos (0 = desligado; de 0,5 a 2). *Dica:* Ótimo para rejunte, rachaduras e frestas entre pedras. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed. |
| `photo_crevice_radius` | `3.0` | 1.0 .. 12.0 | Meia largura (px) do que conta como estreito ao destacar rachaduras. *Dica:* Perto da largura das rachaduras na foto. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed. |

## Physical

2 parâmetros

| Parâmetro | Padrão | Faixa típica / opções | Descrição |
| --- | --- | --- | --- |
| `tile_size_m` | `0.0` | 0.0 .. 20.0 | Tamanho real de um tile em metros. Junto com height_range_m, o normal e a inclinação ficam físicos (o normal_strength é calculado e ignorado). 0 = desligado. *Dica:* Um piso de pedra de 2 m: 2. Mude o tamanho e o relevo continua com a mesma altura real. *Afeta:* normal, slope. |
| `height_range_m` | `0.0` | 0.0 .. 1.0 | Diferença de altura em metros entre o branco e o preto da altura. Usado com tile_size_m. 0 = desligado. *Dica:* Rocha: de 0,02 a 0,1; espuma: de 0,01 a 0,05. *Afeta:* normal, slope. |

## Height

15 parâmetros

| Parâmetro | Padrão | Faixa típica / opções | Descrição |
| --- | --- | --- | --- |
| `height_invert` | `false` |  | Escuro é alto (ex.: furos ou frestas numa superfície clara). *Dica:* Use se o relevo sair ao contrário (buracos viram morros). *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed. |
| `height_highpass` | `0.0` | 0.0 .. 512.0 | Remove formas maiores que este sigma gaussiano (px), como a luz irregular de uma foto. 0 = desligado. *Dica:* De 64 a 128 achata uma rampa ou degradê que não deveria ser relevo. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed. |
| `height_blur` | `0.0` | 0.0 .. 16.0 | Sigma (px) do desfoque gaussiano que suaviza a altura. 0 = desligado. *Dica:* De 0,5 a 1,5 tira serrilhado e ruído sem perder a forma. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed. |
| `height_dequantize_blur` | `0.0` | 0.0 .. 4.0 | Sigma (px) de um desfoque gaussiano aplicado à altura bruta, antes da cadeia da altura, para esconder os degraus de uma fonte de 8 bits no normal e nas inclinações. 0 = desligado. *Dica:* Altura de 8 bits fazendo curvas de nível no normal? Comece com o valor que o aviso sugere (perto de 1); o ideal é uma fonte de 16 bits. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed. |
| `height_bandpass_low_sigma` | `0.0` | 0.0 .. 128.0 | Corte espectral seco dos comprimentos de onda maiores que 2 pi sigma (px): tira redemoinhos e manchas de baixa frequência e mantém todo o resto, ao contrário do height_highpass, que é suave. 0 = desligado. *Dica:* Redemoinhos ou manchas grandes viraram relevo? De 16 a 48 (corta formas acima de 100 a 300 px). *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed. |
| `height_normalize` | `"percentile"` | `percentile`, `tanh`, `equalize`, `none` | Mapeamento do intervalo: esticar por percentil, tanh (corte suave em média ± height_soft_k desvios, sem platôs), equalizar o histograma ou nenhum. *Dica:* none mantém a altura original byte a byte (com levels, contrast e gamma neutros). *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed. |
| `height_soft_k` | `1.8` | 0.5 .. 5.0 | height_normalize = tanh: os z-scores passam por tanh(z / k) e depois são esticados para 0 a 1. k menor achata mais os extremos; de 1,5 a 2,5. *Dica:* 1,8 é a receita da espuma do AWP (tanh de 0,55 z). *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed. |
| `height_low_percentile` | `0.5` | 0.0 .. 20.0 | Percentil que vira 0 quando height_normalize = percentile. *Dica:* Suba se poucos pixels muito escuros achatam o resto. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed. |
| `height_high_percentile` | `99.5` | 80.0 .. 100.0 | Percentil que vira 1 quando height_normalize = percentile. *Dica:* Abaixe se poucos pixels muito claros achatam o resto. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed. |
| `height_levels_low` | `0.0` | 0.0 .. 1.0 | Ponto preto de entrada (levels), depois da normalização. *Dica:* Suba para afundar os vales e aplainar o fundo. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed. |
| `height_levels_high` | `1.0` | 0.0 .. 1.0 | Ponto branco de entrada (levels), depois da normalização. *Dica:* Abaixe para achatar os picos num platô. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed. |
| `height_contrast` | `1.0` | 0.1 .. 4.0 | Contraste em torno de 0,5. 1 = sem mudança. *Dica:* Acima de 1 deixa o relevo mais marcado; abaixo, mais suave. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed. |
| `height_gamma` | `1.0` | 0.2 .. 4.0 | Gama (altura ** gama). Acima de 1 afina os picos e alarga os vales. *Dica:* 1,5 dá calombos arredondados; 0,7 dá platôs com frestas finas. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed. |
| `height_bits` | `16` | `8`, `16` | Profundidade de bits da altura gravada. 8 bits criam degraus em rampas suaves. *Dica:* Mantenha 16 para displacement e parallax. *Afeta:* height. |
| `height_format` | `"png"` | `png`, `exr_float`, `exr_half` | Formato do arquivo da altura (standalone): png (height_bits), exr_float (OpenEXR float de 32 bits, ZIP) ou exr_half (float de 16 bits). O Godot importa PNG de 16 bits como 8 bits; EXR, com precisão total. *Dica:* Altura para o Godot ou para deslocamento forte: exr_float. *Afeta:* height, files. |

## Normal

5 parâmetros

| Parâmetro | Padrão | Faixa típica / opções | Descrição |
| --- | --- | --- | --- |
| `normal_enabled` | `true` |  | Grava o normal map. *Dica:* Quase sempre ligado. *Afeta:* normal. |
| `normal_strength` | `4.0` | 0.0 .. 40.0 | Multiplicador da inclinação (unidades de altura por pixel em reference_size). *Dica:* De 4 a 8 para a maioria; espuma e areia ficam bem perto de 6. *Afeta:* normal. |
| `normal_convention` | `"opengl"` | `opengl`, `directx` | opengl: verde para cima (Unity, Blender). directx: verde para baixo (Unreal). *Dica:* O Unity usa OpenGL. Errar aqui inverte a luz no relevo. *Afeta:* normal. |
| `normal_method` | `"sobel"` | `sobel`, `central` | Filtro de gradiente: sobel (mais suave) ou diferenças centrais (mais nítido). *Dica:* central para detalhe fino e nítido; sobel esconde ruído. *Afeta:* normal. |
| `normal_suffix_convention` | `false` |  | Nomeia o arquivo do normal pela convenção: &lt;prefixo&gt;_Normal_GL.png ou &lt;prefixo&gt;_Normal_DX.png (exportação standalone). *Dica:* Ligue quando a mesma pasta vai para engines diferentes: o nome diz qual verde é. *Afeta:* files. |

## AO

4 parâmetros

| Parâmetro | Padrão | Faixa típica / opções | Descrição |
| --- | --- | --- | --- |
| `ao_enabled` | `true` |  | Grava o mapa de AO (oclusão de ambiente). *Dica:* Deixe ligado para o canal G da mask map. *Afeta:* ao, packed. |
| `ao_radii` | `[2.0, 6.0, 16.0]` |  | Sigmas gaussianos (px) das vizinhanças comparadas com cada pixel. *Dica:* Raios maiores escurecem vales largos; menores, só as frestas. *Afeta:* ao, packed. |
| `ao_strength` | `3.0` | 0.0 .. 10.0 | Quanto escurece uma dada profundidade abaixo da vizinhança. *Dica:* De 2 a 4; acima disso o AO parece sujeira. *Afeta:* ao, packed. |
| `ao_power` | `1.0` | 0.2 .. 4.0 | Gama aplicada ao AO. Acima de 1 escurece. *Dica:* Ajuste fino depois do ao_strength. *Afeta:* ao, packed. |

## Curvature

3 parâmetros

| Parâmetro | Padrão | Faixa típica / opções | Descrição |
| --- | --- | --- | --- |
| `curvature_enabled` | `true` |  | Grava o mapa de curvatura (0,5 plano, claro convexo, escuro côncavo). *Dica:* Bom para desgaste nas quinas num shader. *Afeta:* curvature, roughness, smoothness, packed. |
| `curvature_radii` | `[1.0, 4.0]` |  | Escalas (px) somadas: pequena = quinas finas, grande = formas largas. *Dica:* Duas escalas, uma fina e uma média, funcionam bem. *Afeta:* curvature, roughness, smoothness, packed. |
| `curvature_strength` | `8.0` | 0.0 .. 40.0 | Contraste da curvatura em torno de 0,5. *Dica:* Suba até as quinas ficarem quase brancas. *Afeta:* curvature, roughness, smoothness, packed. |

## Cavity

3 parâmetros

| Parâmetro | Padrão | Faixa típica / opções | Descrição |
| --- | --- | --- | --- |
| `cavity_enabled` | `true` |  | Grava o mapa de cavidade (branco, escuro só nas frestas). *Dica:* Mais nítido que o AO: bom para sujeira nas frestas. *Afeta:* cavity, roughness, smoothness, packed. |
| `cavity_radius` | `1.0` | 0.5 .. 16.0 | Escala (px) das frestas. *Dica:* Perto da largura das frestas. *Afeta:* cavity, roughness, smoothness, packed. |
| `cavity_strength` | `8.0` | 0.0 .. 60.0 | Quanto as frestas escurecem. *Dica:* De 8 a 16 na maioria dos materiais. *Afeta:* cavity, roughness, smoothness, packed. |

## Roughness

8 parâmetros

| Parâmetro | Padrão | Faixa típica / opções | Descrição |
| --- | --- | --- | --- |
| `roughness_enabled` | `true` |  | Grava o mapa de roughness. *Dica:* Deixe ligado para o canal A (smoothness) da mask map. *Afeta:* roughness, smoothness, packed. |
| `roughness_min` | `0.35` | 0.0 .. 1.0 | Roughness das áreas mais lisas (convexas, altas, abertas). *Dica:* Mais baixo = topos brilhantes, como pedra polida. *Afeta:* roughness, smoothness, packed. |
| `roughness_max` | `0.85` | 0.0 .. 1.0 | Roughness das áreas mais ásperas (frestas). *Dica:* Perto de 1 para frestas totalmente foscas. *Afeta:* roughness, smoothness, packed. |
| `roughness_cavity_weight` | `1.0` | 0.0 .. 2.0 | Peso de 1 - cavidade (frestas mais ásperas). *Dica:* O termo mais útil: as frestas ficam foscas. *Afeta:* roughness, smoothness, packed. |
| `roughness_curvature_weight` | `0.5` | 0.0 .. 2.0 | Peso de 1 - curvatura (quinas convexas mais lisas). *Dica:* Imita quinas polidas pelo uso. *Afeta:* roughness, smoothness, packed. |
| `roughness_height_weight` | `0.0` | 0.0 .. 2.0 | Peso de 1 - altura (áreas baixas mais ásperas). *Dica:* Bom para poeira acumulada nos vales. *Afeta:* roughness, smoothness, packed. |
| `roughness_contrast` | `1.0` | 0.1 .. 4.0 | Contraste do termo combinado antes de mapear para [min, max]. *Dica:* Suba para separar mais o brilhante do fosco. *Afeta:* roughness, smoothness, packed. |
| `smoothness_enabled` | `false` |  | Também grava smoothness = 1 - roughness (convenção do Unity). *Dica:* Para shaders que pedem smoothness em vez de roughness. *Afeta:* smoothness. |

## Tone

4 parâmetros

| Parâmetro | Padrão | Faixa típica / opções | Descrição |
| --- | --- | --- | --- |
| `tone_enabled` | `false` |  | Grava &lt;prefixo&gt;_Tone.png: variação de brilho para o albedo, do sombreado da própria altura mais a variação na escala dos aglomerados e o grão fino da origem (o G do detalhe da espuma do AWP). Linear, de banda limitada: sem manchas grandes. *Dica:* Multiplique o albedo por ele, ou empacote com o AO num BC5 (pack_channels = rg). *Afeta:* tone, packed. |
| `tone_height_weight` | `0.55` | 0.0 .. 1.0 | Peso do detalhe da altura (altura menos um desfoque de 40 px) no tom. *Dica:* É o que faz cada aglomerado ter o próprio sombreado. *Afeta:* tone, packed. |
| `tone_band_weight` | `0.3` | 0.0 .. 1.0 | Peso da variação da origem na escala dos aglomerados (luminância menos um desfoque de 24 px). *Dica:* Suba para a cor seguir mais a foto. *Afeta:* tone, packed. |
| `tone_grain_weight` | `0.15` | 0.0 .. 1.0 | Peso do grão fino da origem (luminância menos um desfoque de 2 px). *Dica:* Grão de bolhas ou de areia; abaixe se virar chiado. *Afeta:* tone, packed. |

## Slope

3 parâmetros

| Parâmetro | Padrão | Faixa típica / opções | Descrição |
| --- | --- | --- | --- |
| `slope_enabled` | `false` |  | Grava &lt;prefixo&gt;_Slope.png: a inclinação dH/dx (R) e dH/dv (G, v para cima), com sinal, 16 bits, codificada 0,5 + 0,5 * inclinação / slope_scale. O shader lê isto em vez de derivar na tela uma altura filtrada. Unidade: altura por tile, ou metro por metro com a escala física. *Dica:* A lição da espuma: derivadas de tela de uma altura bilinear desenham facetas e degraus. *Afeta:* slope. |
| `slope_scale` | `0.0` | 0.0 .. 200.0 | Inclinação que vira 0 / 1 no mapa. 0 = automático (a maior inclinação, arredondada para cima); o valor usado vai no manifesto. *Dica:* Fixe um valor quando vários tiles precisam da mesma escala no shader. *Afeta:* slope. |
| `slope_pack_height` | `false` |  | Também grava &lt;prefixo&gt;_SlopeHeight.png, RGBA de 16 bits: R e G inclinação, B e A altura. *Dica:* Uma textura RGBA64 com tudo que o shader precisa para o relevo. *Afeta:* slope. |

## Mask

3 parâmetros

| Parâmetro | Padrão | Faixa típica / opções | Descrição |
| --- | --- | --- | --- |
| `mask_enabled` | `false` |  | Grava uma máscara de limiar das partes mais altas da altura. *Dica:* Útil para musgo, neve ou água nas partes altas ou baixas. *Afeta:* mask. |
| `mask_coverage` | `0.5` | 0.0 .. 1.0 | Fração da área que fica branca. *Dica:* 0,3 cobre só os topos. *Afeta:* mask. |
| `mask_softness` | `0.02` | 0.001 .. 0.2 | Largura do anti-aliasing, em unidades de altura. *Dica:* De 0,02 a 0,05 evita serrilhado. *Afeta:* mask. |

## Pack

8 parâmetros

| Parâmetro | Padrão | Faixa típica / opções | Descrição |
| --- | --- | --- | --- |
| `metallic` | `0.0` | 0.0 .. 1.0 | Valor constante de metallic, disponível no empacotamento como 'metallic'. *Dica:* 0 para materiais não metálicos (pedra, espuma, areia). *Afeta:* packed. |
| `pack_enabled` | `true` |  | Grava uma textura RGBA empacotada. *Dica:* O padrão é a mask map do URP/HDRP (metallic, AO, detail, smoothness). *Afeta:* packed. |
| `pack_suffix` | `"MaskMap"` |  | Sufixo do arquivo da textura empacotada. *Dica:* MaskMap é o nome que o Unity usa. *Afeta:* packed. |
| `pack_channels` | `"rgba"` | `rgba`, `rg` | rgba: quatro canais. rg: só R e G (B gravado como 0, sem alfa), para uma textura BC5 de dois canais, por exemplo pack_r = ao, pack_g = tone. *Dica:* BC5 guarda dois canais com mais qualidade que o BC7 guarda quatro. *Afeta:* packed. |
| `pack_r` | `"metallic"` |  | Fonte do R: nome de um mapa, 'normal.x', uma constante como '0.5' ou '1-&lt;mapa&gt;'. *Dica:* Mask map do Unity: metallic. *Afeta:* packed. |
| `pack_g` | `"ao"` |  | Fonte do G. *Dica:* Mask map do Unity: ao. *Afeta:* packed. |
| `pack_b` | `"1"` |  | Fonte do B (detail mask numa mask map do Unity). *Dica:* 1 = detalhe em toda parte. *Afeta:* packed. |
| `pack_a` | `"1-roughness"` |  | Fonte do A (smoothness numa mask map do Unity). *Dica:* 1-roughness = smoothness do Unity. *Afeta:* packed. |

## Export

1 parâmetros

| Parâmetro | Padrão | Faixa típica / opções | Descrição |
| --- | --- | --- | --- |
| `export_profile` | `"standalone"` | `standalone`, `unity_urp`, `unity_hdrp`, `unreal`, `godot` | Arquivos a gravar (pbrgen/profiles.py): standalone = os mapas soltos escolhidos aqui; unity_urp, unity_hdrp, unreal, godot = o conjunto de material daquela engine, com o empacotamento de canais, a convenção do normal, a altura de 16 bits, um manifesto e notas de importação. *Dica:* Vai direto para uma engine? Escolha-a: os nomes, canais e o verde do normal saem certos e o &lt;prefixo&gt;_IMPORT_NOTES.md diz como importar. *Afeta:* files. |

## Texture pack

8 parâmetros

| Parâmetro | Padrão | Faixa típica / opções | Descrição |
| --- | --- | --- | --- |
| `texpack_enabled` | `false` |  | Também grava &lt;prefixo&gt;.pbrpack: um arquivo só (um zip com o manifesto, os mapas PNG e um descritor pequeno) que o AskrGarden importa num node PBR Material de uma vez. *Dica:* Ligue quando a textura vai para uma árvore, arbusto ou chão do AskrGarden: lá é só 'Importar pacote de texturas'. *Afeta:* files. |
| `texpack_kind` | `"generic"` | `generic`, `bark`, `leaf`, `ground` | Para que serve o conjunto. Só escolhe os padrões de material que o importador aplica: casca (bark) e chão (ground) opacos e de uma face; folha (leaf) recortada (mask, corte 0,5) e de duas faces; generic não define nada. *Dica:* Casca de árvore: bark. Folhas com fundo transparente: leaf. *Afeta:* files. |
| `texpack_name` | `""` |  | Nome do material e da pasta onde o pacote é aberto (letras, dígitos, '.', '_', '-'). Vazio = o prefixo dos arquivos. *Dica:* Deixe vazio, a não ser que o material deva ter outro nome que os arquivos. *Afeta:* files. |
| `texpack_alpha_mode` | `"auto"` | `auto`, `opaque`, `mask` | Alfa do material: opaque (opaco), mask (recortado pelo alfa do albedo) ou auto (o que o tipo do pacote diz). *Dica:* auto serve quase sempre; force mask numa folha marcada como generic. *Afeta:* files. |
| `texpack_alpha_cutoff` | `0.5` | 0.0 .. 1.0 | Alfa abaixo deste valor é recortado quando o modo de alfa é mask (0..1). *Dica:* 0,5 é o usual; baixe para folhas finas que somem de longe. *Afeta:* files. |
| `texpack_double_sided` | `"auto"` | `auto`, `on`, `off` | Renderiza as duas faces: on (sim), off (não) ou auto (o que o tipo do pacote diz). *Dica:* Folhas e panos: on. Casca e chão: off. *Afeta:* files. |
| `texpack_atlas` | `""` |  | Regiões do atlas de folhas: retângulos 'u0, v0, u1, v1' dentro de 0..1 separados por ';' (v para baixo como no glTF, a base da folha em v1), por exemplo '0,0,0.5,1; 0.5,0,1,1'. Vazio = a textura inteira é uma folha. *Dica:* Só para texturas com várias folhas lado a lado. *Afeta:* files. |
| `texpack_translucency` | `0.0` | 0.0 .. 1.0 | Quanto de luz atravessa o material (folhas), 0..1. 0 = não é gravado. *Dica:* De 0,3 a 0,6 dá o brilho de folha contra o sol. *Afeta:* files. |
