<!-- Gerado por scripts/docs_reference.py: edite o código e rode o script. -->

# Parâmetros: Pacote de textura

O arquivo único que leva um material inteiro para o AskrGarden.

## TL;DR

1. Escolha **Avançado** e abra **Pacote de textura** em **2 · Ajustes**.
2. Comece por `texpack_enabled` e `texpack_kind`.
3. Acompanhe o painel **Mapas**: este grupo muda files.
4. Para voltar atrás, use o botão ao lado de um parâmetro diferente do preset.

## Como usar

No app, escolha **Avançado** e abra **Pacote de textura** em **2 · Ajustes**; o `?` de cada parâmetro mostra a mesma ajuda. Na linha de comando, escreva `--set texpack_enabled=<valor>`, e repita `--set` para cada parâmetro.

## Todos os parâmetros

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| `texpack_enabled` | `false` | — | Também grava &lt;prefixo&gt;.pbrpack: um arquivo só (um zip com o manifesto, os mapas PNG e um descritor pequeno) que o AskrGarden importa num node PBR Material de uma vez. *Dica:* Ligue quando a textura vai para uma árvore, arbusto ou chão do AskrGarden: lá é só 'Importar pacote de texturas'. *Afeta:* files. |
| `texpack_kind` | `"generic"` | `generic`, `bark`, `leaf`, `ground` | Para que serve o conjunto. Só escolhe os padrões de material que o importador aplica: casca (bark) e chão (ground) opacos e de uma face; folha (leaf) recortada (mask, corte 0,5) e de duas faces; generic não define nada. *Dica:* Casca de árvore: bark. Folhas com fundo transparente: leaf. *Afeta:* files. |
| `texpack_name` | `""` | — | Nome do material e da pasta onde o pacote é aberto (letras, dígitos, '.', '_', '-'). Vazio = o prefixo dos arquivos. *Dica:* Deixe vazio, a não ser que o material deva ter outro nome que os arquivos. *Afeta:* files. |
| `texpack_alpha_mode` | `"auto"` | `auto`, `opaque`, `mask` | Alfa do material: opaque (opaco), mask (recortado pelo alfa do albedo) ou auto (o que o tipo do pacote diz). *Dica:* auto serve quase sempre; force mask numa folha marcada como generic. *Afeta:* files. |
| `texpack_alpha_cutoff` | `0.5` | 0.0 … 1.0 | Alfa abaixo deste valor é recortado quando o modo de alfa é mask (0..1). *Dica:* 0,5 é o usual; baixe para folhas finas que somem de longe. *Afeta:* files. |
| `texpack_double_sided` | `"auto"` | `auto`, `on`, `off` | Renderiza as duas faces: on (sim), off (não) ou auto (o que o tipo do pacote diz). *Dica:* Folhas e panos: on. Casca e chão: off. *Afeta:* files. |
| `texpack_atlas` | `""` | — | Regiões do atlas de folhas: retângulos 'u0, v0, u1, v1' dentro de 0..1 separados por ';' (v para baixo como no glTF, a base da folha em v1), por exemplo '0,0,0.5,1; 0.5,0,1,1'. Vazio = a textura inteira é uma folha. *Dica:* Só para texturas com várias folhas lado a lado. *Afeta:* files. |
| `texpack_translucency` | `0.0` | 0.0 … 1.0 | Quanto de luz atravessa o material (folhas), 0..1. 0 = não é gravado. *Dica:* De 0,3 a 0,6 dá o brilho de folha contra o sol. *Afeta:* files. |

## Relacionados

- [Pacote de textura (.pbrpack)](../export/texture-pack.md)
- [Parâmetros](../reference/params.md)
