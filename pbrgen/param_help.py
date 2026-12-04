"""Rich help per parameter, for the web UI and `pbrgen params --lang`.

HELP[key] = (help_pt, tip_pt, tip_en). help_en is the field's doc in params.py, so the English text has one home.
Every parameter must have an entry: tests/test_macros.py checks it. params.describe() merges this in, so
/api/params and `pbrgen params` read the same text.
"""

HELP = {
    "reference_size": ("Largura (px) em que os parâmetros em pixels e a força do normal são definidos. 0 desliga a "
                       "escala (parâmetros em pixels brutos).",
                       "Deixe em 1024: o mesmo preset dá o mesmo visual em 512, 1024 ou 4096.",
                       "Leave at 1024: one preset then looks the same at 512, 1024 or 4096."),
    "resize": ("Recorta o centro num quadrado e redimensiona para este tamanho antes de processar. 0 mantém o "
               "tamanho da entrada.",
               "Use 1024 ou 2048 para fotos enormes: fica muito mais rápido.",
               "Use 1024 or 2048 for huge photos: much faster."),
    "output_prefix": ("Prefixo dos arquivos: <prefixo>_Height.png, <prefixo>_Normal.png, ...",
                      "Vazio ou 'Texture' usa o nome do arquivo de entrada.",
                      "Empty or 'Texture' uses the input file name."),
    "input_kind": ("O que é a entrada: um heightmap, uma foto/albedo (a altura é estimada) ou um normal map em "
                   "tangent space (a altura é integrada).",
                   "Tons de cinza com claro = alto é heightmap; roxo/azul é normal map; o resto é foto.",
                   "Grey with light = high is a height map; purple/blue is a normal map; anything else is a photo."),
    "input_channel": ("Como uma entrada colorida vira um canal só (entradas height e photo).",
                      "luma serve para quase tudo; use r/g/b/a se a altura estiver num canal específico.",
                      "luma suits almost everything; use r/g/b/a when the height sits in one channel."),
    "input_normal_convention": ("Convenção do verde de um normal map de entrada.",
                                "Normal map do Unreal ou do Substance (DirectX)? Escolha directx.",
                                "A normal map from Unreal or Substance (DirectX)? Pick directx."),
    "albedo_enabled": ("Também grava a entrada colorida (já repetível) como <prefixo>_Albedo.png.",
                       "Útil com foto + Tornar repetível: o albedo sai com a mesma emenda dos outros mapas.",
                       "Useful with a photo + seamless: the albedo gets the same seam fix as the other maps."),
    "proc_generator": ("Gerador da altura procedural (pbrgen/procedural/): bolhas ou células empacotadas, cordas / "
                       "cristas orientadas, ou ondulações suaves em várias escalas.",
                       "Espuma: bubbles; correnteza: ropes; nuvem ou espuma grossa: billows.",
                       "Foam: bubbles; current: ropes; cloud or thick foam: billows."),
    "proc_seed": ("Semente: a mesma semente dá a mesma altura em qualquer tamanho.",
                  "Não gostou do arranjo? Sorteie outra semente.", "Don't like the layout? Roll another seed."),
    "proc_layers": ("Mistura de geradores no lugar do proc_generator: itens 'gerador:modo:peso' separados por "
                    "vírgula, modo add / max / multiply, ex.: 'billows:add:1, bubbles:max:0.7'. A camada i usa a "
                    "semente proc_seed + i. Vazio = só o proc_generator.",
                    "max põe bolhas por cima das ondulações; multiply recorta uma camada com a outra.",
                    "max puts bubbles on top of the billows; multiply cuts one layer with the other."),
    "proc_bubble_min_radius": ("Raio da menor bolha (px).", "Bolhas pequenas enchem os vãos entre as grandes.",
                               "Small bubbles fill the gaps between the large ones."),
    "proc_bubble_max_radius": ("Raio da maior bolha (px). Os raios entre os dois seguem a densidade cúbica inversa "
                               "da espuma (muitas pequenas, poucas grandes), colocadas das maiores para as menores.",
                               "A razão máx./mín. dá a variedade: 6 a 36 parece espuma.",
                               "The max/min ratio gives the variety: 6 to 36 looks like foam."),
    "proc_bubble_coverage": ("Fração da área coberta pelas bolhas (0 a 1); o lançamento para aí ou quando nenhuma "
                             "candidata cabe mais.",
                             "Menos de 0,6 deixa água aparecendo entre as bolhas.",
                             "Below 0.6 leaves water showing between the bubbles."),
    "proc_bubble_overlap": ("Quanto duas bolhas podem se apertar, como fração do raio da menor (0 = só encostam).",
                            "0,3 é a espuma do AWP: as frestas viram vincos estreitos.",
                            "0.3 is the AWP foam: the gaps become narrow creases."),
    "proc_bubble_profile": ("Perfil de uma bolha: hemisphere (calota esférica), dome (parábola mais suave) ou flat "
                            "(platô: células, pedras).",
                            "flat com overlap baixo dá calçamento de pedras.", "flat with low overlap gives cobbles."),
    "proc_rope_direction": ("Direção em que as cordas correm, graus anti-horários a partir de +x (v para cima).",
                            "Alinhe com a correnteza do rio.", "Line it up with the river current."),
    "proc_rope_jitter": ("Quanto a direção varia pelo tile, em graus (0 = reto).",
                         "De 10 a 25 deixa o fluxo natural.", "10 to 25 makes the flow look natural."),
    "proc_rope_wavelength": ("Distância entre cordas vizinhas (px).", "É o espaçamento visível entre as cristas.",
                             "It is the visible spacing between the crests."),
    "proc_rope_length": ("Quanto uma corda corre antes de se partir (px).",
                         "Comprida = listras; curta = pedaços alongados.", "Long = stripes; short = elongated pieces."),
    "proc_rope_sharpness": ("0 = ondas suaves, 1 = cristas afiadas com vales redondos.",
                            "Dunas e espuma esticada: de 0,4 a 0,7.", "Dunes and stretched foam: 0.4 to 0.7."),
    "proc_billow_scale": ("Tamanho das maiores ondulações (px).", "Perto de 1/4 do tile dá massas grandes.",
                          "About a quarter of the tile gives large masses."),
    "proc_billow_octaves": ("Número de escalas, cada uma lacunarity vezes mais fina.",
                            "Mais oitavas = mais detalhe miúdo.", "More octaves = more fine detail."),
    "proc_billow_persistence": ("Amplitude de cada escala mais fina em relação à anterior.",
                                "0,5 é o clássico; suba para mais textura.",
                                "0.5 is the classic; raise it for more texture."),
    "proc_billow_lacunarity": ("Passo de frequência entre escalas (valores não inteiros também repetem).",
                               "2 é o clássico; 1,8 a 2,2 evita repetição visível entre escalas.",
                               "2 is the classic; 1.8 to 2.2 avoids visible repetition between scales."),
    "proc_billow_softness": ("Moldagem tanh da soma: maior = massas de algodão, menor = vincado.",
                             "Espuma grossa: de 0,4 a 1; acima disso os topos viram platôs.",
                             "Thick foam: 0.4 to 1; above that the tops turn into plateaus."),
    "seam_mode": ("Como uma entrada que não repete passa a repetir. none supõe que ela já repete. periodic "
                  "(Moisan) para fotos: não duplica nada, e a estimativa da altura suaviza a quebra da inclinação. "
                  "periodic_blend para heightmaps: Moisan mais uma mistura estreita só do detalhe fino. offset_blend "
                  "esconde qualquer emenda, mas duplica conteúdo (aglomerados fantasmas).",
                  "Se a imagem já repete (como o heightmap da espuma do AWP), deixe none: o offset_blend cria "
                  "aglomerados fantasmas.",
                  "If the image already tiles (like the AWP foam height), keep none: offset_blend adds ghost "
                  "clumps."),
    "seam_target": ("Aplica na imagem de origem antes de estimar a altura, ou só na altura estimada (a cor fica "
                    "como está).",
                    "source é o normal; height preserva a cor original quando o albedo não importa.",
                    "source is the usual choice; height keeps the colour untouched when the albedo does not matter."),
    "seam_blend_width": ("Largura da faixa nas bordas onde a cópia deslocada assume, como fração do tamanho "
                         "(0 a 0,5). 0 = sem efeito.",
                         "De 0,2 a 0,3 esconde bem a emenda; mais largo mistura mais e borra os detalhes.",
                         "0.2 to 0.3 hides the seam well; wider blends more and smears detail."),
    "seam_detail_sigma": ("periodic_blend: o detalhe mais fino que este sigma gaussiano (px) é misturado nas bordas; "
                          "as formas maiores ficam com a parte periódica de Moisan, sem mistura.",
                          "4 serve para quase tudo; suba se a emenda ainda aparecer no normal.",
                          "4 suits almost everything; raise it if the seam still shows in the normal."),
    "seam_detail_width": ("periodic_blend: largura da faixa das bordas onde o detalhe é misturado, como fração do "
                          "tamanho (0 a 0,5). Estreita = pouco detalhe duplicado.",
                          "De 0,03 a 0,08. Mais larga esconde mais e duplica mais.",
                          "0.03 to 0.08. Wider hides more and duplicates more."),
    "seam_mask_softness": ("Quanto da faixa é uma rampa suave (0 a 1). 0 = troca seca.",
                           "Deixe em 1 para altura; abaixe só se aparecer duplicação na faixa.",
                           "Keep 1 for height; lower it only if the band shows doubling."),
    "photo_flatten_mode": ("Achatamento da luz da foto. blur: só a remoção de luz em log (photo_delight_sigma). "
                           "plane / poly2: antes divide um plano ou uma quádrica ajustados ao log da luminância (um "
                           "degradê de luz atravessando a foto), antes da emenda, e depois remove a luz.",
                           "Foto mais clara de um lado? Use plane; com o centro mais claro (vinheta), poly2.",
                           "Photo brighter on one side? Use plane; brighter in the middle (vignette), poly2."),
    "photo_delight_sigma": ("Remove a iluminação maior que este sigma (px), por razão. 0 = desligado.",
                            "Foto com sombra grande ou vinheta? Diminua para 64.",
                            "Photo with a large shadow or vignette? Lower it to 64."),
    "photo_local_contrast_sigma": ("Vizinhança (px) da normalização de contraste local.",
                                   "Perto do tamanho das formas que devem ficar com o mesmo contraste.",
                                   "Close to the size of the shapes that should share one contrast."),
    "photo_local_contrast": ("Quanto de normalização de contraste local (0 a 1). Iguala regiões lisas e regiões "
                             "cheias de detalhe.",
                             "De 0,3 a 0,5 quando um lado da foto é muito mais escuro.",
                             "0.3 to 0.5 when one side of the photo is much darker."),
    "photo_octaves": ("Número de bandas de diferença de gaussianas; o sigma dobra a cada banda.",
                      "6 cobre de 1 a 64 px; aumente para fotos 4K com formas grandes.",
                      "6 covers 1 to 64 px; raise it for 4K photos with large shapes."),
    "photo_base_sigma": ("Sigma (px) da divisão da banda mais fina.",
                         "Aumente se o ruído do sensor virar relevo.",
                         "Raise it if sensor noise turns into relief."),
    "photo_weight_micro": ("Peso das bandas até 1 px: grão, ruído do sensor.",
                           "Abaixe para tirar o chiado; 0 deixa a superfície limpa.",
                           "Lower it to remove hiss; 0 leaves a clean surface."),
    "photo_weight_fine": ("Peso das bandas de 1 a 4 px: poros pequenos, grãos de areia.",
                          "Suba para areia e concreto; abaixe para pedras lisas.",
                          "Raise it for sand and concrete; lower it for smooth stones."),
    "photo_weight_medium": ("Peso das bandas de 4 a 16 px: pedriscos, rachaduras, calombos.",
                            "É a banda que mais dá a cara do material: comece por ela.",
                            "This band gives the material its look: start here."),
    "photo_weight_large": ("Peso das bandas acima de 16 px e do resíduo: a forma geral.",
                           "Suba para pedras grandes; abaixe se a luz da foto virar relevo.",
                           "Raise it for large stones; lower it if the photo's lighting turns into relief."),
    "photo_crevice_strength": ("Afunda, como rachaduras, os traços escuros e estreitos (0 = desligado; de 0,5 a "
                               "2).",
                               "Ótimo para rejunte, rachaduras e frestas entre pedras.",
                               "Great for grout, cracks and gaps between stones."),
    "photo_crevice_radius": ("Meia largura (px) do que conta como estreito ao destacar rachaduras.",
                             "Perto da largura das rachaduras na foto.",
                             "Close to the width of the cracks in the photo."),
    "height_invert": ("Escuro é alto (ex.: furos ou frestas numa superfície clara).",
                      "Use se o relevo sair ao contrário (buracos viram morros).",
                      "Use it when the relief comes out inside out (holes become hills)."),
    "height_highpass": ("Remove formas maiores que este sigma gaussiano (px), como a luz irregular de uma foto. "
                        "0 = desligado.",
                        "De 64 a 128 achata uma rampa ou degradê que não deveria ser relevo.",
                        "64 to 128 flattens a ramp or gradient that should not be relief."),
    "height_blur": ("Sigma (px) do desfoque gaussiano que suaviza a altura. 0 = desligado.",
                    "De 0,5 a 1,5 tira serrilhado e ruído sem perder a forma.",
                    "0.5 to 1.5 removes aliasing and noise and keeps the shape."),
    "height_bandpass_low_sigma": ("Corte espectral seco dos comprimentos de onda maiores que 2 pi sigma (px): "
                                  "tira redemoinhos e manchas de baixa frequência e mantém todo o resto, ao "
                                  "contrário do height_highpass, que é suave. 0 = desligado.",
                                  "Redemoinhos ou manchas grandes viraram relevo? De 16 a 48 (corta formas acima "
                                  "de 100 a 300 px).",
                                  "Swirls or large blotches turned into relief? 16 to 48 (cuts shapes above 100 to "
                                  "300 px)."),
    "height_soft_k": ("height_normalize = tanh: os z-scores passam por tanh(z / k) e depois são esticados para 0 a 1. "
                      "k menor achata mais os extremos; de 1,5 a 2,5.",
                      "1,8 é a receita da espuma do AWP (tanh de 0,55 z).",
                      "1.8 is the AWP foam recipe (tanh of 0.55 z)."),
    "height_normalize": ("Mapeamento do intervalo: esticar por percentil, tanh (corte suave em média ± "
                         "height_soft_k desvios, sem platôs), equalizar o histograma ou nenhum.",
                         "none mantém a altura original byte a byte (com levels, contrast e gamma neutros).",
                         "none keeps the original height byte for byte (with neutral levels, contrast and gamma)."),
    "height_low_percentile": ("Percentil que vira 0 quando height_normalize = percentile.",
                              "Suba se poucos pixels muito escuros achatam o resto.",
                              "Raise it when a few very dark pixels flatten the rest."),
    "height_high_percentile": ("Percentil que vira 1 quando height_normalize = percentile.",
                               "Abaixe se poucos pixels muito claros achatam o resto.",
                               "Lower it when a few very bright pixels flatten the rest."),
    "height_levels_low": ("Ponto preto de entrada (levels), depois da normalização.",
                          "Suba para afundar os vales e aplainar o fundo.",
                          "Raise it to sink the valleys and flatten the floor."),
    "height_levels_high": ("Ponto branco de entrada (levels), depois da normalização.",
                           "Abaixe para achatar os picos num platô.",
                           "Lower it to clip the peaks into a plateau."),
    "height_contrast": ("Contraste em torno de 0,5. 1 = sem mudança.",
                        "Acima de 1 deixa o relevo mais marcado; abaixo, mais suave.",
                        "Above 1 makes the relief bolder; below 1 softer."),
    "height_gamma": ("Gama (altura ** gama). Acima de 1 afina os picos e alarga os vales.",
                     "1,5 dá calombos arredondados; 0,7 dá platôs com frestas finas.",
                     "1.5 gives rounded lumps; 0.7 gives plateaus with thin gaps."),
    "height_dequantize_blur": ("Sigma (px) de um desfoque gaussiano aplicado à altura bruta, antes da cadeia da "
                               "altura, para esconder os degraus de uma fonte de 8 bits no normal e nas inclinações. "
                               "0 = desligado.",
                               "Altura de 8 bits fazendo curvas de nível no normal? Comece com o valor que o aviso "
                               "sugere (perto de 1); o ideal é uma fonte de 16 bits.",
                               "An 8-bit height drawing contour lines in the normal? Start from the value the warning "
                               "suggests (about 1); a 16-bit source is better."),
    "height_bits": ("Profundidade de bits da altura gravada. 8 bits criam degraus em rampas suaves.",
                    "Mantenha 16 para displacement e parallax.",
                    "Keep 16 for displacement and parallax."),
    "height_format": ("Formato do arquivo da altura (standalone): png (height_bits), exr_float (OpenEXR float de 32 "
                      "bits, ZIP) ou exr_half (float de 16 bits). O Godot importa PNG de 16 bits como 8 bits; EXR, "
                      "com precisão total.",
                      "Altura para o Godot ou para deslocamento forte: exr_float.",
                      "A height for Godot or for strong displacement: exr_float."),
    "tile_size_m": ("Tamanho real de um tile em metros. Junto com height_range_m, o normal e a inclinação ficam "
                    "físicos (o normal_strength é calculado e ignorado). 0 = desligado.",
                    "Um piso de pedra de 2 m: 2. Mude o tamanho e o relevo continua com a mesma altura real.",
                    "A 2 m stone floor: 2. Change the size and the relief keeps the same real height."),
    "height_range_m": ("Diferença de altura em metros entre o branco e o preto da altura. Usado com tile_size_m. "
                       "0 = desligado.",
                       "Rocha: de 0,02 a 0,1; espuma: de 0,01 a 0,05.",
                       "Rock: 0.02 to 0.1; foam: 0.01 to 0.05."),
    "normal_enabled": ("Grava o normal map.", "Quase sempre ligado.", "Almost always on."),
    "normal_strength": ("Multiplicador da inclinação (unidades de altura por pixel em reference_size).",
                        "De 4 a 8 para a maioria; espuma e areia ficam bem perto de 6.",
                        "4 to 8 for most; foam and sand look right around 6."),
    "normal_convention": ("opengl: verde para cima (Unity, Blender). directx: verde para baixo (Unreal).",
                          "O Unity usa OpenGL. Errar aqui inverte a luz no relevo.",
                          "Unity uses OpenGL. Getting this wrong flips the light on the relief."),
    "normal_suffix_convention": ("Nomeia o arquivo do normal pela convenção: <prefixo>_Normal_GL.png ou "
                                 "<prefixo>_Normal_DX.png (exportação standalone).",
                                 "Ligue quando a mesma pasta vai para engines diferentes: o nome diz qual verde é.",
                                 "Turn it on when one folder feeds different engines: the name says which green "
                                 "it is."),
    "normal_method": ("Filtro de gradiente: sobel (mais suave) ou diferenças centrais (mais nítido).",
                      "central para detalhe fino e nítido; sobel esconde ruído.",
                      "central for crisp fine detail; sobel hides noise."),
    "ao_enabled": ("Grava o mapa de AO (oclusão de ambiente).", "Deixe ligado para o canal G da mask map.",
                   "Keep it on for the G channel of the mask map."),
    "ao_radii": ("Sigmas gaussianos (px) das vizinhanças comparadas com cada pixel.",
                 "Raios maiores escurecem vales largos; menores, só as frestas.",
                 "Larger radii darken wide valleys; smaller ones only the gaps."),
    "ao_strength": ("Quanto escurece uma dada profundidade abaixo da vizinhança.",
                    "De 2 a 4; acima disso o AO parece sujeira.",
                    "2 to 4; beyond that the AO reads as dirt."),
    "ao_power": ("Gama aplicada ao AO. Acima de 1 escurece.", "Ajuste fino depois do ao_strength.",
                 "Fine tuning after ao_strength."),
    "curvature_enabled": ("Grava o mapa de curvatura (0,5 plano, claro convexo, escuro côncavo).",
                          "Bom para desgaste nas quinas num shader.", "Good for edge wear in a shader."),
    "curvature_radii": ("Escalas (px) somadas: pequena = quinas finas, grande = formas largas.",
                        "Duas escalas, uma fina e uma média, funcionam bem.",
                        "Two scales, one fine and one medium, work well."),
    "curvature_strength": ("Contraste da curvatura em torno de 0,5.", "Suba até as quinas ficarem quase brancas.",
                           "Raise it until the edges get almost white."),
    "cavity_enabled": ("Grava o mapa de cavidade (branco, escuro só nas frestas).",
                       "Mais nítido que o AO: bom para sujeira nas frestas.",
                       "Sharper than AO: good for dirt in the gaps."),
    "cavity_radius": ("Escala (px) das frestas.", "Perto da largura das frestas.", "Close to the width of the gaps."),
    "cavity_strength": ("Quanto as frestas escurecem.", "De 8 a 16 na maioria dos materiais.",
                        "8 to 16 for most materials."),
    "roughness_enabled": ("Grava o mapa de roughness.", "Deixe ligado para o canal A (smoothness) da mask map.",
                          "Keep it on for the A channel (smoothness) of the mask map."),
    "roughness_min": ("Roughness das áreas mais lisas (convexas, altas, abertas).",
                      "Mais baixo = topos brilhantes, como pedra polida.", "Lower = shiny tops, like polished stone."),
    "roughness_max": ("Roughness das áreas mais ásperas (frestas).", "Perto de 1 para frestas totalmente foscas.",
                      "Close to 1 for fully matte gaps."),
    "roughness_cavity_weight": ("Peso de 1 - cavidade (frestas mais ásperas).",
                                "O termo mais útil: as frestas ficam foscas.", "The most useful term: gaps get matte."),
    "roughness_curvature_weight": ("Peso de 1 - curvatura (quinas convexas mais lisas).",
                                   "Imita quinas polidas pelo uso.", "Mimics edges polished by wear."),
    "roughness_height_weight": ("Peso de 1 - altura (áreas baixas mais ásperas).",
                                "Bom para poeira acumulada nos vales.", "Good for dust settled in the valleys."),
    "roughness_contrast": ("Contraste do termo combinado antes de mapear para [min, max].",
                           "Suba para separar mais o brilhante do fosco.", "Raise it to separate shiny from matte."),
    "smoothness_enabled": ("Também grava smoothness = 1 - roughness (convenção do Unity).",
                           "Para shaders que pedem smoothness em vez de roughness.",
                           "For shaders that want smoothness instead of roughness."),
    "tone_enabled": ("Grava <prefixo>_Tone.png: variação de brilho para o albedo, do sombreado da própria altura mais "
                     "a variação na escala dos aglomerados e o grão fino da origem (o G do detalhe da espuma do AWP). "
                     "Linear, de banda limitada: sem manchas grandes.",
                     "Multiplique o albedo por ele, ou empacote com o AO num BC5 (pack_channels = rg).",
                     "Multiply the albedo by it, or pack it with the AO in a BC5 (pack_channels = rg)."),
    "tone_height_weight": ("Peso do detalhe da altura (altura menos um desfoque de 40 px) no tom.",
                           "É o que faz cada aglomerado ter o próprio sombreado.",
                           "It gives each clump its own shading."),
    "tone_band_weight": ("Peso da variação da origem na escala dos aglomerados (luminância menos um desfoque de "
                         "24 px).",
                         "Suba para a cor seguir mais a foto.", "Raise it for the tone to follow the photo more."),
    "tone_grain_weight": ("Peso do grão fino da origem (luminância menos um desfoque de 2 px).",
                          "Grão de bolhas ou de areia; abaixe se virar chiado.",
                          "Bubble or sand grain; lower it if it turns into hiss."),
    "slope_enabled": ("Grava <prefixo>_Slope.png: a inclinação dH/dx (R) e dH/dv (G, v para cima), com sinal, 16 "
                      "bits, codificada 0,5 + 0,5 * inclinação / slope_scale. O shader lê isto em vez de derivar na "
                      "tela uma altura filtrada. Unidade: altura por tile, ou metro por metro com a escala física.",
                      "A lição da espuma: derivadas de tela de uma altura bilinear desenham facetas e degraus.",
                      "The foam lesson: screen derivatives of a bilinear height draw facets and stair steps."),
    "slope_scale": ("Inclinação que vira 0 / 1 no mapa. 0 = automático (a maior inclinação, arredondada para cima); "
                    "o valor usado vai no manifesto.",
                    "Fixe um valor quando vários tiles precisam da mesma escala no shader.",
                    "Pin a value when several tiles must share one scale in the shader."),
    "slope_pack_height": ("Também grava <prefixo>_SlopeHeight.png, RGBA de 16 bits: R e G inclinação, B e A altura.",
                          "Uma textura RGBA64 com tudo que o shader precisa para o relevo.",
                          "One RGBA64 texture with all a shader needs for the relief."),
    "mask_enabled": ("Grava uma máscara de limiar das partes mais altas da altura.",
                     "Útil para musgo, neve ou água nas partes altas ou baixas.",
                     "Useful for moss, snow or water on the high or low parts."),
    "mask_coverage": ("Fração da área que fica branca.", "0,3 cobre só os topos.", "0.3 covers only the tops."),
    "mask_softness": ("Largura do anti-aliasing, em unidades de altura.", "De 0,02 a 0,05 evita serrilhado.",
                      "0.02 to 0.05 avoids jaggies."),
    "metallic": ("Valor constante de metallic, disponível no empacotamento como 'metallic'.",
                 "0 para materiais não metálicos (pedra, espuma, areia).",
                 "0 for non-metals (stone, foam, sand)."),
    "pack_channels": ("rgba: quatro canais. rg: só R e G (B gravado como 0, sem alfa), para uma textura BC5 de dois "
                      "canais, por exemplo pack_r = ao, pack_g = tone.",
                      "BC5 guarda dois canais com mais qualidade que o BC7 guarda quatro.",
                      "BC5 keeps two channels at higher quality than BC7 keeps four."),
    "pack_enabled": ("Grava uma textura RGBA empacotada.",
                     "O padrão é a mask map do URP/HDRP (metallic, AO, detail, smoothness).",
                     "The default is the URP/HDRP mask map (metallic, AO, detail, smoothness)."),
    "pack_suffix": ("Sufixo do arquivo da textura empacotada.", "MaskMap é o nome que o Unity usa.",
                    "MaskMap is the name Unity uses."),
    "pack_r": ("Fonte do R: nome de um mapa, 'normal.x', uma constante como '0.5' ou '1-<mapa>'.",
               "Mask map do Unity: metallic.", "Unity mask map: metallic."),
    "pack_g": ("Fonte do G.", "Mask map do Unity: ao.", "Unity mask map: ao."),
    "pack_b": ("Fonte do B (detail mask numa mask map do Unity).", "1 = detalhe em toda parte.",
               "1 = detail everywhere."),
    "pack_a": ("Fonte do A (smoothness numa mask map do Unity).", "1-roughness = smoothness do Unity.",
               "1-roughness = Unity smoothness."),
    "export_profile": ("Arquivos a gravar (pbrgen/profiles.py): standalone = os mapas soltos escolhidos aqui; "
                       "unity_urp, unity_hdrp, unreal, godot = o conjunto de material daquela engine, com o "
                       "empacotamento de canais, a convenção do normal, a altura de 16 bits, um manifesto e notas de "
                       "importação.",
                       "Vai direto para uma engine? Escolha-a: os nomes, canais e o verde do normal saem certos e o "
                       "<prefixo>_IMPORT_NOTES.md diz como importar.",
                       "Going straight into an engine? Pick it: names, channels and the normal's green come out "
                       "right, and <prefix>_IMPORT_NOTES.md says how to import."),
    "texpack_enabled": ("Também grava <prefixo>.pbrpack: um arquivo só (um zip com o manifesto, os mapas PNG e um "
                        "descritor pequeno) que o AskrGarden importa num node PBR Material de uma vez.",
                        "Ligue quando a textura vai para uma árvore, arbusto ou chão do AskrGarden: lá é só "
                        "'Importar pacote de texturas'.",
                        "Turn it on when the texture goes to an AskrGarden tree, bush or ground: there it is just "
                        "'Import texture pack'."),
    "texpack_kind": ("Para que serve o conjunto. Só escolhe os padrões de material que o importador aplica: casca "
                     "(bark) e chão (ground) opacos e de uma face; folha (leaf) recortada (mask, corte 0,5) e de "
                     "duas faces; generic não define nada.",
                     "Casca de árvore: bark. Folhas com fundo transparente: leaf.",
                     "Tree bark: bark. Leaves on a transparent background: leaf."),
    "texpack_name": ("Nome do material e da pasta onde o pacote é aberto (letras, dígitos, '.', '_', '-'). Vazio = "
                     "o prefixo dos arquivos.",
                     "Deixe vazio, a não ser que o material deva ter outro nome que os arquivos.",
                     "Leave it empty unless the material should be named differently from the files."),
    "texpack_alpha_mode": ("Alfa do material: opaque (opaco), mask (recortado pelo alfa do albedo) ou auto (o que "
                           "o tipo do pacote diz).",
                           "auto serve quase sempre; force mask numa folha marcada como generic.",
                           "auto is right nearly always; force mask on a leaf marked as generic."),
    "texpack_alpha_cutoff": ("Alfa abaixo deste valor é recortado quando o modo de alfa é mask (0..1).",
                             "0,5 é o usual; baixe para folhas finas que somem de longe.",
                             "0.5 is usual; lower it for thin leaves that vanish at a distance."),
    "texpack_double_sided": ("Renderiza as duas faces: on (sim), off (não) ou auto (o que o tipo do pacote diz).",
                             "Folhas e panos: on. Casca e chão: off.",
                             "Leaves and cloth: on. Bark and ground: off."),
    "texpack_atlas": ("Regiões do atlas de folhas: retângulos 'u0, v0, u1, v1' dentro de 0..1 separados por ';' (v "
                      "para baixo como no glTF, a base da folha em v1), por exemplo '0,0,0.5,1; 0.5,0,1,1'. Vazio = "
                      "a textura inteira é uma folha.",
                      "Só para texturas com várias folhas lado a lado.",
                      "Only for textures with several leaves side by side."),
    "texpack_translucency": ("Quanto de luz atravessa o material (folhas), 0..1. 0 = não é gravado.",
                             "De 0,3 a 0,6 dá o brilho de folha contra o sol.",
                             "0.3 to 0.6 gives the glow of a leaf against the sun."),
}

# Which output maps a parameter changes (UI chips). Names match pipeline map names, plus "files".
HEIGHT_CHAIN = ("height", "normal", "ao", "curvature", "cavity", "roughness", "smoothness", "mask", "packed")
AFFECTS_BY_GROUP = {
    "Input": HEIGHT_CHAIN, "Seam": HEIGHT_CHAIN + ("albedo",), "Photo": HEIGHT_CHAIN, "Height": HEIGHT_CHAIN,
    "Normal": ("normal",), "AO": ("ao", "packed"), "Curvature": ("curvature", "roughness", "smoothness", "packed"),
    "Cavity": ("cavity", "roughness", "smoothness", "packed"), "Roughness": ("roughness", "smoothness", "packed"),
    "Mask": ("mask",), "Pack": ("packed",), "Procedural": HEIGHT_CHAIN, "Physical": ("normal", "slope"),
    "Tone": ("tone", "packed"),
    "Slope": ("slope",),
    "Texture pack": ("files",),
}
AFFECTS = {
    "reference_size": HEIGHT_CHAIN, "resize": HEIGHT_CHAIN + ("albedo",), "output_prefix": ("files",),
    "albedo_enabled": ("albedo",), "height_bits": ("height",), "height_format": ("height", "files"),
    "smoothness_enabled": ("smoothness",),
    "normal_convention": ("normal",), "normal_suffix_convention": ("files",), "export_profile": ("files",),
}
