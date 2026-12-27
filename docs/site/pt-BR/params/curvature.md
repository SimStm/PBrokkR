<!-- Gerado por scripts/docs_reference.py: edite o código e rode o script. -->

# Parâmetros: Curvatura

O mapa de quinas e sulcos, usado para desgaste e máscaras.

## TL;DR

1. Escolha **Avançado** e abra **Curvatura** em **2 · Ajustes**.
2. Comece por `curvature_strength` e `curvature_radii`.
3. Acompanhe o painel **Mapas**: este grupo muda curvature, roughness, smoothness, packed.
4. Para voltar atrás, use o botão ao lado de um parâmetro diferente do preset.

## Como usar

No app, escolha **Avançado** e abra **Curvatura** em **2 · Ajustes**; o `?` de cada parâmetro mostra a mesma ajuda. Na linha de comando, escreva `--set curvature_strength=<valor>`, e repita `--set` para cada parâmetro.

## Todos os parâmetros

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| `curvature_enabled` | `true` | — | Grava o mapa de curvatura (0,5 plano, claro convexo, escuro côncavo). *Dica:* Bom para desgaste nas quinas num shader. *Afeta:* curvature, roughness, smoothness, packed. |
| `curvature_radii` | `[1.0, 4.0]` | — | Escalas (px) somadas: pequena = quinas finas, grande = formas largas. *Dica:* Duas escalas, uma fina e uma média, funcionam bem. *Afeta:* curvature, roughness, smoothness, packed. |
| `curvature_strength` | `8.0` | 0.0 … 40.0 | Contraste da curvatura em torno de 0,5. *Dica:* Suba até as quinas ficarem quase brancas. *Afeta:* curvature, roughness, smoothness, packed. |

## Relacionados

- [Os mapas](../maps/index.md)
- [Parâmetros](../reference/params.md)
