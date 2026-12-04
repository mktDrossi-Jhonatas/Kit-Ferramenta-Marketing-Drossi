# 50504: so o estofado do Bege por IA entra na sala Grafite v4 (fundo identico); depois ajuste de tom p/ o Bege aprovado da 50354
import numpy as np,cv2,glob
from PIL import Image
base=glob.glob('W:/2026/Dmov/Corre*Fotos/Marisa/50504 *')[0].replace(chr(92),'/')+'/_novas/'
rd=lambda p:np.array(Image.open(p).convert('RGB')).astype(np.float32)/255
lab=lambda x:cv2.cvtColor(x.astype(np.float32),cv2.COLOR_RGB2LAB)
u8=lambda x:np.round(np.clip(x,0,1)*255).astype(np.uint8)
G=rd(base+'Grafite_sala_2k_ug7BVR_v4.png'); B=rd(base+'Bege_bege_2k_hrsDc9_v1.png')
cob=np.array(Image.open('masc_amb_suave.png').convert('L')).astype(np.float32)/255
nucleo=cv2.erode((cob>0.99).astype(np.uint8),np.ones((5,5),np.uint8))
fx=cv2.dilate((cob>0.002).astype(np.uint8),np.ones((9,9),np.uint8))
faixa=((nucleo==0)&(fx>0)).astype(np.uint8); faixa=faixa|(cv2.dilate(faixa,np.ones((13,13),np.uint8))&(fx==0).astype(np.uint8))
enc_v=cv2.inpaint(u8(G),faixa,5,cv2.INPAINT_TELEA).astype(np.float32)/255
L=lab(B)
R=lab(rd(glob.glob('W:/2026/Dmov/Corre*Fotos/Marisa/50354 *')[0].replace(chr(92),'/')+'/_novas/Bege_ambiente_sala_v1.jpg'))
AB=[(550,1314,742,1346),(265,1166,477,1230),(1420,1362,1537,1389),(1675,1166,1823,1219)]   # caixas do estofado na 50354
ref=np.median(np.concatenate([R[y0:y1,x0:x1].reshape(-1,3) for x0,y0,x1,y1 in AB]),0)
E=cob>0.99; med=np.median(L[E],0); print('ref 50354',ref.round(1),'| IA',med.round(1))
da,db=float(ref[1]-med[1]),float(np.clip(ref[2]-med[2],-1.5,1.5)); print('ajuste a',round(da,1),'b',round(db,1))
O=L.copy(); w=np.clip(L[...,0]/med[0],0.5,1.1); O[...,1]+=da*w; O[...,2]+=db*w
novo=np.clip(cv2.cvtColor(O.astype(np.float32),cv2.COLOR_LAB2RGB),0,1)
enc_n=cv2.inpaint(u8(novo),faixa,5,cv2.INPAINT_TELEA).astype(np.float32)/255
borda=np.clip(G+cob[...,None]*(enc_n-enc_v),0,1)
fin=np.where(nucleo[...,None]>0,novo,np.where(cob[...,None]>0.002,borda,G))
import os; os.makedirs('ambF',exist_ok=True)
Image.fromarray(u8(fin)).save('ambF/Bege.jpg',quality=95,subsampling=0)
print('final estofado',np.median(lab(fin)[E],0).round(1))
S='C:/Users/USER/AppData/Local/Temp/claude/f9c9311b7dccd06d/df93910e-fdbb-4689-90ee-e6f1a0d88033/scratchpad/k50504/'
Image.fromarray(u8(fin)).save(S+'bege_composto.jpg',quality=94)
Image.fromarray(u8(fin[1080:1760,60:1990])).save(S+'bege_composto_perto.jpg',quality=95)
