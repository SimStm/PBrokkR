# Painéis e layouts

A janela é feita de painéis que você arruma como em um programa de desktop.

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

A arrumação é lembrada quando você fecha o app.

## Layouts prontos

**Exibir > Layout** tem três:

| Layout | Use quando |
| --- | --- |
| **Padrão** | Trabalho do dia a dia: passos à esquerda, a visualização no meio, mapas à direita e a biblioteca embaixo. |
| **Clássico** | Você prefere a arrumação anterior: uma coluna de passos e uma visualização grande. |
| **Comparar** | Você quer a visualização e um mapa grande lado a lado. |

| Clássico | Comparar |
| --- | --- |
| ![O layout clássico](/images/app_layout_classic.jpg) | ![O layout de comparação](/images/app_layout_compare.jpg) |

## Seus próprios layouts

1. Arrume os painéis.
2. Use **Exibir > Layout > Salvar o layout como…** e dê um nome.

Ele passa a aparecer em **Exibir > Layout** e na paleta de comandos. **Gerenciar layouts…** renomeia e apaga.

Um layout é um pequeno arquivo JSON na pasta `layouts` da sua biblioteca. **Exportar layout…** grava o layout atual em
qualquer pasta. **Importar layout…** lê um de qualquer pasta, então um layout pode ser copiado para outro computador
ou compartilhado.

```json
{
  "format": "pbrgen-layout",
  "version": 1,
  "name": "Wide preview",
  "layout": { "kind": "split", "dir": "row", "sizes": [25, 75], "children": [] }
}
```

Um arquivo que cita painéis que não existem, ou que foi escrito por uma versão mais nova, é recusado com uma mensagem
que explica o motivo. O seu layout atual continua como estava.
