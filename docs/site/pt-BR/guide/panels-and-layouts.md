# Painéis e layouts

A janela é feita de painéis que você arruma como em um programa de desktop. Cada [área](tour.md#areas) (Material, Biblioteca, Exportar) guarda a própria arrumação.

## TL;DR

1. Arraste uma aba para mover o painel; a área azul mostra onde ele vai ficar.
2. Arraste a borda entre dois painéis para redimensionar.
3. Dê duplo clique em uma aba para ver um painel sozinho, e de novo para voltar.
4. Traga de volta um painel fechado em **Exibir > Painéis**.
5. Guarde uma organização em **Exibir > Layout > Salvar o layout como…**.
6. Desfaça uma bagunça com **Exibir > Restaurar os painéis desta área**.

## Mexendo nas coisas

| Para fazer isto | Faça isto |
| --- | --- |
| Deixar um painel mais largo ou mais alto | Arraste a borda entre dois painéis. Os vizinhos cedem espaço: quando o ao lado chega ao mínimo, o seguinte encolhe. |
| Empilhar dois painéis como abas | Arraste uma aba até a barra de abas de outro grupo. |
| Colocar um painel ao lado de outro | Arraste a aba para a metade esquerda, direita, de cima ou de baixo daquele painel. |
| Dar a um painel um lado inteiro da janela | Arraste a aba até a borda da janela. A área azul mostra onde ele vai ficar. |
| Ver um painel sozinho | Dê um duplo clique na aba dele. Dê outro duplo clique para voltar. |
| Fechar um painel | Clique no `×` da aba. |
| Trazer de volta um painel fechado | **Exibir > Painéis**, ou a paleta de comandos ("Painel: …"). |

A arrumação de cada área é lembrada quando você fecha o app. **Exibir > Restaurar os painéis desta área** devolve a área aberta ao estado inicial e não mexe nas outras duas.

## Layouts prontos

Um layout muda os painéis da área que está aberta. **Exibir > Layout** tem três:

| Layout | Use quando |
| --- | --- |
| **Completo** (Complete) | Você quer todos os painéis em uma tela: passos à esquerda, a visualização no meio, mapas à direita e a biblioteca embaixo. |
| **Clássico** (Classic) | Você prefere a primeira arrumação do app: os três passos em uma coluna e uma visualização grande. |
| **Comparar** (Compare) | Você quer a visualização e um mapa grande lado a lado. |

| Clássico | Comparar |
| --- | --- |
| ![O layout clássico](/images/app_layout_classic.jpg) | ![O layout de comparação](/images/app_layout_compare.jpg) |

## Seus próprios layouts

1. Arrume os painéis.
2. Use **Exibir > Layout > Salvar o layout como…** e dê um nome.

Ele passa a aparecer em **Exibir > Layout** e na paleta de comandos. **Gerenciar layouts…** renomeia e apaga.

Um layout é um pequeno arquivo JSON na pasta `layouts` da sua biblioteca. **Exportar layout…** grava o layout atual em qualquer pasta. **Importar layout…** lê um de qualquer pasta, então um layout pode ser copiado para outro computador ou compartilhado.

```json
{
  "format": "pbrgen-layout",
  "version": 1,
  "name": "Wide preview",
  "layout": { "kind": "split", "dir": "row", "sizes": [25, 75], "children": [] }
}
```

Um arquivo que cita painéis que não existem, ou que foi escrito por uma versão mais nova, é recusado com uma mensagem que explica o motivo. O seu layout atual continua como estava.

## Solução de problemas

| O que você vê | Por quê | Solução |
| --- | --- | --- |
| Um painel sumiu | Ele está em outra área, foi fechado, ou outro está sozinho na tela | Pressione `1`, `2` ou `3`, use **Exibir > Painéis**, ou duplo clique na aba que ocupa a janela |
| Um arquivo de layout é recusado | Ele cita um painel que não existe, ou foi gravado por uma versão mais nova | Leia a mensagem, depois atualize o PBrokkR ou exporte o layout de novo |

## Relacionados

- [Tour pelo app](tour.md)
- [Biblioteca e arquivos](library.md)
- [Preferências](preferences.md)
