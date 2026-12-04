# -*- coding: utf-8 -*-
"""Espelha uma imagem na horizontal (esquerda <-> direita) e grava uma copia em JPEG. Nao altera o original.
Uso: python espelhar_imagem.py ENTRADA SAIDA.jpg
Usado pela troca de base: a base desejada pode ser espelhada para ficar do mesmo lado da foto mestre."""
import sys
from PIL import Image, ImageOps

if len(sys.argv) != 3:
    sys.exit(2)
im = ImageOps.exif_transpose(Image.open(sys.argv[1])).convert("RGB")
im.transpose(Image.FLIP_LEFT_RIGHT).save(sys.argv[2], quality=95)
