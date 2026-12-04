# Arquivos e manifest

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

Um perfil de engine muda os nomes e o conjunto ([Perfis de engine](/pt-BR/export/profiles)) e acrescenta
`rock_IMPORT_NOTES.md`.

## `_params.json`: a receita

Todos os parâmetros usados nesta execução, em um único objeto JSON plano. Ele mesmo é um preset: passe-o de volta com
`-p` e você obtém os mesmos arquivos de novo.

```powershell
.\pbrgen.cmd generate rock.jpg -p out\rock\rock_params.json -o out\rock_again
```

Guarde-o junto das texturas. Ele responde à pergunta "como isto foi feito?" seis meses depois.

## `_manifest.json`: a descrição

O que cada arquivo é, para os programas que leem o conjunto: nome do arquivo, o mapa que ele guarda, canais,
profundidade de bits, espaço de cor (sRGB ou linear), a convenção do normal e a escala física, quando uma foi
definida.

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

`--sheet` na linha de comando acrescenta `<prefixo>_sheet.png`: todos os mapas lado a lado, com legendas, mais o
resultado iluminado repetido 2 por 2. É o jeito mais rápido de avaliar um lote sem abrir uma engine.
