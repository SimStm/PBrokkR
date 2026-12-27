# Biblioteca e arquivos

A **biblioteca** é uma pasta do seu computador onde o PBrokkR guarda o que você faz. Você escolhe onde ela fica.

## TL;DR

1. Salve um material com `Ctrl+S` e dê a ele um nome e uma **categoria**.
2. Pressione `2` para ir à área **Biblioteca** e clique em um cartão para abri-lo de novo.
3. Encontre seus arquivos em `Documents/PBrokkR`; mude a pasta em **Arquivo > Preferências**.
4. Copie o arquivo de um material para compartilhar: ele guarda os parâmetros, com uma cópia da imagem ao lado.

## Onde ela fica

O padrão é `Documents/PBrokkR`. Mude em **Arquivo > Preferências…** (`Ctrl+,`), ou inicie o app com `--library <pasta>` para uma sessão. Mudar a pasta não move os arquivos que já estão na antiga.

```text
PBrokkR/
  materials/<category>/<name>.json          um material salvo
  materials/<category>/<name>_source.png    a imagem de onde ele veio (uma cópia)
  exports/<name>/                           mapas exportados
  layouts/<name>.json                       layouts da janela
  thumbnails/                               uma miniatura por material
  .cache/                                   o rascunho automático e cópias das imagens abertas
```

Você pode apagar a `.cache` para liberar espaço, mas salve o trabalho antes: o [rascunho automático](welcome.md) fica nela.

## Materiais

Um **material** é tudo o que é preciso para gerar os mapas de novo: todos os parâmetros, mais uma cópia da imagem de entrada. É um arquivo JSON simples, então pode ser copiado, compartilhado e guardado em controle de versão. Ele nunca guarda o caminho de uma pasta do seu computador.

- **Salvar**: **Arquivo > Salvar material** (`Ctrl+S`). A janela pede um nome e uma **categoria**.
- **Abrir**: clique em um cartão da área **Biblioteca** (`2`), ou use **Arquivo > Abrir material…** (`Ctrl+Shift+O`).
- **Abrir arrastando**: arraste um cartão para a visualização 3D.
- **Aplicar à imagem aberta**: abra um exemplo, ou um material salvo sem imagem. Ele não tem imagem própria, então os ajustes vão para a imagem que já está aberta.

### Categorias

Uma categoria é uma subpasta de `materials`. Na janela de salvar você pode clicar em uma sugestão (`rock`, `ground`, `bark`, `foam`…) ou digitar qualquer nome: um nome novo cria uma pasta nova. Deixe vazio para salvar sem categoria.

### Exemplos

Os presets que acompanham o PBrokkR aparecem em **Exemplos**. Eles são somente leitura: abrir um e salvar coloca uma cópia na sua biblioteca, e o original continua como estava.

### Miniaturas

Uma miniatura é gerada quando um material é salvo, com a mesma iluminação da visualização 3D. Se uma miniatura estiver faltando ou for mais antiga que o material, ela é feita de novo na próxima vez que a biblioteca for mostrada.

## Abrir e salvar arquivos

O PBrokkR tem a sua própria janela de arquivos, igual em todos os sistemas. Ela abre na biblioteca, mostra miniaturas de imagens e materiais, e tem um campo onde você pode colar um caminho completo. Para achar um material pelo nome, digite no campo **Procurar…** da área Biblioteca. **Outra pasta…** na janela de salvar permite gravar um material em qualquer lugar, não só na biblioteca.

## Para onde vão as exportações

A **Pasta de saída** do painel Exportar começa como `exports/<prefixo>` na biblioteca. **Escolher…** seleciona outra pasta, que vale até você clicar em **usar a da biblioteca** ou fechar o app.

## Solução de problemas

| O que você vê | Por quê | Solução |
| --- | --- | --- |
| A biblioteca ficou vazia depois de mudar a pasta | Os arquivos continuam na pasta antiga | Mova-os você mesmo, ou volte para a pasta antiga |
| Um exemplo não pode ser mudado | Os exemplos são somente leitura | Salve: a cópia vai para a sua biblioteca |
| Falta uma miniatura | Ela ainda não foi feita | Mostre a biblioteca de novo: ela é feita nessa hora |

## Relacionados

- [Seu primeiro material](first-material.md)
- [Arquivos e manifest](../export/files.md)
- [Boas-vindas e rascunho](welcome.md)
- [Preferências](preferences.md)
