# Tipos de entrada

O PBrokkR sempre termina com uma altura, e depois deriva os outros mapas dela. O **tipo de entrada** diz como ele obtém essa altura.

## TL;DR

1. Abra a imagem e confira o cartão que o PBrokkR selecionou.
2. Prefira um mapa de altura de verdade, em um PNG de 16 bits.
3. Tire fotos de cima, com luz suave, de um material só.
4. Para um mapa de normal, escolha a convenção em que ele foi feito.
5. Sem imagem, escolha **Gerar (procedural)**.

## Os quatro tipos {#kinds}

![Os quatro tipos de entrada: a entrada, a altura feita a partir dela e o resultado iluminado](/images/cmp_input_kinds.jpg)

| Tipo | Você entrega | Como a altura é feita | Melhor para |
| --- | --- | --- | --- |
| **Heightmap** | Uma imagem cinza, branco = alto | Usada como está, depois de uma limpeza opcional | Scans, alturas esculpidas, alturas de outras ferramentas |
| **Foto / textura comum** | Uma foto colorida ou um albedo | Estimada a partir da imagem: a iluminação é removida, depois detalhes de vários tamanhos são combinados, e linhas finas escuras são empurradas para baixo como rachaduras | Uma foto tirada de frente, com luz suave |
| **Normal map** | Um mapa de normal em tangent space | Integrado de volta em uma altura | Reconstruir os mapas que faltam de um asset antigo que só tem a normal |
| **Gerar (procedural)** | Nada | Feita por um gerador a partir de uma seed | Espuma, bolhas, fibras, formas de nuvem: veja [Alturas procedurais](./procedural.md) |

O app adivinha o tipo quando você abre uma imagem. Na linha de comando, diga o tipo com `--kind`:

```powershell
pbrokkr-cli generate wall.jpg --kind photo -p photo_rock -o out\wall
```

## Mapa de altura

Um PNG de 16 bits dá o resultado mais suave. Uma altura de 8 bits tem só 256 níveis, o que aparece como degraus no mapa de normal. O PBrokkR avisa na visualização 3D e abaixo dos mapas, onde **Aplicar sugestão** esconde os degraus com `height_dequantize_blur` (cerca de 0.5).

Se na sua imagem o escuro significa alto (buracos desenhados em branco, por exemplo), ligue **Inverter relevo**.

## Foto

Uma foto não é uma altura: claro não quer dizer alto. O PBrokkR faz um relevo plausível, não um relevo medido. Ele funciona melhor quando:

- a foto é tirada de cima, sem perspectiva;
- a luz é suave e uniforme (céu nublado, sombra), porque sombras duras viram relevo falso;
- a superfície é de um só material, sem objetos em cima dela.

Os controles mais úteis são **Grão fino × formas grandes** (quais tamanhos de detalhe contam) e **Destacar rachaduras**. A cor da foto, sem emenda, é gravada como albedo.

## Mapa de normal

Escolha a convenção com que o mapa de normal foi feito (`input_normal_convention`: no OpenGL o verde aponta para cima, no DirectX para baixo). Se o relevo sair invertido, essa é a configuração a mudar.

## Presets como ponto de partida

Um preset é um conjunto completo de parâmetros para um tipo de entrada.

| Preset | Feito para |
| --- | --- |
| `default` | Um mapa de altura limpo |
| `foam_mat`, `foam_mat_seam` | Uma altura de espuma. O segundo também a deixa repetível |
| `photo_rock` | Uma foto de rocha ou de chão |
| `photo_foam_topdown` | Uma foto de espuma tirada de cima |
| `from_normal` | Um mapa de normal |
| `proc_bubbles`, `proc_ropes`, `proc_billows`, `proc_foam_mix` | Alturas procedurais |
| `synthetic_smooth` | Formas suaves de teste |

## Solução de problemas

| O que você vê | Por quê | Solução |
| --- | --- | --- |
| O relevo está do avesso | Escuro é alto na imagem, ou a convenção do normal está errada | **Inverter relevo**, ou `input_normal_convention` |
| O mapa de normal mostra degraus | Uma altura de 8 bits tem só 256 níveis | Use 16 bits, ou `height_dequantize_blur` perto de 0.5 |
| Sombras viraram buracos | A foto tem luz dura | Use uma foto com luz suave, ou diminua `photo_delight_sigma` |
| O tipo adivinhado está errado | A imagem parece ser de outro tipo | Clique no cartão certo, ou escreva `--kind` |

## Relacionados

- [Alturas procedurais](procedural.md)
- [Fazendo a textura repetir](seamless.md)
- [Parâmetros: Entrada](../params/input.md)
- [Parâmetros: Relevo da foto](../params/photo.md)
