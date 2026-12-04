# Troca de pés por foto de apoio (flow de 2 imagens) — validado em 2026-11-19

Flow Magnific `NAYo6D9QR2` ("Prompt aberto 2 entrada. Nano 2.1 1k", saída 1024x1024).
Entradas pela API: `imagem_2` (lista: foto a editar), `imagem_3` (lista: foto de apoio), `prompt_2` (texto).
Custo: o flow não informa (estimated_cost_credits = 0); conferir no histórico da Magnific.

Uso validado: 103067 (Namoradeira Elisa pé de ferro dourado), costas 45° Bege.
- imagem_2 = mestre de costas com os pés de madeira (`_enviadas/mestre103287_costas45_Bege_v1.png`)
- imagem_3 = foto real de costas do próprio anúncio (`Bege/foto_10.jpg`, render com os pés de ferro)
- Resultado aprovado pelo usuário: `_novas/Bege_costas45_flow2img_vrml6v_v1.png` (na produção final, comp sofa)

Por que este caminho: em 8 tentativas só com texto (flow aberto LwxdswO4tg) o gerador nunca acertou a inclinação das duas hastes da esquerda juntas. Com a foto real como apoio acertou.
Ponto fraco: toquinhos de ligação e tampas pretas do topo ficam discretos; saída em 1K.

## Prompt (enviar em `prompt_2`)

```
Edit Image #2 so that its sofa takes on the legs of the sofa in Image #3.

Image #2 is the photograph to edit: a two-seat bouclé sofa seen from behind and slightly from the side, on a white studio floor. It keeps everything it has: the upholstered body, its shape, proportions, arms, padded back panel, bouclé fabric, off-white color, texture, stitching, lighting, camera angle, framing, white studio background, exposure and the soft floor reflection.

Image #3 is the reference for the legs only. It shows the same sofa model from the same viewpoint with its real gold iron legs. Replace the four wooden legs of Image #2 with four gold iron legs copied from Image #3: the same thin round tubes in warm satin brass-gold, the same lean angles, the same length, the same small black cap at the top of each tube, the same tiny nub where the tube meets the underside of the arm, and the same small black foot cap at the floor. Each leg stands at the same place on the sofa as in Image #3: two legs under the arm on the left of the photo and two legs under the far end of the sofa on the right, with matching perspective and the same height of the seat above the floor. The metal is a warm brass-gold, slightly brighter and warmer than in Image #3.

Remove every trace of the old wooden legs, including their shadows and reflections, and add small natural contact shadows under each new foot and a soft ground shadow that matches the light of Image #2.

The result is one single full-frame photograph of one single sofa, with the framing, size and position of Image #2.
```

Para outra vista (frente 45°): trocar a foto de apoio pela vista equivalente (ex.: `Bege/foto_07.jpg`) e ajustar a frase "two legs under the arm on the left..." à vista.

## Frente 45° (103067, Bege) — validado em 2026-11-19
- imagem_2 = `_enviadas/mestre103287_frente45_Bege_v1.png`; imagem_3 = `Bege/foto_07.jpg` (real, vista frontal 45°).
- Prompt: o mesmo, trocando a descrição da vista ("seen from the front and slightly from the side", "tufted back and seat") e a posição das hastes por "under the front end and the back end of each arm".
- Resultado levado à produção final: `_novas/Bege_frente45_flow2img_On7Vzn_v1.png` (comp sofa). A v4 por texto (2K) ficou como alternativa em `_novas/Bege_frente45_aberto_runsixFkc_1_v1.png`.
