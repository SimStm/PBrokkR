# Fazendo a textura repetir

Uma textura **repete sem emenda** (tile) quando a borda esquerda continua na borda direita e a de cima na de baixo, então repeti-la não mostra nenhuma linha. Uma foto quase nunca é assim. O PBrokkR pode corrigir isso antes de gerar os mapas.

![Os cinco modos de emenda, cada um repetido 2 por 2: a cor em cima, o relevo iluminado embaixo](/images/cmp_seamless.jpg)

## TL;DR

1. Na **Visualização 3D**, ajuste a repetição para 2 ou 3 e olhe onde as cópias se encontram.
2. Se houver uma linha, ligue **Tornar repetível**.
3. Para outro resultado, escolha o método em `seam_mode`; `offset_blend` serve para superfícies uniformes e granuladas.
4. Alargue ou estreite a faixa misturada com `seam_blend_width`.

## O jeito rápido

No modo Simples, ligue **Tornar repetível**. Na visualização 3D, coloque **Repetição** em 2 ou 3 e olhe onde as cópias se encontram.

## Os modos

`seam_mode` escolhe o método.

| Modo | Como funciona | Use para | Cuidado com |
| --- | --- | --- | --- |
| `none` | Nada: assume que a entrada já repete | Entradas que já repetem e alturas procedurais | Uma linha visível, se ela não repetia |
| `offset_blend` | Desloca a imagem pela metade e dissolve as bordas antigas, mantendo o contraste | Superfícies uniformes e granuladas: rocha, areia, concreto | Formas grandes e distintas ficam duplicadas |
| `histogram_preserving` | Mistura como `offset_blend`, mas mantém a distribuição exata de tons | Superfícies onde uma mistura desbotada apareceria | Mais lento |
| `periodic` | Remove só a diferença suave entre bordas opostas | Entradas que quase repetem, ou que têm um leve gradiente | Não esconde bordas fortes |
| `mirror` | Espelha a imagem nas duas direções | Qualquer coisa, repetição garantida | A simetria é fácil de notar |

`seam_blend_width` define a largura da faixa misturada. `seam_target` escolhe o que fica sem emenda: a imagem de **origem** (o padrão, para que o albedo também repita) ou a **altura** estimada.

## Por que os outros mapas não precisam de correção

Todo filtro depois desta etapa dá a volta na borda, como se a imagem já estivesse repetida. Então, quando a altura repete, a normal, o AO, a curvature e o resto também repetem, sem trabalho extra.

## Confira

- No app: **Repetição** em 2 ou mais na visualização 3D, e **Ampliar 2x2** embaixo do mapa grande.
- Na linha de comando: `--sheet` grava uma folha de contato que inclui o resultado iluminado repetido 2 por 2.

## Solução de problemas

| O que você vê | Por quê | Solução |
| --- | --- | --- |
| Uma linha continua visível | `periodic` não esconde bordas fortes, e `none` não faz nada | Use `offset_blend` ou `histogram_preserving` |
| Formas grandes aparecem duas vezes | `offset_blend` duplica formas distintas | Diminua `seam_blend_width`, ou use uma imagem sem objetos grandes |
| A simetria é fácil de ver | O modo é `mirror` | Escolha outro modo |
| A altura repete, mas a cor não | `seam_target` é a altura | Mude para a origem (`source`) |

## Relacionados

- [Parâmetros: Emenda (repetição)](../params/seam.md)
- [Modo simples (macros)](../maps/simple-mode.md)
- [Tipos de entrada](index.md)
