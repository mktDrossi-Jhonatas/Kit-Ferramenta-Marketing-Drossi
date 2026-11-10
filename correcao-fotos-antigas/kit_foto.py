# -*- coding: utf-8 -*-
"""Kit (2/3/4/6/8) de UMA foto de fundo infinito, com a mesma lógica do gerador de kits
(kit4-fundo-infinito/gerar_kits_cli.py): fundo de estúdio vira branco, o produto é recortado
pela caixa e repetido nas células do layout do app.

    python kit_foto.py --foto F.jpg --saida DIR --kits 2,4

Só LÊ a foto. Grava "kit <N>.jpg" em --saida e nunca sobrescreve (nome existente é pulado).
Uma linha JSON por evento no stdout: kit_ok / kit_erro / erro. Sem créditos, tudo local.
"""
import argparse, json, os, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
KIT4 = os.environ.get("CORRECAO_KIT4_DIR") or os.path.join(AQUI, "..", "kit4-fundo-infinito")
sys.path.insert(0, os.path.abspath(KIT4))

import numpy as np  # noqa: E402
import gerar_kits_cli as g  # noqa: E402


def ev(**kw):
    print(json.dumps(kw, ensure_ascii=False), flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--foto", required=True)
    ap.add_argument("--saida", required=True)
    ap.add_argument("--kits", required=True)
    a = ap.parse_args()
    kits = g.parse_kits(a.kits)
    if not kits:
        ev(tipo="erro", erro="kits inválidos (use 2, 3, 4, 6 ou 8)")
        sys.exit(1)
    try:
        im = g.abrir(a.foto)
        if min(im.size) < 300:
            raise RuntimeError("foto pequena demais (menos de 300 px)")
        if not g.eh_estudio(np.asarray(im.resize((128, 128))).astype(np.float32)):
            raise RuntimeError("a foto não é de fundo infinito (fundo claro e liso); o kit só funciona com fundo de estúdio")
        im = g.fundo_plano(im)
        caixa = g.caixa_produto(im)
        if not caixa:
            raise RuntimeError("produto não detectado na foto")
    except Exception as e:
        ev(tipo="erro", erro=str(e))
        sys.exit(1)
    os.makedirs(a.saida, exist_ok=True)
    for n in kits:
        nome = f"kit {n}.jpg"
        destino = os.path.join(a.saida, nome)
        try:
            if os.path.exists(destino):
                raise RuntimeError("já existe")
            dados = g.jpeg_ate(g.montar(im, caixa, n))
            with open(destino, "xb") as fh:
                fh.write(dados)
            ev(tipo="kit_ok", n=n, arquivo=nome)
        except Exception as e:
            ev(tipo="kit_erro", n=n, erro=str(e))


if __name__ == "__main__":
    main()
