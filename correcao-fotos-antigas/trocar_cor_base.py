# Troca a cor da BASE (pés/estrutura) de várias fotos do mesmo produto de uma vez, para a cor de outra variação (ex.: base castanho -> base preta).
# O "molde" (máscara da base) sai UMA vez da foto mestre do ângulo (a da cor-base, onde o tecido é claro e a madeira se destaca) e vale para as demais
# cores do mesmo ângulo, que vêm da mesma foto e têm a base no mesmo lugar. Local, sem créditos.
# Mesma lógica do recolor: com --ref-base (foto do produto COM a base na cor desejada) o claro/escuro da base é remapeado por quantis para o
# da referência (a base preta real tem brilhos e meios-tons, não é um preto chapado); sem referência, só um tom único (--cor).
# A máscara é suave (alfa contínuo), sem borda serrilhada, e o JPEG sai sem subamostragem de cor para não "pixelizar" a borda.
import argparse, json, os
import cv2, numpy as np

SIGMA_BORDA = float(os.environ.get('SIGMA_BORDA', '8.0'))   # alisamento do contorno da base ao longo do arco (px): pés inclinados criavam degraus de 1 px a cada ~20 linhas ("dentes"); quinas e junções ficam preservadas (canto_tol)

CANTO_BORDA = float(os.environ.get('CANTO_BORDA', '3.0'))   # desvio (px) a partir do qual o contorno volta ao quase original (quinas reais); menor preserva mais, maior alisa mais

ERO_BASE = int(os.environ.get('ERO_BASE', '0'))   # erosão (px) da máscara do detector: o SAM costuma passar ~1,4 px da borda real do pé de cada lado
DIL_BASE = int(os.environ.get('DIL_BASE', '1'))   # dilatação (px, diâmetro) da máscara automática da base; 5 deixava a máscara 2-3 px maior que o pé de cada lado ("véu" cinza em volta)

LARGA_BASE = int(os.environ.get('LARGA_BASE', '1'))   # dilatação (px, diâmetro) da máscara por saturação (base colorida/madeira/dourada); 5 passa ~2 px da borda real

def abrir(p):
    im = cv2.imdecode(np.fromfile(p, dtype=np.uint8), cv2.IMREAD_COLOR)   # fromfile: o imread não abre caminhos com acento no Windows
    if im is None: raise SystemExit(json.dumps({'erro': 'não consegui abrir: ' + p}))
    return im

def alfa_madeira(bgr):
    """Máscara suave da base colorida (madeira): saturação alta na metade de baixo, só os blocos grandes; borda com alfa contínuo."""
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV).astype(np.float32); s = hsv[..., 1] / 255; v = hsv[..., 2] / 255
    h = s.shape[0]
    duro = ((s > 0.28) & (v > 0.15) & (v < 0.98)).astype(np.uint8); duro[:int(h * .5)] = 0
    duro = cv2.morphologyEx(duro, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(duro); regiao = np.zeros_like(duro); minimo = max(120, int(duro.size * 0.0002))
    for i in range(1, n):
        if st[i, 4] > minimo: regiao[lab == i] = 1
    if regiao.sum() < max(400, int(regiao.size * 0.0015)): return None, regiao
    zona = cv2.dilate(regiao, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))).astype(np.float32)   # só perto da base achada
    suave = np.clip((s - 0.14) / (0.30 - 0.14), 0, 1) * np.clip((0.995 - v) / 0.05, 0, 1)   # 0 no tecido claro, 1 na madeira, contínuo na borda
    larga = cv2.dilate(regiao, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (LARGA_BASE, LARGA_BASE))) if LARGA_BASE > 1 else regiao   # cobre a franja de borda (mistura madeira/fundo)
    a = np.maximum(suave * zona, cv2.GaussianBlur(larga.astype(np.float32), (0, 0), 0.8))
    return cv2.GaussianBlur(np.clip(a, 0, 1), (0, 0), 0.6), regiao

def pixels_escuros(bgr):
    """Base escura (preta) numa foto real: pixels bem escuros na metade de baixo, só os blocos grandes."""
    lab = cv2.cvtColor(bgr, cv2.COLOR_BGR2LAB); L = lab[..., 0]; h = L.shape[0]
    m = (L < 95).astype(np.uint8); m[:int(h * .45)] = 0
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)); n, l, st, _ = cv2.connectedComponentsWithStats(m); out = np.zeros_like(m)
    for i in range(1, n):
        if st[i, 4] > max(150, int(m.size * 0.0003)): out[l == i] = 1
    return lab.astype(np.float32)[out > 0]

def hex_lab(h):
    h = h.lstrip('#'); r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return cv2.cvtColor(np.uint8([[[b, g, r]]]), cv2.COLOR_BGR2LAB)[0, 0].astype(np.float32)

def regiao_ponto(bgr, fx, fy):
    """Base marcada pelo usuário: cresce a partir do ponto clicado pelos pixels de cor parecida, parando nas quinas (a perna clara numa foto de fundo branco não vaza para o chão nem para o tecido)."""
    lab = cv2.cvtColor(bgr, cv2.COLOR_BGR2LAB).astype(np.float32); h, w = lab.shape[:2]
    x = min(max(int(fx * w), 0), w - 1); y = min(max(int(fy * h), 0), h - 1)
    r = max(3, int(min(h, w) * 0.004)); seed = np.median(lab[max(0, y - r):y + r + 1, max(0, x - r):x + r + 1].reshape(-1, 3), 0)
    sm = cv2.GaussianBlur(lab, (0, 0), 1.0)
    gL = np.hypot(cv2.Sobel(sm[..., 0], cv2.CV_32F, 1, 0), cv2.Sobel(sm[..., 0], cv2.CV_32F, 0, 1))
    gC = np.hypot(cv2.Sobel(sm[..., 2], cv2.CV_32F, 1, 0), cv2.Sobel(sm[..., 2], cv2.CV_32F, 0, 1)) + np.hypot(cv2.Sobel(sm[..., 1], cv2.CV_32F, 1, 0), cv2.Sobel(sm[..., 1], cv2.CV_32F, 0, 1))
    barreira = cv2.dilate(((gL > 16) | (gC > 10)).astype(np.uint8), np.ones((2, 2), np.uint8))
    minimo = max(150, int(h * w * 0.0002)); dL_, dab_ = 26.0, 9.0; reg = None
    for _ in range(6):
        dL = np.abs(lab[..., 0] - seed[0]); dab = np.hypot(lab[..., 1] - seed[1], lab[..., 2] - seed[2])
        tol = ((dL < dL_) & (dab < dab_)).astype(np.uint8); m = cv2.morphologyEx(tol & (1 - barreira), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
        n, l, st, _ = cv2.connectedComponentsWithStats(m, connectivity=4); a = l[y, x]
        if a == 0:   # clicou numa quina: pega o componente mais próximo
            ys, xs = np.nonzero(l)
            if len(ys) == 0: dL_ *= 1.5; dab_ *= 1.5; continue
            k = np.argmin((ys - y) ** 2 + (xs - x) ** 2); a = l[ys[k], xs[k]]
        cand = cv2.dilate((l == a).astype(np.uint8), np.ones((3, 3), np.uint8)) & tol
        if cand.sum() > 0.12 * cand.size: dL_ *= 0.6; dab_ *= 0.6; continue   # vazou para o fundo ou pegou o estofado: aperta
        if cand.sum() < minimo: dL_ *= 1.4; dab_ *= 1.4; continue                  # pegou pouco: afrouxa
        reg = cand; break
    if reg is None or reg.sum() > 0.06 * reg.size: return None, None   # base de verdade é pequena; área grande = estofado ou fundo
    return lab[reg > 0], reg

def tira_tecido(lab, reg, uph):
    """O detector às vezes leva junto um retalho de TECIDO colado no pé (a teia entre o pé e a borda do assento, o canto do braço ao lado do topo do pé).
    Tira da máscara os blocos grossos cuja cor está mais perto da do tecido do que da da base; fios finos de brilho dentro do pé (menos de ~7 px) ficam."""
    if uph is None or not np.asarray(uph).any() or reg.sum() < 200: return reg
    uph = np.asarray(uph).astype(np.uint8)
    nuc = cv2.erode(reg, np.ones((3, 3), np.uint8)); nuc = nuc if nuc.sum() > 100 else reg
    mb = np.median(lab[nuc > 0], 0); mt = np.median(lab[uph > 0], 0)
    db = np.linalg.norm(lab - mb, axis=2); dt = np.linalg.norm(lab - mt, axis=2)
    cand = ((reg > 0) & (dt < db) & (dt < 45)).astype(np.uint8)
    cand = cv2.morphologyEx(cand, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)))
    n, lab_c, st, _ = cv2.connectedComponentsWithStats(cand); out = reg.copy()
    for i in range(1, n):
        if st[i, 4] >= 120: out[cv2.dilate((lab_c == i).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0] = 0
    n2, l2, st2, _ = cv2.connectedComponentsWithStats(out)   # sobras minúsculas soltas saem
    for i in range(1, n2):
        if st2[i, 4] < 60: out[l2 == i] = 0
    return out if out.sum() > 0.5 * reg.sum() else reg   # se levou mais da metade, algo deu errado: mantém a máscara de antes

def regiao_auto(caminho):
    """Detecta sozinho os pés/a estrutura (GroundingDINO + SAM2, a mesma dupla do recolor) e devolve (pixels Lab, máscara) da base."""
    import os, sys
    sys.path.insert(0, os.getcwd()); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from detectar_base import detectar
    img, uph, base = detectar(caminho)
    if not base.any(): return None, None
    reg = base.astype(np.uint8); bgr = cv2.cvtColor(np.asarray(img), cv2.COLOR_RGB2BGR)
    lab = cv2.cvtColor(bgr, cv2.COLOR_BGR2LAB).astype(np.float32)
    reg = estende_escura(lab, reg, uph)
    reg = tira_tecido(lab, reg, uph)
    return lab[reg > 0], reg

def base_escura(L, reg):
    base_L = L[reg > 0]; nucleo = base_L[base_L < 100]
    return len(base_L) >= 200 and len(nucleo) >= 0.4 * len(base_L) and float(np.median(nucleo)) <= 70, nucleo

def alfa_escura(bgr, reg):
    """Alfa FINO da base escura, feito UMA vez na foto mestre: o miolo da máscara vale 1; na borda o alfa é a cobertura real do pixel (quão mais escuro que o fundo
    ao redor ele está), então a borda sai suave e sem serrilhado nem franja escura. Buracos pequenos dentro da base são fechados. None se a base não é escura."""
    L = cv2.cvtColor(bgr, cv2.COLOR_BGR2LAB).astype(np.float32)[..., 0]; escura, nucleo = base_escura(L, reg)
    if not escura: return None
    m = cv2.morphologyEx(reg.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    inv = (1 - m).astype(np.uint8); n, lab_c, st, _ = cv2.connectedComponentsWithStats(inv)
    for i in range(1, n):   # buraco = área de fora que não toca a borda da imagem
        x, y, w_, h_, area = st[i]
        if x > 0 and y > 0 and x + w_ < m.shape[1] and y + h_ < m.shape[0] and area < 400: m[lab_c == i] = 1
    if 'gc' not in os.environ.get('SEM', ''): m = refina_borda(bgr, m)
    return matte_borda(bgr, m)

def corta_sombra_baixo(L, dura, off=22, prof=9, minimo=5):
    """Regra aprendida nos retoques do usuário (2026-11-25): tira a faixa de SOMBRA colada embaixo de barra escura apoiada no chão: trecho claro de até `prof` px,
    na borda de baixo, logo depois de pelo menos `minimo` px de base. Face iluminada larga (trecho maior que `prof`) fica inteira. Desliga com SEM=sombra2."""
    m = dura > 127
    if m.sum() < 200: return dura
    nuc = float(np.median(L[m]))
    if nuc > 90: return dura   # só base escura
    claro = L > nuc + off; out = dura.copy()
    for x in np.where(m.any(0))[0]:
        ys = np.where(m[:, x])[0]
        for trecho in np.split(ys, np.where(np.diff(ys) > 1)[0] + 1):
            k = len(trecho) - 1; n = 0
            while k >= 0 and claro[trecho[k], x]: k -= 1; n += 1
            if 0 < n <= prof and k + 1 >= minimo: out[trecho[k + 1:], x] = 0
    return out

DURA = {}
def tira_sombra(L, dura):
    """A sombra de contato no chão é quase tão escura quanto a barra, mas a barra termina num DEGRAU nítido e a sombra é uma rampa suave. Corta a máscara nas
    bordas nítidas (Canny) e descarta os pedaços que ficam do lado de fora sem nenhum pixel tão escuro quanto o miolo da barra."""
    m = (dura > 127).astype(np.uint8)
    if m.sum() < 200: return dura
    Lu = np.clip(L, 0, 255).astype(np.uint8); bordas = cv2.Canny(cv2.GaussianBlur(Lu, (0, 0), 0.8), 25, 60) > 0
    nucleo_lim = float(np.percentile(L[m > 0], 35)) + 8   # o miolo da barra (o mais escuro)
    partes = (m > 0) & ~bordas
    n, lab_c, st, _ = cv2.connectedComponentsWithStats(partes.astype(np.uint8), connectivity=4)
    fica = np.zeros_like(m)
    for i in range(1, n):
        comp = lab_c == i
        if (L[comp] < nucleo_lim).sum() >= max(3, 0.15 * st[i, 4]): fica[comp] = 1; continue
        # face iluminada de barra (cinza) x sombra: a barra tem borda nítida em volta toda; a sombra se dissolve no chão de um lado
        anel = (cv2.dilate(comp.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0) & ~comp
        if anel.sum() and (cv2.dilate(bordas.astype(np.uint8), np.ones((3, 3), np.uint8))[anel] > 0).mean() >= 0.8: fica[comp] = 1
    fica = np.maximum(fica, ((cv2.dilate(fica, np.ones((3, 3), np.uint8)) > 0) & bordas & (m > 0)).astype(np.uint8))   # a própria linha de borda da barra fica
    # descasca a RAMPA de sombra de fora para dentro: pixel da beira bem mais claro que o miolo e SEM salto forte para o chão ao lado (a sombra se dissolve
    # no chão; a face iluminada da barra tem degrau nítido para o chão e fica)
    Lf = L.astype(np.float32); miolo_L = float(np.percentile(Lf[fica > 0], 30)) if fica.any() else 50.0
    # chão ORIGINAL mais próximo (inpaint de fora para dentro) e a distância até ele: a rampa de sombra sobe ~20-30 de claridade por pixel até o chão;
    # a face iluminada da barra tem um degrau de mais de 100 para o chão e não passa
    chao = cv2.inpaint(np.clip(L, 0, 255).astype(np.uint8), (fica * 255).astype(np.uint8), 3, cv2.INPAINT_TELEA).astype(np.float32)
    dist = cv2.distanceTransform(fica, cv2.DIST_L2, 3)
    rampa = (fica > 0) & (Lf > miolo_L + 35) & (Lf >= chao - 30.0 * dist)
    for _ in range(8):   # só descasca de fora para dentro (rampa contígua ao chão)
        borda_in = (fica > 0) & (cv2.erode(fica, np.ones((3, 3), np.uint8)) == 0)
        fora_L = cv2.dilate(np.where(fica > 0, 0, Lf).astype(np.float32), np.ones((3, 3), np.uint8))   # vizinho de fora mais claro (chão ou rampa já tirada)
        tira = borda_in & rampa & ((fora_L - Lf) >= 6)   # rampa sobe até o chão; face plana para no 1º pixel
        if not tira.any(): break
        fica[tira] = 0
    # o descascamento para em profundidades diferentes onde a barra se dissolve na sombra (borda mordida): fecha as mordidas sem passar do contorno de antes
    fica = ((cv2.medianBlur((fica * 255).astype(np.uint8), 7) > 127) & (m > 0)).astype(np.uint8)   # mediana: alisa mordidas e pontas sem empurrar borda reta
    return (fica * 255).astype(np.uint8)
def elipse(d): return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (d, d))

def matte_borda(bgr, m):
    """Alfa de borda MEDIDO: a base é escura e o fundo (chão/estofado) é claro, então a cobertura de cada pixel de borda sai da claridade dele entre a do fundo
    estimado (refeito por inpaint, sem a base) e a da base logo ao lado: a = (L_fundo - L) / (L_fundo - L_base). Miolo = 1; sem serrilhado nem franja escura."""
    m = m.astype(np.uint8); L = cv2.cvtColor(bgr, cv2.COLOR_BGR2LAB).astype(np.float32)[..., 0]
    L0 = cv2.cvtColor(bgr, cv2.COLOR_BGR2LAB).astype(np.float32)[..., 0]
    f0 = cv2.inpaint(bgr, (cv2.dilate(m, elipse(7)) * 255).astype(np.uint8), 3, cv2.INPAINT_TELEA); Lf0 = cv2.cvtColor(f0, cv2.COLOR_BGR2LAB).astype(np.float32)[..., 0]
    # o fio prateado da borda entra inteiro na base (em vez de virar pontilhado), mas só se for MUITO mais escuro que o fundo estimado: o estofado claro colado na barra não passa
    # o fio é tratado como UMA faixa: a máscara dele é suavizada (some o degrau de pixel de uma linha rasa) e vale 1 em toda a largura, sem alfa parcial pontilhado
    fio = ((cv2.dilate(m, elipse(3)) > 0) & (L0 < Lf0 - 35) & (L0 < 195) & (m == 0)).astype(np.float32)
    fio_s = ((cv2.GaussianBlur(fio, (0, 0), 1.6) > 0.35) & (cv2.dilate(fio.astype(np.uint8), elipse(5)) > 0)).astype(np.uint8)
    fio_s = np.zeros_like(fio_s)   # NÃO junta: a faixa cinza colada embaixo da barra é a SOMBRA dela no chão, não base
    zona = cv2.dilate(m, elipse(7)); miolo = cv2.erode(m, elipse(3))
    fundo = cv2.inpaint(bgr, (zona * 255).astype(np.uint8), 3, cv2.INPAINT_TELEA)
    Lf = cv2.cvtColor(fundo, cv2.COLOR_BGR2LAB).astype(np.float32)[..., 0]
    mi = miolo.astype(np.float32); LB = cv2.GaussianBlur(L * mi, (0, 0), 2.5) / np.maximum(cv2.GaussianBlur(mi, (0, 0), 2.5), 1e-3)   # claridade da base logo ao lado
    a = np.clip((Lf - L) / np.maximum(Lf - LB, 25.0), 0, 1); a = np.clip((a - 0.22) / 0.78, 0, 1)   # cobertura fraca (<22%) é sombra/textura do estofado: vira 0 (no tecido preto aparecia como ponta dourada)
    alfa = np.where(miolo > 0, 1.0, a * zona).astype(np.float32)
    mediana = cv2.medianBlur((np.clip(alfa, 0, 1) * 255).astype(np.uint8), 3).astype(np.float32) / 255   # tira pontos isolados de alfa na borda sem borrar o contorno
    alfa = np.where((miolo > 0) | (fio_s > 0), 1.0, mediana)
    # contorno como no recolor: a máscara vira curva, é alisada ao longo do próprio comprimento (cantos preservados), redesenhada numa grade 4x e reduzida por área
    # (antisserrilhado de verdade, sem rebarba). A máscara de partida é a dura + o que o alfa medido dá como base de fato (>0.5).
    try:
        import sys as _s, os as _o; _s.path.insert(0, _o.getcwd())
        from recolor_mascara import alpha_contorno_suave
        dura = (np.maximum(m, (alfa > 0.5).astype(np.uint8)) * 255).astype(np.uint8)
        dura = cv2.morphologyEx(dura, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
        # o contorno preto fino da própria barra (1-2 px bem escuros, L<110) é base: entra. A sombra no chão é cinza (L>=150) e fica de fora
        for _ in range(0 if 'b128' in os.environ.get('SEM', '') else 2): dura = np.where((cv2.dilate(dura, elipse(3)) > 0) & (L0 < 110), 255, dura).astype(np.uint8)
        if 'sombra' not in os.environ.get('SEM', ''): dura = tira_sombra(L0, dura)
        if 'sombra2' not in os.environ.get('SEM', ''): dura = corta_sombra_baixo(L0, dura)
        lisa, _f = alpha_contorno_suave(bgr, dura, SIGMA_BORDA, sup=int(os.environ.get('SUP_BORDA', '4')), area_min=20, recuo=0.0, canto_tol=CANTO_BORDA)
        DURA['m'] = dura > 127   # o que era base na máscara dura e ficou fora do contorno liso vira fundo reconstruído (como a parede no recolor)
        return np.clip(lisa.astype(np.float32), 0, 1)
    except Exception:
        return np.clip(cv2.GaussianBlur(alfa, (0, 0), 0.5), 0, 1)

def corta_vu(bgr, alfa):
    """Tira o "véu": o alisamento do contorno preenche as concavidades (a junção do pé com o assento, os cantos) e a máscara fica com uma casquinha de FUNDO em volta.
    Na faixa de borda (fora do núcleo da base) cada pixel só fica se a cor dele for de fato diferente do fundo reconstruído ao redor (inpaint sem a base), na proporção
    da distância base-fundo; pixel que é fundo puro vira 0. Não mexe no miolo, nem em base escura (essa tem o matte próprio)."""
    m = alfa > 0.5
    if m.sum() < 200 or 'vu' in os.environ.get('SEM', ''): return alfa
    nucleo = cv2.erode(m.astype(np.uint8), elipse(7)) > 0
    if nucleo.sum() < 100: nucleo = m
    zona = (cv2.dilate(m.astype(np.uint8), elipse(11)) * 255).astype(np.uint8)
    fundo = cv2.inpaint(bgr, zona, 4, cv2.INPAINT_TELEA)
    lab = cv2.cvtColor(bgr, cv2.COLOR_BGR2LAB).astype(np.float32); labf = cv2.cvtColor(fundo, cv2.COLOR_BGR2LAB).astype(np.float32)
    base = np.median(lab[nucleo], 0)
    d_base = np.linalg.norm(base[None, None, :] - labf, axis=2); d_px = np.linalg.norm(lab - labf, axis=2)
    c = np.clip((d_px - 5.0) / np.maximum(0.5 * d_base - 5.0, 4.0), 0, 1)
    c = np.where(d_base < 14.0, 1.0, c)   # base quase da cor do fundo: não dá para medir, mantém
    c = cv2.GaussianBlur(c.astype(np.float32), (0, 0), 0.7)
    faixa = (alfa > 0) & ~nucleo
    out = alfa.copy(); out[faixa] = np.minimum(alfa[faixa], c[faixa])
    return out

def refina_borda(bgr, m):
    """Ajusta a máscara à borda REAL da imagem (GrabCut, só numa faixa estreita em volta): tira o que pegou de chão/sombra e completa os trechos da base que a
    cor sozinha deixou de fora. O miolo da máscara é tratado como certo; o que está a mais de ~10 px dela é fundo certo."""
    h, w = m.shape; r = max(5, int(min(h, w) * 0.010))
    zona = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1)))
    ys, xs = np.where(zona > 0)
    if len(ys) == 0: return m
    y0, y1, x0, x1 = max(ys.min() - 4, 0), min(ys.max() + 5, h), max(xs.min() - 4, 0), min(xs.max() + 5, w)
    gc = np.full((h, w), cv2.GC_BGD, np.uint8); gc[zona > 0] = cv2.GC_PR_BGD; gc[m > 0] = cv2.GC_PR_FGD
    Lb = cv2.cvtColor(bgr, cv2.COLOR_BGR2LAB)[..., 0]
    gc[(cv2.erode(m, np.ones((3, 3), np.uint8)) > 0) & (Lb < 120)] = cv2.GC_FGD   # certo só o que é escuro de fato (a face iluminada e a franja ficam como 'provável')
    sub = gc[y0:y1, x0:x1].copy(); bg_m = np.zeros((1, 65), np.float64); fg_m = np.zeros((1, 65), np.float64)
    try:
        cv2.grabCut(bgr[y0:y1, x0:x1], sub, None, bg_m, fg_m, 6, cv2.GC_INIT_WITH_MASK)
    except Exception:
        return m
    out = np.zeros((h, w), np.uint8); out[y0:y1, x0:x1] = ((sub == cv2.GC_FGD) | (sub == cv2.GC_PR_FGD)).astype(np.uint8)
    # vãos no meio de uma barra (trecho de cinza médio) e barras finas mais claras coladas na base (face prateada do travessão do outro lado): a barra é
    # localmente mais escura que a vizinhança; a sombra do chão é suave e não passa nesse teste
    Lf = Lb.astype(np.float32); fora = (out == 0).astype(np.float32); Lbl = cv2.GaussianBlur(Lf * fora, (0, 0), 6) / np.maximum(cv2.GaussianBlur(fora, (0, 0), 6), 1e-3)   # média do entorno SEM a base (a barra escura já achada não pode puxar a média)
    fecha = cv2.morphologyEx(out, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (25, 25)))
    vao = (fecha > 0) & (out == 0) & (Lf < 175) & ('vao' not in os.environ.get('SEM', ''))
    perto = cv2.dilate(out, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13)))
    crista = (Lbl - Lf) > 14
    barra = crista & (out == 0) & (Lf < 140) & ('barra' not in os.environ.get('SEM', ''))   # barra escura: segue longe (vão comprido)
    anel = (cv2.dilate(out, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))) > 0) & (Lf < 200) & (out == 0)   # só 2 px em volta e só o que é de fato escuro: pega o fio prateado da borda sem vazar para a sombra do chão
    add = (vao | barra).astype(np.uint8); add = cv2.morphologyEx(add, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
    n, lab_c, st, _ = cv2.connectedComponentsWithStats(add); toca = cv2.dilate(out, np.ones((5, 5), np.uint8))
    for i in range(1, n):
        comp = lab_c == i
        if st[i, 4] >= 10 and (toca[comp] > 0).any(): out[comp] = 1
    # (sem anel em volta: o cinza colado na barra é sombra no chão e fica como está)
    return cv2.morphologyEx(out, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))

def grad_cinza(im):
    g = cv2.GaussianBlur(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32), (0, 0), 1.2)
    m = np.sqrt(cv2.Sobel(g, cv2.CV_32F, 1, 0) ** 2 + cv2.Sobel(g, cv2.CV_32F, 0, 1) ** 2); return m / (m.max() + 1e-6)

def estende_escura(lab, reg, uph):
    """Base ESCURA (preta): o detector costuma deixar de fora o travessão fino do chão e a tira embaixo do assento. Soma os pixels tão escuros quanto a base,
    ligados a ela, fora do estofado e perto dela. Base clara/colorida não passa por aqui (o molde por saturação já pega)."""
    L = lab[..., 0]; base_L = L[reg > 0]
    nucleo = base_L[base_L < 100]   # a máscara do detector traz franja clara de borda: o "tom" da base é o núcleo escuro
    if len(base_L) < 200 or len(nucleo) < 0.4 * len(base_L) or float(np.median(nucleo)) > 70: return reg
    lim = max(float(np.percentile(nucleo, 80)) + 8, 110.0);   # o travessão tem uma face iluminada (L médio); sombra de chão fica bem acima disso
    h, w = L.shape; r = max(6, int(min(h, w) * 0.045))
    zona = cv2.dilate(reg, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1)))
    tecido = cv2.dilate(uph.astype(np.uint8), np.ones((5, 5), np.uint8)) if uph is not None else np.zeros_like(reg)
    if uph is not None and uph.any() and float(np.median(L[uph > 0])) > 150: tecido = np.zeros_like(reg)   # estofado CLARO: o que é bem escuro e encostado na base é base (a tira sob o assento)
    cand = ((L < lim) & (tecido == 0)).astype(np.uint8); cand = cv2.morphologyEx(cand, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
    n, lab_c, st, _ = cv2.connectedComponentsWithStats(cand); toca = cv2.dilate(reg, np.ones((5, 5), np.uint8)); out = reg.copy()
    for i in range(1, n):
        comp = lab_c == i
        if 12 <= st[i, 4] <= max(int(reg.sum() * 1.5), 800) and (toca[comp] > 0).any(): out[comp] = 1   # o travessão pode ir longe do pé; o limite de área barra vazar para sombra/estofado
    # a face de cima do travessão é iluminada (cinza, mais clara que o resto da base): entra o que é só um pouco mais claro e está colado no que já é base
    perto = cv2.dilate(out, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * max(4, int(min(h, w) * 0.01)) + 1,) * 2))
    face = ((L < 150) & (perto > 0) & (tecido == 0) & ('face' not in os.environ.get('SEM', ''))).astype(np.uint8); face = cv2.morphologyEx(face, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
    return np.maximum(out, face)

def hex_de_lab(lab):
    return '#%02x%02x%02x' % tuple(int(v) for v in cv2.cvtColor(np.uint8([[np.clip(lab, 0, 255).astype(np.uint8)]]), cv2.COLOR_LAB2RGB)[0, 0])

ap = argparse.ArgumentParser(); ap.add_argument('--mestre', default=''); ap.add_argument('--cor', default='#1e1e1e'); ap.add_argument('--ref-base', default=''); ap.add_argument('--ref-ponto', default='', help='x,y (frações 0-1) sobre a base na foto de referência'); ap.add_argument('--so-amostra', action='store_true')
ap.add_argument('--miniatura', default='', help='com --mascara: grava a foto mestre com a máscara em rosa (miniatura) e sai'); ap.add_argument('--mascara', default='', help='máscara da base já pronta (PNG, branco = base): usa ela em vez de detectar'); ap.add_argument('--so-mascara', default='', help='grava o alfa da base da foto mestre neste PNG e sai'); ap.add_argument('--detalhe', type=float, default=0.7, help='quanto do veio fino da madeira fica (0 = liso, 1 = veio inteiro)'); ap.add_argument('--entradas', nargs='*', default=[]); ap.add_argument('--saidas', nargs='*', default=[])
ap.add_argument('--suaviza', type=float, default=10.0, help='raio (px) da suavização do tom geral da base: maior = some com as manchas do veio'); ap.add_argument('--bilateral', type=float, default=40.0, help='se > 0, suaviza com filtro que respeita quinas (valor = tolerância de claro/escuro); --suaviza vira o raio espacial'); ap.add_argument('--contraste', type=float, default=0.9, help='quanto do contraste claro/escuro da referência fica (1 = todo)')
a = ap.parse_args(); DETALHE = a.detalhe; SUAVIZA = a.suaviza; BILATERAL = a.bilateral; CONTRASTE = a.contraste
if a.so_amostra:   # só mostra que cor a marcação pegou (e onde), sem criar nada
    if not a.ref_base: raise SystemExit(json.dumps({'erro': 'faltou a foto'}))
    img = abrir(a.ref_base)
    if a.ref_ponto: fx, fy = [float(v) for v in a.ref_ponto.split(',')]; px, reg = regiao_ponto(img, fx, fy)
    else: px, reg = regiao_auto(a.ref_base)
    if px is None: raise SystemExit(json.dumps({'erro': 'Não achei a base nesse ponto, ou a área marcada ficou grande demais (estofado ou fundo). Clique no meio de um pé ou da estrutura.'}))
    vis = img.copy(); cont, _ = cv2.findContours(reg, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE); cv2.drawContours(vis, cont, -1, (255, 200, 0), max(2, img.shape[0] // 300))
    esc = 520 / max(vis.shape[:2]); vis = cv2.resize(vis, (int(vis.shape[1] * esc), int(vis.shape[0] * esc)), interpolation=cv2.INTER_AREA)
    ok, buf = cv2.imencode('.jpg', vis, [cv2.IMWRITE_JPEG_QUALITY, 85]); import base64
    print(json.dumps({'ok': True, 'hex': hex_de_lab(np.median(px, 0)), 'pixels': int(len(px)), 'imagem': 'data:image/jpeg;base64,' + base64.b64encode(buf.tobytes()).decode()})); raise SystemExit(0)
if not a.mestre or (not a.entradas and not a.so_mascara and not a.miniatura): raise SystemExit(json.dumps({'erro': 'faltou a foto mestre e as imagens'}))
if not a.so_mascara and not a.miniatura and len(a.entradas) != len(a.saidas): raise SystemExit(json.dumps({'erro': 'entradas e saídas diferentes'}))
COMPOR_FUNDO = False; mestre = abrir(a.mestre)
if a.mascara:   # máscara pronta (editada à mão ou guardada): só alisa o contorno como no recolor e usa
    mg = cv2.imdecode(np.fromfile(a.mascara, np.uint8), cv2.IMREAD_GRAYSCALE)
    if mg is None: raise SystemExit(json.dumps({'erro': 'não consegui abrir a máscara'}))
    if mg.shape != mestre.shape[:2]: mg = cv2.resize(mg, (mestre.shape[1], mestre.shape[0]), interpolation=cv2.INTER_NEAREST)
    dura = ((mg > 127) * 255).astype(np.uint8)
    if a.miniatura:
        v = mestre.astype(np.float32); mm = (dura > 0)[..., None]; v = np.where(mm, v * 0.35 + np.array([110, 0, 255], np.float32) * 0.65, v)
        ys, xs = np.where(dura > 0)
        if len(ys):   # recorta em volta da base (com folga) para a miniatura mostrar o que importa
            pad = 40; y0, y1, x0, x1 = max(ys.min() - pad, 0), min(ys.max() + pad, v.shape[0]), max(xs.min() - pad, 0), min(xs.max() + pad, v.shape[1]); v = v[y0:y1, x0:x1]
        esc = 420 / max(v.shape[:2]); v = cv2.resize(v.astype(np.uint8), (int(v.shape[1] * esc), int(v.shape[0] * esc)), interpolation=cv2.INTER_AREA)
        ok, buf = cv2.imencode('.jpg', v, [cv2.IMWRITE_JPEG_QUALITY, 85]); buf.tofile(a.miniatura); print(json.dumps({'ok': True})); raise SystemExit(0)
    try:
        if os.environ.get('MASC_DIRETA'): raise LookupError('máscara direta')   # quinas da máscara editada à mão ficam como desenhadas (só um leve alisamento abaixo)
        import sys as _s; _s.path.insert(0, os.getcwd())
        from recolor_mascara import alpha_contorno_suave
        alfa0 = np.clip(alpha_contorno_suave(mestre, dura, SIGMA_BORDA, sup=int(os.environ.get('SUP_BORDA', '4')), area_min=20, recuo=0.0, canto_tol=CANTO_BORDA)[0].astype(np.float32), 0, 1)
    except Exception:
        alfa0 = cv2.GaussianBlur((dura > 0).astype(np.float32), (0, 0), float(os.environ.get('MASC_DIRETA') or 0.6))
    regiao = cv2.dilate((dura > 0).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
    COMPOR_FUNDO = bool(base_escura(cv2.cvtColor(mestre, cv2.COLOR_BGR2LAB).astype(np.float32)[..., 0], (dura > 0).astype(np.uint8))[0])
    if not COMPOR_FUNDO: alfa0 = corta_vu(mestre, alfa0)
    if a.so_mascara:
        ok, buf = cv2.imencode('.png', (alfa0 * 255).astype(np.uint8)); buf.tofile(a.so_mascara); print(json.dumps({'ok': True, 'pixels': int((alfa0 > 0.5).sum())})); raise SystemExit(0)
else: alfa0, regiao = alfa_madeira(mestre)
try:
    if a.mascara: raise LookupError('máscara pronta: não detecta')
    # o detector (GroundingDINO + SAM2) completa a máscara com o que a cor não pegou (lado do pé mais claro/escuro)
    _px, _rd = regiao_auto(a.mestre)
    if _rd is not None:
        det = cv2.GaussianBlur((cv2.dilate(_rd, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (DIL_BASE, DIL_BASE))) if DIL_BASE > 1 else (cv2.erode(_rd, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * ERO_BASE + 1, 2 * ERO_BASE + 1))) if ERO_BASE > 0 else _rd)).astype(np.float32), (0, 0), 0.8)
        fino = alfa_escura(mestre, _rd)   # base escura: alfa fino de borda; o conjunto de pixels p/ os quantis continua o mesmo de antes (a cor aprovada não muda)
        if fino is not None: alfa0 = fino; regiao = (det > 0.5).astype(np.uint8); COMPOR_FUNDO = True
        else:
            alfa0 = det if alfa0 is None else np.maximum(alfa0, det)
            regiao = (alfa0 > 0.5).astype(np.uint8)
except Exception:
    pass
if alfa0 is not None and not a.mascara and not COMPOR_FUNDO: alfa0 = corta_vu(mestre, alfa0)
if alfa0 is None: raise SystemExit(json.dumps({'erro': 'Não achei a base colorida na foto mestre (base preta, cinza ou branca?). Esta troca parte de uma base colorida, como madeira.'}))
if a.so_mascara:
    ok, buf = cv2.imencode('.png', (np.clip(alfa0, 0, 1) * 255).astype(np.uint8)); buf.tofile(a.so_mascara); print(json.dumps({'ok': True, 'pixels': int((alfa0 > 0.5).sum())})); raise SystemExit(0)
lm = cv2.cvtColor(mestre, cv2.COLOR_BGR2LAB).astype(np.float32); fonte = lm[regiao > 0]
qs = np.linspace(0, 100, 101); fonteL = np.percentile(fonte[:, 0], qs)
modo = 'tom unico'
alvoL = None; alvo_ab = hex_lab(a.cor)[1:]
if a.ref_base:
    if a.ref_ponto:
        fx, fy = [float(v) for v in a.ref_ponto.split(',')]; px, _r = regiao_ponto(abrir(a.ref_base), fx, fy)
        if px is None: raise SystemExit(json.dumps({'erro': 'Não achei a base no ponto marcado da foto de referência (ou a área ficou grande demais). Marque o meio de um pé ou da estrutura.'}))
    else:
        px, _r = regiao_auto(a.ref_base)   # sem ponto: o detector acha os pés sozinho
        if px is None: raise SystemExit(json.dumps({'erro': 'Não consegui achar os pés/a base nessa foto. Clique no meio de um pé para marcar.'}))
    if len(px) > 400:
        alvoL = np.percentile(px[:, 0], qs); alvo_ab = np.median(px[:, 1:], 0); modo = 'referencia'
if alvoL is None:   # sem referência: uma curva simples que leva a mediana da base para o L do tom pedido, mantendo o relevo relativo
    alvoL = fonteL * (hex_lab(a.cor)[0] / max(float(np.median(fonte[:, 0])), 1))
# os quantis de origem precisam ser crescentes para o interp
alvo_med = float(alvoL[50]); fonteL = np.maximum.accumulate(fonteL + np.arange(len(fonteL)) * 1e-4); feitos = []; movidas = []; avisos = []; GRAD_M = grad_cinza(mestre); JANELA = cv2.createHanningWindow(GRAD_M.shape[::-1], cv2.CV_32F)
for ent, sai in zip(a.entradas, a.saidas):
    im = abrir(ent); w = alfa0
    if im.shape[:2] != mestre.shape[:2]: w = cv2.resize(alfa0, (im.shape[1], im.shape[0]))
    # as fotos das cores são a MESMA foto recolorida: a base está no mesmo lugar da mestre, então o molde vale sem analisar de novo.
    # Só confere o deslocamento (sub-pixel): se for desprezível nada muda; se for pequeno, desloca o molde; se for grande, não arrisca e avisa.
    if im.shape[:2] == mestre.shape[:2]:
        (dx, dy), resp = cv2.phaseCorrelate(GRAD_M, grad_cinza(im), JANELA)
        if abs(dx) > 0.6 or abs(dy) > 0.6:
            if abs(dx) > 20 or abs(dy) > 20 or resp < 0.05: avisos.append(os.path.basename(ent) + f': a base não está no lugar da mestre (desloc. {dx:.0f},{dy:.0f}px); esta foto não foi trocada'); continue
            w = cv2.warpAffine(w, np.float32([[1, 0, dx], [0, 1, dy]]), (w.shape[1], w.shape[0]), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0); movidas.append(os.path.basename(ent))
    lo = cv2.cvtColor(im, cv2.COLOR_BGR2LAB).astype(np.float32); new = lo.copy()
    # claro/escuro em duas camadas: o tom geral (sombra, brilho, quantis da referência) e o veio fino da madeira, que é atenuado (a base pintada de
    # preto é lisa; o veio inteiro virava textura suja). A média local é calculada só dentro da base para não puxar o tecido claro da borda.
    wb = np.maximum(w, 1e-3); L0 = lo[..., 0]
    if COMPOR_FUNDO:   # pixel de borda = mistura de base e fundo: para o tom da base usa a claridade da base logo ao lado, não a do pixel misturado
        mi = (w >= 0.99).astype(np.float32); FL = cv2.GaussianBlur(L0 * mi, (0, 0), 2.5) / np.maximum(cv2.GaussianBlur(mi, (0, 0), 2.5), 1e-3)
        L0 = np.where(mi > 0, L0, FL).astype(np.float32)
        L0 = cv2.medianBlur(np.clip(L0, 0, 255).astype(np.uint8), 3).astype(np.float32)   # brilho de 1 px na quina da barra (linha rasa) virava fileira de pontos claros no dourado
    if BILATERAL > 0:   # suavização que respeita as quinas: some com as manchas do veio, mas mantém a luz/sombra entre as faces do pé (a "profundidade")
        Lb = L0.copy()
        for _ in range(2): Lb = cv2.bilateralFilter(Lb, 0, BILATERAL, SUAVIZA)
        suave = Lb
    else: suave = cv2.GaussianBlur(L0 * wb, (0, 0), SUAVIZA) / cv2.GaussianBlur(wb, (0, 0), SUAVIZA)
    mapa = np.interp(suave, fonteL, alvoL)
    mapa = alvo_med + (mapa - alvo_med) * CONTRASTE   # manchas escuras do veio: o contraste do tom geral é comprimido junto com a suavização
    new[..., 0] = mapa + (L0 - suave) * DETALHE
    # cor: quase neutra (da referência); mantém uma fração do desvio de cor original só para não ficar chapado
    new[..., 1] = alvo_ab[0] + (lo[..., 1] - np.median(fonte[:, 1])) * 0.15; new[..., 2] = alvo_ab[1] + (lo[..., 2] - np.median(fonte[:, 2])) * 0.15
    w3 = w[..., None]
    if COMPOR_FUNDO:   # fundo estimado SEM a base (inpaint): o dourado é composto sobre ele, então a borda não leva o preto original
        zc = cv2.dilate((w > 0.001).astype(np.uint8), elipse(7))
        fundo = cv2.inpaint(im, (zc * 255).astype(np.uint8), 3, cv2.INPAINT_TELEA)
        fl = cv2.cvtColor(fundo, cv2.COLOR_BGR2LAB).astype(np.float32)
        # resto da base antiga logo fora do contorno liso (fio prateado/franja escura que ficou de fora): vira fundo reconstruído, como a "parede" no recolor
        # só o resto de base PRETA de fato, colado no contorno (1 px); a sombra cinza no chão continua
        resto = np.zeros(w.shape, bool)   # nada fora do contorno é apagado: a sombra no chão (mesmo a parte mais escura, colada na barra) fica como está
        # pixel de borda: compõe sobre o PRÓPRIO pixel, só puxando metade do caminho para o fundo onde ele é mais escuro (o fundo reconstruído puro, entre barra e
        # tecido, sai claro demais e virava uma fresta tracejada)
        meio = np.where((lo[..., 0] < fl[..., 0])[..., None], 0.5 * lo + 0.5 * fl, lo)
        base_lab = np.where(resto[..., None], fl, np.where((w > 0.001)[..., None], meio, lo))
    else: base_lab = lo
    out = cv2.cvtColor(np.clip(base_lab * (1 - w3) + new * w3, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR)
    if sai.lower().endswith('.png'): ok, buf = cv2.imencode('.png', out)
    else: ok, buf = cv2.imencode('.jpg', out, [cv2.IMWRITE_JPEG_QUALITY, 97, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])
    buf.tofile(sai); feitos.append(sai)
print(json.dumps({'ok': True, 'feitos': len(feitos), 'modo': modo, 'pixels': int(regiao.sum()), 'movidas': len(movidas), 'avisos': avisos, 'hex': hex_de_lab(np.array([alvoL[50], alvo_ab[0], alvo_ab[1]]))}))
