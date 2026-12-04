# Superamostragem 2x da troca de cor da base: amplia a foto mestre, as entradas (e a máscara, se houver) 2x, roda o trocar_cor_base.py normal
# e reduz as saídas de volta ao tamanho original com INTER_AREA. A borda fina da base (barras de 4-6 px) sai antisserrilhada e lisa.
# Mesmos argumentos do trocar_cor_base.py.
import sys, os, subprocess, tempfile, shutil, json
import numpy as np, cv2
AQUI = os.path.dirname(os.path.abspath(__file__)); ESC = 2
def le(p, flag=cv2.IMREAD_COLOR): return cv2.imdecode(np.fromfile(p, np.uint8), flag)
def grava(p, im, q=97):
    ext = os.path.splitext(p)[1].lower() or '.jpg'
    par = [cv2.IMWRITE_JPEG_QUALITY, q] if ext in ('.jpg', '.jpeg') else []
    try:
        if ext in ('.jpg', '.jpeg'): par += [cv2.IMWRITE_JPEG_SAMPLING_FACTOR, cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444]
    except Exception: pass
    ok, buf = cv2.imencode(ext, im, par); buf.tofile(p)
def tira_fiapos(bgr, base):
    # base escura: fiapos = o fio claro/azulado pontilhado que sobra colado na barra (brilho da base original). A máscara da base é fechada (os pontilhados viram barra
    # lisa) e o que sobra fora vira piso. Só mexe numa faixa em volta da base; o tecido e o resto da foto ficam intactos.
    el = lambda d: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (d, d))
    b = (base > 127).astype(np.uint8)
    if b.sum() < 300: return bgr
    fech = cv2.morphologyEx(b, cv2.MORPH_CLOSE, el(15))
    # o fechamento só vale onde o pixel é escuro (pontilhado/fiapo da base); onde é piso claro ele criaria filete arredondado nas quinas côncavas (junção do tubo com a travessa)
    L0 = cv2.cvtColor(bgr, cv2.COLOR_BGR2LAB)[..., 0].astype(np.float32) * 100.0 / 255.0
    fech = (b | (fech & (L0 < 60))).astype(np.uint8); fech = cv2.morphologyEx(fech, cv2.MORPH_OPEN, el(3))
    a = cv2.GaussianBlur(fech.astype(np.float32), (0, 0), 1.1)
    # só a faixa de ~9 px logo ABAIXO da base (os fiapos são o reflexo sob a barra); o resto da foto e o contorno de cima ficam como estão
    zb = fech.copy()
    for dy in range(1, 10): zb[dy:, :] |= fech[:-dy, :]
    zona = (zb > 0).astype(np.float32)
    lab = cv2.cvtColor(bgr, cv2.COLOR_BGR2LAB).astype(np.float32); L = lab[..., 0] * 100.0 / 255.0
    nuc = cv2.erode(b, el(5)) > 0
    cor_barra = np.median(bgr[nuc], axis=0) if nuc.sum() > 50 else np.array([44, 44, 44], np.float32)
    # dentro da barra a cor é a da base nova: mantém a luz (L) do pixel, mas o matiz/saturação é o da barra (some o azulado dos fiapos)
    cb = cv2.cvtColor(np.uint8([[cor_barra]]), cv2.COLOR_BGR2LAB)[0, 0].astype(np.float32)
    lab_b = lab.copy(); lmed = cv2.medianBlur(np.clip(lab[..., 0], 0, 255).astype(np.uint8), 9).astype(np.float32); lab_b[..., 0] = np.minimum(np.where(L < 60, lmed, cb[0]), cb[0] + 14); lab_b[..., 1] = cb[1]; lab_b[..., 2] = cb[2]
    barra = cv2.cvtColor(np.clip(lab_b, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR).astype(np.float32)
    # 1) restos escuros/azulados FORA da barra fechada (os fiapos): viram o piso/sombra vizinho (média local só de pixels claros ao lado)
    perto = cv2.dilate(fech, el(5)) > 0
    resto = ((L < 70) & ~perto & (zona > 0)).astype(np.float32)
    # os pés/ponteiras (blobs escuros e largos logo abaixo da barra) NÃO são fiapos: ficam como na foto; fiapo é fino (some na abertura)
    pes = cv2.morphologyEx(resto.astype(np.uint8), cv2.MORPH_OPEN, el(7)); pes = cv2.dilate(pes, el(9)) > 0
    resto = resto * (~pes).astype(np.float32)
    conhecido = ((L >= 70) & ~perto & (resto == 0)).astype(np.float32)
    if conhecido.sum() < 1000: return bgr
    num = cv2.GaussianBlur(bgr.astype(np.float32) * conhecido[..., None], (0, 0), 3); den = cv2.GaussianBlur(conhecido, (0, 0), 3)[..., None]
    chao = num / np.maximum(den, 1e-3)
    wr = cv2.GaussianBlur(resto, (0, 0), 0.8)[..., None]
    cur = bgr.astype(np.float32) * (1 - wr) + chao * wr
    # 2) dentro da barra fechada: cor limpa da base (pontilhados viram barra lisa), com borda suave
    z = (zb > 0).astype(np.float32)[..., None]; aa = a[..., None]
    novo = cur * (1 - aa) + barra * aa
    return np.clip(cur * (1 - z) + novo * z, 0, 255).astype(np.uint8)

def tira_pintas(bgr, base, esc=ESC):
    # pontinhos/rebarbas PRETAS (mais escuras que a própria base) coladas na borda da base mas FORA dela, dentro do tecido: viram tecido (inpaint).
    # Só tira se o entorno do ponto for tecido (escuro/saturado); ponta dos pés (entorno = piso claro) fica como está.
    el = lambda d: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (d, d))
    m = (base > 127).astype(np.uint8)
    if m.sum() < 300: return bgr
    L = cv2.cvtColor(bgr, cv2.COLOR_BGR2LAB)[..., 0].astype(np.float32) * 100.0 / 255.0
    nuc = cv2.erode(m, el(5 * esc // 2 * 2 + 1)) > 0
    lb = float(np.median(L[nuc])) if nuc.sum() > 50 else 22.0
    near = cv2.dilate(m, el(10 * esc + 1)) > 0; far = cv2.dilate(m, el(2 * esc + 1)) > 0
    cand = ((L < max(14.0, lb - 4.0)) & near & ~far).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(cand, connectivity=8)
    rem = np.zeros(cand.shape, np.uint8)
    for i in range(1, n):
        if st[i, 4] < 3 * esc * esc: continue
        comp = (lab == i).astype(np.uint8)
        anel = (cv2.dilate(comp, el(6 * esc + 1)) > 0) & (comp == 0) & ~(cv2.dilate(m, el(2 * esc + 1)) > 0)
        if anel.sum() < 20: continue
        if np.median(L[anel]) < 65: rem |= comp
    if not rem.any(): return bgr
    rem = cv2.dilate(rem, el(2 * esc + 1))
    rem = rem & (~(cv2.dilate(m, el(1)) > 0)).astype(np.uint8)
    return cv2.inpaint(bgr, rem * 255, 3 * esc, cv2.INPAINT_TELEA)

def main():
    args = sys.argv[1:]
    if '--so-mascara' in args or '--so-amostra' in args or '--miniatura' in args or '--mestre' not in args:
        r = subprocess.run([sys.executable, os.path.join(AQUI, 'trocar_cor_base.py')] + args); sys.exit(r.returncode)
    tmp = tempfile.mkdtemp(prefix='cb2x_'); novo = []; i = 0; saidas = []; originais = {}
    try:
        modo = None
        while i < len(args):
            a = args[i]
            if a in ('--mestre', '--mascara'):
                p = args[i + 1]; flag = cv2.IMREAD_GRAYSCALE if a == '--mascara' else cv2.IMREAD_COLOR
                im = le(p, flag)
                if im is None: novo += [a, p]; i += 2; continue
                g = cv2.resize(im, None, fx=ESC, fy=ESC, interpolation=cv2.INTER_CUBIC if a == '--mascara' else cv2.INTER_LANCZOS4)
                q = os.path.join(tmp, f'{len(novo)}_{os.path.basename(p)}'.replace('.jpg', '.png').replace('.jpeg', '.png') if a != '--mascara' else f'm_{len(novo)}.png'); grava(q, g); novo += [a, q]; i += 2; modo = None
            elif a in ('--entradas', '--saidas'):
                novo.append(a); modo = a; i += 1
                while i < len(args) and not args[i].startswith('--'):
                    p = args[i]
                    if modo == '--entradas':
                        im = le(p); g = cv2.resize(im, None, fx=ESC, fy=ESC, interpolation=cv2.INTER_LANCZOS4)
                        q = os.path.join(tmp, f'e{len(novo)}_{i}.png'); grava(q, g); novo.append(q)
                    else:
                        q = os.path.join(tmp, f's{len(saidas)}' + (os.path.splitext(p)[1] or '.jpg')); saidas.append((q, p)); novo.append(q)
                    i += 1
            else:
                novo.append(a); i += 1
        base2x = None
        try:
            mest2 = novo[novo.index('--mestre') + 1]; mk2 = os.path.join(tmp, 'base2x.png')
            if '--mascara' in novo: base2x = le(novo[novo.index('--mascara') + 1], cv2.IMREAD_GRAYSCALE)
            else:
                subprocess.run([sys.executable, os.path.join(AQUI, 'trocar_cor_base.py'), '--mestre', mest2, '--so-mascara', mk2], capture_output=True)
                if os.path.exists(mk2): base2x = le(mk2, cv2.IMREAD_GRAYSCALE)
        except Exception: base2x = None
        env = dict(os.environ); env.setdefault('SIGMA_BORDA', '2.5'); env.setdefault('CANTO_BORDA', '0.5'); env.setdefault('MASC_DIRETA', '1.4')   # sigma menor e quina fina: as quinas (junção do tubo) ficam retas, sem arredondar
        r = subprocess.run([sys.executable, os.path.join(AQUI, 'trocar_cor_base.py')] + novo, env=env, capture_output=True, text=True, encoding='utf-8', errors='replace')
        sys.stderr.write(r.stderr[-2000:]); sys.stdout.write(r.stdout)
        escura = False
        try:
            hx = json.loads((r.stdout.strip().splitlines() or ['{}'])[-1]).get('hex', '')
            if hx.startswith('#') and len(hx) == 7:
                rr, gg, bb = (int(hx[k:k + 2], 16) for k in (1, 3, 5)); escura = (0.299 * rr + 0.587 * gg + 0.114 * bb) < 75
        except Exception: pass
        for q, p in saidas:
            if os.path.exists(q):
                g = le(q)
                if escura and base2x is not None and base2x.shape[:2] == g.shape[:2]: g = tira_fiapos(g, base2x); g = tira_pintas(g, base2x)
                h, w = g.shape[:2]; grava(p, cv2.resize(g, (w // ESC, h // ESC), interpolation=cv2.INTER_AREA))
        sys.exit(r.returncode)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
main()
