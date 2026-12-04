# -*- coding: utf-8 -*-
"""
Etapa 1 - lê a planilha 'Correção Fotos Antigas.xlsx', abre o link de um produto,
baixa as fotos do anúncio e salva a descrição. SÓ LÊ o site e SÓ GRAVA em pasta nova
(nunca sobrescreve: se o arquivo existir, pula).

Uso:
  python baixar_produto.py --listar                    -> mostra as linhas da planilha
  python baixar_produto.py --aba Elisa --linha 2       -> baixa 1 produto (linha da planilha)
"""
import argparse, html, json, os, re, sys, urllib.request
import numpy as np
import openpyxl
from PIL import Image

PLANILHA = r"C:\Users\USER\Downloads\Correção Fotos Antigas.xlsx"
SAIDA = r"W:\2026\Dmov\Correções de Fotos"
UA = {"User-Agent": "Mozilla/5.0"}

def get(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=40) as r:
        raw, ct = r.read(), r.headers.get("Content-Type", "")
        final = r.geturl()
    m = re.search(r"charset=([\w-]+)", ct, re.I) or re.search(rb'charset=["\']?([\w-]+)', raw[:3000], re.I)
    enc = (m.group(1).decode() if isinstance(m.group(1), bytes) else m.group(1)) if m else "utf-8"
    return raw, enc, final

def linhas():
    wb = openpyxl.load_workbook(PLANILHA, read_only=True)
    for ws in wb:
        for i, r in enumerate(ws.iter_rows(min_row=1, values_only=True), 1):
            if i > 1 and len(r) > 2 and r[2]:
                yield ws.title, i, r[0], (r[1] or "").strip(), str(r[2]).strip()

def limpar(s): return re.sub(r'[<>:"/\|?*]', " ", s).strip()[:90]

def titulo_ok(t):
    """Parece nome de produto: tem tamanho e pelo menos 3 palavras com letras ("0.80 m" não serve)."""
    t = re.sub(r"\s+", " ", str(t or "")).strip()
    return len(t) >= 15 and len([w for w in t.split() if re.search(r"[A-Za-zÀ-ÿ]{2,}", w)]) >= 3

def extrair(txt):
    # título do anúncio: a tag <title> da página às vezes traz outra coisa (ex.: "0.80 m"); usa o primeiro candidato que parece nome de produto
    cands = [html.unescape(x).strip() for x in re.findall(r"<title>(.*?)</title>", txt, re.S)]
    cands += [html.unescape(x).strip() for x in re.findall(r"<meta[^>]+property=[\"']og:title[\"'][^>]+content=[\"'](.*?)[\"']", txt, re.S)]
    cands += [html.unescape(re.sub(r"<[^>]+>", "", x)).strip() for x in re.findall(r"<h1[^>]*>(.*?)</h1>", txt, re.S)]
    titulo = next((c for c in cands if titulo_ok(c)), cands[0] if cands else "")
    # fotos do anúncio: cdn da Tray, pasta da loja, sem ícones; mantém ordem e tira duplicata
    fotos = []
    for u in re.findall(r"https?://images\.tcdn\.com\.br/img/img_prod/[^\"'\s)]+\.(?:jpg|jpeg|png|webp)", txt):
        base = re.sub(r"/\d+_", "/", u)
        if u not in fotos: fotos.append(u)
    i = txt.find('class="product__description"')
    desc = ""
    if i >= 0:
        bloco = txt[i:i + 20000]
        fim = re.search(r"</div>\s*</div>", bloco)
        bloco = bloco[: fim.end()] if fim else bloco
        bloco = re.sub(r"(?is)<(script|style).*?</\1>", "", bloco)
        bloco = re.sub(r"(?i)<br\s*/?>|</p>|</li>|</h\d>", "\n", bloco)
        bloco = bloco.split(">", 1)[1] if ">" in bloco else bloco   # tira o resto da tag de abertura
        desc = html.unescape(re.sub(r"<[^>]+>", "", bloco))
        desc = re.sub(r"\n\s*\n+", "\n", desc).strip()
    return titulo, fotos, desc


def sugerir(caminho):
    """Palpite do tipo da foto (o usuário confere na tela). Só lê a imagem."""
    im = Image.open(caminho).convert("RGB"); im.thumbnail((256, 256))
    a = np.asarray(im).astype(np.float32)
    borda = np.concatenate([a[0], a[-1], a[:, 0], a[:, -1]])
    estudio = borda.mean() > 232 and borda.std(0).max() < 14
    mx, mn = a.max(-1), a.min(-1)
    sat = float(np.mean((mx - mn) / np.maximum(mx, 1)))
    escuro = float(np.mean(a.mean(-1) < 110))
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    pele = float(np.mean((r > 150) & (r > g + 20) & (g > b + 5) & (r - b > 45) & (r < 250) & (g > 90)))
    if estudio and sat < 0.04 and escuro < 0.12: return "croqui"
    if estudio and pele > 0.03: return "modelo"
    if estudio: return "fundo_infinito"
    g8 = np.asarray(im.convert("L").resize((16, 16))).astype(np.float32)
    if g8.std() < 14: return "detalhe"
    return "ambiente"

def variacoes_do_anuncio(txt, final):
    """Cores (variações) do anúncio: id, nome, referência do SKU e EAN. Cada cor tem galeria própria."""
    dec = json.JSONDecoder()
    i = txt.find('"listSku":')
    skus = []
    if i >= 0:
        try: skus, _ = dec.raw_decode(txt[i + len('"listSku":'):])
        except Exception: skus = []
    por_id = {}
    for s in skus:
        m = re.match(r"(\d+)-(\d+)$", s.get("idSku", ""))
        if m: por_id[m.group(2)] = s
    sel = re.search(r'id="variation_first_select".*?</select>', txt, re.S)
    out = []
    if sel:
        for vid, nome in re.findall(r'<option value="(\d+)"[^>]*>\s*([^<]*?)\s*</option>', sel.group(0), re.S):
            s = por_id.get(vid, {})
            out.append({"id": vid, "cor": html.unescape(nome).strip(), "ref_sku": s.get("reference", ""), "ean": s.get("EAN", "")})
    pid = (re.search(r'data-product-id="(\d+)"', txt) or [0, ""])[1]
    loja = (re.search(r"variant_gallery/\?loja=(\d+)", txt) or [0, "475075"])[1]
    origem = re.match(r"https?://[^/]+", final).group(0)
    return out, pid, loja, origem

def baixar(aba, linha, ref, nome, url):
    raw, enc, final = get(url)
    txt = raw.decode(enc, errors="replace")
    titulo, fotos, desc = extrair(txt)
    vars_, pid, loja, origem = variacoes_do_anuncio(txt, final)
    pasta = os.path.join(SAIDA, aba, f"{int(ref)} - {limpar(nome)}")
    os.makedirs(pasta, exist_ok=True)
    meta = {"aba": aba, "linha": linha, "ref": int(ref), "nome_planilha": nome, "titulo_site": titulo,
            "url": url, "url_final": final, "id_produto_site": pid, "fotos": [], "variacoes": []}

    def salvar(u, dest):
        if not os.path.exists(dest):                 # nunca sobrescreve
            data, _, _ = get(u)
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            with open(dest, "wb") as fh: fh.write(data)

    if vars_:
        for v in vars_:
            gal = get(f"{origem}/mvc/store/product/variant_gallery/?loja={loja}&variant_id={v['id']}&product_id={pid}")[0].decode("utf-8", errors="replace")
            urls = []
            for u in re.findall(r"https?://images\.tcdn\.com\.br/img/img_prod/[^\"'\s)]+\.(?:jpg|jpeg|png|webp)", gal):
                if u not in urls: urls.append(u)
            urls.sort(key=lambda u: int((re.search(r"_variacao_\d+_(\d+)_", u) or [0, 999])[1]))
            sub = limpar(v["cor"])
            v["pasta"] = sub; v["fotos"] = []
            for n, u in enumerate(urls, 1):
                ext = os.path.splitext(u.split("?")[0])[1].lower()
                rel = f"{sub}/foto_{n:02d}{ext}"
                salvar(u, os.path.join(pasta, sub, f"foto_{n:02d}{ext}"))
                v["fotos"].append({"arquivo": rel, "url": u, "sugestao": sugerir(os.path.join(pasta, sub, f"foto_{n:02d}{ext}"))})
            meta["variacoes"].append(v)
    else:
        for n, u in enumerate(fotos, 1):
            ext = os.path.splitext(u.split("?")[0])[1].lower()
            dest = os.path.join(pasta, f"foto_{n:02d}{ext}")
            salvar(u, dest)
            meta["fotos"].append({"arquivo": os.path.basename(dest), "url": u, "sugestao": sugerir(dest)})
    d = os.path.join(pasta, "descricao.txt")
    if not os.path.exists(d):
        with open(d, "w", encoding="utf-8") as fh: fh.write(desc)
    for nome_arq in ("meta.json", "variacoes.json"):          # só cria; o que já existe fica como está
        m = os.path.join(pasta, nome_arq)
        if not os.path.exists(m) and (nome_arq == "meta.json" or meta["variacoes"]):
            with open(m, "w", encoding="utf-8") as fh: json.dump(meta, fh, ensure_ascii=False, indent=2)
    return pasta, meta, desc

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--listar", action="store_true")
    ap.add_argument("--json", action="store_true", help="imprime só um JSON com tudo (uso do site)")
    ap.add_argument("--aba"); ap.add_argument("--linha", type=int)
    a = ap.parse_args()
    if a.listar:
        for aba, i, ref, nome, url in linhas(): print(aba, i, int(ref), nome)
    else:
        for aba, i, ref, nome, url in linhas():
            if aba == a.aba and i == a.linha:
                pasta, meta, desc = baixar(aba, i, ref, nome, url)
                if a.json:
                    print(json.dumps({"pasta": pasta, "meta": meta, "descricao": desc}, ensure_ascii=False)); break
                print("Pasta:", pasta); print("Título do site:", meta["titulo_site"]); print("Fotos:", len(meta["fotos"]), "| cores:", [(v["cor"], v["ref_sku"], len(v["fotos"])) for v in meta["variacoes"]])
                print("--- descrição ---"); print(desc[:3000])
