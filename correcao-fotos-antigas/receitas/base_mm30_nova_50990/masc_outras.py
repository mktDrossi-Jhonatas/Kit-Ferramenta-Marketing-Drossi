# mascaras por cor (125066 Verde/Whisky) e 31037: corta madeira abaixo da borda e suaviza contorno
import cv2,numpy as np,json
F=json.load(open('costas_fontes.json',encoding='utf-8'))
borda=[(446,670.2),(460,664.5),(487,658.5),(513,653.5),(517.5,650),(523,651.3),(553,643.5),(603,632.5),(660,620.3),(695,612.8)]
base=open('../recolor_estudio_giratoria-mm30_50990/contorno.py',encoding='utf-8').read().replace("d=glob.glob('W:/2026/Dmov/Corre*Fotos/Marisa/50990 *')[0]+'/'\n","d=''\n").replace("for t in json.load(open('fontes.json')):","for t in F2:")
for t,orig,chave,corta in (('125066_costas_Verde','m_125066_costas_Verde.png','elisa-20|Verde',True),('125066_costas_Whisky','m_125066_costas_Whisky.png','elisa-20|Whisky',True),('31037_costas','m_31037_costas.png','elisa-2|Bege',False)):
    m=cv2.imread(orig,0)
    if corta:
        p=np.array(borda+[(695,720),(446,720)],float); cv2.fillPoly(m,[np.round(p*16).astype(np.int32)],0,cv2.LINE_AA,4)
    cv2.imwrite('m_%s_seg.png'%t,m)
    exec(base.replace("F=json.load(open('fontes.json'))\n","F=F2\n"),{'F2':{t:F[chave]}})
