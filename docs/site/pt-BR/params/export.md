<!-- Gerado por scripts/docs_reference.py: edite o código e rode o script. -->

# Parâmetros: Exportação

O conjunto de arquivos a gravar, por engine.

![O efeito do grupo Exportação](/images/app_export_profiles.jpg)

## TL;DR

1. Escolha **Avançado** e abra **Exportação** em **2 · Ajustes**.
2. Comece por `export_profile`.
3. Acompanhe o painel **Mapas**: este grupo muda files.
4. Para voltar atrás, use o botão ao lado de um parâmetro diferente do preset.

## Como usar

No app, escolha **Avançado** e abra **Exportação** em **2 · Ajustes**; o `?` de cada parâmetro mostra a mesma ajuda. Na linha de comando, escreva `--set export_profile=<valor>`, e repita `--set` para cada parâmetro.

## Todos os parâmetros

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| `export_profile` | `"standalone"` | `standalone`, `unity_urp`, `unity_hdrp`, `unreal`, `godot` | Arquivos a gravar (pbrgen/profiles.py): standalone = os mapas soltos escolhidos aqui; unity_urp, unity_hdrp, unreal, godot = o conjunto de material daquela engine, com o empacotamento de canais, a convenção do normal, a altura de 16 bits, um manifesto e notas de importação. *Dica:* Vai direto para uma engine? Escolha-a: os nomes, canais e o verde do normal saem certos e o &lt;prefixo&gt;_IMPORT_NOTES.md diz como importar. *Afeta:* files. |

## Relacionados

- [Perfis de engine](../export/profiles.md)
- [Exportando](../export/index.md)
- [Parâmetros](../reference/params.md)
