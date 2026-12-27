# Limitações

O que o PBrokkR não faz, para você planejar o trabalho com isso em mente.

## TL;DR

1. Use um mapa de altura ou um scan quando o relevo precisa ser exato: uma foto só dá um relevo plausível.
2. Defina você mesmo o valor de metallic. O PBrokkR não acha metal em uma foto.
3. Entregue um material por imagem, e salve o material para guardar uma cópia da entrada.
4. Espere que exportações de 8192 pixels peçam vários gigabytes de memória.

## Limites atuais {#limits}

- **Uma foto dá um relevo plausível, não um relevo medido.** Brilho não é altura. Sombras duras, perspectiva e materiais misturados na foto criam relevo falso. Um mapa de altura de verdade ou um scan é sempre melhor.
- **Não há mapa metallic.** O canal metallic de uma textura empacotada é um valor constante que você define. O PBrokkR não sabe distinguir metal de não metal em uma foto.
- **Um material por imagem.** Não há pintura, máscara por região nem camadas de várias fontes.
- **O app é para uma pessoa em um computador.** O servidor escuta só em `127.0.0.1`, e não há contas de usuário.
- **Imagens abertas no app são arquivos de sessão.** Um material salvo guarda a própria cópia da entrada. Uma imagem que você só abriu é uma cópia na pasta `.cache` da biblioteca. Ela continua lá depois de reiniciar o app, mas se perde se você apagar essa pasta.
- **Tamanhos grandes levam tempo e memória.** 4096 pixels funciona. 8192 precisa de vários gigabytes de RAM. A prévia continua rápida porque roda em uma cópia reduzida.
- **Os programas não são assinados.** O Windows SmartScreen e o macOS podem pedir uma confirmação na primeira vez: veja [Instalar e executar](./guide/install.md).
- **O servidor MCP foi testado com o próprio cliente.** Ele segue o protocolo e passa nos testes, mas não foi experimentado em todos os agentes listados nestas páginas.

## Relacionados

- [Tipos de entrada](inputs/index.md)
- [Os mapas](maps/index.md)
- [Instalar e executar](guide/install.md)
