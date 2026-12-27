# Boas-vindas e rascunho

O PBrokkR abre com uma janela que leva você ao trabalho em um clique, e guarda um rascunho do que ainda não foi salvo.

![A janela de boas-vindas, em inglês: quatro jeitos de começar, seus materiais recentes e os exemplos](/images/app_welcome.jpg)

## TL;DR

1. Clique em **Abrir uma imagem** (Open an image) ou **Começar sem imagem** (Start without an image) para fazer algo novo.
2. Clique em **Continuar** (Continue) para voltar ao último material que você abriu ou salvou.
3. Clique em **Recuperar rascunho** (Recover the draft) para trazer de volta um trabalho que não foi salvo.
4. Procure a marca **não salvo** ao lado do nome do arquivo; `Ctrl+S` salva o material.
5. Abra a janela de novo quando quiser em **Arquivo > Boas-vindas…**.

## Jeitos de começar

| Botão | O que faz |
| --- | --- |
| **Abrir uma imagem** | Abre a janela de arquivos: uma foto, um mapa de altura ou um mapa de normal. |
| **Começar sem imagem** | Começa uma [altura procedural](../inputs/procedural.md): bolhas, cordas ou ondulações. |
| **Continuar** | Abre o último material que você abriu ou salvou. O nome dele fica embaixo do botão. |
| **Recuperar rascunho** | Traz de volta o trabalho não salvo. O nome e a hora do rascunho ficam embaixo do botão. |

Abaixo dos botões estão os seis materiais que você salvou por último e seis dos exemplos que acompanham o programa. Clique em um cartão para abri-lo, ou em **Ver todos** para ir à área **Biblioteca**. Um exemplo sem figura é um conjunto de ajustes para uma foto ou um mapa de altura: abra-o e depois dê uma imagem a ele. **Tutoriais** abre esta documentação.

## Desligando a janela

Desmarque **Mostrar ao abrir** no rodapé da janela, ou em **Arquivo > Preferências…**. **Arquivo > Boas-vindas…** continua abrindo a janela. Ela também não aparece quando você recarrega uma página que já tem uma imagem aberta.

## O rascunho automático

Quando algo na tela não está em nenhum arquivo de material, a barra de título mostra **não salvo** ao lado do nome do arquivo. Quatro segundos depois da sua última mudança, e também quando você fecha a janela, o PBrokkR grava um rascunho com todos os ajustes e a imagem que estava aberta.

Para trazê-lo de volta, use **Recuperar rascunho** na janela de boas-vindas ou **Arquivo > Recuperar rascunho**. Depois de recarregar a página, um aviso oferece a mesma coisa.

- Salvar o material apaga o rascunho, porque não sobra nada para recuperar.
- Abrir outro material mantém o rascunho até você mudar alguma coisa nele, então um clique errado não perde nada.
- Há um rascunho por biblioteca. Com duas janelas abertas, fica guardado o da última que você editou.

O rascunho é uma rede de segurança, não um lugar para guardar trabalho. Ele fica na pasta `.cache` da sua [biblioteca](library.md), e apagar essa pasta apaga o rascunho também.

## Solução de problemas

| O que você vê | Por quê | Solução |
| --- | --- | --- |
| **Recuperar rascunho** está cinza | Não há rascunho: o último trabalho foi salvo, ou nada foi mudado | Abra o material em **Seus materiais recentes** |
| Os ajustes voltaram sem a imagem | A cópia da imagem não está mais na pasta `.cache` | Abra a imagem de novo: os ajustes continuam |
| Um aviso diz que o rascunho não pôde ser gravado | A pasta da biblioteca está cheia, protegida contra gravação ou desconectada | Salve o material em outra pasta e depois confira a biblioteca em **Arquivo > Preferências…** |
| A janela não aparece no início | Ela foi desligada | **Arquivo > Boas-vindas…**, depois marque **Mostrar ao abrir** |

## Relacionados

- [Seu primeiro material](first-material.md)
- [Biblioteca e arquivos](library.md)
- [Preferências](preferences.md)
