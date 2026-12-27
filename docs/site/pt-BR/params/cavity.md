<!-- Gerado por scripts/docs_reference.py: edite o código e rode o script. -->

# Parâmetros: Cavidade

O mapa dos buracos pequenos, usado para sujeira e para deixar as frestas mais ásperas.

## TL;DR

1. Escolha **Avançado** e abra **Cavidade** em **2 · Ajustes**.
2. Comece por `cavity_strength` e `cavity_radius`.
3. Acompanhe o painel **Mapas**: este grupo muda cavity, roughness, smoothness, packed.
4. Para voltar atrás, use o botão ao lado de um parâmetro diferente do preset.

## Como usar

No app, escolha **Avançado** e abra **Cavidade** em **2 · Ajustes**; o `?` de cada parâmetro mostra a mesma ajuda. Na linha de comando, escreva `--set cavity_strength=<valor>`, e repita `--set` para cada parâmetro.

## Todos os parâmetros

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| `cavity_enabled` | `true` | — | Grava o mapa de cavidade (branco, escuro só nas frestas). *Dica:* Mais nítido que o AO: bom para sujeira nas frestas. *Afeta:* cavity, roughness, smoothness, packed. |
| `cavity_radius` | `1.0` | 0.5 … 16.0 | Escala (px) das frestas. *Dica:* Perto da largura das frestas. *Afeta:* cavity, roughness, smoothness, packed. |
| `cavity_strength` | `8.0` | 0.0 … 60.0 | Quanto as frestas escurecem. *Dica:* De 8 a 16 na maioria dos materiais. *Afeta:* cavity, roughness, smoothness, packed. |

## Relacionados

- [Os mapas](../maps/index.md)
- [Parâmetros](../reference/params.md)
