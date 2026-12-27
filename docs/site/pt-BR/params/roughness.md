<!-- Gerado por scripts/docs_reference.py: edite o código e rode o script. -->

# Parâmetros: Roughness

Quanto cada parte da superfície é fosca ou brilhante.

![O efeito do grupo Roughness](/images/cmp_macro_roughness.jpg)

## TL;DR

1. Escolha **Avançado** e abra **Roughness** em **2 · Ajustes**.
2. Comece por `roughness_min`, `roughness_max` e `roughness_cavity_weight`.
3. Acompanhe o painel **Mapas**: este grupo muda roughness, smoothness, packed.
4. Para voltar atrás, use o botão ao lado de um parâmetro diferente do preset.

## Como usar

No app, escolha **Avançado** e abra **Roughness** em **2 · Ajustes**; o `?` de cada parâmetro mostra a mesma ajuda. Na linha de comando, escreva `--set roughness_min=<valor>`, e repita `--set` para cada parâmetro.

## Todos os parâmetros

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| `roughness_enabled` | `true` | — | Grava o mapa de roughness. *Dica:* Deixe ligado para o canal A (smoothness) da mask map. *Afeta:* roughness, smoothness, packed. |
| `roughness_min` | `0.35` | 0.0 … 1.0 | Roughness das áreas mais lisas (convexas, altas, abertas). *Dica:* Mais baixo = topos brilhantes, como pedra polida. *Afeta:* roughness, smoothness, packed. |
| `roughness_max` | `0.85` | 0.0 … 1.0 | Roughness das áreas mais ásperas (frestas). *Dica:* Perto de 1 para frestas totalmente foscas. *Afeta:* roughness, smoothness, packed. |
| `roughness_cavity_weight` | `1.0` | 0.0 … 2.0 | Peso de 1 - cavidade (frestas mais ásperas). *Dica:* O termo mais útil: as frestas ficam foscas. *Afeta:* roughness, smoothness, packed. |
| `roughness_curvature_weight` | `0.5` | 0.0 … 2.0 | Peso de 1 - curvatura (quinas convexas mais lisas). *Dica:* Imita quinas polidas pelo uso. *Afeta:* roughness, smoothness, packed. |
| `roughness_height_weight` | `0.0` | 0.0 … 2.0 | Peso de 1 - altura (áreas baixas mais ásperas). *Dica:* Bom para poeira acumulada nos vales. *Afeta:* roughness, smoothness, packed. |
| `roughness_contrast` | `1.0` | 0.1 … 4.0 | Contraste do termo combinado antes de mapear para [min, max]. *Dica:* Suba para separar mais o brilhante do fosco. *Afeta:* roughness, smoothness, packed. |
| `smoothness_enabled` | `false` | — | Também grava smoothness = 1 - roughness (convenção do Unity). *Dica:* Para shaders que pedem smoothness em vez de roughness. *Afeta:* smoothness. |

## Relacionados

- [Os mapas](../maps/index.md)
- [Modo simples (macros)](../maps/simple-mode.md)
- [Parâmetros](../reference/params.md)
