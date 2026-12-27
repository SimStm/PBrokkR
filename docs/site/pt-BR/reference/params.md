<!-- Gerado por scripts/docs_reference.py: edite o código e rode o script. -->

# Parâmetros

Cada parâmetro do pipeline está na página do seu grupo, com o padrão, a faixa e os mapas que ele muda. Os textos são os mesmos que os botões `?` do app mostram.

## TL;DR

1. Encontre o grupo na tabela abaixo, ou busque o nome do parâmetro.
2. No app, escolha **Avançado** e abra o grupo em **2 · Ajustes**. Na linha de comando, use `--set nome=valor`.
3. Leia a ajuda em um terminal com `pbrokkr-cli params --lang pt`.
4. Guarde os valores que deram certo: salve o material, ou reaproveite o `_params.json` gravado por uma exportação.

## Como usar

Um parâmetro pode ser definido no modo **Avançado** do app, com `--set nome=valor` na linha de comando, em um arquivo de preset (um objeto JSON simples) ou no argumento `params` de uma [ferramenta MCP](../mcp/tools.md). Raios, desfoques e a força do normal são definidos em `reference_size` (1024) pixels e acompanham o tamanho da imagem, então um preset dá o mesmo resultado em 512 e em 4096.

## Os grupos

| Grupo | O que define | Parâmetros |
| --- | --- | --- |
| [Geral](../params/general.md) | O tamanho em que o pipeline trabalha e o começo do nome dos arquivos. | `reference_size`, `resize`, `output_prefix` |
| [Entrada](../params/input.md) | Como o PBrokkR lê a imagem que você entrega, e se a cor também é gravada. | `input_kind`, `input_channel`, `input_normal_convention`, `albedo_enabled` |
| [Procedural](../params/procedural.md) | Os geradores que desenham uma altura sem imagem de entrada. | `proc_generator`, `proc_seed`, `proc_layers`, `proc_bubble_min_radius`, `proc_bubble_max_radius`, `proc_bubble_coverage`, `proc_bubble_overlap`, `proc_bubble_profile`, `proc_rope_direction`, `proc_rope_jitter`, `proc_rope_wavelength`, `proc_rope_length`, `proc_rope_sharpness`, `proc_billow_scale`, `proc_billow_octaves`, `proc_billow_persistence`, `proc_billow_lacunarity`, `proc_billow_softness` |
| [Emenda (repetição)](../params/seam.md) | Como uma entrada que não se repete passa a repetir sem emenda. | `seam_mode`, `seam_target`, `seam_blend_width`, `seam_mask_softness`, `seam_detail_sigma`, `seam_detail_width` |
| [Relevo da foto](../params/photo.md) | Como uma foto vira altura: a iluminação a remover, os tamanhos de detalhe e as rachaduras. | `photo_flatten_mode`, `photo_delight_sigma`, `photo_local_contrast_sigma`, `photo_local_contrast`, `photo_octaves`, `photo_base_sigma`, `photo_weight_micro`, `photo_weight_fine`, `photo_weight_medium`, `photo_weight_large`, `photo_crevice_strength`, `photo_crevice_radius` |
| [Escala física](../params/physical.md) | O tamanho real da superfície, para inclinações medidas em vez de escolhidas no olho. | `tile_size_m`, `height_range_m` |
| [Altura](../params/height.md) | A forma da altura, de onde saem todos os outros mapas, e o formato do arquivo dela. | `height_invert`, `height_highpass`, `height_blur`, `height_dequantize_blur`, `height_bandpass_low_sigma`, `height_normalize`, `height_soft_k`, `height_low_percentile`, `height_high_percentile`, `height_levels_low`, `height_levels_high`, `height_contrast`, `height_gamma`, `height_bits`, `height_format` |
| [Normal](../params/normal.md) | A força, a convenção e o filtro do mapa de normal. | `normal_enabled`, `normal_strength`, `normal_convention`, `normal_method`, `normal_suffix_convention` |
| [AO (oclusão)](../params/ao.md) | Quanto as frestas e os vales escurecem no mapa de oclusão de ambiente. | `ao_enabled`, `ao_radii`, `ao_strength`, `ao_power` |
| [Curvatura](../params/curvature.md) | O mapa de quinas e sulcos, usado para desgaste e máscaras. | `curvature_enabled`, `curvature_radii`, `curvature_strength` |
| [Cavidade](../params/cavity.md) | O mapa dos buracos pequenos, usado para sujeira e para deixar as frestas mais ásperas. | `cavity_enabled`, `cavity_radius`, `cavity_strength` |
| [Roughness](../params/roughness.md) | Quanto cada parte da superfície é fosca ou brilhante. | `roughness_enabled`, `roughness_min`, `roughness_max`, `roughness_cavity_weight`, `roughness_curvature_weight`, `roughness_height_weight`, `roughness_contrast`, `smoothness_enabled` |
| [Tom](../params/tone.md) | Um mapa cinza opcional de variação de brilho, para multiplicar em uma cor lisa. | `tone_enabled`, `tone_height_weight`, `tone_band_weight`, `tone_grain_weight` |
| [Inclinação](../params/slope.md) | Um mapa opcional de 16 bits com a inclinação da altura, para shaders que a leem direto. | `slope_enabled`, `slope_scale`, `slope_pack_height` |
| [Máscara](../params/mask.md) | Um mapa opcional em preto e branco das partes mais altas da superfície. | `mask_enabled`, `mask_coverage`, `mask_softness` |
| [Empacotamento](../params/pack.md) | O que vai em cada canal da textura empacotada. | `metallic`, `pack_enabled`, `pack_suffix`, `pack_channels`, `pack_r`, `pack_g`, `pack_b`, `pack_a` |
| [Exportação](../params/export.md) | O conjunto de arquivos a gravar, por engine. | `export_profile` |
| [Pacote de textura](../params/texture-pack.md) | O arquivo único que leva um material inteiro para o AskrGarden. | `texpack_enabled`, `texpack_kind`, `texpack_name`, `texpack_alpha_mode`, `texpack_alpha_cutoff`, `texpack_double_sided`, `texpack_atlas`, `texpack_translucency` |

## Relacionados

- [Modo avançado](../maps/advanced-mode.md)
- [Modo simples (macros)](../maps/simple-mode.md)
- [Linha de comando](./cli.md)
