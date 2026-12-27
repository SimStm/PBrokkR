# Os mapas

O PBrokkR grava até dez mapas a partir de uma altura. Esta página diz o que cada um guarda e como as engines os leem.

## TL;DR

1. Olhe primeiro a altura: todos os outros mapas saem dela.
2. Confira a convenção do normal: OpenGL para Unity, Blender e Godot, DirectX para Unreal.
3. Use a textura empacotada quando a engine lê vários mapas cinza de um arquivo só.
4. Escolha um perfil de engine e tudo isso já vem definido.

## O que cada mapa guarda {#list}

![Todos os mapas de uma foto de rocha](/images/cmp_maps.jpg)

| Mapa | Sufixo do arquivo | O que guarda | Derivado de |
| --- | --- | --- | --- |
| **Albedo** | `_Albedo` | A cor da superfície, sem emenda | A foto de origem |
| **Height** | `_Height` | Elevação, branco = alto. 16 bits por padrão | A entrada |
| **Normal** | `_Normal` | A direção da superfície, para a iluminação | As inclinações da altura |
| **AO** | `_AO` | Quão fechado é cada ponto: escuro nos buracos | A altura comparada com a vizinhança borrada |
| **Curvature** | `_Curvature` | Cinza = plano, branco = crista, escuro = sulco | A segunda derivada da altura |
| **Cavity** | `_Cavity` | Só os buracos pequenos | Curvature em escala fina |
| **Roughness** | `_Roughness` | Branco = fosco, preto = espelho | Um valor base moldado pela altura, pelo AO e pelo cavity |
| **Smoothness** | `_Smoothness` | O inverso da roughness (Unity) | A roughness |
| **Mask** | `_Mask` | Preto ou branco por um limiar sobre qualquer mapa | O mapa que você escolher |
| **Packed** | `_MaskMap` | Até quatro mapas cinza em R, G, B e A | Os mapas que você escolher |

Mais dois mapas vêm desligados por padrão: **tone** e **slope**, descritos em [Escala física, tone e slope](./physical-scale.md).

## Convenção do normal

Há duas formas de guardar um mapa de normal. Elas só diferem no canal verde.

![Normais OpenGL e DirectX, e o que acontece quando uma é lida como a outra](/images/cmp_normal_convention.jpg)

| Convenção | O verde aponta para | Usada por |
| --- | --- | --- |
| **OpenGL** (padrão) | cima | Unity, Blender, Godot, three.js |
| **DirectX** | baixo | Unreal Engine |

Lido com a convenção errada, o relevo parece afundado em vez de levantado, como se a luz viesse de baixo. Um perfil de engine define a convenção certa para você ([Perfis de engine](../export/profiles.md)).

## A textura empacotada

As engines leem vários mapas cinza de um só arquivo para economizar memória. `pack_r`, `pack_g`, `pack_b` e `pack_a` dizem o que vai em cada canal: o nome de um mapa, um número como `0.5`, ou `1-roughness` para o inverso.

O padrão é um mask map do Unity: R metallic, G AO, B máscara de detalhe, A smoothness. Os perfis de engine definem o próprio empacotamento (MetallicSmoothness no URP, ORM no Unreal e no Godot).

## Os tamanhos acompanham a imagem

Raios, desfoques e a força do normal são definidos para uma imagem de 1024 pixels e crescem com o tamanho real. Um material fica igual exportado em 512 e em 4096. A versão maior só tem mais detalhe.

## Solução de problemas

| O que você vê | Por quê | Solução |
| --- | --- | --- |
| O relevo parece afundado | O mapa de normal é lido na outra convenção | Escolha o perfil da engine, ou mude `normal_convention` |
| Não há albedo | A entrada não é uma foto, ou o mapa está desligado | Ligue `albedo_enabled` para uma entrada colorida |
| O metal parece plástico | `metallic` é uma constante, 0 por padrão | Mude para 1 em um metal |

## Relacionados

- [Modo simples (macros)](simple-mode.md)
- [Escala física, tone e slope](physical-scale.md)
- [Perfis de engine](../export/profiles.md)
- [Parâmetros](../reference/params.md)
