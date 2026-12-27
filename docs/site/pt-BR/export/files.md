# Arquivos e manifest

Uma exportação grava os mapas e dois arquivos JSON: um para fazer os mesmos mapas de novo, e um que os descreve.

## TL;DR

1. Guarde o `<prefix>_params.json` ao lado das texturas: ele é a receita.
2. Rode `pbrokkr-cli generate <imagem> -p <prefix>_params.json` para ter os mesmos arquivos de novo.
3. Leia o `<prefix>_manifest.json` em um programa para saber o que cada arquivo guarda.
4. Com um perfil de engine, siga o `<prefix>_IMPORT_NOTES.md`.
5. Adicione `--sheet` para avaliar muitas exportações de relance.

## O que uma exportação grava {#list}

Uma exportação Standalone de `rock` grava:

```text
rock_Height.png        cinza de 16 bits
rock_Normal.png
rock_AO.png
rock_Curvature.png
rock_Cavity.png
rock_Roughness.png
rock_MaskMap.png       RGBA empacotado
rock_Albedo.png        quando a entrada é uma foto
rock_manifest.json
rock_params.json
```

Um perfil de engine muda os nomes e o conjunto ([Perfis de engine](./profiles.md)) e acrescenta `rock_IMPORT_NOTES.md`.

## `_params.json`: a receita

Todos os parâmetros usados nesta execução, em um único objeto JSON plano. Ele mesmo é um preset: passe-o de volta com `-p` e você obtém os mesmos arquivos de novo.

```powershell
pbrokkr-cli generate rock.jpg -p out\rock\rock_params.json -o out\rock_again
```

Guarde-o junto das texturas. Ele responde à pergunta "como isto foi feito?" seis meses depois.

## `_manifest.json`: a descrição

O que cada arquivo é, para os programas que leem o conjunto: nome do arquivo, o mapa que ele guarda, canais, profundidade de bits, espaço de cor (sRGB ou linear), a convenção do normal e a escala física, quando uma foi definida.

```json
{
  "generator": "pbrgen 1.0.0",
  "profile": "standalone",
  "output_prefix": "rock",
  "size": [1024, 1024],
  "normal_convention": "opengl",
  "files": [
    { "map": "height", "file": "rock_Height.png", "channels": "gray", "bit_depth": 16, "color_space": "linear" },
    { "map": "normal", "file": "rock_Normal.png", "channels": "RGB", "bit_depth": 8, "color_space": "linear" }
  ]
}
```

O exemplo está abreviado. Abra um manifest de verdade para ver todos os campos.

## Profundidade de bits e formatos

| Arquivo | Formato |
| --- | --- |
| Height | PNG de 16 bits por padrão; `height_bits = 8`, ou `height_format = exr_float` / `exr_half` |
| Slope | PNG de 16 bits |
| Todo o resto | PNG de 8 bits |

## A folha de contato

`--sheet` na linha de comando acrescenta `<prefixo>_sheet.png`: todos os mapas lado a lado, com legendas, mais o resultado iluminado repetido 2 por 2. É o jeito mais rápido de avaliar um lote sem abrir uma engine.

## Solução de problemas

| O que você vê | Por quê | Solução |
| --- | --- | --- |
| Não há arquivo `_Albedo` | A entrada não é uma foto | Ligue `albedo_enabled` para uma entrada colorida |
| A altura mostra degraus na engine | Ela foi importada em 8 bits | Importe como textura de 16 bits e um canal |
| Os nomes são diferentes desta lista | Um perfil de engine foi escolhido | Veja [Perfis de engine](./profiles.md) |

## Relacionados

- [Perfis de engine](profiles.md)
- [Exportando](index.md)
- [Linha de comando](../reference/cli.md)
