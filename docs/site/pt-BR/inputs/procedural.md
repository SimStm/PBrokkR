# Alturas procedurais

Com o tipo **Gerar (procedural)** não há imagem de entrada: um gerador desenha a altura a partir de uma **seed**. O resultado sempre repete sem emenda, fica igual em qualquer resolução, e a mesma seed sempre dá a mesma imagem.

![Os quatro presets procedurais: a altura em cima, o resultado iluminado embaixo](/images/cmp_procedural.jpg)

## TL;DR

1. Clique no cartão **Gerar (procedural)** em **1 · Entrada**.
2. Escolha um gerador: bubbles, ropes, billows ou layers.
3. Mude a seed para outra disposição com o mesmo jeito.
4. Misture geradores com `proc_layers`, por exemplo `billows:add:1, bubbles:max:0.8`.
5. Defina o tamanho da exportação: não há entrada de onde tirá-lo.

## Os geradores

| Gerador | Parece com | Controles principais |
| --- | --- | --- |
| **bubbles** | Bolhas redondas amontoadas, de tamanhos variados | menor e maior raio, cobertura, quanto elas se apertam umas nas outras, o perfil de uma bolha |
| **ropes** | Cristas longas que correm em uma direção | direção, quanto ela varia, distância entre as cordas, comprimento, nitidez |
| **billows** | Massas macias, como nuvens | tamanho das maiores, número de escalas, suavidade |
| **layers** | Uma mistura dos outros | `proc_layers`, veja abaixo |

## A seed

![O mesmo gerador com quatro seeds](/images/cmp_proc_seed.jpg)

Mude `proc_seed` para obter outro arranjo com o mesmo caráter. No app, o botão de dado ao lado da seed sorteia uma nova.

## Misturando geradores

`proc_layers` combina vários geradores. Cada item é `gerador:modo:peso`, separado por vírgulas:

```text
billows:add:1, bubbles:max:0.8, ropes:multiply:0.3
```

| Modo | Efeito |
| --- | --- |
| `add` | Soma a camada ao que está embaixo |
| `max` | Fica com o mais alto dos dois: bolhas sobre as ondas |
| `multiply` | Escurece pela camada: cordas entalhadas na superfície |

Cada camada recebe a sua própria seed (`proc_seed` + a posição dela), então elas não se alinham.

![O cartão procedural no app, com o gerador, a seed e as camadas](/images/app_procedural_card.jpg)

## Na linha de comando

```powershell
pbrokkr-cli generate --kind procedural -p proc_bubbles --size 2048 --set proc_seed=7 -o out\bubbles
```

`--size` define a resolução, já que não há entrada de onde tirá-la.

## Solução de problemas

| O que você vê | Por quê | Solução |
| --- | --- | --- |
| Um ajuste de um gerador não muda nada | Outro gerador está selecionado, ou `proc_layers` está preenchido | Limpe `proc_layers`, ou mude o gerador |
| `proc_layers` dá erro | Um item não está na forma `gerador:modo:peso` | Use os modos `add`, `max` e `multiply`, com vírgulas entre os itens |

## Relacionados

- [Parâmetros: Procedural](../params/procedural.md)
- [Tipos de entrada](index.md)
- [Pacote de textura (.pbrpack)](../export/texture-pack.md)
