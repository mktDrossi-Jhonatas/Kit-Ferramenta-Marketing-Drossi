# -*- coding: utf-8 -*-
"""
Kits 2/4/6/8 da Stellinha Base alta industrial (poltrona), estrutura
<BASE>\\<Tecido>\\<Cor>.

Cada pasta de cor tem duas fotos de estúdio (fundo cinza com degradê): uma de
FRENTE (assento à mostra) e uma de COSTAS. O kit sai só da de frente, escolhida
por IoU de silhueta contra uma referência de cada lado.

O fundo não usa a máscara da Stellinha (desenhada para outra cadeira): o
degradê do estúdio é estimado por um polinômio 2D ajustado só nos pixels de
fundo e a foto é dividida por ele — fundo vira branco e a sombra mantém o
degradê. A montagem é a mesma do kit4_fundo_infinito.py (layout do app).

SEGURANÇA: só lê os originais. Grava primeiro em --saida (fora da raiz);
com --nas-pastas copia também para as pastas de cor, sem sobrescrever nada.

Uso:
  python kits_base_alta.py                          -> simulação (lista as fotos escolhidas)
  python kits_base_alta.py --gerar --saida <pasta>  -> gera na pasta de saída
  python kits_base_alta.py --gerar --saida <pasta> --nas-pastas
"""
import argparse, os, re, shutil, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit4_fundo_infinito as k4

RAIZ = r"W:\2026\Dmov\Stellinha\Base alta industrial"
REF_FRENTE = os.path.join(RAIZ, r"BASE CHAMPANHE\Boucle\Azul\base champanhe azul 01.jpg")
REF_COSTAS = os.path.join(RAIZ, r"BASE CHAMPANHE\Boucle\Azul\base champanhe azul 02.jpg")
KITS = (2, 4, 6, 8)
EXCLUIR = re.compile(r"(?i)croqui|drossi_|kit")
N = 128

# ── qual foto usar ──
def eh_estudio(im):
    a = np.asarray(im.resize((256, 256))).astype(np.float32)
    borda = np.concatenate([a[0], a[-1], a[:, 0], a[:, -1]])
    return borda.mean() > 200 and borda.std(0).max() < 12

def silhueta(im):
    a = np.asarray(im).astype(np.float32)
    bg = np.median(np.concatenate([a[0], a[-1], a[:, 0], a[:, -1]]), axis=0)
    m = np.sqrt(((a - bg) ** 2).sum(-1)) > 40
    ys, xs = np.where(m.sum(1) >= 3)[0], np.where(m.sum(0) >= 3)[0]
    m = m[ys[0]:ys[-1] + 1, xs[0]:xs[-1] + 1]
    return np.asarray(Image.fromarray(m.astype(np.uint8) * 255).resize((N, N), Image.BILINEAR)) > 127

def iou(a, b): return (a & b).sum() / max(1, (a | b).sum())

def foto_de_frente(pasta, rf, rc):
    cands = []
    for f in sorted(os.listdir(pasta)):
        if not f.lower().endswith(k4.EXT) or EXCLUIR.search(f): continue
        p = os.path.join(pasta, f)
        im = k4.abrir_rgb(p)
        if not eh_estudio(im): continue
        s = silhueta(im)
        cands.append((iou(s, rf) - iou(s, rc), p))
    if not cands: return None, 0
    m, p = max(cands)
    return (p, m) if m > 0 else (None, m)

# ── fundo de estúdio -> branco ──
def _feats(X, Y):
    return np.stack([np.ones_like(X), X, Y, X*X, X*Y, Y*Y, X**3, X*X*Y, X*Y*Y, Y**3], -1)

def fundo_plano(im):
    a = np.asarray(im).astype(np.float32)
    H, W = a.shape[:2]
    b = a[::4, ::4]; h, w = b.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    F = _feats(xx / w - .5, yy / h - .5).reshape(-1, 10)
    L = b @ k4.PESO_LUMA
    bg0 = np.median(np.concatenate([L[0], L[-1], L[:, 0], L[:, -1]]))
    ok = (L > bg0 - 25).reshape(-1) & ((b.max(-1) - b.min(-1)).reshape(-1) < 25)
    for _ in range(4):   # reajusta tirando o que ficou mais escuro que o fundo (sombra/produto)
        coef = [np.linalg.lstsq(F[ok], b.reshape(-1, 3)[ok, c], rcond=None)[0] for c in range(3)]
        fit = np.stack([F @ cf for cf in coef], -1)
        ok &= ((b.reshape(-1, 3) - fit) @ k4.PESO_LUMA) > -6
    Yf, Xf = np.mgrid[0:H, 0:W]
    Ff = _feats(Xf / W - .5, Yf / H - .5)
    fundo = np.stack([Ff @ cf for cf in coef], -1)
    out = np.clip(a / np.maximum(fundo, 1) * 255.0, 0, 255)
    # resíduo do ajuste (249-254) -> 255 por rampa suave; sombra (<236) intacta.
    # Sem isso aparece a borda de cada cópia no kit.
    t = np.clip(((out @ k4.PESO_LUMA) - 236.0) / 15.0, 0, 1)
    t = t * t * (3 - 2 * t)
    out = out + (255.0 - out) * t[..., None]
    return Image.fromarray((out + .5).astype(np.uint8))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--gerar", action="store_true")
    ap.add_argument("--saida", default=None)
    ap.add_argument("--nas-pastas", action="store_true", dest="nas_pastas")
    args = ap.parse_args()

    rf, rc = silhueta(k4.abrir_rgb(REF_FRENTE)), silhueta(k4.abrir_rgb(REF_COSTAS))
    alvos, sem = [], []
    for dp, dn, fn in os.walk(RAIZ):
        partes = os.path.relpath(dp, RAIZ).split(os.sep)
        if len(partes) != 3: continue
        p, m = foto_de_frente(dp, rf, rc)
        (alvos.append((partes, p, m)) if p else sem.append(dp))
    print(len(alvos), "pastas com foto de frente;", len(sem), "sem")
    for s in sem: print("  SEM:", os.path.relpath(s, RAIZ))
    if not args.gerar:
        for partes, p, m in alvos: print(f"  {m:.2f}  {os.path.relpath(p, RAIZ)}")
        return
    if not args.saida: raise SystemExit("--saida obrigatório")
    saida = os.path.normpath(args.saida)
    if os.path.normcase(saida + os.sep).startswith(os.path.normcase(RAIZ + os.sep)):
        raise SystemExit("a saída não pode ficar dentro da raiz")

    feitos = copiados = pulados = 0
    for k, (partes, p, m) in enumerate(alvos, 1):
        base, tecido, cor = partes
        im = fundo_plano(k4.abrir_rgb(p))
        pasta = os.path.join(saida, *partes); os.makedirs(pasta, exist_ok=True)
        for n in KITS:
            nome = f"kit {n} {cor} {tecido} {base}".lower() + ".jpg"
            d = os.path.join(pasta, nome)
            if not os.path.exists(d):
                with open(d, "wb") as fh:
                    fh.write(k4.jpeg_ate(k4.fundo_para_branco(k4.montar_kit(im, n, fundo=255))))
                feitos += 1
            if args.nas_pastas:
                alvo = os.path.join(RAIZ, *partes, nome)
                if os.path.exists(alvo): pulados += 1
                else: shutil.copy2(d, alvo); copiados += 1
        print(f"[{k}/{len(alvos)}] ok {os.path.join(*partes)}")
    print(f"{feitos} kits gerados em {saida}; {copiados} copiados p/ as pastas; {pulados} já existiam")

if __name__ == "__main__":
    main()
