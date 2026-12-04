# mascara das costas 125066: tira a madeira que veio junto (abaixo da borda do assento) e suaviza o contorno
import cv2,numpy as np,glob
d=glob.glob('W:/2026/Corre*/_site/*/125066 *')[0].replace(chr(92),'/')+'/'
m=cv2.imread('m_125066_costas.png',0)
borda=[(446,670.2),(460,664.5),(487,658.5),(513,653.5),(517.5,650),(523,651.3),(553,643.5),(603,632.5),(660,620.3),(695,612.8)]
p=np.array(borda+[(695,720),(446,720)],float)
cv2.fillPoly(m,[np.round(p*16).astype(np.int32)],0,cv2.LINE_AA,4)
cv2.imwrite('m_125066_costas_seg.png',m)
src=open('../recolor_estudio_giratoria-mm30_50990/contorno.py',encoding='utf-8').read()
src=src.replace("d=glob.glob('W:/2026/Dmov/Corre*Fotos/Marisa/50990 *')[0]+'/'\n","").replace("F=json.load(open('fontes.json'))\n","F={'125066_costas':'_novas/Bege_costas45_baseMM30_v1.png'}\n").replace("for t in json.load(open('fontes.json')):","for t in F:")
exec(src)
