<!-- Gerado por scripts/docs_reference.py: edite o código e rode o script. -->

# Parâmetros: Empacotamento

O que vai em cada canal da textura empacotada.

## TL;DR

1. Escolha **Avançado** e abra **Empacotamento** em **2 · Ajustes**.
2. Comece por `pack_r`, `pack_g`, `pack_b` e `pack_a`.
3. Acompanhe o painel **Mapas**: este grupo muda packed.
4. Para voltar atrás, use o botão ao lado de um parâmetro diferente do preset.

## Como usar

No app, escolha **Avançado** e abra **Empacotamento** em **2 · Ajustes**; o `?` de cada parâmetro mostra a mesma ajuda. Na linha de comando, escreva `--set pack_r=<valor>`, e repita `--set` para cada parâmetro.

## Todos os parâmetros

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| `metallic` | `0.0` | 0.0 … 1.0 | Valor constante de metallic, disponível no empacotamento como 'metallic'. *Dica:* 0 para materiais não metálicos (pedra, espuma, areia). *Afeta:* packed. |
| `pack_enabled` | `true` | — | Grava uma textura RGBA empacotada. *Dica:* O padrão é a mask map do URP/HDRP (metallic, AO, detail, smoothness). *Afeta:* packed. |
| `pack_suffix` | `"MaskMap"` | — | Sufixo do arquivo da textura empacotada. *Dica:* MaskMap é o nome que o Unity usa. *Afeta:* packed. |
| `pack_channels` | `"rgba"` | `rgba`, `rg` | rgba: quatro canais. rg: só R e G (B gravado como 0, sem alfa), para uma textura BC5 de dois canais, por exemplo pack_r = ao, pack_g = tone. *Dica:* BC5 guarda dois canais com mais qualidade que o BC7 guarda quatro. *Afeta:* packed. |
| `pack_r` | `"metallic"` | — | Fonte do R: nome de um mapa, 'normal.x', uma constante como '0.5' ou '1-&lt;mapa&gt;'. *Dica:* Mask map do Unity: metallic. *Afeta:* packed. |
| `pack_g` | `"ao"` | — | Fonte do G. *Dica:* Mask map do Unity: ao. *Afeta:* packed. |
| `pack_b` | `"1"` | — | Fonte do B (detail mask numa mask map do Unity). *Dica:* 1 = detalhe em toda parte. *Afeta:* packed. |
| `pack_a` | `"1-roughness"` | — | Fonte do A (smoothness numa mask map do Unity). *Dica:* 1-roughness = smoothness do Unity. *Afeta:* packed. |

## Relacionados

- [Os mapas](../maps/index.md)
- [Perfis de engine](../export/profiles.md)
- [Parâmetros](../reference/params.md)
