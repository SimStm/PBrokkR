# Modo avançado

O modo avançado mostra todos os parâmetros do pipeline, na ordem em que o pipeline roda. Use quando uma macro já te leva perto e um detalhe ainda está errado.

![Modo avançado com a ajuda de um parâmetro aberta](/images/app_advanced_help.jpg)

## TL;DR

1. Escolha **Avançado** no topo.
2. Busque o parâmetro pelo nome, ou abra o grupo dele.
3. Clique em `?` para ler o que ele faz e quais mapas muda.
4. Mude uma coisa de cada vez, e use o botão ao lado para voltar ao preset.
5. No modo simples, **Ver no avançado** pula para o que um controle moveu.

## Achando o caminho

- Os parâmetros ficam em **grupos** que seguem o pipeline: Input, Seam, Photo, Height, Normal, AO, Curvature, Cavity, Roughness, Mask, Pack, Export.
- O campo de **busca** filtra pelo nome.
- Um parâmetro que difere do preset fica marcado e ganha um botão para voltar ao valor do preset.
- O botão `?` de cada parâmetro o explica, dá uma dica e lista os mapas que ele muda.

No modo Simples, **Ver no avançado**, embaixo de um controle, leva aos parâmetros que aquele controle moveu.

## Os que vale conhecer

### Força do normal

`normal_strength` multiplica as inclinações. Ela muda o quanto a iluminação reage, não a altura em si.

![Força do normal em 2, 6 e 14](/images/cmp_normal_strength.jpg)

### Força do AO

`ao_strength` define o quanto escurece uma dada profundidade. `ao_power` curva o resultado.

![Força do AO em 1, 3 e 8](/images/cmp_ao_strength.jpg)

### Moldando a altura

| Parâmetro | Efeito |
| --- | --- |
| `height_highpass` | Remove formas maiores que este tamanho: corrige iluminação irregular em uma foto |
| `height_blur` | Suaviza |
| `height_normalize` | Como a faixa de valores é esticada: `percentile` (padrão), `tanh` (sem platôs chapados), `equalize`, `none` |
| `height_contrast`, `height_gamma` | Contraste, e picos mais agudos ou vales mais largos |
| `height_levels_low`, `height_levels_high` | Cortam a parte mais escura ou a mais clara |

### Da foto para a altura

O grupo `photo_*` controla como uma foto vira altura: o quanto a iluminação é removida, o peso de cada tamanho de detalhe e as rachaduras. Comece pelo preset `photo_rock` e mude uma coisa de cada vez.

## A lista completa

Todos os parâmetros, com padrão, faixa e ajuda: [Parâmetros](../reference/params.md).

## Voltando atrás

**Editar > Restaurar todos os parâmetros** volta ao preset. **Editar > Zerar os ajustes simples** devolve só as macros ao neutro.

## Solução de problemas

| O que você vê | Por quê | Solução |
| --- | --- | --- |
| Um parâmetro não está na lista | O campo de busca ainda tem texto | Limpe-o |
| Um parâmetro de foto não tem efeito | A entrada não é uma foto | Escolha **Foto** em **1 · Entrada** |
| Você se perdeu | Muitos parâmetros mudaram | **Editar > Restaurar todos os parâmetros** |

## Relacionados

- [Parâmetros](../reference/params.md)
- [Modo simples (macros)](simple-mode.md)
- [Os mapas](index.md)
