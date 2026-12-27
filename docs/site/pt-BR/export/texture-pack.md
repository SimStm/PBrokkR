# Pacote de textura (.pbrpack)

Um **pacote de textura** é um arquivo que guarda um material inteiro: os mapas, o manifest que os descreve e um pequeno descritor. O AskrGarden (o gerador de árvores) o importa em um passo e preenche todos os slots de um nó de material PBR, com o espaço de cor e a convenção de normal corretos.

## TL;DR

1. Em **3 · Exportar**, marque **Gerar o pacote**.
2. Escolha o **Tipo**: genérico, casca, folha ou chão.
3. Exporte: o `<prefix>.pbrpack` aparece ao lado dos mapas.
4. No AskrGarden, importe-o em um node de material PBR.

## Fazendo um

No painel Exportar, marque **Gerar o pacote** e escolha um **Tipo**:

| Tipo | Para | O que o importador assume |
| --- | --- | --- |
| **Genérico** (generic) | Qualquer coisa | Opaco, de um lado só |
| **Casca** (bark) | Troncos e galhos | Opaco, de um lado só |
| **Folha** (leaf) | Folhas e frondes | Recortado pelo alfa do albedo, dos dois lados |
| **Chão** (ground) | Solo, rocha, terreno | Opaco, de um lado só |

O pacote é gravado junto dos mapas como `<prefixo>.pbrpack`. Os arquivos soltos também são gravados. Um pacote só guarda mapas PNG, então não está disponível com o perfil Godot nem com altura em EXR.

```powershell
pbrokkr-cli generate --kind procedural -p proc_ropes --pack bark -o out\bark
```

## Opções

| Parâmetro | Significado |
| --- | --- |
| `texpack_name` | Nome do material e da pasta onde o pacote é desempacotado. Vazio = o prefixo dos arquivos. |
| `texpack_alpha_mode` | `auto` (o que o tipo diz), `opaque` ou `mask` |
| `texpack_alpha_cutoff` | O alfa abaixo deste valor é cortado no modo `mask` |
| `texpack_double_sided` | `auto`, `on` ou `off` |
| `texpack_atlas` | Regiões do atlas de folhas, quando uma imagem tem várias folhas: retângulos `u0, v0, u1, v1` separados por `;` |
| `texpack_translucency` | Quanta luz atravessa (folhas), de 0 a 1 |

## O que tem dentro

Um pacote é um zip comum com uma lista simples de arquivos:

```text
bark.pbrpack
  pbrpack.json            para que serve o conjunto, configurações de alfa e dois lados
  bark_manifest.json      cada mapa: arquivo, canais, profundidade de bits, espaço de cor
  bark_Height.png
  bark_Normal.png
  ...
```

```json
{
  "format": "pbrpack",
  "pack_version": 1,
  "generator": "pbrgen 1.0.0",
  "name": "bark",
  "kind": "bark",
  "manifest": "bark_manifest.json"
}
```

Os mesmos parâmetros sempre produzem o mesmo pacote, byte a byte, então um pacote pode ser guardado em controle de versão e comparado.

## Solução de problemas

| O que você vê | Por quê | Solução |
| --- | --- | --- |
| O pacote não está disponível | O perfil da Godot, ou uma altura em EXR, está escolhido | Escolha outro perfil, ou uma altura em PNG |
| As folhas são retângulos cheios | O tipo não é folha, ou o albedo não tem alpha | Escolha **Folha** e use uma imagem de fundo transparente |
| As folhas só aparecem de um lado | `texpack_double_sided` está desligado | Mude para `on` ou `auto` |

## Relacionados

- [Parâmetros: Pacote de textura](../params/texture-pack.md)
- [Trabalhando com outros apps do Forge](forge-apps.md)
- [Exportando](index.md)
