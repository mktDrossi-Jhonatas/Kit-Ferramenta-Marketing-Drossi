# -*- coding: utf-8 -*-
"""
Varredura rápida (só leitura do site) dos 117 anúncios: acha quais têm uma foto de fundo infinito que NÃO é
só o espelho da primeira (candidata a costas/lado). Baixa apenas as 2 primeiras fotos de fundo infinito de
UMA cor por anúncio, para um cache local em data/varredura (nunca no W:).

Uso: python varredura.py            -> roda tudo e grava data/varredura.json
     python varredura.py --limite 5 -> só os 5 primeiros (teste)
"""
import argparse, json, os, re, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import baixar_produto as bp

AQUI = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(AQUI, "data")
CACHE = os.path.join(DATA, "varredura", "img")
os.makedirs(CACHE, exist_ok=True)

def pequeno(p, n=64):
    im = Image.open(p).convert("L"); im = im.resize((n, n), Image.BILINEAR)
    return np.asarray(im).astype(np.float32)

def varrer(p):
    out = {"id": p["id"], "aba": p["aba"], "ref": p["ref"], "nome": p["nome"], "kit": p["kit"]}
    try:
        raw, enc, final = bp.get(p["url"])
        txt = raw.decode(enc, errors="replace")
        titulo, fotos, _ = bp.extrair(txt)
        vars_, pid, loja, origem = bp.variacoes_do_anuncio(txt, final)
        out["titulo"] = titulo; out["cores"] = [{"cor": v["cor"], "ref": v["ref_sku"]} for v in vars_]
        urls = fotos
        if vars_:
            v = vars_[0]
            gal = bp.get(f"{origem}/mvc/store/product/variant_gallery/?loja={loja}&variant_id={v['id']}&product_id={pid}")[0].decode("utf-8", "replace")
            urls = []
            for u in re.findall(r"https?://images\.tcdn\.com\.br/img/img_prod/[^\"'\s)]+\.(?:jpg|jpeg|png|webp)", gal):
                if u not in urls: urls.append(u)
            urls.sort(key=lambda u: int((re.search(r"_variacao_\d+_(\d+)_", u) or [0, 999])[1]))
            out["cor_amostra"] = v["cor"]
        out["n_galeria"] = len(urls)
        fi = []                                   # fundo infinito, na ordem
        for n, u in enumerate(urls[:8], 1):
            ext = os.path.splitext(u.split("?")[0])[1].lower() or ".jpg"
            dest = os.path.join(CACHE, f"{p['id']}_{n:02d}{ext}")
            if not os.path.exists(dest):
                with open(dest, "wb") as fh: fh.write(bp.get(u)[0])
            s = bp.sugerir(dest)
            if s == "fundo_infinito": fi.append({"arquivo": os.path.basename(dest), "url": u})
            if len(fi) == 2: break
        out["fundo_infinito"] = fi
        out["espelho"] = None
        if len(fi) >= 2:
            a = pequeno(os.path.join(CACHE, fi[0]["arquivo"])); b = pequeno(os.path.join(CACHE, fi[1]["arquivo"]))
            d_igual, d_esp = float(np.abs(a - b).mean()), float(np.abs(a - b[:, ::-1]).mean())
            out["dif_igual"], out["dif_espelho"] = round(d_igual, 1), round(d_esp, 1)
            out["espelho"] = d_esp < 12        # a 2ª é a 1ª espelhada: duas frentes
        out["ok"] = True
    except Exception as e:
        out["ok"] = False; out["erro"] = str(e)[:200]
    return out

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(); ap.add_argument("--limite", type=int, default=0)
    a = ap.parse_args()
    prods = json.load(open(os.path.join(DATA, "produtos.json"), encoding="utf-8"))
    if a.limite: prods = prods[:a.limite]
    with ThreadPoolExecutor(6) as ex: res = list(ex.map(varrer, prods))
    json.dump(res, open(os.path.join(DATA, "varredura.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    ok = [r for r in res if r["ok"]]
    print(len(res), "anúncios;", len(ok), "lidos;", len(res) - len(ok), "com erro")
    print("duas frentes espelhadas:", sum(1 for r in ok if r["espelho"] is True))
    print("2ª foto DIFERENTE (candidata a costas/lado):", sum(1 for r in ok if r["espelho"] is False))
    print("menos de 2 fotos de fundo infinito:", sum(1 for r in ok if r["espelho"] is None))
