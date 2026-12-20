# Seu primeiro material

Dez minutos, de uma foto até os arquivos na sua engine. Abra o app primeiro ([Instalar e executar](/pt-BR/guide/install)).

## 1. Dê uma imagem a ele

Vá ao painel **1 · Entrada** e solte uma imagem nele, ou use **Arquivo > Abrir imagem…** (`Ctrl+O`).

O PBrokkR olha a imagem e adivinha o que ela é: um **mapa de altura** (cinza, branco é alto), uma **foto** ou um
**mapa de normal** (aquele azul-arroxeado). O palpite aparece como um cartão selecionado. Se estiver errado, clique no
cartão certo.

Sem imagem à mão? Clique no cartão **Gerar (procedural)** e você recebe uma altura feita do nada. Veja
[Alturas procedurais](/pt-BR/inputs/procedural).

Observe o relevo mudar no plano e a luz percorrer a esfera. Compare os reflexos nas bordas das pedras.

<video controls muted playsinline preload="metadata" width="100%" src="/pbrokkr/docs/relief.mp4"></video>

## 2. Olhe o resultado

A **Visualização 3D** mostra o material em um plano, iluminado por uma luz que você pode mover.

- Arraste para girar a vista, use a roda para dar zoom e `Shift` + arrastar para mover a luz.
- **Malha e repetição** muda a forma (plano, esfera, cubo, cilindro) e quantas vezes a textura se repete. Coloque 2
  ou 3 repetições: é assim que você enxerga uma emenda.

O painel **Mapas**, à direita, mostra todos os mapas. Clique em um para vê-lo grande.

## 3. Ajuste

Abra **2 · Ajustes**. No modo **Simples** há oito controles, cada um com o nome do que você vê:

![Três valores do controle de profundidade do relevo](/images/cmp_macro_relief_depth.jpg)

Comece por **Profundidade do relevo**, depois **Grão fino × formas grandes**. Se a textura mostra uma emenda quando
se repete, ligue **Tornar repetível**. Cada controle é explicado em [Modo simples](/pt-BR/maps/simple-mode).

Precisa de mais? Troque para **Avançado** no topo: todos os parâmetros estão lá, cada um com um botão `?` que o
explica.

## 4. Salve

**Arquivo > Salvar material** (`Ctrl+S`) pede um nome e uma categoria, e guarda o material na sua biblioteca com uma
miniatura. Ele aparece no painel **Biblioteca**, e você pode abri-lo de novo quando quiser com um duplo clique.

![A janela de salvar: nome, categoria com sugestões e o lugar onde o arquivo vai ficar](/images/app_save_material.jpg)

## 5. Exporte

Abra **3 · Exportar**.

1. Escolha a **Engine / destino**: Unity URP, Unity HDRP, Unreal Engine 5, Godot 4, ou *Standalone* para mapas soltos.
2. Confira a lista **Arquivos que serão gravados**.
3. Clique em **Exportar em resolução final** (`Ctrl+E`).

![O painel de exportação com o perfil do Unreal Engine 5 e a lista de arquivos](/images/app_export_profiles.jpg)

Os arquivos vão para `exports/<nome>` na sua biblioteca, a menos que você escolha outra pasta. Junto dos mapas você
recebe `*_IMPORT_NOTES.md`, que explica como configurar cada textura naquela engine.

O botão de exportar fica cinza depois de uma exportação e continua cinza até você mudar alguma coisa: não há nada
novo para gravar.

## A mesma coisa na linha de comando

**Arquivo > Copiar a linha de comando (CLI)** coloca na área de transferência o comando equivalente. Um exemplo típico:

```powershell
pbrokkr-cli generate rock.jpg -p photo_rock --macro relief_depth=1.4 --profile unreal -o out\rock
```
