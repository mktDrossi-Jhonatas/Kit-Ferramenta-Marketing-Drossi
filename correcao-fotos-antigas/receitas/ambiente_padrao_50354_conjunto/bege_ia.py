# só o sofá do Bege por IA entra na sala das outras cores (fundo idêntico); depois ajuste fino de tom para o estúdio
import numpy as np,cv2,glob
from PIL import Image,ImageDraw,ImageFont
base=glob.glob('W:/2026/Dmov/Corre*Fotos/Marisa/50354 *')[0]+'/'
rd=lambda p:np.array(Image.open(p).convert('RGB')).astype(np.float32)/255
lab=lambda x:cv2.cvtColor(x.astype(np.float32),cv2.COLOR_RGB2LAB)
u8=lambda x:np.round(np.clip(x,0,1)*255).astype(np.uint8)
G=rd(base+'_novas/Grafite_ambiente_2k_sala_pufEfp_v2.png'); B=rd(sorted(glob.glob(base+'_novas/Bege_ambiente_2k_sala_*_v1.png'))[-1])
cob=np.array(Image.open('masc_amb_suave.png').convert('L')).astype(np.float32)/255
nucleo=cv2.erode((cob>0.99).astype(np.uint8),np.ones((5,5),np.uint8))
fx=cv2.dilate((cob>0.002).astype(np.uint8),np.ones((9,9),np.uint8))
faixa=((nucleo==0)&(fx>0)).astype(np.uint8); faixa=faixa|(cv2.dilate(faixa,np.ones((13,13),np.uint8))&(fx==0).astype(np.uint8))
enc_v=cv2.inpaint(u8(G),faixa,5,cv2.INPAINT_TELEA).astype(np.float32)/255
L=lab(B); AB=[(550,1314,742,1346),(265,1166,477,1230),(1420,1362,1537,1389),(1675,1166,1823,1219)]
m=np.median(np.concatenate([L[y0:y1,x0:x1].reshape(-1,3) for x0,y0,x1,y1 in AB]),0)
for nome,(dL,da,db) in {'puro':(0,0,0),'ajustado':(-3.0,1.8,0.8)}.items():
    O=L.copy(); w=np.clip(L[...,0]/m[0],0.5,1.1)
    O[...,0]=L[...,0]+dL*w; O[...,1]+=da*w; O[...,2]+=db*w
    novo=np.clip(cv2.cvtColor(O.astype(np.float32),cv2.COLOR_LAB2RGB),0,1)
    enc_n=cv2.inpaint(u8(novo),faixa,5,cv2.INPAINT_TELEA).astype(np.float32)/255
    borda=np.clip(G+cob[...,None]*(enc_n-enc_v),0,1)
    fin=np.where(nucleo[...,None]>0,novo,np.where(cob[...,None]>0.002,borda,G))
    Image.fromarray(u8(fin)).save(f'ambF/Bege_ia_{nome}.jpg',quality=95,subsampling=0)
    F_=lab(fin); print(nome,np.median(np.concatenate([F_[y0:y1,x0:x1].reshape(-1,3) for x0,y0,x1,y1 in AB]),0).round(1))
import shutil
shutil.copy('ambF/Bege.jpg','ambF/Bege_local.jpg'); shutil.copy('ambF/Bege_ia_ajustado.jpg','ambF/Bege.jpg')
E=Image.new('RGB',(5*410,410),(190,0,0)); im=Image.open('ambF/Bege.jpg')
for k,(x,y) in enumerate([(200,1140),(860,1220),(300,1460),(1660,1140),(1450,1470)]): E.paste(im.crop((x-60,y-60,x+60,y+60)).resize((400,400),Image.BICUBIC),(k*410,0))
E.save('bege_bordas.jpg',quality=96)
