<!-- Gerado por scripts/docs_reference.py: edite o código e rode o script. -->

# Parâmetros: Entrada

Como o PBrokkR lê a imagem que você entrega, e se a cor também é gravada.

![O efeito do grupo Entrada](/images/cmp_input_kinds.jpg)

## TL;DR

1. Escolha **Avançado** e abra **Entrada** em **2 · Ajustes**.
2. Comece por `input_kind` e `albedo_enabled`.
3. Acompanhe o painel **Mapas**: este grupo muda height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed, albedo.
4. Para voltar atrás, use o botão ao lado de um parâmetro diferente do preset.

## Como usar

No app, escolha **Avançado** e abra **Entrada** em **2 · Ajustes**; o `?` de cada parâmetro mostra a mesma ajuda. Na linha de comando, escreva `--set input_kind=<valor>`, e repita `--set` para cada parâmetro.

## Todos os parâmetros

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| `input_kind` | `"height"` | `height`, `photo`, `normal`, `procedural` | O que é a entrada: um heightmap, uma foto/albedo (a altura é estimada) ou um normal map em tangent space (a altura é integrada). *Dica:* Tons de cinza com claro = alto é heightmap; roxo/azul é normal map; o resto é foto. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed. |
| `input_channel` | `"luma"` | `luma`, `average`, `r`, `g`, `b`, `a` | Como uma entrada colorida vira um canal só (entradas height e photo). *Dica:* luma serve para quase tudo; use r/g/b/a se a altura estiver num canal específico. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed. |
| `input_normal_convention` | `"opengl"` | `opengl`, `directx` | Convenção do verde de um normal map de entrada. *Dica:* Normal map do Unreal ou do Substance (DirectX)? Escolha directx. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed. |
| `albedo_enabled` | `false` | — | Também grava a entrada colorida (já repetível) como &lt;prefixo&gt;_Albedo.png. *Dica:* Útil com foto + Tornar repetível: o albedo sai com a mesma emenda dos outros mapas. *Afeta:* albedo. |

## Relacionados

- [Tipos de entrada](../inputs/index.md)
- [Os mapas](../maps/index.md)
- [Parâmetros](../reference/params.md)
