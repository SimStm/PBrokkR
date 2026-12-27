<!-- Gerado por scripts/docs_reference.py: edite o código e rode o script. -->

# Parâmetros: Normal

A força, a convenção e o filtro do mapa de normal.

![O efeito do grupo Normal](/images/cmp_normal_strength.jpg)

## TL;DR

1. Escolha **Avançado** e abra **Normal** em **2 · Ajustes**.
2. Comece por `normal_strength` e `normal_convention`.
3. Acompanhe o painel **Mapas**: este grupo muda normal, files.
4. Para voltar atrás, use o botão ao lado de um parâmetro diferente do preset.

## Como usar

No app, escolha **Avançado** e abra **Normal** em **2 · Ajustes**; o `?` de cada parâmetro mostra a mesma ajuda. Na linha de comando, escreva `--set normal_strength=<valor>`, e repita `--set` para cada parâmetro.

## Todos os parâmetros

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| `normal_enabled` | `true` | — | Grava o normal map. *Dica:* Quase sempre ligado. *Afeta:* normal. |
| `normal_strength` | `4.0` | 0.0 … 40.0 | Multiplicador da inclinação (unidades de altura por pixel em reference_size). *Dica:* De 4 a 8 para a maioria; espuma e areia ficam bem perto de 6. *Afeta:* normal. |
| `normal_convention` | `"opengl"` | `opengl`, `directx` | opengl: verde para cima (Unity, Blender). directx: verde para baixo (Unreal). *Dica:* O Unity usa OpenGL. Errar aqui inverte a luz no relevo. *Afeta:* normal. |
| `normal_method` | `"sobel"` | `sobel`, `central` | Filtro de gradiente: sobel (mais suave) ou diferenças centrais (mais nítido). *Dica:* central para detalhe fino e nítido; sobel esconde ruído. *Afeta:* normal. |
| `normal_suffix_convention` | `false` | — | Nomeia o arquivo do normal pela convenção: &lt;prefixo&gt;_Normal_GL.png ou &lt;prefixo&gt;_Normal_DX.png (exportação standalone). *Dica:* Ligue quando a mesma pasta vai para engines diferentes: o nome diz qual verde é. *Afeta:* files. |

## Relacionados

- [Os mapas](../maps/index.md)
- [Perfis de engine](../export/profiles.md)
- [Parâmetros](../reference/params.md)
