# Exportando

Exportar grava os mapas em resolução final, com os nomes e o empacotamento que o seu destino espera.

![O painel de exportação](/images/app_export_profiles.jpg)

## TL;DR

1. Pressione `3` para ir à área **Exportar** e escolha a engine, ou *Standalone* para mapas soltos.
2. Defina o tamanho, o prefixo dos arquivos e a pasta.
3. Confira a lista **Arquivos que serão gravados**.
4. Aperte **Exportar em resolução final** (`Ctrl+E`).

## Os passos

1. **Engine / destino**: um perfil de engine, ou *Standalone* para mapas soltos que você escolhe. Veja [Perfis de engine](./profiles.md).
2. **Mapas a gravar** (só no Standalone; um perfil decide isso por você).
3. **Tamanho**: o tamanho da entrada, ou um fixo (512, 1024, 2048, 4096).
4. **Prefixo dos arquivos**: o nome com que todos os arquivos começam.
5. **Pasta de saída**: `exports/<prefixo>` na sua biblioteca, ou qualquer pasta que você escolher.
6. Opcional: **Pacote de textura**, um arquivo para o AskrGarden. Veja [Pacote de textura](./texture-pack.md).
7. Clique em **Exportar em resolução final** (`Ctrl+E`).

**Arquivos que serão gravados** sempre mostra a lista exata antes de você exportar.

Outros apps do Forge (AskrGarden) também podem rodar o PBrokkR por você: veja [Trabalhando com outros apps do Forge](./forge-apps.md).

## O botão sabe quando não há nada a fazer

Depois de uma exportação o botão fica cinza: os arquivos no disco correspondem ao que está na tela. Mude qualquer parâmetro, a pasta ou o prefixo e ele acende de novo. Isso vale também depois de fechar e reabrir o app.

## A prévia é menor que a exportação

Enquanto você mexe nos controles, o app trabalha em uma cópia reduzida (a **Resolução da prévia**) para continuar rápido. A exportação sempre roda no tamanho final. Como todo tamanho no PBrokkR acompanha a imagem, o resultado final fica parecido com a prévia, com mais detalhe.

## Pela linha de comando

```powershell
pbrokkr-cli generate rock.jpg -p photo_rock --profile unity_hdrp --size 2048 -o out\rock
```

Uma exportação pelo app e este comando, com os mesmos parâmetros, gravam os mesmos bytes.

## O que é gravado

Veja [Arquivos e manifest](./files.md).

## Solução de problemas

| O que você vê | Por quê | Solução |
| --- | --- | --- |
| O botão está cinza | Os arquivos no disco já são iguais ao que está na tela | Mude um parâmetro, a pasta ou o prefixo |
| A exportação tem mais detalhe que a prévia | A prévia roda em uma cópia reduzida | Aumente a **Resolução da prévia** para avaliar o detalhe fino |
| Uma exportação grande demora ou para | 8192 pixels pedem vários gigabytes de memória | Exporte em 4096 |

## Relacionados

- [Perfis de engine](profiles.md)
- [Arquivos e manifest](files.md)
- [Pacote de textura (.pbrpack)](texture-pack.md)
