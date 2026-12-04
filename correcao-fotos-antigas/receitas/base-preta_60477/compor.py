# devolve o estofado aprovado (mascara suave) sobre a geracao da IA; mede alinhamento. uso: compor.py
import glob,os,numpy as np,cv2
from PIL import Image
D=glob.glob('W:/2026/Dmov/Corre*Fotos/Marisa/60464 *')[0]+'/_novas/'
R='../recolor_estudio_basex_60504/'
A={'frente45':D+'Bege_frente45_base-corrigida_v3.png','costas45':D+'Bege_costas45v2_2k_LiGokw_v3.png'}
ler=lambda p:np.array(Image.open(p).convert('RGB').resize((2048,2048),Image.LANCZOS),np.float32)
for t,f in A.items():
    src=ler(f);ia=ler(glob.glob(f'ia/Bege_{t}_*_v1.png')[0])
    m=np.array(Image.open(R+f'm_{t}_suave.png').convert('L').resize((2048,2048)),np.float32)/255
    g=lambda i:cv2.cvtColor(i/255,cv2.COLOR_RGB2GRAY)
    w=np.eye(2,3,dtype=np.float32)
    cc,w=cv2.findTransformECC(g(src),g(ia),w,cv2.MOTION_AFFINE,(cv2.TERM_CRITERIA_EPS|cv2.TERM_CRITERIA_COUNT,100,1e-6),np.uint8((m>.9)*255),5)
    al=cv2.warpAffine(ia,w,(2048,2048),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
    d=np.abs(al-src).max(-1)[cv2.erode((m>.9).astype(np.uint8),np.ones((15,15)))>0]
    print(t,'ecc',round(cc,4),'matriz',np.round(w,4).tolist(),'dif estofado antes de recompor: mediana',np.median(d))
    o=al*(1-m[...,None])+src*m[...,None]
    Image.fromarray(np.uint8(o.clip(0,255)+.5)).save(f'previas/ia_Bege_{t}.png')
    Image.fromarray(np.uint8(al.clip(0,255))).save(f'previas/ia_bruta_{t}.png')
im=Image.new('RGB',(2400,1220),'white')
for k,t in enumerate(A):
    im.paste(Image.open(f'previas/ia_Bege_{t}.png').resize((1200,1200),Image.LANCZOS),(k*1200,0))
im.save('previas/ia_Bege_par.jpg',quality=93)
# pintinha rosada da IA ao lado da perna esquerda da frente: copia o fundo vizinho
p='previas/ia_Bege_frente45.png';o=np.array(Image.open(p).convert('RGB'))
o2=o.copy();o2[1255:1278,350:355]=o[1255:1278,343:348]
Image.fromarray(o2).save(p)
for t in A: Image.open(f'previas/ia_Bege_{t}.png').save(f'previas/60477_ia_Bege_{t}.jpg',quality=95)
