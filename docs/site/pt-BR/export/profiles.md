# Perfis de engine

Um **perfil de engine** grava o conjunto de arquivos que uma engine espera: os nomes dos arquivos, o empacotamento dos canais, a convenção do normal e o formato da altura. Ele também grava uma nota que explica como importar cada arquivo.

## TL;DR

1. Escolha a engine em **3 · Exportar**, ou adicione `--profile` ao comando.
2. Exporte, e copie os arquivos para o seu projeto.
3. Siga o `<prefix>_IMPORT_NOTES.md` para as configurações de cada textura.
4. Em **Mapas**, escolha **Arquivos do perfil** para vê-los antes de exportar.

## Os perfis {#list}

| Perfil | Arquivos | Normal | Canais empacotados |
| --- | --- | --- | --- |
| **Standalone** | Os mapas soltos que você marcar | À sua escolha | À sua escolha (`pack_*`) |
| **Unity 6 URP (Lit)** | `_BaseMap`, `_Normal`, `_MetallicSmoothness`, `_Occlusion`, `_Height` | OpenGL | R metallic, A smoothness |
| **Unity 6 HDRP (Lit)** | `_BaseColor`, `_Normal`, `_MaskMap`, `_Height` | OpenGL | R metallic, G AO, B máscara de detalhe, A smoothness |
| **Unreal Engine 5** | `T_<nome>_BC`, `_N`, `_ORM`, `_H` | DirectX | R AO, G roughness, B metallic |
| **Godot 4 (ORMMaterial3D)** | `_albedo`, `_normal`, `_orm`, `_height` (EXR) | OpenGL | R AO, G roughness, B metallic |

Quando um perfil é escolhido, as configurações que ele fixa (convenção, mapas, bits da altura) ficam travadas no painel, com uma linha que avisa isso.

## Notas de importação

Toda exportação com perfil inclui `<prefixo>_IMPORT_NOTES.md`: para cada arquivo, se ele é sRGB ou linear, o tipo de textura a escolher e onde ele entra no material. Siga a nota uma vez e o material fica igual à prévia.

## Vendo os arquivos do perfil

No painel **Mapas** da área Material (`1`), troque de **Mapas do pipeline** para **Arquivos do perfil** para ver os arquivos como serão gravados, com os canais empacotados.

## Linha de comando

```powershell
pbrokkr-cli generate rock.jpg -p photo_rock --profile unreal -o out\rock
```

## No Unity

- Defina o **Texture Type** do arquivo de normal como *Normal map*.
- Desmarque **sRGB** em todos os mapas, exceto o da cor (BaseMap / BaseColor).
- Importe a altura como uma textura de um canal e 16 bits (R16), para evitar degraus.

## Solução de problemas

| O que você vê | Por quê | Solução |
| --- | --- | --- |
| O relevo parece do avesso na engine | Foi usado o mapa de normal de outro perfil | Exporte de novo com o perfil dessa engine |
| As cores ou a aspereza ficam lavadas | Um mapa cinza foi importado como sRGB | Desmarque **sRGB** em todos os mapas, menos na cor |
| Um ajuste está travado | O perfil define o valor | Escolha *Standalone* para definir você mesmo |

## Relacionados

- [Exportando](index.md)
- [Arquivos e manifest](files.md)
- [Parâmetros: Exportação](../params/export.md)
- [Parâmetros: Empacotamento](../params/pack.md)
