# Preferências

**Arquivo > Preferências…** (`Ctrl+,`) define a aparência do app, a pasta da sua biblioteca, os outros apps do Forge e os painéis.

![As preferências em inglês, abertas na aba General (Geral)](/images/app_preferences.jpg)

## TL;DR

1. Pressione `Ctrl+,` e escolha uma aba: **Geral** (General), **Biblioteca** (Library), **Apps do Forge** (Forge apps) ou **Painéis** (Panels).
2. Em **Geral**, escolha o idioma, o tema e a densidade.
3. Em **Biblioteca**, escolha a pasta que guarda seus materiais e exportações.
4. Em **Apps do Forge**, veja quais outros apps do Forge foram achados neste computador.
5. Feche a janela: toda mudança vale na hora.

## Geral

| Ajuste | Padrão | O que faz |
| --- | --- | --- |
| **Idioma** (Language) | Português | O idioma da interface e da ajuda dos parâmetros. |
| **Tema** (Theme) | **Escuro** | **Escuro**, **Claro**, ou **Do sistema** para seguir a configuração do computador. |
| **Densidade** (Density) | **Normal** | **Compacta** diminui as barras, os botões e as linhas, e cabe mais em uma tela pequena. |
| **Modo de ajuste** (Adjustment mode) | **Simples** | Oito controles simples (**Simples**) ou todos os parâmetros (**Avançado**). |
| **Boas-vindas** (Welcome) | Ligado | Mostra a [janela de boas-vindas](welcome.md) quando o app abre. |

O idioma, o tema e o modo também têm um botão na barra superior. O botão de sol ou lua troca entre claro e escuro.

## Biblioteca

A **Pasta da biblioteca** é onde ficam seus materiais, exportações, layouts e miniaturas. **Alterar…** escolhe outra pasta, **Usar o padrão** volta para `Documents/PBrokkR`, e **Abrir pasta** mostra a pasta no gerenciador de arquivos. Os arquivos que já estão na pasta antiga continuam lá. Veja [Biblioteca e arquivos](library.md).

## Apps do Forge

Esta aba lista os outros apps do SIMSDEV Forge neste computador, como o AskrGarden e o YmirLand, com a pasta e o jeito como cada um foi achado. Se um app está em um lugar fora do comum, **Ligar uma pasta…** aponta o PBrokkR para ele, e **Desligar** desfaz isso. **Conferir versões** pergunta a cada app qual é a versão dele. Veja [Trabalhando com outros apps do Forge](../export/forge-apps.md).

## Painéis

**Restaurar os painéis desta área** devolve a área aberta à arrumação original e não mexe nas outras áreas. **Gerenciar layouts…** abre a lista de layouts que você salvou. Veja [Painéis e layouts](panels-and-layouts.md).

## Onde as escolhas ficam guardadas

A pasta da biblioteca e os apps ligados ficam no arquivo de configurações do PBrokkR. A aparência, o idioma, o modo e os painéis são guardados pelo navegador que desenha a janela, para o endereço do app. Se você iniciar o PBrokkR em outra porta, eles começam de novo com os padrões.

## Solução de problemas

| O que você vê | Por quê | Solução |
| --- | --- | --- |
| A pasta da biblioteca volta depois de reiniciar | O app foi iniciado com `--library`, que vale por uma sessão | Inicie sem `--library` e depois mude a pasta |
| O tema e o idioma voltaram ao padrão | O app abriu em outra porta ou em outro navegador | Escolha de novo, ou inicie na porta de sempre |
| Um app do Forge não está na lista | Ele nunca rodou neste computador, ou está em uma pasta fora do comum | Abra esse app uma vez, ou use **Ligar uma pasta…** |

## Relacionados

- [Tour pelo app](tour.md)
- [Biblioteca e arquivos](library.md)
- [Painéis e layouts](panels-and-layouts.md)
- [Trabalhando com outros apps do Forge](../export/forge-apps.md)
