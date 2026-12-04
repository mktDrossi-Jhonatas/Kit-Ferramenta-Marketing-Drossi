# -*- coding: utf-8 -*-
"""Kits de fundo infinito, com a mesma lógica do gerador de kits (kit4-fundo-infinito/gerar_kits_cli.py):
o fundo de estúdio vira branco, o produto é recortado pela caixa e posto nas células do layout do app.

  Kit do mesmo produto (2/3/4/6/8 cópias de UMA foto):
    python kit_foto.py --foto F.jpg --saida DIR --kits 2,4

  Kit com produtos diferentes (uma foto por célula, na ordem das células do layout):
    python kit_foto.py --misto --layout 3 --foto POLTRONA.png --foto POLTRONA.png --foto SOFA.png --saida DIR
    (opcional: --dim 82,66,63 --dim 82,66,63 --dim 80,112,65 = altura,largura,profundidade reais em cm de cada foto, para manter a proporção entre os produtos)

Só LÊ as fotos. Grava "kit <N>.jpg" (ou "kit misto.jpg") em --saida e nunca sobrescreve (nome existente é pulado).
Uma linha JSON por evento no stdout: kit_ok / kit_erro / erro. Sem créditos, tudo local.
"""
import argparse, json, os, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
KIT4 = os.environ.get("CORRECAO_KIT4_DIR") or os.path.join(AQUI, "..", "kit4-fundo-infinito")
sys.path.insert(0, os.path.abspath(KIT4))

import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402
import gerar_kits_cli as g  # noqa: E402


def ev(**kw):
    print(json.dumps(kw, ensure_ascii=False), flush=True)


def nucleo_produto(im, caixa):
    """Caixa só do CORPO do produto (cor ou escuro), sem a sombra suave que a caixa normal também inclui.
    Se achar pouco (produto claro e sem cor), volta para a caixa normal."""
    a = np.asarray(im).astype(np.float32)
    d = np.sqrt(((a - 255.0) ** 2).sum(-1))
    m = ((a.max(-1) - a.min(-1)) > 16) | (d > 110)
    ys, xs = np.where(m.sum(1) >= 3)[0], np.where(m.sum(0) >= 3)[0]
    if not len(ys) or not len(xs):
        return caixa
    nx, ny, nw, nh = int(xs[0]), int(ys[0]), int(xs[-1] - xs[0] + 1), int(ys[-1] - ys[0] + 1)
    if nw < caixa[2] * .55 or nh < caixa[3] * .55:
        return caixa
    return nx, ny, nw, nh


def mascara_corpo(a):
    """O CORPO do produto (cor ou escuro de verdade), sem a sombra: sombra é cinza e mais clara que um pé preto.
    Devolve um mapa 0..1 com folga em volta, para proteger o produto quando as bordas da foto esmaecem."""
    from PIL import ImageFilter
    mx, mn = a.max(-1), a.min(-1)
    lum = a.mean(-1)
    m = ((mx - mn) > 28) | (lum < 80)
    im = Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MaxFilter(3))   # tira pontinhos
    im = im.filter(ImageFilter.MaxFilter(17)).filter(ImageFilter.GaussianBlur(7))   # folga de ~8 px, suave
    return np.asarray(im).astype(np.float32) / 255.0


def suaviza_bordas(im, caixa):
    """A sombra do produto vai até a borda da foto original; ao reduzir a foto no kit, essa borda aparecia como um corte reto.
    As bordas da foto esmaecem para o branco por uma faixa FIXA (12%), e o corpo do produto fica protegido por uma máscara
    (antes a faixa encolhia quando o produto encostava na borda, e a sombra ali era cortada reto)."""
    a = np.asarray(im).astype(np.float32)
    H, W = a.shape[:2]
    fx, fy = max(8, int(W * .12)), max(8, int(H * .12))

    def rampa(n, ini, fim):
        t = np.ones(n, np.float32)
        if ini:
            t[:ini] = np.minimum(t[:ini], np.arange(ini, dtype=np.float32) / ini)
        if fim:
            t[n - fim:] = np.minimum(t[n - fim:], np.arange(fim - 1, -1, -1, dtype=np.float32) / fim)
        return t * t * (3 - 2 * t)

    al = rampa(H, fy, fy)[:, None] * rampa(W, fx, fx)[None, :]
    al = np.maximum(al, mascara_corpo(a))   # o produto nunca esmaece
    out = 255.0 - (255.0 - a) * al[..., None]
    return Image.fromarray(np.clip(out + .5, 0, 255).astype(np.uint8))


def preparar(caminho):
    """Abre a foto, confere que é de fundo de estúdio e devolve (imagem com fundo branco, caixa do produto)."""
    im = g.abrir(caminho)
    if min(im.size) < 300:
        raise RuntimeError("foto pequena demais (menos de 300 px): " + os.path.basename(caminho))
    if not g.eh_estudio(np.asarray(im.resize((128, 128))).astype(np.float32)):
        raise RuntimeError("a foto não é de fundo infinito (fundo claro e liso); o kit só funciona com fundo de estúdio: " + os.path.basename(caminho))
    im = g.fundo_plano(im)
    caixa = g.caixa_produto(im)
    if not caixa:
        raise RuntimeError("produto não detectado na foto: " + os.path.basename(caminho))
    nuc = nucleo_produto(im, caixa)
    return suaviza_bordas(im, nuc), caixa, nuc


# quanto da escala vem da largura vista a 45° (0 = só altura, 1 = só largura); mais largura = o produto mais largo (namoradeira) fica maior em relação ao estreito (poltrona)
PESO_LARGURA = 1.0
# correção visual: a peça estreita e alta (poltrona) ao lado de uma larga (namoradeira) parece maior; reduz um pouco mais
FATOR_ESTREITO = 0.90


def px_por_cm(nuc, dim):
    """Pixels da foto por cm real do produto. Pesa a ALTURA total e a LARGURA vista a 45° (PESO_LARGURA) ((largura + profundidade) x 0,707),
    porque só a altura deixava o produto mais largo/baixo (a namoradeira) menor do que parece na vida real."""
    nw, nh = nuc[2], nuc[3]
    alt, larg, prof = dim
    ph = nh / alt
    if larg and prof:
        pw = nw / ((larg + prof) * 0.7071)
        return ph ** (1 - PESO_LARGURA) * pw ** PESO_LARGURA
    return ph


def caixas_misto(itens, n, dims=None):
    """Onde cada peça cai no encaixe AUTOMÁTICO: devolve (OUT, [(esc, cx, cy)]) com a escala da foto e o centro do corpo do
    produto (em px da tela). É a base do ajuste manual: o manual só multiplica a escala e troca o centro."""
    OUT = min(g.MAX_OUT, max(max(im.size) for im, _, _ in itens))
    cels = g.celulas(n, OUT)
    ks = None
    if dims and len(dims) == len(itens) and all(d[0] for d in dims):
        ks = [px_por_cm(nuc, d) for (im, caixa, nuc), d in zip(itens, dims)]
        c = min(min(cw * g.FILL_FACTOR * k / nuc[2], ch * g.FILL_FACTOR * k / nuc[3])
                for (im, caixa, nuc), (cx, cy, cw, ch), k in zip(itens, cels, ks))
    out = []
    for idx, ((im, caixa, nuc), (cx, cy, cw, ch)) in enumerate(zip(itens, cels)):
        nw, nh = nuc[2], nuc[3]
        esc = c / ks[idx] if ks else min(cw / nw, ch / nh) * g.FILL_FACTOR
        if ks and dims[idx][1] and dims[idx][1] < max(d[1] for d in dims) * 0.8:
            esc *= FATOR_ESTREITO   # peça bem mais estreita que as outras (poltrona ao lado da namoradeira): alta e volumosa, parece maior do que é
        out.append((esc, cx + cw / 2, cy + ch / 2))
    return OUT, out


def montar_misto(itens, n, dims=None, manual=None):
    """Cada célula do layout recebe a SUA foto. Com --dim (altura,largura,profundidade em cm), todos os produtos usam a MESMA
    escala (pixels do kit por cm real), então a namoradeira e a poltrona ficam na proporção verdadeira; sem --dim, cada um
    enche a própria célula. O que vale é o CORPO do produto (sem a sombra), que pode passar da célula e esmaece nas bordas.
    manual (opcional): [{x, y, s}] por peça = centro do corpo em fração da tela e multiplicador da escala automática
    (o mesmo modo manual do gerador de kits: arrastar e redimensionar)."""
    OUT, auto = caixas_misto(itens, n, dims)
    canvas = np.full((OUT, OUT, 3), 255, np.float32)
    usar_manual = bool(manual) and len(manual) == len(itens)
    for idx, ((im, caixa, nuc), (esc, cx, cy)) in enumerate(zip(itens, auto)):
        W, H = im.size
        nx, ny, nw, nh = nuc
        if usar_manual:
            m = manual[idx]
            esc *= min(4.0, max(0.25, float(m.get("s", 1))))
            cx, cy = float(m.get("x", cx / OUT)) * OUT, float(m.get("y", cy / OUT)) * OUT
        dw, dh = nw * esc, nh * esc
        fa = np.asarray(im.resize((max(1, round(W * esc)), max(1, round(H * esc))), Image.LANCZOS)).astype(np.float32)
        ox, oy = round(cx - dw / 2 - nx * esc), round(cy - dh / 2 - ny * esc)
        x0, y0 = max(0, ox), max(0, oy)
        x1, y1 = min(OUT, ox + fa.shape[1]), min(OUT, oy + fa.shape[0])
        if x1 > x0 and y1 > y0:
            np.minimum(canvas[y0:y1, x0:x1], fa[y0 - oy:y1 - oy, x0 - ox:x1 - ox], out=canvas[y0:y1, x0:x1])
    return Image.fromarray(np.clip(canvas + .5, 0, 255).astype(np.uint8))


def plano_misto(itens, n, dims=None):
    """Para o editor da tela: cada peça com uma miniatura do CORPO (fundo branco) e o retângulo dela no encaixe automático,
    em fração da tela (cx, cy, w, h)."""
    import base64, io
    OUT, auto = caixas_misto(itens, n, dims)
    pecas = []
    for (im, caixa, nuc), (esc, cx, cy) in zip(itens, auto):
        nx, ny, nw, nh = nuc
        mini = im.crop((nx, ny, nx + nw, ny + nh))
        f = min(1.0, 420 / max(mini.size))
        if f < 1:
            mini = mini.resize((max(1, round(mini.size[0] * f)), max(1, round(mini.size[1] * f))), Image.LANCZOS)
        b = io.BytesIO()
        mini.convert("RGB").save(b, "JPEG", quality=86)
        pecas.append({"img": "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode(), "cx": cx / OUT, "cy": cy / OUT, "w": nw * esc / OUT, "h": nh * esc / OUT})
    return pecas


# ── disposição das células (além do layout padrão do gerador de kits) ──
# padrão: 2 lado a lado · 3 com 2 em cima e 1 embaixo · 4 em 2x2 · 6 em 3x2 · 8 em 4x2. A tela continua quadrada.
DISP_PADRAO = {2: "lado", 3: "2+1", 4: "2x2", 6: "3x2", 8: "4x2"}
GRADES = {(2, "pilha"): (1, 2), (3, "linha"): (3, 1), (3, "coluna"): (1, 3), (4, "linha"): (4, 1), (4, "coluna"): (1, 4), (6, "2x3"): (2, 3), (8, "2x4"): (2, 4)}


def celulas_disp(n, OUT, disp, orig):
    d = disp.get(n)
    if not d or d == DISP_PADRAO.get(n):
        return orig(n, OUT)
    if n == 3 and d == "1+2":   # a célula larga em cima (1ª foto) e duas embaixo
        pad, gap = round(OUT * .03), round(OUT * .014)
        topH = round(OUT * .47)
        botH = OUT - pad * 2 - topH - gap
        hw = (OUT - pad * 2 - gap) / 2
        return [(pad, pad, OUT - pad * 2, botH), (pad, pad + botH + gap, hw, topH), (pad + hw + gap, pad + botH + gap, hw, topH)]
    cols, rows = GRADES[(n, d)]
    pad, gap = (round(OUT * .05), round(OUT * .02)) if n == 2 else (round(OUT * .03), round(OUT * .01))
    cw = (OUT - pad * 2 - gap * (cols - 1)) / cols
    ch = (OUT - pad * 2 - gap * (rows - 1)) / rows
    return [(pad + (i % cols) * (cw + gap), pad + (i // cols) * (ch + gap), cw, ch) for i in range(cols * rows)]


def aplicar_disp(texto):
    """--disp "2=pilha,3=1+2": troca o cálculo das células do gerador de kits só nesta execução."""
    disp = {}
    for par in (texto or "").split(","):
        if "=" in par:
            k, v = par.split("=", 1)
            if k.strip().isdigit() and (int(k), v.strip()) in set(GRADES) | {(3, "1+2")}:
                disp[int(k)] = v.strip()
    if disp:
        orig = g.celulas
        g.celulas = lambda n, OUT: celulas_disp(n, OUT, disp, orig)
    return disp


def gravar(saida, nome, imagem, n):
    os.makedirs(saida, exist_ok=True)
    destino = os.path.join(saida, nome)
    try:
        if os.path.exists(destino):
            raise RuntimeError("já existe")
        with open(destino, "xb") as fh:
            fh.write(g.jpeg_ate(imagem))
        ev(tipo="kit_ok", n=n, arquivo=nome)
    except Exception as e:
        ev(tipo="kit_erro", n=n, erro=str(e))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--foto", action="append", required=True)
    ap.add_argument("--saida", default="")   # obrigatório, menos no --plano
    ap.add_argument("--kits")
    ap.add_argument("--misto", action="store_true")
    ap.add_argument("--layout", type=int)
    ap.add_argument("--dim", action="append")   # "altura,largura,profundidade" em cm de cada foto do --misto, na mesma ordem
    ap.add_argument("--disp")   # "2=pilha,3=1+2": disposição das células por tamanho de kit (omitido = layout padrão)
    ap.add_argument("--manual")   # JSON [{"x":0.3,"y":0.4,"s":1.1},...]: centro (fração da tela) e escala de cada peça do --misto, na ordem das fotos
    ap.add_argument("--manual-kits")   # JSON {"4":[{x,y,s}x4]}: kits do mesmo produto com posição/tamanho ajustados à mão (por tamanho de kit)
    ap.add_argument("--plano", action="store_true")   # só calcula o encaixe automático e devolve miniaturas + caixas (para o editor da tela); não grava kit
    a = ap.parse_args()
    aplicar_disp(a.disp)

    if a.misto:
        if a.layout not in (2, 3, 4, 6, 8) or len(a.foto) != a.layout:
            ev(tipo="erro", erro=f"o kit misto precisa de uma foto por célula (layout {a.layout}, {len(a.foto)} foto(s))")
            sys.exit(1)
        try:
            itens = [preparar(f) for f in a.foto]
            dims = [tuple(float(x or 0) for x in (d.split(",") + ["0", "0"])[:3]) for d in a.dim] if a.dim else None
            if a.plano:
                ev(tipo="plano", pecas=plano_misto(itens, a.layout, dims))
                return
            manual = json.loads(a.manual) if a.manual else None
            gravar(a.saida, "kit misto.jpg", montar_misto(itens, a.layout, dims, manual), "misto")
        except Exception as e:
            ev(tipo="erro", erro=str(e))
            sys.exit(1)
        return

    kits = g.parse_kits(a.kits or "")
    if not kits or len(a.foto) != 1:
        ev(tipo="erro", erro="kits inválidos (use 2, 3, 4, 6 ou 8) ou mais de uma foto sem --misto")
        sys.exit(1)
    try:
        im, caixa, nuc = preparar(a.foto[0])
        item = (im, caixa, nuc)
    except Exception as e:
        ev(tipo="erro", erro=str(e))
        sys.exit(1)
    mk = json.loads(a.manual_kits) if a.manual_kits else {}
    for n in kits:
        try:
            man = mk.get(str(n))
            if man and len(man) == n:   # mesmo encaixe do editor manual (o do kit misto), com a mesma foto em todas as posições
                gravar(a.saida, f"kit {n}.jpg", montar_misto([item] * n, n, None, man), n)
            else:
                gravar(a.saida, f"kit {n}.jpg", g.montar(im, caixa, n), n)
        except Exception as e:
            ev(tipo="kit_erro", n=n, erro=str(e))


if __name__ == "__main__":
    main()
