# Limitações

O que o PBrokkR não faz, para você planejar o trabalho com isso em mente.

- **Uma foto dá um relevo plausível, não um relevo medido.** Brilho não é altura. Sombras duras, perspectiva e
  materiais misturados na foto criam relevo falso. Um mapa de altura de verdade ou um scan é sempre melhor.
- **Não há mapa metallic.** O canal metallic de uma textura empacotada é um valor constante que você define. O
  PBrokkR não sabe distinguir metal de não metal em uma foto.
- **Um material por imagem.** Não há pintura, máscara por região nem camadas de várias fontes.
- **O app é para uma pessoa em um computador.** O servidor escuta só em `127.0.0.1`, e não há contas de usuário.
- **Imagens abertas no app são arquivos de sessão.** Um material salvo guarda a própria cópia da entrada. Uma imagem
  que você só abriu é esquecida quando o cache da sessão é limpo.
- **Tamanhos grandes levam tempo e memória.** 4096 pixels funciona. 8192 precisa de vários gigabytes de RAM. A prévia
  continua rápida porque roda em uma cópia reduzida.
- **A janela do desktop ainda precisa do terminal.** `serve --app` abre uma janela própria, mas o programa é iniciado
  pelo launcher. Um instalador de duplo clique está planejado.
- **O servidor MCP foi testado com o próprio cliente.** Ele segue o protocolo e passa nos testes, mas não foi
  experimentado em todos os agentes listados nestas páginas.
