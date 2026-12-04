# Iguala a cor da BASE (pés/estrutura de madeira ou outra cor viva) do resultado da troca de base à cor da base da imagem de referência.
# Local, sem créditos. Só mexe nos pixels da base (máscara por saturação na metade de baixo); luz, sombra e veio do resultado são mantidos.
# Bases sem cor (preta/cinza/branca) não têm saturação para a máscara: o script avisa e não grava nada.
import argparse, json, sys
import cv2, numpy as np

def mascara(bgr):
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV).astype(float); s = hsv[..., 1] / 255; v = hsv[..., 2] / 255
    h = s.shape[0]; m = ((s > 0.28) & (v > 0.15) & (v < 0.85)).astype(np.uint8); m[:int(h * .5)] = 0
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m); out = np.zeros_like(m)
    minimo = max(120, int(m.size * 0.0002))
    for i in range(1, n):
        if st[i, 4] > minimo: out[lab == i] = 1
    return out

def ler(p):
    im = cv2.imdecode(np.fromfile(p, dtype=np.uint8), cv2.IMREAD_COLOR)   # fromfile: o imread não abre caminhos com acento no Windows
    if im is None: raise SystemExit(json.dumps({'erro': 'não consegui abrir a imagem: ' + p}))
    return im

ap = argparse.ArgumentParser(); ap.add_argument('--resultado', required=True); ap.add_argument('--ref', required=True); ap.add_argument('--saida', required=True)
a = ap.parse_args()
res, ref = ler(a.resultado), ler(a.ref)
mr, mo = mascara(ref), mascara(res)
minimo = max(400, int(mo.size * 0.0015))
if mr.sum() < minimo: raise SystemExit(json.dumps({'erro': 'A base da imagem de referência tem pouca cor (preta, cinza ou branca?). Dá para igualar só bases coloridas, como madeira.'}))
if mo.sum() < minimo: raise SystemExit(json.dumps({'erro': 'Não achei a base colorida no resultado (talvez seja preta ou cinza). Nada foi gravado.'}))
lr = cv2.cvtColor(ref, cv2.COLOR_BGR2LAB).astype(float); alvo = np.median(lr[mr > 0], 0)
lo = cv2.cvtColor(res, cv2.COLOR_BGR2LAB).astype(float); src = np.median(lo[mo > 0], 0)
new = lo.copy(); new[..., 0] = lo[..., 0] * (alvo[0] / max(src[0], 1)); new[..., 1] = lo[..., 1] + (alvo[1] - src[1]); new[..., 2] = lo[..., 2] + (alvo[2] - src[2])
w = cv2.GaussianBlur(mo.astype(np.float32), (0, 0), 1.2)[..., None]
out = cv2.cvtColor(np.clip(lo * (1 - w) + new * w, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR)
ok, buf = cv2.imencode('.png', out); buf.tofile(a.saida)
hexa = lambda lab: '#%02x%02x%02x' % tuple(int(x) for x in cv2.cvtColor(np.uint8([[lab.astype(np.uint8)]]), cv2.COLOR_LAB2RGB)[0, 0])
print(json.dumps({'ok': True, 'de': hexa(src), 'para': hexa(alvo), 'pixels': int(mo.sum())}))
