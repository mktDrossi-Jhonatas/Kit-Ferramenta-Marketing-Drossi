# -*- coding: utf-8 -*-
"""
Kits 4, 6 e 8 em massa a partir das fotos "Fundo Infinito".

1. Varre uma pasta raiz (recursivo) e DETECTA as fotos de fundo infinito pela
   silhueta do produto (comparada com a imagem de referência) — não depende do
   nome do arquivo (muitas estão como "Ambientada", "BEGE.jpg", "azul 1"...).
2. Aplica a máscara do Photoshop (branco = mantém a foto, preto = branco puro),
   alinhada à caixa do produto de cada foto, pra uniformizar o fundo.
3. Monta os kits (4=2x2, 6=3x2, 8=4x2) com a mesma matemática do gerador-kit/index.html
   (pad 3%, gap 1%, FILL_FACTOR 0.92, saída <= 1000 KB, teto 2400 px).

SEGURANÇA: só LÊ os originais. Toda saída vai pra uma pasta NOVA, fora da
árvore de origem, e nenhum arquivo existente é sobrescrito (ganha sufixo).

Uso:
  python kit4_fundo_infinito.py                 -> só lista o que detectou (simulação)
  python kit4_fundo_infinito.py --gerar         -> gera os kits (padrão: só kit 4)
  python kit4_fundo_infinito.py --gerar --kits 4,6,8
  python kit4_fundo_infinito.py --raiz "W:\\2026\\Dmov\\Outra" --gerar
"""
import argparse, csv, io, os, sys, datetime
import numpy as np
from PIL import Image, ImageOps, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ_PADRAO = r"W:\2026\Dmov\Stellinha"
REF_PADRAO = r"W:\2026\Dmov\Stellinha\CORANO\DOURADO\branco\Fundo Infinito_comprimido.jpg"
MASCARA_PADRAO = os.path.join(AQUI, "mascara.jpg")
EXT = (".jpg", ".jpeg", ".png", ".webp")
IGNORAR_PASTAS = ("_backup", "_auto_")   # pastas de backup / saídas anteriores

LIMIAR_SIMILARIDADE = 0.65   # IoU da silhueta vs referência (fundo infinito real: >=0.72, resto <=0.60)
N_SIL = 96

# ── leitura ──
def abrir_rgb(path):
    with Image.open(path) as im:
        im = ImageOps.exif_transpose(im)
        if im.mode in ("RGBA", "LA", "P"):
            im = im.convert("RGBA")
            fundo = Image.new("RGBA", im.size, (255, 255, 255, 255))
            im = Image.alpha_composite(fundo, im)
        return im.convert("RGB")

def silhueta(im):
    a = np.asarray(im.resize((N_SIL, N_SIL), Image.BILINEAR)).astype(np.float32)
    borda = np.concatenate([a[0], a[-1], a[:, 0], a[:, -1]])
    bg = np.median(borda, axis=0)
    return np.sqrt(((a - bg) ** 2).sum(-1)) > 28

def iou(a, b):
    return float((a & b).sum()) / max(1, float((a | b).sum()))

# ── caixa do produto (porta do detectProductRegion do index.html) ──
def regiao_produto(arr, dist_tol=32):
    H, W = arr.shape[:2]
    a = arr.astype(np.float32)
    step = max(1, min(W, H) // 300)
    borda = np.concatenate([a[0, ::step], a[-1, ::step], a[::step, 0], a[::step, -1]])
    bg = borda.mean(axis=0)
    linhas = a[::step]
    dist = np.sqrt(((linhas - bg) ** 2).sum(-1))
    pico = dist.max(axis=1)
    hit = dist > dist_tol
    # Uma coluna/linha só conta como produto se VÁRIOS pixels destoarem do
    # fundo. Com "basta um pixel" (como era antes), fotos cujo fundo de estúdio
    # tem vinheta — a borda destas varia até 50 níveis — marcavam a coluna 2
    # como produto, a caixa virava a largura toda e a máscara era esticada por
    # cima da sombra. Mesmo exigindo 3 pixels, perna fina de metal continua
    # detectada (atravessa a coluna inteira).
    MIN_PX = 3
    ys = np.where(hit.sum(axis=1) >= MIN_PX)[0]
    if len(ys) == 0:
        return None
    xs = np.where(hit.sum(axis=0) >= MIN_PX)[0]
    if len(xs) == 0:
        return None
    minX, maxX = int(xs[0]), int(xs[-1])
    rTop, rBot = int(ys[0]), int(ys[-1])
    minY, maxY = rTop * step, rBot * step
    # corte da cauda de reflexo/sombra (mesma regra do app)
    pico_caixa = pico[rTop:rBot + 1].max()
    cut = rBot
    for r in range(rBot, rTop - 1, -1):
        if pico[r] >= pico_caixa * 0.45:
            cut = r; break
    bh = maxY - minY
    maxY = max(min(maxY, cut * step + step), maxY - bh * 0.45, minY)
    return dict(minX=minX, minY=minY, maxX=maxX, maxY=int(maxY), bg=bg, step=step)

# ── máscara ──
def aplicar_mascara(im, mascara, caixa_ref, caixa):
    """Alinha a máscara (desenhada sobre a referência) à caixa do produto desta
    foto e mistura: branco da máscara = foto original, preto = branco puro.
    O produto em si é protegido (nunca clareia a peça, só o fundo)."""
    W, H = im.size
    rw, rh = mascara.size
    # mapeia caixa da referência -> caixa desta foto (em coordenadas normalizadas)
    sx = (caixa["maxX"] - caixa["minX"]) / max(1, caixa_ref["maxX"] - caixa_ref["minX"])
    sy = (caixa["maxY"] - caixa["minY"]) / max(1, caixa_ref["maxY"] - caixa_ref["minY"])
    # transformação: ponto p na foto -> ponto na máscara
    # p = caixa.min + (q - ref.min) * s  =>  q = ref.min + (p - caixa.min) / s
    kx = W / rw  # referência pode ter resolução diferente
    ky = H / rh
    rminX, rminY = caixa_ref["minX"] * kx, caixa_ref["minY"] * ky
    ax, ay = 1 / sx, 1 / sy
    m_big = mascara.resize((W, H), Image.BICUBIC)
    m_al = m_big.transform((W, H), Image.AFFINE,
                           (ax, 0, rminX - caixa["minX"] * ax,
                            0, ay, rminY - caixa["minY"] * ay),
                           resample=Image.BICUBIC, fillcolor=0)
    m = np.asarray(m_al).astype(np.float32) / 255.0

    # proteção do produto: silhueta (distância até o fundo) dilatada + suavizada
    a = np.asarray(im).astype(np.float32)
    d = np.sqrt(((a - caixa["bg"]) ** 2).sum(-1))
    prod = Image.fromarray(((d > 40) * 255).astype(np.uint8))
    r = max(3, int(min(W, H) * 0.006))
    prod = prod.filter(ImageFilter.MaxFilter(2 * r + 1)).filter(ImageFilter.GaussianBlur(r))
    p = np.asarray(prod).astype(np.float32) / 255.0
    alpha = np.maximum(m, p)[..., None]

    out = a * alpha + 255.0 * (1 - alpha)
    return Image.fromarray(np.clip(out + 0.5, 0, 255).astype(np.uint8))

# ── kit 4 (porta do renderKit/computeAutoSlots do index.html) ──
FILL_FACTOR = 0.92
MAX_OUT = 2400

def caixa_recorte(im):
    """Recorte do produto na imagem já mascarada (bbox + margem, como no app)."""
    arr = np.asarray(im)
    reg = regiao_produto(arr)
    W, H = im.size
    m = max(6, reg["step"])
    sx, sy = max(0, reg["minX"] - m), max(0, reg["minY"] - m)
    ex, ey = min(W, reg["maxX"] + m), min(H, reg["maxY"] + m)
    return sx, sy, ex - sx, ey - sy

KIT_LAYOUTS = {2: (2, 1), 4: (2, 2), 6: (3, 2), 8: (4, 2)}   # mesmo kitLayouts do index.html

def montar_kit(im, n=4, fundo=None):
    cols, rows = KIT_LAYOUTS[n]
    W, H = im.size
    OUT = min(MAX_OUT, max(W, H))
    # o kit 2 do app usa margem e espaçamento maiores que os kits em grade
    pad, gap = ((round(OUT * 0.05), round(OUT * 0.02)) if n == 2
                else (round(OUT * 0.03), round(OUT * 0.01)))
    cellW = (OUT - pad * 2 - gap * (cols - 1)) / cols
    cellH = (OUT - pad * 2 - gap * (rows - 1)) / rows
    sx, sy, sw, sh = caixa_recorte(im)
    gs = min(cellW / sw, cellH / sh) * FILL_FACTOR
    dw, dh = sw * gs, sh * gs

    # Em vez de colar retângulos recortados (que deixariam "costura" onde o
    # fundo não é 255 puro), cada cadeira é desenhada com a foto mascarada
    # INTEIRA na escala certa e combinada por "escurecer" (Darken): onde a
    # máscara já levou o fundo a branco, não cobre nada; onde há produto, ele
    # aparece. Resultado idêntico ao encaixe do app, sem bordas retas.
    # O canvas nasce na COR DE FUNDO DA PRÓPRIA FOTO (e não em 255 puro). Com
    # fundo 255 e foto de estúdio em ~250, a área desenhada ficava um tiquinho
    # mais escura que o canvas e o retângulo de cada cópia aparecia. Partindo da
    # cor do fundo da foto, o "escurecer" nivela tudo e não sobra borda reta.
    canvas = np.full((OUT, OUT, 3), 255 if fundo is None else fundo, np.float32)
    full = im.resize((max(1, round(W * gs)), max(1, round(H * gs))), Image.LANCZOS)
    fa = np.asarray(full).astype(np.float32)
    for i in range(cols * rows):
        col, row = i % cols, i // cols
        cx = pad + col * (cellW + gap) + (cellW - dw) / 2
        cy = pad + row * (cellH + gap) + (cellH - dh) / 2
        ox, oy = round(cx - sx * gs), round(cy - sy * gs)   # onde fica o (0,0) da foto
        x0, y0 = max(0, ox), max(0, oy)
        x1, y1 = min(OUT, ox + fa.shape[1]), min(OUT, oy + fa.shape[0])
        if x1 <= x0 or y1 <= y0: continue
        np.minimum(canvas[y0:y1, x0:x1], fa[y0 - oy:y1 - oy, x0 - ox:x1 - ox], out=canvas[y0:y1, x0:x1])
    return Image.fromarray(np.clip(canvas + 0.5, 0, 255).astype(np.uint8))

# Depois da montagem o fundo fica uniforme, mas na cor da foto (estúdio real dá
# uns 238-250, não 255). Aqui o fundo vai pra branco puro por uma CURVA suave
# sobre o brilho do pixel, sem limiar nenhum: o acréscimo é (255 - fundo) * r,
# com r = (brilho/brilho do fundo) elevado a POTENCIA. No fundo r = 1 (branco
# exato), na sombra r cai de forma contínua (o degradê é preservado) e no
# produto r é quase zero.
# A primeira versão disto decidia por limiar de distância de cor e, no meio do
# degradê da sombra, o pixel caía de um lado ou do outro do limiar — a sombra
# saía salpicada, com borda dura. Curva contínua não tem esse efeito.
POTENCIA = 6.0
PESO_LUMA = np.array([0.299, 0.587, 0.114], np.float32)

def fundo_para_branco(im):
    a = np.asarray(im).astype(np.float32)
    bg = np.median(np.concatenate([a[0], a[-1], a[:, 0], a[:, -1]]), axis=0)
    if bg.min() < 200:
        return im                      # fundo escuro de propósito: não mexe
    bg_luma = float(bg @ PESO_LUMA)
    if bg_luma <= 0:
        return im
    r = np.clip((a @ PESO_LUMA) / bg_luma, 0, 1) ** POTENCIA
    out = np.clip(a + (255.0 - bg) * r[..., None], 0, 255)
    return Image.fromarray((out + 0.5).astype(np.uint8))

def jpeg_ate(im, max_bytes=1000 * 1024):
    q = 92
    while True:
        buf = io.BytesIO()
        im.save(buf, "JPEG", quality=q, optimize=True, subsampling=0 if q >= 85 else 2)
        if buf.tell() <= max_bytes or q <= 30:
            return buf.getvalue()
        q -= 6

def caminho_livre(path):
    if not os.path.exists(path): return path
    base, ext = os.path.splitext(path)
    n = 2
    while os.path.exists(f"{base} ({n}){ext}"): n += 1
    return f"{base} ({n}){ext}"

# ── principal ──
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raiz", default=RAIZ_PADRAO)
    ap.add_argument("--ref", default=REF_PADRAO)
    ap.add_argument("--mascara", default=MASCARA_PADRAO)
    ap.add_argument("--saida", default=None, help="pasta de saída (padrão: <raiz>_KIT4_AUTO_<data>, ao lado da raiz)")
    ap.add_argument("--gerar", action="store_true")
    ap.add_argument("--kits", default="4", help="quais kits gerar, ex: 4,6,8")
    ap.add_argument("--limite", type=int, default=0, help="gera só os N primeiros (teste)")
    args = ap.parse_args()

    raiz = os.path.normpath(args.raiz)
    kits = [int(k) for k in args.kits.split(",")]
    saida = args.saida or f"{raiz}_KIT{''.join(map(str, kits))}_AUTO_{datetime.datetime.now():%Y%m%d_%H%M%S}"
    saida = os.path.normpath(saida)
    if os.path.normcase(saida + os.sep).startswith(os.path.normcase(raiz + os.sep)):
        sys.exit("ERRO: a pasta de saída não pode ficar dentro da pasta dos originais.")

    ref_im = abrir_rgb(args.ref)
    ref_sil = silhueta(ref_im)
    caixa_ref = regiao_produto(np.asarray(ref_im))
    with Image.open(args.mascara) as mm:
        mascara = mm.convert("L")
    if mascara.size != ref_im.size:
        mascara = mascara.resize(ref_im.size, Image.BICUBIC)

    achados = []
    for dp, dn, fn in os.walk(raiz):
        dn[:] = [d for d in dn if not any(t in d.lower() for t in IGNORAR_PASTAS)]
        for f in sorted(fn):
            if not f.lower().endswith(EXT) or f.lower().startswith("kit ") or f.lower() == "croqui.jpg":
                continue
            p = os.path.join(dp, f)
            try:
                im = abrir_rgb(p)
            except Exception as e:
                print("  [erro ao abrir]", p, e); continue
            s = iou(silhueta(im), ref_sil)
            if s >= LIMIAR_SIMILARIDADE:
                achados.append((p, s))
    print(f"Detectadas {len(achados)} fotos de fundo infinito em {raiz}")

    if not args.gerar:
        for p, s in achados: print(f"  {s:.2f}  {os.path.relpath(p, raiz)}")
        print("\n(simulação — rode com --gerar pra criar os kits)")
        return

    os.makedirs(saida, exist_ok=True)
    rel_ok = []
    lista = achados[:args.limite] if args.limite else achados
    for k, (p, s) in enumerate(lista, 1):
        rel = os.path.relpath(p, raiz)
        partes = os.path.dirname(rel).split(os.sep)   # Tecido / Base / Cor (quando existir)
        try:
            im = abrir_rgb(p)
            caixa = regiao_produto(np.asarray(im))
            masc = aplicar_mascara(im, mascara, caixa_ref, caixa)
            pasta = os.path.join(saida, os.path.dirname(rel))
            os.makedirs(pasta, exist_ok=True)
            for n in kits:
                kit = fundo_para_branco(montar_kit(masc, n, fundo=caixa["bg"]))
                nome = f"kit {n}"
                if len(partes) >= 3: nome += f" {partes[2]} base {partes[1]}".lower()
                elif partes and partes[0]: nome += " " + " ".join(partes).lower()
                destino = caminho_livre(os.path.join(pasta, nome + ".jpg"))
                with open(destino, "wb") as fh:
                    fh.write(jpeg_ate(kit))
                rel_ok.append([rel, os.path.relpath(destino, saida), f"{s:.3f}", "ok"])
            print(f"[{k}/{len(lista)}] ok  {rel}")
        except Exception as e:
            rel_ok.append([rel, "", f"{s:.3f}", f"ERRO: {e}"])
            print(f"[{k}/{len(lista)}] ERRO {rel}: {e}")

    with open(os.path.join(saida, "_relatorio.csv"), "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.writer(fh, delimiter=";")
        w.writerow(["original", "kit gerado", "similaridade", "status"])
        w.writerows(rel_ok)
    print(f"\nPronto. Saída em: {saida}")

if __name__ == "__main__":
    main()
