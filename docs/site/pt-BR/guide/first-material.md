# Seu primeiro material

Dez minutos, de uma foto até os arquivos na sua engine. Abra o app primeiro ([Instalar e executar](./install.md)).

## TL;DR

1. Clique em **Abrir uma imagem** na janela de boas-vindas e confira o tipo que o PBrokkR adivinhou.
2. Na **Visualização 3D**, ajuste a repetição para 2 ou 3 e procure uma emenda.
3. Em **2 · Ajustes**, mude primeiro a **Profundidade do relevo**; ligue **Tornar repetível** se aparecer uma emenda.
4. Salve com `Ctrl+S`.
5. Pressione `3` para ir à área **Exportar**, escolha a engine e aperte **Exportar em resolução final** (`Ctrl+E`).

## 1. Dê uma imagem a ele

O app abre com a [janela de boas-vindas](welcome.md): clique em **Abrir uma imagem** e escolha uma. Depois disso, solte uma imagem em qualquer lugar da janela ou use **Arquivo > Abrir imagem…** (`Ctrl+O`).

O PBrokkR mostra o painel **1 · Entrada**, olha a imagem e adivinha o que ela é: um **mapa de altura** (cinza, branco é alto), uma **foto** ou um **mapa de normal** (aquele azul-arroxeado). O palpite aparece como um cartão selecionado. Se estiver errado, clique no cartão certo.

Sem imagem à mão? Clique em **Começar sem imagem** na janela de boas-vindas, ou no cartão **Gerar (procedural)**, e você recebe uma altura feita do nada. Veja [Alturas procedurais](../inputs/procedural.md).

Observe o relevo mudar no plano e a luz percorrer a esfera. Compare os reflexos nas bordas das pedras.

<video controls muted playsinline preload="metadata" width="100%" src="/pbrokkr/docs/relief.mp4"></video>

## 2. Olhe o resultado

A **Visualização 3D** mostra o material em um plano, iluminado por uma luz que você pode mover.

- Arraste para girar a vista, use a roda para dar zoom e `Shift` + arrastar para mover a luz.
- **Malha e repetição** muda a forma (plano, esfera, cubo, cilindro) e quantas vezes a textura se repete. Coloque 2 ou 3 repetições: é assim que você enxerga uma emenda.

O painel **Mapas**, à direita, mostra todos os mapas. Clique em um para vê-lo grande.

## 3. Ajuste

Abra **2 · Ajustes**. No modo **Simples** há oito controles, cada um com o nome do que você vê:

![Três valores do controle de profundidade do relevo](/images/cmp_macro_relief_depth.jpg)

Comece por **Profundidade do relevo**, depois **Grão fino × formas grandes**. Se a textura mostra uma emenda quando se repete, ligue **Tornar repetível**. Cada controle é explicado em [Modo simples](../maps/simple-mode.md).

Precisa de mais? Troque para **Avançado** no topo: todos os parâmetros estão lá, cada um com um botão `?` que o explica.

## 4. Salve

**Arquivo > Salvar material** (`Ctrl+S`) pede um nome e uma categoria, e guarda o material na sua biblioteca com uma miniatura. Pressione `2` para vê-lo na área **Biblioteca**; clique no cartão dele para abri-lo de novo.

Enquanto você não salva, a barra de título mostra **não salvo** e o PBrokkR guarda um [rascunho automático](welcome.md), então fechar a janela sem querer não perde o trabalho.

![A janela de salvar: nome, categoria com sugestões e o lugar onde o arquivo vai ficar](/images/app_save_material.jpg)

## 5. Exporte

Pressione `3` ou clique em **Exportar** ao lado de **Biblioteca** na barra superior para ir à área Exportar.

1. Escolha a **Engine / destino**: Unity URP, Unity HDRP, Unreal Engine 5, Godot 4, ou *Standalone* para mapas soltos.
2. Confira a lista **Arquivos que serão gravados**.
3. Clique em **Exportar em resolução final** (`Ctrl+E`).

![O painel de exportação com o perfil do Unreal Engine 5 e a lista de arquivos](/images/app_export_profiles.jpg)

Os arquivos vão para `exports/<nome>` na sua biblioteca, a menos que você escolha outra pasta. Junto dos mapas você recebe `*_IMPORT_NOTES.md`, que explica como configurar cada textura naquela engine.

O botão de exportar fica cinza depois de uma exportação e continua cinza até você mudar alguma coisa: não há nada novo para gravar.

## A mesma coisa na linha de comando

**Arquivo > Copiar a linha de comando (CLI)** coloca na área de transferência o comando equivalente. Um exemplo típico:

```powershell
pbrokkr-cli generate rock.jpg -p photo_rock --macro relief_depth=1.4 --profile unreal -o out\rock
```

## Solução de problemas

| O que você vê | Por quê | Solução |
| --- | --- | --- |
| O relevo parece do avesso | Escuro significa alto na sua imagem, ou um mapa de normal foi lido na convenção errada | Ligue **Inverter relevo**, ou mude `input_normal_convention` |
| Há uma linha onde a textura se repete | A entrada não repete sem emenda | Ligue **Tornar repetível** |
| A superfície mostra degraus | A altura é uma imagem de 8 bits | Use um PNG de 16 bits, ou aumente `height_dequantize_blur` para cerca de 0.5 |
| O botão de exportar está cinza | Nada mudou desde a última exportação | Mude algo, ou use os arquivos que já estão lá |

## Relacionados

- [Modo simples (macros)](../maps/simple-mode.md)
- [Fazendo a textura repetir](../inputs/seamless.md)
- [Perfis de engine](../export/profiles.md)
- [Biblioteca e arquivos](library.md)
