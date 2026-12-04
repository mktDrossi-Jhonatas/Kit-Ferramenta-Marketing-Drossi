# Padrão de recolor aprovado (2026-11-26)

Padrão de qualidade para qualquer troca de cor (não só ambiente), aprovado na ref. 47375.

**Why:** o usuário reprovou recolor borrado, liso, com textura colada por cima, com cara de 3D e com borda serrilhada; aprovou este método ("é esse o padrão que eu quero") e pediu para anotar.

**How to apply:**
1. **Mestre primeiro:** conferir nitidez, textura real do tecido, volume, integração e estrutura do produto (base, pés) na foto de partida. Fraca = melhorar a mestre, nunca remendar cor por cor. Mostrar para aprovação.
2. **Mestre escura ou média** com textura (ex.: Grafite). IA cria a textura uma vez (crédito só com confirmação); o computador troca a cor, grátis.
3. **Escuras (L < 40):** mudar só o tom em Lab, pixel a pixel; sem desfoque, sem textura sintética, sem alisar luz.
4. **Claras (L >= 40):** luz e costuras de uma foto clara alinhada + textura passa-alta (sigma ~16) da mestre; esticar a escura estoura as laterais. Sem foto clara alinhada, avisar e testar antes.
5. **Tom:** conferir o valor médio de cada cor contra o banco de cores / valores já aprovados; informar desvios (Cinza do banco puxa lilás).
6. **Borda:** contorno suavizado como linha, ajustado à borda real e antisserrilhado; preservar o fundo original (borda = mestre + alfa*(tecido_novo - tecido_velho)). Nada de limiar simples nem reconstruir o fundo.
7. **Conferir de longe (tamanho de vitrine) e de perto** (bordas, pernas, cantos) antes de mostrar.
8. Mostrar todas as cores, esperar "aprovo", então pôr na final com arquivos novos (nunca sobrescrever).

Scripts: `correcao-fotos-antigas/receitas/ambiente_padrao_47375/` (`cor_ia3.py`, `contorno.py`; caminhos são da 47375, adaptar).
