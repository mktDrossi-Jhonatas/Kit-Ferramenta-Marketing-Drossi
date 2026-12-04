# Prompts dos flows (Magnific Space) — Correção de Fotos Antigas

Salvos em 2026-11-11. Cada bloco é o prompt inteiro, pronto para colar no nó de texto.
Modelo usado nos testes: Nano Banana, 2K, 1 imagem por geração.
Regra: nenhuma geração gasta crédito sem confirmação do usuário.

---

## 1. REALISMO FRENTE (validado na Elisa — resultado aprovado)

Entradas, nesta ordem:
1. Elisa 3D já em 45° (saída do flow de melhoria)
2. Foto REAL do mesmo modelo (apoio). Só funciona bem com o MESMO modelo; com outro produto o modelo redesenha o da referência.

Observação: a versão que gerou a imagem aprovada (39) não foi a que está abaixo. Esta é a versão com travas de cor, ângulo e sombra, ainda não testada. A versão curta que funcionou na poltrona de pés dourados está no item 6.

```
Transform the first image, which is a clean 3D-looking render of an armchair, into a real professional studio photograph of the same physical armchair. The second image is a real-looking photograph of the very same armchair model, with the same suede upholstery and the same wooden legs; use it only as a reference for photographic realism: how this exact model's padded arms, back and seat are softly rounded and puffy, how the upholstery sags slightly, how the suede creases and pulls at the seams and tufted channels, how the legs attach to the seat frame, and how the fabric nap and soft light behave. The second image is darker and warmer in color, photographed from a higher camera position and without a floor shadow: do not copy its color, its camera angle, its framing or its lack of shadow.

Keep from the first image, exactly: the camera angle and camera height, the framing and the position of the armchair in the frame, the pure white studio background, and above all the exact color of the upholstery, including its lightness and its light creamy beige tone. The suede must stay as light and as creamy as in the first image, never darker, never more orange, never more brown. The proportions, tufted channels, seams, piping and wooden legs also stay identical to the first image.

Make the physical object behave like real upholstery: edges and corners softly rounded and slightly puffy instead of sharp and perfect, the seat cushion slightly settled with a very subtle natural sag, soft natural creases and gentle tension lines where the fabric pulls toward the seams and channels, seams with tiny natural irregularities, and left and right sides that are not mathematically symmetrical. The suede has a fine natural nap; its sheen changes with the shape of each fold, softly brighter where it catches the light and softly darker in the grooves, with only a very subtle variation of tone across the surface and no large cloudy patches. The wooden legs show real wood grain and a satin finish with small natural variations.

Lighting is a real softbox: soft realistic gradients across the forms. Add a clearly visible soft contact shadow under and around each leg and a gentle shadow under the seat on the white floor, so the armchair is firmly grounded. Add very slight natural sensor grain and lens softness. Avoid a plastic, clay, 3D-render, CGI, airbrushed or flat look.
```

---

## 2. REALISMO COSTAS (validado na Elisa — resultado aprovado, imagem 40)

Entradas, nesta ordem:
1. Frente REAL aprovada (verdade do material, da cor e do realismo)
2. Elisa 3D de COSTAS em 45° (verdade da geometria)

```
Create a real professional studio photograph of the BACK of the armchair, seen from behind at a 45 degree angle, on a pure white studio background. The first image is a real-looking photograph of the FRONT of this armchair and is the truth for the material, the color and the realistic look: the suede upholstery with its exact color and fine natural nap, the wooden legs with their grain, finish and rubber feet, the softly rounded and puffy edges, the way the fabric creases and pulls at the seams, and the soft studio lighting with soft contact shadows. The second image is a 3D render of the BACK of the same armchair and is the truth for the geometry: use it for the exact shape and silhouette of the back, the proportions, the position of the legs, every panel, seam and stitching line visible from behind, and the camera angle and framing. Do not copy the 3D look of the second image, and do not copy the front details of the first image onto the back: do not add a seat, front tufted channels or the inside of the arms where they would not be visible from behind.

The upholstery color must match the first image exactly, including its lightness and its light creamy beige tone, never darker, never more orange, never more brown. The wooden legs match those of the first image in color, grain and finish.

Make the physical object behave like real upholstery: edges and corners softly rounded and slightly puffy instead of sharp and perfect, soft natural creases and gentle tension lines where the fabric pulls toward the seams, seams with tiny natural irregularities, and left and right sides that are not mathematically symmetrical. The suede has a fine natural nap; its sheen changes with the shape of each fold, softly brighter where it catches the light and softly darker in the grooves, with only a very subtle variation of tone across the surface and no large cloudy patches.

Lighting is a real softbox: soft realistic gradients across the forms. Add a clearly visible soft contact shadow under and around each leg and a gentle shadow under the chair on the white floor, so the armchair is firmly grounded. Add very slight natural sensor grain and lens softness. Avoid a plastic, clay, 3D-render, CGI, airbrushed or flat look.
```

---

## 3. SÓ ADICIONAR RUGAS (1 imagem, sem referência) — níveis

Uso: quando NÃO há foto real de apoio e a forma não pode mudar. Realismo menor, forma garantida. Gerar uma imagem só, 2K.
Para trocar de nível, substitua o segundo parágrafo ("Only add...") pelo do nível desejado.

### Nível BAIXO (prompt completo)

```
This is a retouching task, not a redesign. Take the image and keep the armchair exactly as it is: identical silhouette, proportions, edges, corners, arms, back, seat, legs, tufted channels and seams, piping, color, camera angle, framing, shadow and pure white background. Every outline and every seam must stay in exactly the same position. Do not redraw, reshape, round, soften, resize or move any part of the product, and do not add or remove any element.

Only add a very small amount of realistic fabric wrinkling to the existing surface, as a light touch of retouching. Add a very low level of realism: a few very subtle, fine, soft micro-creases only where real upholstery naturally tightens, namely along the seat where it meets the arms, and along the vertical channel seams, with faint tension lines running gently from the corners of the channels. The creases are shallow, short and barely visible, covering only a small part of the surface. Most of the fabric stays smooth and clean. Add a very fine natural suede nap, with only a slight variation of sheen following the folds. Do not add large wrinkles, deep folds, sagging, stains, dirt or wear.

Keep the existing lighting and the existing soft shadow on the floor. Do not change the color or the wooden legs. Avoid any change to the shape of the product.
```

### Parágrafo do nível MÉDIO

```
Only add a moderate amount of realistic fabric wrinkling to the existing surface. Add soft natural creases along the seat where it meets the arms, along all the channel seams, and gentle tension lines running from the corners of the channels, plus a slight variation of sheen following the folds. Add a fine natural suede nap. The creases are soft, of medium depth and visible but not heavy, covering a moderate part of the surface. Do not add deep folds, sagging, stains, dirt or wear.
```

### Parágrafo do nível ALTO

```
Only add a clearly visible amount of realistic fabric wrinkling to the existing surface, like a well-used but clean piece of furniture. Add soft natural creases and fold lines across the seat, along the arms and along every channel seam, with clear tension lines from the corners of the channels and soft shading inside the grooves. Add a fine natural suede nap with visible sheen variation. Do not add deep folds, sagging, stains, dirt or wear.
```

---

## 4. TECIDO BOUCLÉ TED (foto de apoio + prompt curto)

Entradas: 1 = foto do produto (fundo infinito); 2 = recorte da amostra, em
`data/tecidos/boucle-ted/<Cor>_apoio.jpg` (Creme, Bege, Azul-claro, Cinza, Mostarda, Rosa).
Rosa foi testado e ficou o melhor até agora (resultado 24). As outras cores ainda não foram testadas.
Evitar as palavras "plump", "soft", "cotton ball": viram pelúcia teddy. Evitar "strands/zigzag": viram rachadura.

```
Replace only the upholstery fabric of the armchair in the first image with the exact fabric shown in the second image (reference swatch). The second image is a macro close-up: it shows only about 9 cm of fabric across its width. The armchair in the first image is about 70 cm wide, so the texture must appear roughly 8 times smaller on the armchair than in the swatch image.

The fabric is a woven chenille bouclé upholstery fabric in dusty pink. The surface is made of short, tight, smooth, flat-lying loops of chenille yarn, packed densely and slightly glossy, with a clean tidy look like a real sofa fabric. The loops are small, about 3 mm, and lie close to the surface. Between the loops, the flat woven base in a darker muted burgundy-brown thread shows through in small separate stitch-like marks, about 2 to 3 mm wide, scattered about 1 cm apart. Most of the surface is dusty pink loops; the dark marks are small, subtle and never black.

Do not make it teddy, sherpa, shearling, wool, fleece, curly, frizzy, shaggy or furry. Do not create cracks, veins, thin connected lines, marble, cobblestone, leopard spots, terrazzo, speckled print, or any lettering or text-like marks.

Keep the exact shape, tufted seat and back channels with their visible grooves and soft shading, seams, piping, legs, camera angle, lighting, soft shadow and pure white background of the first image. Follow the folds, tufting and curves of the seat, backrest and arms, with the fabric catching light naturally.

Change nothing else.
```

Para outras cores, troque estas duas expressões (cor do laço / fio de fundo) e a frase "in dusty pink" / "dusty pink loops":

| Cor | Cor do laço | Fio de fundo |
|---|---|---|
| Rosa (aprovado) | dusty pink | muted burgundy-brown |
| Azul-claro | light dusty blue | navy-blue (um pouco mais visível) |
| Cinza | light grey | charcoal-grey |
| Mostarda | warm mustard-gold | dark brown |
| Bege | warm taupe-beige | dark brown |
| Creme | off-white cream | soft beige, contraste bem baixo |

---

## 5. TROCAR BASE POR GERAÇÃO (EXPERIMENTAL — não deu bom resultado)

Testado com corpo de outro modelo como mestra: pés ficaram compridos, perspectiva errada e a cor da madeira mudou.
Melhor caminho: usar foto real do MESMO modelo já com a base certa (item 1), ou colagem local quando o corpo é idêntico.
Para trocar só a COR dos pés, usar o recolor local.

```
This is a precise local edit, not a redesign. The first image is the master armchair and must be preserved. The second image shows a different armchair that has the leg design (the base) I want. Take ONLY the legs from the second image and apply them to the armchair in the first image, replacing its original legs. Copy from the second image only the shape, thickness, taper, material, finish, exact wood color and feet of its legs. Ignore everything else in the second image: its upholstered body, arms, back, seat, fabric, proportions, background and lighting must not appear in the result.

Everything else in the first image must stay exactly the same, pixel for pixel where possible: the upholstered body, arms, back and seat, the shape and silhouette, the tufted channels, the seams and piping, the fabric color and texture, every wrinkle and crease, the camera angle, the framing, the lighting and the pure white background. Do not redraw, reshape, resize or move the upholstered body. The result must still be clearly the same armchair as the first image, only with different legs.

Proportion and perspective are critical. The new legs must keep the same visible height as the original legs of the first image, so the distance between the floor and the underside of the seat stays the same and the armchair does not become taller. The legs lean outward only slightly, about 10 to 15 degrees from vertical, as in the second image, never more. Draw them in the exact viewing angle and camera height of the first image, which looks at the chair from slightly above; do not copy the viewing angle of the second image. The legs must appear to attach under the corners of the seat frame at the same attachment points as the original legs, believably connected.

Keep the exact wood color of the legs in the second image: a warm honey-orange natural wood with visible grain, not darker, not browner. Keep their small dark rubber feet. Light the legs with the same softbox lighting as the rest of the first image, with soft realistic highlights along their length. Add a soft contact shadow under each foot and a gentle shadow under the seat on the white floor, consistent with the lighting of the chair.

Change nothing else.
```

---

## 6. REALISMO FRENTE — versão curta que funcionou na poltrona de pés dourados

Entradas: 1 = render 3D; 2 = foto real do MESMO produto. Resultado (imagem 33) muito bom em realismo.
Defeitos vistos depois em outros testes: a cor pode desviar e a sombra pode sumir; por isso o item 1 trava esses pontos.

```
Transform the first image, which is a clean 3D-looking render of an armchair, into a real professional studio photograph of the same physical armchair. The second image is a real-looking photograph of a similar tufted upholstered armchair in cream suede-like fabric; use it only as a reference for photographic realism: how this kind of padded upholstery sags and compresses, how the edges and corners are softly rounded and puffy, how the fabric creases and pulls at the seams and channels, how the soft light wraps around the forms with brighter and softly darker areas, and how the chair sits on the floor with a soft contact shadow. Do not copy the second image's legs, arm shape, proportions, color or any detail of its design.

Keep the product from the first image recognizable and identical in design: same proportions, the same number and layout of tufted channels and seams, same piping, same wooden legs, same beige color, same camera angle and framing, on a pure white studio background. Inside that design, make the physical object behave like real upholstery: the edges and corners of the padded arms, back and seat are softly rounded and slightly puffy instead of sharp and perfect; the seat cushion is slightly settled with a very subtle natural sag; the fabric shows soft natural creases and gentle tension lines where it pulls toward the seams and channels; the seams are not perfectly straight and show tiny natural irregularities; the left and right sides are not mathematically symmetrical.

The suede fabric has a fine natural nap and its sheen changes with the shape of each fold, brighter where it catches the light and softly darker in the grooves, never a flat uniform tone. The wooden legs show real wood grain and a satin finish with small natural variations.

Lighting is a real softbox: soft realistic gradients across the forms, and a clearly visible soft contact shadow under and around each leg and a gentle shadow under the seat on the white floor, so the armchair is firmly grounded. Add very slight natural sensor grain and lens softness. Avoid a plastic, clay, 3D-render, CGI, airbrushed or flat look.
```
