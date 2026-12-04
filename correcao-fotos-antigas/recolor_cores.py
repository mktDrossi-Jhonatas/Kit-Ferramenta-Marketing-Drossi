# -*- coding: utf-8 -*-
"""Troca de cor de uma foto nova (fundo infinito ou ambiente) usando a ferramenta de recolor (recolor-estofado).
Roda com o python do venv do recolor-estofado, com a pasta dele como diretório de trabalho.
1) gera a máscara do estofado localmente (Grounding DINO + SAM 2.1, sem crédito) se ainda não existir;
2) chama modulo/aplicar_cores.py (receita aprovada, cor vinda do banco de cores).
Escreve uma linha JSON por evento. Só grava dentro de --saida e dos caminhos --mascara/--previa (dados do site)."""
import argparse, json, subprocess, sys
from pathlib import Path

import os
RECOLOR = Path(os.environ.get("CORRECAO_RECOLOR_DIR") or Path(__file__).resolve().parent.parent / "recolor-estofado")
sys.path.insert(0, str(RECOLOR))


def ev(**kw):
    print(json.dumps(kw, ensure_ascii=False), flush=True)


def gerar_mascara(foto: Path, mascara: Path, previa: Path):
    import numpy as np
    from PIL import Image, ImageOps
    import torch
    from detector import UPHOLSTERY, GroundingDinoDetector
    from segmenter import Sam2Segmenter
    import recolor as rc
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    ev(tipo="etapa", texto=f"gerando a máscara do tecido ({dev})")
    img = ImageOps.exif_transpose(Image.open(foto)).convert("RGB")
    det = GroundingDinoDetector(rc._model("grounding-dino-base", "IDEA-Research/grounding-dino-base"), dev, None, None, 0.30, min_rel_size=0.3)
    seg = Sam2Segmenter(rc._model("sam2.1-hiera-large", "facebook/sam2.1-hiera-large"), dev)
    dets = det.detect(img)
    if not any(d.kind == UPHOLSTERY for d in dets):
        raise RuntimeError("não achei o estofado na foto")
    uph, base = seg.segment(img, dets, thin_ratio=0.06, trim_tol=0.0)
    if not uph.any():
        raise RuntimeError("máscara vazia")
    mascara.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(uph.astype(np.uint8) * 255).save(mascara)
    a = np.asarray(img).astype(np.float32)
    s = a * 0.55
    s[uph] = a[uph] * 0.45 + np.array([255, 0, 110]) * 0.55
    Image.fromarray(s.astype(np.uint8)).save(previa, quality=88)
    ev(tipo="mascara", ocupa=round(float(uph.mean()), 3))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--foto", required=True)
    ap.add_argument("--mascara", required=True)
    ap.add_argument("--previa", required=True)
    ap.add_argument("--so-mascara", action="store_true")
    ap.add_argument("--tecido", default="")
    ap.add_argument("--base", default="SEM")
    ap.add_argument("--cores", default="")
    ap.add_argument("--saida", default="")
    ap.add_argument("--ancora", default="mediana", choices=("mediana", "meio", "meio1", "meio2"))   # "meio": modo opcional p/ fotos com varias pecas de luz diferente; o site nao liga por padrao
    ap.add_argument("--curva", default="linear", choices=("linear", "doislados"))   # "doislados": opção por anúncio "Luz sem lavar a cor"
    ap.add_argument("--brilho-claras", dest="brilho_claras", type=float, default=0.0)   # Corano: reflexo somado de volta nas cores claras (ver modulo/aplicar_cores.py)
    a = ap.parse_args()
    foto, mascara, previa = Path(a.foto), Path(a.mascara), Path(a.previa)
    try:
        if a.so_mascara and mascara.exists():
            mascara.unlink()
        if not mascara.exists():
            gerar_mascara(foto, mascara, previa)
        else:
            ev(tipo="etapa", texto="máscara já existente reaproveitada")
    except Exception as e:
        ev(tipo="erro", erro=f"{type(e).__name__}: {e}")
        return 1
    if a.so_mascara:
        return 0
    cmd = [sys.executable, str(RECOLOR / "modulo" / "aplicar_cores.py"), "aplicar", "--ambiente", str(foto), "--mascara", str(mascara),
           "--tecido", a.tecido, "--base", a.base, "--cores", a.cores, "--saida", a.saida, "--ancora", a.ancora] + (["--curva", a.curva] if a.curva != "linear" else []) + (["--brilho-claras", str(a.brilho_claras)] if a.brilho_claras > 0 else [])
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace", cwd=str(RECOLOR))
    for l in p.stdout:
        print(l.rstrip(), flush=True)
    return p.wait()


if __name__ == "__main__":
    sys.exit(main())
