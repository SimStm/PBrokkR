<!-- Gerado por scripts/docs_reference.py: edite o código e rode o script. -->

# Parâmetros: AO (oclusão)

Quanto as frestas e os vales escurecem no mapa de oclusão de ambiente.

![O efeito do grupo AO (oclusão)](/images/cmp_ao_strength.jpg)

## TL;DR

1. Escolha **Avançado** e abra **AO (oclusão)** em **2 · Ajustes**.
2. Comece por `ao_strength` e `ao_power`.
3. Acompanhe o painel **Mapas**: este grupo muda ao, packed.
4. Para voltar atrás, use o botão ao lado de um parâmetro diferente do preset.

## Como usar

No app, escolha **Avançado** e abra **AO (oclusão)** em **2 · Ajustes**; o `?` de cada parâmetro mostra a mesma ajuda. Na linha de comando, escreva `--set ao_strength=<valor>`, e repita `--set` para cada parâmetro.

## Todos os parâmetros

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| `ao_enabled` | `true` | — | Grava o mapa de AO (oclusão de ambiente). *Dica:* Deixe ligado para o canal G da mask map. *Afeta:* ao, packed. |
| `ao_radii` | `[2.0, 6.0, 16.0]` | — | Sigmas gaussianos (px) das vizinhanças comparadas com cada pixel. *Dica:* Raios maiores escurecem vales largos; menores, só as frestas. *Afeta:* ao, packed. |
| `ao_strength` | `3.0` | 0.0 … 10.0 | Quanto escurece uma dada profundidade abaixo da vizinhança. *Dica:* De 2 a 4; acima disso o AO parece sujeira. *Afeta:* ao, packed. |
| `ao_power` | `1.0` | 0.2 … 4.0 | Gama aplicada ao AO. Acima de 1 escurece. *Dica:* Ajuste fino depois do ao_strength. *Afeta:* ao, packed. |

## Relacionados

- [Os mapas](../maps/index.md)
- [Modo simples (macros)](../maps/simple-mode.md)
- [Parâmetros](../reference/params.md)
