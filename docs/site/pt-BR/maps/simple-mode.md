# Modo simples (macros)

O modo simples tem oito controles. Cada um é uma **macro**: ela move vários parâmetros juntos, do jeito que faria
alguém que conhece o pipeline. Embaixo de cada controle, o app lista os mapas que ele muda e traz um link para os
parâmetros por trás dele no modo Avançado.

Uma macro no valor neutro não muda nada, então o preset de onde você partiu continua como estava.

## Profundidade do relevo

Quão fundo o relevo parece sob a luz. Ela aumenta a força do normal e, junto com ela, o AO.

![Profundidade do relevo em 0.4, 1 e 2.2](/images/cmp_macro_relief_depth.jpg)

Faixa de 0 a 3, neutro 1. Use este primeiro: a maioria dos materiais só precisa dele.

## Grão fino × formas grandes

Quais tamanhos de detalhe contam. Para a esquerda, poros e grãos. Para a direita, as formas grandes.

![Escala do detalhe em -1, 0 e 1](/images/cmp_macro_detail_scale.jpg)

Faixa de -1 a 1, neutro 0. Vá para a direita em superfícies vistas de longe e para a esquerda em closes.

## Suavizar

Desfoca a altura e remove o ruído de uma foto.

![Suavizar em 0, 0.5 e 1](/images/cmp_macro_smooth.jpg)

Faixa de 0 a 1. Um pouco já rende muito: demais e o material parece cera.

## Sombra nas frestas (AO)

Quão escuros ficam os vãos e os vales.

![Quantidade de AO em 0, 1 e 2](/images/cmp_macro_ao_amount.jpg)

Faixa de 0 a 2, neutro 1. Em 0 não há sombra gravada na textura, o que é certo quando a engine calcula a sua própria.

## Aspereza

Brilhante à esquerda, fosco à direita. Ela desloca o mapa de roughness como um todo.

![O mapa de roughness em -1, 0 e 1](/images/cmp_macro_roughness.jpg)

Faixa de -1 a 1, neutro 0.

## Destacar rachaduras

Empurra para baixo as linhas finas escuras de uma foto, como rachaduras e juntas. Só para entrada do tipo foto.

![Frestas em 0, 1 e 2](/images/cmp_macro_crevices.jpg)

Faixa de 0 a 2.

## Tornar repetível

Ligado ou desligado. Remove a emenda de uma entrada que não se repete. Veja
[Fazendo a textura repetir](/pt-BR/inputs/seamless).

## Inverter relevo

Ligado ou desligado. Troca o alto pelo baixo, para imagens em que o escuro é alto.

![Inverter desligado e ligado: a altura e o resultado iluminado](/images/cmp_macro_invert.jpg)

## Na linha de comando

```powershell
pbrokkr-cli generate rock.jpg -p photo_rock --macro relief_depth=1.6 --macro seamless=on
```

`pbrokkr-cli macros` lista todas com as suas faixas. O app e a linha de comando calculam as macros com a mesma aritmética,
então os mesmos valores dão os mesmos arquivos.
