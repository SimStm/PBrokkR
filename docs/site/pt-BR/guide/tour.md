# Tour pelo app

O app tem três áreas: uma para fazer o material, uma para a sua biblioteca e uma para exportar. Esta página diz para que serve cada parte.

![O app em inglês](/images/app_english.jpg)

## TL;DR

1. Trabalhe na área **Material**: **1 · Entrada**, depois **2 · Ajustes**.
2. Pressione `1`, `2` e `3` para ir às áreas **Material**, **Biblioteca** e **Exportar**.
3. Avalie o resultado na **Visualização 3D**, e cada mapa em **Mapas**.
4. Fique no **Simples** para oito controles, ou escolha **Avançado** para todos os parâmetros.
5. Pressione `Ctrl+K` e digite para achar qualquer comando.
6. Clique no `?` de um parâmetro para ler o que ele faz.

## As três áreas {#areas}

Os botões **Material**, **Biblioteca** e **Exportar** na barra superior mudam os painéis que estão na tela. O material é o mesmo nas três, então você pode ir e voltar sem perder nada.

| Área | Tecla | O que mostra |
| --- | --- | --- |
| **Material** | `1` | A entrada e os ajustes, a visualização 3D e os mapas. |
| **Biblioteca** | `2` | Seus materiais salvos e os exemplos, com a visualização 3D ao lado. |
| **Exportar** | `3` | As opções de exportação, a visualização 3D e o registro. |

![A área Library (Biblioteca), em inglês, no tema claro](/images/app_library_light.jpg)

As teclas não fazem nada enquanto você digita em um campo. As áreas também estão no menu **Exibir**.

## Barra superior

| Parte | O que faz |
| --- | --- |
| **Arquivo, Editar, Exibir, Ajuda** | Os menus. Toda ação do app está em um deles. |
| **Material, Biblioteca, Exportar** | As três áreas (`1`, `2`, `3`). |
| Abrir imagem, abrir material, salvar | Os três botões de ícone depois das áreas (`Ctrl+O`, `Ctrl+Shift+O`, `Ctrl+S`). |
| Nome do arquivo | A imagem ou o material que está aberto, com o tamanho. A marca **não salvo** ao lado quer dizer que há uma mudança fora do arquivo do material: veja [o rascunho automático](welcome.md). |
| **Simples / Avançado** | Oito controles simples, ou todos os parâmetros. |
| **Buscar comando** (`Ctrl+K`) | Digite algumas letras do que você quer. |
| Sol ou lua | Troca entre o tema claro e o escuro. |
| **EN** / **PT** | Troca o idioma da interface e da ajuda dos parâmetros. |
| O botão azul **Exportar** | Grava os arquivos (`Ctrl+E`), a partir de qualquer área. |

**Arquivo > Copiar a linha de comando (CLI)** copia o comando que dá o mesmo resultado. **Arquivo > Preferências…** (`Ctrl+,`) define a aparência, a pasta da biblioteca e mais: veja [Preferências](preferences.md). **Ajuda** tem os atalhos (`F1`), **Deixe seu Feedback** e **Sobre**.

## Os painéis

| Painel | O que tem nele |
| --- | --- |
| **1 · Entrada** | A imagem, o tipo de entrada e o gerador procedural. |
| **2 · Ajustes** | Os controles: simples ou avançados. |
| **3 · Exportar** | Engine, mapas, tamanho, pasta, pacote de textura e os arquivos que serão gravados. |
| **Visualização 3D** | O material em uma malha, com repetição, displacement e uma luz móvel. |
| **Mapas** | Todos os mapas do pipeline, ou os arquivos do perfil de engine escolhido, e avisos sobre a entrada. |
| **Biblioteca** | Seus materiais salvos por categoria, e os exemplos que acompanham o programa. |
| **Registro** | O que a última exportação gravou, e o tempo que cada etapa levou. |

Os painéis podem ser movidos, redimensionados, empilhados como abas e fechados: veja [Painéis e layouts](./panels-and-layouts.md).

## Avisos

Um cartão pequeno no canto inferior direito diz o que acabou de ser feito: um material salvo, arquivos exportados, um layout importado. Ele some sozinho depois de alguns segundos, e fica na tela enquanto o ponteiro está sobre ele. Depois de salvar ou exportar, ele tem um botão **Abrir pasta**. Um cartão vermelho, com um erro, fica até o problema acabar.

## A paleta de comandos

![A paleta de comandos](/images/app_command_palette.jpg)

Pressione `Ctrl+K`, digite parte do nome de um comando ("exp", "layout", "esfera") e pressione `Enter`. Cada linha mostra o atalho quando existe um, então a paleta também é onde você aprende os atalhos.

## Atalhos de teclado

| Atalho | Ação |
| --- | --- |
| `1`, `2`, `3` | Ir para a área Material, Biblioteca ou Exportar |
| `Ctrl+K` | Procurar um comando |
| `Ctrl+O` | Abrir imagem |
| `Ctrl+Shift+O` | Abrir material |
| `Ctrl+S` | Salvar material |
| `Ctrl+Shift+S` | Salvar material como |
| `Ctrl+E` | Exportar mapas |
| `Ctrl+,` | Preferências |
| `F1` | Atalhos de teclado |

**Ajuda > Atalhos de teclado** mostra a lista atual.

## Ajuda em cada parâmetro

No modo Avançado, cada parâmetro tem um botão `?`. Ele abre uma explicação curta, uma dica prática, a faixa típica e os mapas que o parâmetro muda. Os textos são os mesmos de [Parâmetros](../reference/params.md) e de `pbrokkr-cli params`.

![Modo avançado com a ajuda da força do normal aberta](/images/app_advanced_help.jpg)

## Depois de recarregar

A imagem aberta, o idioma e o modo ficam no endereço da página, então continuam lá depois de recarregar. Os ajustes que não foram salvos estão no [rascunho automático](welcome.md): um aviso oferece a recuperação.

## Solução de problemas

| O que você vê | Por quê | Solução |
| --- | --- | --- |
| Um painel não aparece | Ele é de outra área, ou foi fechado | Pressione `1`, `2` ou `3`, ou use **Exibir > Painéis** |
| Um parâmetro de foto não tem efeito | A entrada não é uma foto | Escolha o tipo certo em **1 · Entrada** |
| Uma exportação parece errada | A entrada pode ter um problema | Leia os avisos abaixo dos mapas, em **Mapas** |

## Relacionados

- [Boas-vindas e rascunho](welcome.md)
- [Seu primeiro material](first-material.md)
- [Painéis e layouts](panels-and-layouts.md)
- [Modo simples (macros)](../maps/simple-mode.md)
- [Modo avançado](../maps/advanced-mode.md)
