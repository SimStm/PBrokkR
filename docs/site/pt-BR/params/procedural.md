<!-- Gerado por scripts/docs_reference.py: edite o código e rode o script. -->

# Parâmetros: Procedural

Os geradores que desenham uma altura sem imagem de entrada.

![O efeito do grupo Procedural](/images/cmp_procedural.jpg)

## TL;DR

1. Escolha **Avançado** e abra **Procedural** em **2 · Ajustes**.
2. Comece por `proc_generator`, `proc_seed` e `proc_layers`.
3. Acompanhe o painel **Mapas**: este grupo muda height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed.
4. Para voltar atrás, use o botão ao lado de um parâmetro diferente do preset.

## Como usar

No app, escolha **Avançado** e abra **Procedural** em **2 · Ajustes**; o `?` de cada parâmetro mostra a mesma ajuda. Na linha de comando, escreva `--set proc_generator=<valor>`, e repita `--set` para cada parâmetro.

## Todos os parâmetros

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| `proc_generator` | `"bubbles"` | `bubbles`, `ropes`, `billows` | Gerador da altura procedural (pbrgen/procedural/): bolhas ou células empacotadas, cordas / cristas orientadas, ou ondulações suaves em várias escalas. *Dica:* Espuma: bubbles; correnteza: ropes; nuvem ou espuma grossa: billows. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed. |
| `proc_seed` | `1` | 0 … 9999 | Semente: a mesma semente dá a mesma altura em qualquer tamanho. *Dica:* Não gostou do arranjo? Sorteie outra semente. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed. |
| `proc_layers` | `""` | — | Mistura de geradores no lugar do proc_generator: itens 'gerador:modo:peso' separados por vírgula, modo add / max / multiply, ex.: 'billows:add:1, bubbles:max:0.7'. A camada i usa a semente proc_seed + i. Vazio = só o proc_generator. *Dica:* max põe bolhas por cima das ondulações; multiply recorta uma camada com a outra. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed. |
| `proc_bubble_min_radius` | `6.0` | 1.0 … 64.0 | Raio da menor bolha (px). *Dica:* Bolhas pequenas enchem os vãos entre as grandes. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed. |
| `proc_bubble_max_radius` | `36.0` | 2.0 … 128.0 | Raio da maior bolha (px). Os raios entre os dois seguem a densidade cúbica inversa da espuma (muitas pequenas, poucas grandes), colocadas das maiores para as menores. *Dica:* A razão máx./mín. dá a variedade: 6 a 36 parece espuma. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed. |
| `proc_bubble_coverage` | `0.8` | 0.1 … 1.0 | Fração da área coberta pelas bolhas (0 a 1); o lançamento para aí ou quando nenhuma candidata cabe mais. *Dica:* Menos de 0,6 deixa água aparecendo entre as bolhas. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed. |
| `proc_bubble_overlap` | `0.3` | 0.0 … 0.9 | Quanto duas bolhas podem se apertar, como fração do raio da menor (0 = só encostam). *Dica:* 0,3 é a espuma do AWP: as frestas viram vincos estreitos. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed. |
| `proc_bubble_profile` | `"hemisphere"` | `hemisphere`, `dome`, `flat` | Perfil de uma bolha: hemisphere (calota esférica), dome (parábola mais suave) ou flat (platô: células, pedras). *Dica:* flat com overlap baixo dá calçamento de pedras. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed. |
| `proc_rope_direction` | `0.0` | -180.0 … 180.0 | Direção em que as cordas correm, graus anti-horários a partir de +x (v para cima). *Dica:* Alinhe com a correnteza do rio. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed. |
| `proc_rope_jitter` | `0.0` | 0.0 … 90.0 | Quanto a direção varia pelo tile, em graus (0 = reto). *Dica:* De 10 a 25 deixa o fluxo natural. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed. |
| `proc_rope_wavelength` | `48.0` | 4.0 … 256.0 | Distância entre cordas vizinhas (px). *Dica:* É o espaçamento visível entre as cristas. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed. |
| `proc_rope_length` | `192.0` | 8.0 … 1024.0 | Quanto uma corda corre antes de se partir (px). *Dica:* Comprida = listras; curta = pedaços alongados. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed. |
| `proc_rope_sharpness` | `0.5` | 0.0 … 1.0 | 0 = ondas suaves, 1 = cristas afiadas com vales redondos. *Dica:* Dunas e espuma esticada: de 0,4 a 0,7. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed. |
| `proc_billow_scale` | `256.0` | 16.0 … 1024.0 | Tamanho das maiores ondulações (px). *Dica:* Perto de 1/4 do tile dá massas grandes. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed. |
| `proc_billow_octaves` | `5` | 1 … 8 | Número de escalas, cada uma lacunarity vezes mais fina. *Dica:* Mais oitavas = mais detalhe miúdo. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed. |
| `proc_billow_persistence` | `0.5` | 0.1 … 0.9 | Amplitude de cada escala mais fina em relação à anterior. *Dica:* 0,5 é o clássico; suba para mais textura. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed. |
| `proc_billow_lacunarity` | `2.0` | 1.5 … 3.0 | Passo de frequência entre escalas (valores não inteiros também repetem). *Dica:* 2 é o clássico; 1,8 a 2,2 evita repetição visível entre escalas. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed. |
| `proc_billow_softness` | `0.5` | 0.0 … 4.0 | Moldagem tanh da soma: maior = massas de algodão, menor = vincado. *Dica:* Espuma grossa: de 0,4 a 1; acima disso os topos viram platôs. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed. |

## Relacionados

- [Alturas procedurais](../inputs/procedural.md)
- [Parâmetros](../reference/params.md)
