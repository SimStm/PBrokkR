# Tour pelo app

A janela tem as etapas, a visualização 3D, os mapas e a sua biblioteca. Esta página diz para que serve cada parte.

![O app em inglês](/images/app_english.jpg)

## TL;DR

1. Siga os painéis em ordem: **1 · Entrada**, **2 · Ajustes** e **3 · Exportar**.
2. Avalie o resultado na **Visualização 3D**, e cada mapa em **Mapas**.
3. Fique no **Simples** para oito controles, ou escolha **Avançado** para todos os parâmetros.
4. Pressione `Ctrl+K` e digite para achar qualquer comando.
5. Clique no `?` de um parâmetro para ler o que ele faz.

## Barra superior

| Parte | O que faz |
| --- | --- |
| **Arquivo, Editar, Exibir, Ajuda** | Os menus. Toda ação do app está em um deles. |
| Abrir imagem, abrir material, salvar | Os três botões de ícone depois dos menus (`Ctrl+O`, `Ctrl+Shift+O`, `Ctrl+S`). |
| Nome do arquivo | A imagem ou o material que está aberto, com o tamanho. |
| **Simples / Avançado** | Oito controles simples, ou todos os parâmetros. |
| **Buscar comando** (`Ctrl+K`) | Digite algumas letras do que você quer. |
| **EN** / **PT** | Troca o idioma da interface e da ajuda dos parâmetros. |
| **Exportar** | Grava os arquivos (`Ctrl+E`). |

**Arquivo > Copiar a linha de comando (CLI)** copia o comando que dá o mesmo resultado. **Arquivo > Preferências** (`Ctrl+,`) define a pasta da biblioteca, o idioma e o modo de ajuste; **Ajuda** tem os atalhos (`F1`), **Deixe seu Feedback** e **Sobre**.

## Os painéis

| Painel | O que tem nele |
| --- | --- |
| **1 · Entrada** | A imagem, o tipo de entrada e o gerador procedural. |
| **2 · Ajustes** | Os controles: simples ou avançados. |
| **3 · Exportar** | Engine, mapas, tamanho, pasta, pacote de textura e os arquivos que serão gravados. |
| **Visualização 3D** | O material em uma malha, com repetição, displacement e uma luz móvel. |
| **Mapas** | Todos os mapas do pipeline, ou os arquivos do perfil de engine escolhido. |
| **Biblioteca** | Seus materiais salvos por categoria, e os exemplos que acompanham o programa. |
| **Registro** | O que a última exportação gravou, o tempo de cada etapa e avisos sobre a entrada. |

Os painéis podem ser movidos, redimensionados, empilhados como abas e fechados: veja [Painéis e layouts](./panels-and-layouts.md).

## A paleta de comandos

![A paleta de comandos](/images/app_command_palette.jpg)

Pressione `Ctrl+K`, digite parte do nome de um comando ("exp", "layout", "esfera") e pressione `Enter`. Cada linha mostra o atalho quando existe um, então a paleta também é onde você aprende os atalhos.

## Atalhos de teclado

| Atalho | Ação |
| --- | --- |
| `Ctrl+K` | Procurar um comando |
| `Ctrl+O` | Abrir imagem |
| `Ctrl+Shift+O` | Abrir material |
| `Ctrl+S` | Salvar material |
| `Ctrl+Shift+S` | Salvar material como |
| `Ctrl+E` | Exportar mapas |
| `Ctrl+,` | Preferências |

**Ajuda > Atalhos de teclado** mostra a lista atual.

## Ajuda em cada parâmetro

No modo Avançado, cada parâmetro tem um botão `?`. Ele abre uma explicação curta, uma dica prática, a faixa típica e os mapas que o parâmetro muda. Os textos são os mesmos de [Parâmetros](../reference/params.md) e de `pbrokkr-cli params`.

![Modo avançado com a ajuda da força do normal aberta](/images/app_advanced_help.jpg)

## A barra de endereço guarda o estado

O modo, o idioma, a malha, a repetição, o preset e os valores dos controles simples ficam na URL. Recarregue a página e você volta onde estava. Copie o endereço para voltar à mesma vista mais tarde.

## Solução de problemas

| O que você vê | Por quê | Solução |
| --- | --- | --- |
| Um painel não aparece | Ele foi fechado | **Exibir > Painéis** |
| Um parâmetro de foto não tem efeito | A entrada não é uma foto | Escolha o tipo certo em **1 · Entrada** |
| Uma exportação parece errada | A entrada pode ter um problema | Leia os avisos em **Registro** |

## Relacionados

- [Seu primeiro material](first-material.md)
- [Painéis e layouts](panels-and-layouts.md)
- [Modo simples (macros)](../maps/simple-mode.md)
- [Modo avançado](../maps/advanced-mode.md)
