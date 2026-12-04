# Detecta sozinho os pés/a estrutura (a BASE) de um móvel numa foto, com a mesma dupla do recolor (GroundingDINO + SAM2). Local, sem créditos.
# Grava a máscara da base (PNG, branco = base) e uma prévia com o contorno. Rodar com o python do recolor-estofado, na pasta dele.
import argparse, json, os, sys
from pathlib import Path
sys.path.insert(0, os.getcwd())   # roda dentro da pasta do recolor-estofado (detector.py, segmenter.py, recolor.py)

def ev(**kw): print(json.dumps(kw, ensure_ascii=False), flush=True)

def detectar(foto):
    import numpy as np
    from PIL import Image, ImageOps
    import torch
    from detector import GroundingDinoDetector
    from segmenter import Sam2Segmenter
    import recolor as rc
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    img = ImageOps.exif_transpose(Image.open(foto)).convert("RGB")
    det = GroundingDinoDetector(rc._model("grounding-dino-base", "IDEA-Research/grounding-dino-base"), dev, None, None, 0.30, min_rel_size=0.3)
    seg = Sam2Segmenter(rc._model("sam2.1-hiera-large", "facebook/sam2.1-hiera-large"), dev)
    dets = det.detect(img)
    uph, base = seg.segment(img, dets, thin_ratio=0.06, trim_tol=0.0)
    return img, uph, base

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--foto", required=True); ap.add_argument("--mascara", required=True); ap.add_argument("--previa", default="")
    a = ap.parse_args()
    try:
        import numpy as np, cv2
        from PIL import Image
        img, uph, base = detectar(a.foto)
        if not base.any(): raise RuntimeError("não achei os pés/a base nessa foto")
        Path(a.mascara).parent.mkdir(parents=True, exist_ok=True)
        Image.fromarray(base.astype(np.uint8) * 255).save(a.mascara)
        if a.previa:
            arr = np.asarray(img).copy(); cont, _ = cv2.findContours(base.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            cv2.drawContours(arr, cont, -1, (0, 200, 255), max(2, arr.shape[0] // 300)); Image.fromarray(arr).save(a.previa, quality=88)
        ev(ok=True, ocupa=round(float(base.mean()), 4))
    except Exception as e:
        print(json.dumps({"erro": str(e)}, ensure_ascii=False)); sys.exit(1)
