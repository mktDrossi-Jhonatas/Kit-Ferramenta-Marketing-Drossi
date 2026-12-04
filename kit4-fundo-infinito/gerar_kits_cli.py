# -*- coding: utf-8 -*-
"""
Gerador de kits (2/3/4/6/8) em massa, 100% pelo terminal.

Você aponta a PASTA RAIZ e UMA FOTO DE REFERÊNCIA (o produto de frente, em
fundo infinito). O programa entra pasta por pasta, acha as fotos do MESMO
produto no MESMO ângulo (comparação de silhueta — por isso a foto de costas e
os infográficos/ambientes são ignorados) e gera os kits de cada uma.

Sem argumentos ele pergunta tudo. Também aceita argumentos (para .bat/agendador):

  python gerar_kits_cli.py --raiz "W:\\...\\Base alta" --ref "W:\\...\\foto.jpg" --kits 2,4,6,8
  python gerar_kits_cli.py ... --filtro ROSE          só pastas com esse nome (em qualquer nível)
  python gerar_kits_cli.py ... --simular            só lista o que encontrou
  python gerar_kits_cli.py ... --nas-pastas         também copia o kit para a pasta da foto
  python gerar_kits_cli.py ... --todas              todas as fotos parecidas (padrão: 1 por pasta)
  python gerar_kits_cli.py ... --limiar 0.75        rigor da comparação (0-1)
  python gerar_kits_cli.py ... --mascara m.jpg      máscara de vinheta (opcional, tipo Photoshop)

SEGURANÇA: só LÊ os originais. Nunca apaga, nunca sobrescreve (nome já
existente é pulado) e a saída tem que ficar fora da pasta raiz.
"""
import argparse, csv, datetime, io, os, shutil, sys
import numpy as np
from PIL import Image, ImageOps, ImageFilter

EXT = (".jpg", ".jpeg", ".png", ".webp")
IGNORAR_PASTAS = ("_backup", "_auto_", "_kits", "kits_gerados")
N_SIL = 128
FILL_FACTOR, MAX_OUT = 0.92, 2400
LAYOUTS = {2: (2, 1), 4: (2, 2), 6: (3, 2), 8: (4, 2)}       # 3 é especial
PESO = np.array([0.299, 0.587, 0.114], np.float32)

# ───────────────────────── leitura / silhueta ─────────────────────────
def abrir(p):
    with Image.open(p) as im:
        im = ImageOps.exif_transpose(im)
        if im.mode in ("RGBA", "LA", "P"):
            im = im.convert("RGBA")
            im = Image.alpha_composite(Image.new("RGBA", im.size, (255, 255, 255, 255)), im)
        return im.convert("RGB")

def fundo_borda(a):
    return np.median(np.concatenate([a[0], a[-1], a[:, 0], a[:, -1]]), axis=0)

def eh_estudio(a_pequeno):
    """Borda clara e uniforme = fundo de estúdio (descarta ambientes e infográficos)."""
    b = np.concatenate([a_pequeno[0], a_pequeno[-1], a_pequeno[:, 0], a_pequeno[:, -1]])
    return b.mean() > 190 and b.std(0).max() < 14

def silhueta(im):
    """Silhueta do produto. O fundo é normalizado antes (degradê -> branco), senão
    produto claro (bege/branco) em fundo cinza perde contraste e a silhueta sai
    incompleta."""
    im = im.copy(); im.thumbnail((384, 384))          # silhueta não precisa de resolução
    a = np.asarray(fundo_plano(im)).astype(np.float32)
    m = np.sqrt(((a - 255.0) ** 2).sum(-1)) > 30
    ys, xs = np.where(m.sum(1) >= 3)[0], np.where(m.sum(0) >= 3)[0]
    if not len(ys) or not len(xs): return None
    m = m[ys[0]:ys[-1] + 1, xs[0]:xs[-1] + 1]
    return np.asarray(Image.fromarray(m.astype(np.uint8) * 255)
                      .resize((N_SIL, N_SIL), Image.BILINEAR)) > 127

def iou(a, b):
    return float((a & b).sum()) / max(1, float((a | b).sum()))

# ───────────────────────── fundo -> branco ─────────────────────────
def _feats(X, Y):
    return np.stack([np.ones_like(X), X, Y, X*X, X*Y, Y*Y, X**3, X*X*Y, X*Y*Y, Y**3], -1)

def fundo_plano(im):
    """Fundo de estúdio com degradê: estima o fundo (polinômio 2D só nos pixels
    de fundo) e divide a foto por ele -> fundo 255, sombra mantém o degradê."""
    a = np.asarray(im).astype(np.float32)
    H, W = a.shape[:2]
    b = a[::4, ::4]; h, w = b.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    F = _feats(xx / w - .5, yy / h - .5).reshape(-1, 10)
    L = b @ PESO
    bg0 = np.median(np.concatenate([L[0], L[-1], L[:, 0], L[:, -1]]))
    ok = (L > bg0 - 25).reshape(-1) & ((b.max(-1) - b.min(-1)).reshape(-1) < 25)
    if ok.sum() < 200: return im
    for _ in range(4):
        coef = [np.linalg.lstsq(F[ok], b.reshape(-1, 3)[ok, c], rcond=None)[0] for c in range(3)]
        fit = np.stack([F @ cf for cf in coef], -1)
        ok &= ((b.reshape(-1, 3) - fit) @ PESO) > -6
        if ok.sum() < 200: return im
    Yf, Xf = np.mgrid[0:H, 0:W]
    Ff = _feats(Xf / W - .5, Yf / H - .5)
    fundo = np.stack([Ff @ cf for cf in coef], -1)
    out = np.clip(a / np.maximum(fundo, 1) * 255.0, 0, 255)
    t = np.clip(((out @ PESO) - 236.0) / 15.0, 0, 1)          # resíduo 249-254 -> 255
    t = t * t * (3 - 2 * t)
    out = out + (255.0 - out) * t[..., None]
    return Image.fromarray((out + .5).astype(np.uint8))

def aplicar_mascara(im, masc):
    """Máscara opcional: branco = mantém foto, preto = vira branco; produto protegido."""
    W, H = im.size
    m = np.asarray(masc.resize((W, H), Image.BICUBIC)).astype(np.float32) / 255.0
    a = np.asarray(im).astype(np.float32)
    d = np.sqrt(((a - fundo_borda(a)) ** 2).sum(-1))
    r = max(3, int(min(W, H) * 0.006))
    p = Image.fromarray(((d > 40) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(2 * r + 1)).filter(ImageFilter.GaussianBlur(r))
    al = np.maximum(m, np.asarray(p).astype(np.float32) / 255.0)[..., None]
    return Image.fromarray(np.clip(a * al + 255.0 * (1 - al) + .5, 0, 255).astype(np.uint8))

# ───────────────────────── montagem do kit ─────────────────────────
def caixa_produto(im):
    a = np.asarray(im).astype(np.float32)
    hit = np.sqrt(((a - 255.0) ** 2).sum(-1)) > 40
    ys, xs = np.where(hit.sum(1) >= 3)[0], np.where(hit.sum(0) >= 3)[0]
    if not len(ys) or not len(xs): return None
    W, H = im.size
    sx, sy = max(0, int(xs[0]) - 6), max(0, int(ys[0]) - 6)
    ex, ey = min(W, int(xs[-1]) + 7), min(H, int(ys[-1]) + 7)
    return sx, sy, ex - sx, ey - sy

def celulas(n, OUT):                       # mesmas contas do computeAutoSlots do app
    if n == 3:
        pad, gap = round(OUT * .03), round(OUT * .014)
        topH = round(OUT * .47); botH = OUT - pad * 2 - topH - gap
        hw = (OUT - pad * 2 - gap) / 2
        return [(pad, pad, hw, topH), (pad + hw + gap, pad, hw, topH),
                (pad, pad + topH + gap, OUT - pad * 2, botH)]
    cols, rows = LAYOUTS[n]
    pad, gap = (round(OUT * .05), round(OUT * .02)) if n == 2 else (round(OUT * .03), round(OUT * .01))
    cw = (OUT - pad * 2 - gap * (cols - 1)) / cols
    ch = (OUT - pad * 2 - gap * (rows - 1)) / rows
    return [(pad + (i % cols) * (cw + gap), pad + (i // cols) * (ch + gap), cw, ch)
            for i in range(cols * rows)]

def montar(im, caixa, n):
    W, H = im.size
    OUT = min(MAX_OUT, max(W, H))
    cels = celulas(n, OUT)
    sx, sy, sw, sh = caixa
    gs = min(min(c[2] / sw, c[3] / sh) for c in cels) * FILL_FACTOR
    canvas = np.full((OUT, OUT, 3), 255, np.float32)
    for cx, cy, cw, ch in cels:
        dw, dh = sw * gs, sh * gs
        if dw > cw or dh > ch:
            k = min(cw / dw, ch / dh); dw *= k; dh *= k
        esc = dw / sw
        fa = np.asarray(im.resize((max(1, round(W * esc)), max(1, round(H * esc))), Image.LANCZOS)).astype(np.float32)
        ox, oy = round(cx + (cw - dw) / 2 - sx * esc), round(cy + (ch - dh) / 2 - sy * esc)
        x0, y0 = max(0, ox), max(0, oy)
        x1, y1 = min(OUT, ox + fa.shape[1]), min(OUT, oy + fa.shape[0])
        if x1 > x0 and y1 > y0:
            np.minimum(canvas[y0:y1, x0:x1], fa[y0 - oy:y1 - oy, x0 - ox:x1 - ox], out=canvas[y0:y1, x0:x1])
    return Image.fromarray(np.clip(canvas + .5, 0, 255).astype(np.uint8))

def jpeg_ate(im, max_bytes=1000 * 1024):
    q = 92
    while True:
        buf = io.BytesIO()
        im.save(buf, "JPEG", quality=q, optimize=True, subsampling=0 if q >= 85 else 2)
        if buf.tell() <= max_bytes or q <= 30: return buf.getvalue()
        q -= 6

# ───────────────────────── interação ─────────────────────────
def limpa(s):
    return s.strip().strip('"').strip("'").strip()

def perguntar(msg, padrao=None, validar=None):
    while True:
        r = limpa(input(f"{msg}" + (f" [{padrao}]" if padrao else "") + ": "))
        if not r and padrao is not None: r = padrao
        if not r: continue
        if validar:
            erro = validar(r)
            if erro: print("  ->", erro); continue
        return r

def parse_kits(s):
    try:
        ks = sorted({int(x) for x in s.replace(" ", "").split(",") if x})
    except ValueError:
        return None
    return ks if ks and all(k in (2, 3, 4, 6, 8) for k in ks) else None

def achar_fotos(raiz, ref_sil, limiar, todas, saida, costas_sil=None, so_subpastas=False, filtro=None):
    achados, vistos = [], 0
    for dp, dn, fn in os.walk(raiz):
        dn[:] = [d for d in dn if not any(t in d.lower() for t in IGNORAR_PASTAS)]
        if os.path.normcase(os.path.abspath(dp)).startswith(os.path.normcase(os.path.abspath(saida))): continue
        pasta = []
        if filtro and filtro.lower() not in os.path.relpath(dp, raiz).lower().split(os.sep): continue
        if so_subpastas and os.path.normcase(os.path.abspath(dp)) == os.path.normcase(os.path.abspath(raiz)): continue
        for f in sorted(fn):
            if not f.lower().endswith(EXT) or f.lower().startswith(("kit", "drossi_")) or "croqui" in f.lower(): continue   # kits já gerados, infográficos drossi_*, croquis
            p = os.path.join(dp, f)
            try:
                im = abrir(p)
                if min(im.size) < 300: continue
                vistos += 1
                if not eh_estudio(np.asarray(im.resize((128, 128))).astype(np.float32)): continue
                s = silhueta(im)
                if s is None: continue
                sc = iou(s, ref_sil)
                # com referência de costas: só entra se parecer MAIS com a frente do que com as costas
                if costas_sil is not None and iou(s, costas_sil) >= sc: continue
                if sc >= limiar: pasta.append((sc, p))
            except Exception as e:
                print("  [não abriu]", p, e)
        if pasta:
            pasta.sort(reverse=True)
            achados += pasta if todas else pasta[:1]
        sys.stdout.write(f"\r  analisadas {vistos} fotos, {len(achados)} do produto...")
        sys.stdout.flush()
    print()
    return achados

def main():
    ap = argparse.ArgumentParser(description="Gera kits 2/3/4/6/8 achando as variações de um produto.")
    ap.add_argument("--raiz"); ap.add_argument("--ref"); ap.add_argument("--ref-costas", dest="ref_costas"); ap.add_argument("--kits")
    ap.add_argument("--saida"); ap.add_argument("--mascara")
    ap.add_argument("--limiar", type=float, default=0.75)
    ap.add_argument("--todas", action="store_true"); ap.add_argument("--nas-pastas", action="store_true", dest="nas_pastas")
    ap.add_argument("--so-subpastas", action="store_true", dest="so_subpastas", help="ignora as fotos soltas na pasta raiz");
    ap.add_argument("--filtro", help="só entra em pastas com este nome exato (ex.: ROSE)");
    ap.add_argument("--simular", action="store_true"); ap.add_argument("--limite", type=int, default=0)
    ap.add_argument("-y", "--sim", action="store_true", help="não pede confirmação")
    args = ap.parse_args()
    interativo = not (args.raiz and args.ref and args.kits)

    print("=" * 60); print("  GERADOR DE KITS — D'Rossi"); print("=" * 60)
    raiz = args.raiz or perguntar("Pasta raiz (onde estão as variações)", validar=lambda r: None if os.path.isdir(limpa(r)) else "pasta não existe")
    raiz = os.path.normpath(limpa(raiz))
    ref = args.ref or perguntar("Foto de referência (produto de frente, fundo infinito)", validar=lambda r: None if os.path.isfile(limpa(r)) else "arquivo não existe")
    ref = limpa(ref)
    kits = parse_kits(args.kits) if args.kits else parse_kits(perguntar("Kits a gerar (2, 3, 4, 6, 8 — separe por vírgula)", "2,4,6,8", lambda r: None if parse_kits(r) else "use só 2,3,4,6,8"))
    if not kits: sys.exit("kits inválidos (use 2,3,4,6,8)")
    todas, nas_pastas = args.todas, args.nas_pastas
    ref_costas = limpa(args.ref_costas) if args.ref_costas else None
    if interativo:
        if not ref_costas:
            r = input("Foto de COSTAS do produto, para descartar as de costas (Enter = não tenho): ")
            ref_costas = limpa(r) if limpa(r) and os.path.isfile(limpa(r)) else None
        todas = perguntar("Gerar de TODAS as fotos parecidas em cada pasta? (s = todas / n = só a melhor por pasta)", "n").lower().startswith("s")
        nas_pastas = perguntar("Copiar também o kit para a pasta da foto original? (s/n)", "n").lower().startswith("s")
    saida = args.saida or os.path.join(os.path.dirname(raiz.rstrip("\\/")) or ".",
            f"{os.path.basename(raiz)}_KITS_{datetime.datetime.now():%Y%m%d_%H%M%S}")
    if interativo and not args.saida:
        saida = perguntar("Pasta de saída dos kits", saida)
    saida = os.path.normpath(limpa(saida))
    if os.path.normcase(saida + os.sep).startswith(os.path.normcase(raiz + os.sep)):
        sys.exit("ERRO: a pasta de saída não pode ficar dentro da pasta raiz.")

    masc = None
    if args.mascara:
        with Image.open(args.mascara) as mm: masc = mm.convert("L")

    ref_im = abrir(ref)
    ref_sil = silhueta(ref_im)
    if ref_sil is None: sys.exit("não consegui achar o produto na foto de referência.")
    print(f"\nProcurando em: {raiz}\nReferência:    {ref}\nKits:          {kits}\n")
    costas_sil = silhueta(abrir(ref_costas)) if ref_costas else None
    if ref_costas: print(f"Costas (descartar): {ref_costas}")
    achados = achar_fotos(raiz, ref_sil, args.limiar, todas, saida, costas_sil, args.so_subpastas, args.filtro)
    if args.limite: achados = achados[:args.limite]
    pastas = {os.path.dirname(p) for _, p in achados}
    print(f"\n{len(achados)} fotos encontradas em {len(pastas)} pastas -> {len(achados) * len(kits)} kits")
    if args.simular or not achados:
        for sc, p in achados: print(f"  {sc:.2f}  {os.path.relpath(p, raiz)}")
        if not achados: print("Nada encontrado. Tente --limiar menor (ex.: 0.70) ou outra foto de referência.")
        return
    if interativo and not args.sim:
        r = perguntar("Gerar agora? (s/n/l = listar antes)", "s").lower()
        if r.startswith("l"):
            for sc, p in achados: print(f"  {sc:.2f}  {os.path.relpath(p, raiz)}")
            r = perguntar("Gerar agora? (s/n)", "s").lower()
        if not r.startswith("s"): print("Cancelado."); return

    os.makedirs(saida, exist_ok=True)
    rel, feitos, copiados, pulados = [], 0, 0, 0
    por_pasta = {}
    for _, p in achados: por_pasta[os.path.dirname(p)] = por_pasta.get(os.path.dirname(p), 0) + 1
    for k, (sc, p) in enumerate(achados, 1):
        relp = os.path.relpath(p, raiz)
        partes = [x for x in os.path.dirname(relp).split(os.sep) if x]
        stem = os.path.splitext(os.path.basename(p))[0].strip().lower()
        # pasta com várias fotos do produto (ex.: cores juntas na mesma pasta): o nome da foto entra no kit
        if not partes: etiqueta = stem
        elif por_pasta[os.path.dirname(p)] > 1: etiqueta = " ".join(reversed(partes)).lower() + " " + stem
        else: etiqueta = " ".join(reversed(partes)).lower()
        try:
            im = abrir(p)
            im = aplicar_mascara(im, masc) if masc is not None else fundo_plano(im)
            caixa = caixa_produto(im)
            if not caixa: raise RuntimeError("produto não detectado")
            pasta = os.path.join(saida, os.path.dirname(relp)); os.makedirs(pasta, exist_ok=True)
            for n in kits:
                nome = f"kit {n} {etiqueta}".strip() + ".jpg"
                d = os.path.join(pasta, nome)
                if os.path.exists(d): pulados += 1
                else:
                    with open(d, "wb") as fh: fh.write(jpeg_ate(montar(im, caixa, n)))
                    feitos += 1
                if nas_pastas:
                    alvo = os.path.join(os.path.dirname(p), nome)
                    if not os.path.exists(alvo): shutil.copy2(d, alvo); copiados += 1
                rel.append([relp, os.path.relpath(d, saida), f"{sc:.3f}", "ok"])
            print(f"[{k}/{len(achados)}] ok  {relp}")
        except Exception as e:
            rel.append([relp, "", f"{sc:.3f}", f"ERRO: {e}"]); print(f"[{k}/{len(achados)}] ERRO {relp}: {e}")
    with open(os.path.join(saida, "_relatorio.csv"), "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.writer(fh, delimiter=";"); w.writerow(["original", "kit", "similaridade", "status"]); w.writerows(rel)
    print(f"\nPronto: {feitos} kits gerados, {pulados} já existiam, {copiados} copiados p/ as pastas de origem.\nSaída: {saida}")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nInterrompido.")
