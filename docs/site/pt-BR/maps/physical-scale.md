# Escala física, tone e slope

Estes recursos são opcionais. Deixe-os de lado até precisar deles.

## TL;DR

1. Deixe tudo desligado em um material comum.
2. Para inclinações verdadeiras, defina `tile_size_m` e `height_range_m`.
3. Ligue `tone_enabled` para levar relevo e grão a uma cor lisa.
4. Ligue `slope_enabled` quando um shader lê a inclinação direto.
5. Use `height_format` `exr_float` ou `exr_half` para deslocamento em float.

## Escala física

Por padrão, a força do normal é uma questão de aparência, não uma medida. Se você sabe o tamanho real da superfície, o PBrokkR pode calcular as inclinações verdadeiras.

| Parâmetro | Significado |
| --- | --- |
| `tile_size_m` | Quantos metros uma repetição da textura cobre |
| `height_range_m` | A diferença de altura, em metros, entre o preto e o branco |

Com os dois definidos, o mapa de normal mostra a inclinação real daquela superfície, e os valores são gravados no manifest para que uma engine ou um shader use os mesmos números no displacement.

```powershell
pbrokkr-cli generate foam.png -p foam_mat --set tile_size_m=4 --set height_range_m=0.12 -o out\foam
```

## Mapa de tone

`tone_enabled` grava `<prefixo>_Tone.png`: um mapa cinza com a variação de brilho, que um shader multiplica por uma cor lisa, para que uma superfície de uma cor só ainda mostre relevo e grão. Ele mistura três coisas, cada uma com um peso:

| Parâmetro | O que acrescenta |
| --- | --- |
| `tone_height_weight` | O sombreado da própria altura |
| `tone_band_weight` | Variação do tamanho de tufos na imagem de origem |
| `tone_grain_weight` | O grão fino da imagem de origem |

## Mapa de slope

`slope_enabled` grava `<prefixo>_Slope.png`: a inclinação da altura em X (vermelho) e em Y (verde), com sinal, em 16 bits. Um shader pode ler a inclinação direto, em vez de amostrar a altura várias vezes.

- `slope_scale` é a inclinação que corresponde às pontas da faixa. `0` escolhe sozinho e grava no manifest o valor usado.
- `slope_pack_height` também grava `<prefixo>_SlopeHeight.png`, com a inclinação em R e G e a altura em B e A.

## Empacotamento em dois canais

`pack_channels = rg` grava uma textura empacotada só com R e G, para o formato BC5: dois canais em alta qualidade.

## Alturas em float (EXR)

`height_format` pode ser `exr_float` ou `exr_half` em vez de PNG. O perfil do Godot usa isso, e serve para displacement em renderizadores que leem imagens float.

## Solução de problemas

| O que você vê | Por quê | Solução |
| --- | --- | --- |
| A escala física não muda nada | Só um dos dois valores está definido | Defina `tile_size_m` e `height_range_m` |
| `normal_strength` não muda nada | Com escala física, a força vem das medidas | Ponha um dos dois valores em 0 para escolher a força no olho |
| Um pacote de textura não pode ser gravado | A altura está em EXR, e um pacote leva só PNG | Mude `height_format` para `png` |

## Relacionados

- [Parâmetros: Escala física](../params/physical.md)
- [Parâmetros: Tom](../params/tone.md)
- [Parâmetros: Inclinação](../params/slope.md)
- [Os mapas](index.md)
