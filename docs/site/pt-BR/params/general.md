<!-- Gerado por scripts/docs_reference.py: edite o código e rode o script. -->

# Parâmetros: Geral

O tamanho em que o pipeline trabalha e o começo do nome dos arquivos.

## TL;DR

1. Escolha **Avançado** e abra **Geral** em **2 · Ajustes**.
2. Comece por `resize` e `output_prefix`.
3. Acompanhe o painel **Mapas**: este grupo muda height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed, albedo, files.
4. Para voltar atrás, use o botão ao lado de um parâmetro diferente do preset.

## Como usar

No app, escolha **Avançado** e abra **Geral** em **2 · Ajustes**; o `?` de cada parâmetro mostra a mesma ajuda. Na linha de comando, escreva `--set resize=<valor>`, e repita `--set` para cada parâmetro.

## Todos os parâmetros

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| `reference_size` | `1024` | 0 … 4096 | Largura (px) em que os parâmetros em pixels e a força do normal são definidos. 0 desliga a escala (parâmetros em pixels brutos). *Dica:* Deixe em 1024: o mesmo preset dá o mesmo visual em 512, 1024 ou 4096. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed. |
| `resize` | `0` | 0 … 4096 | Recorta o centro num quadrado e redimensiona para este tamanho antes de processar. 0 mantém o tamanho da entrada. *Dica:* Use 1024 ou 2048 para fotos enormes: fica muito mais rápido. *Afeta:* height, normal, ao, curvature, cavity, roughness, smoothness, mask, packed, albedo. |
| `output_prefix` | `"Texture"` | — | Prefixo dos arquivos: &lt;prefixo&gt;_Height.png, &lt;prefixo&gt;_Normal.png, ... *Dica:* Vazio ou 'Texture' usa o nome do arquivo de entrada. *Afeta:* files. |

## Relacionados

- [Exportando](../export/index.md)
- [Arquivos e manifest](../export/files.md)
- [Parâmetros](../reference/params.md)
