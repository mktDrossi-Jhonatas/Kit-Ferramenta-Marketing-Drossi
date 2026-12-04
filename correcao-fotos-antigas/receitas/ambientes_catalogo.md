# Catálogo de ambientes (prompt único)

Banco: `data/prompts_ambiente.json` (flow aberto `LwxdswO4tg`, 2K, 65 créditos). O app escolhe a **categoria** pelo tipo da peça
(poltrona/sofá/puff = sala, cadeira = jantar, banqueta = cozinha), monta o prompt com os dados do anúncio e usa uma **cena** do catálogo.
Na tela do Ambiente: motor "Prompt único", lista de cenas da categoria, resumo da cena e o texto final editável.

Origem das cenas novas: documentos da pasta `X:\MARKETING D'ROSSI\Elaine\PROMPT`, reescritos em linguagem positiva (o gerador desenha o que é citado)
e com a luz de estúdio sobre o produto (softbox à frente, lado esquerdo claro). Luzes quentes (âmbar, LED dourado) ficam só no fundo.

| Categoria | Cena | Essência | Tons / tecidos |
|---|---|---|---|
| sala | Sala clara · janela à esquerda | parede branca lisa, sol de janela, estante, figueira, tapete de lã (aprovada no 103031/103043) | todos |
| sala | Japandi minimalista · luz suave | poucos elementos, parede creme, tapete areia, mesa lateral clara, planta, abajur discreto, nicho em arco | todos |
| sala | Sofisticado · madeira e pedra | painel de madeira ripada, spots e abajur âmbar ao fundo, janela com vista, palmeira, mesa de centro de madeira, aparador de pedra | médio/escuro; preferida p/ sintético (corano) |
| sala | Escandinavo · janela à direita | paredes brancas, janela do chão ao teto à direita (luz pela direita), luminária preta com cúpula branca, rack baixo, eucalipto seco, tapete cinza | médio/escuro |
| jantar | Jantar escandinavo · luz da manhã | porta de vidro à esquerda, sol diagonal, parede bege/areia/cinza (roda), porcelanato bege, mesa de carvalho mel com 1, 2, 4, 6, 8, 10 ou N cadeiras | todos |
| cozinha | Cozinha luxo · pedra e luz quente | travertino cinza, ilha de pedra com LED quente, forno embutido, torneira preta, piso grande | todos |
| cozinha | Cozinha contemporânea · mármore e nogueira | ilha de mármore, laca branca + nogueira, concreto polido, azulejo metrô, janelas pretas, pendentes pretos | todos |
| cozinha | Cozinha aconchegante · tons claros | paredes cinza/bege, plantas, móveis claros, porcelanato claro ou carvalho | todos |

A cena é escolhida pelo tom do tecido (claro/médio/escuro, pela claridade do banco de cores) e pelo tecido; entre as indicadas ela roda a cada nova geração do anúncio.
A pessoa pode trocar a cena na tela. Os documentos de detalhe/infográfico (aurora, "promp detalhe", "detalhes técnicos") e a cozinha com modelo humano
não entraram: detalhe é feito pelo Studio local e o catálogo não usa pessoas.

## Como acrescentar uma cena
Em `cenas`, uma entrada nova com `categoria`, `resumo` (para a tela), `texto` (inglês, positivo, pode usar `{TODAS}` `{LUZ}` `{ARRANJO}` `{PAREDE}`),
e opcionais `mesa`, `adj`, `lado_mesa` (arranjo da sala), `luz` (`direita`), `paredes` (lista que roda), `tons`, `tecidos`.
Pré-visualizar outra peça sem anúncio dela: `GET /api/produto/<id>/ambiente-prompt?foto=...&tipo=cadeira&qtd=6&cena=...`.
