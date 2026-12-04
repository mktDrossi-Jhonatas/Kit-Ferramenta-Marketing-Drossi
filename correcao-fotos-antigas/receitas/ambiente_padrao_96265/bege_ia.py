# só o sofá do Bege por IA entra na sala das outras cores (fundo idêntico); depois ajuste fino de tom para o estúdio
import numpy as np,cv2,glob
from PIL import Image,ImageDraw,ImageFont
base=glob.glob('W:/2026/Dmov/Corre*Fotos/Marisa/96265 *')[0]+'/'
rd=lambda p:np.array(Image.open(p).convert('RGB')).astype(np.float32)/255
lab=lambda x:cv2.cvtColor(x.astype(np.float32),cv2.COLOR_RGB2LAB)
u8=lambda x:np.round(np.clip(x,0,1)*255).astype(np.uint8)
G=rd(open('sala_mestre.txt',encoding='utf-8').read()); B=rd(open('saida_ambiente_bege.txt',encoding='utf-8').read())
cob=np.array(Image.open('masc_amb_suave.png').convert('L')).astype(np.float32)/255
nucleo=cv2.erode((cob>0.99).astype(np.uint8),np.ones((5,5),np.uint8))
fx=cv2.dilate((cob>0.002).astype(np.uint8),np.ones((9,9),np.uint8))
faixa=((nucleo==0)&(fx>0)).astype(np.uint8); faixa=faixa|(cv2.dilate(faixa,np.ones((13,13),np.uint8))&(fx==0).astype(np.uint8))
enc_v=cv2.inpaint(u8(G),faixa,5,cv2.INPAINT_TELEA).astype(np.float32)/255
L=lab(B); AB=[(960,1225,1450,1255),(800,1040,1200,1140)]
m=np.median(np.concatenate([L[y0:y1,x0:x1].reshape(-1,3) for x0,y0,x1,y1 in AB]),0)
for nome,(dL,da,db) in {'puro':(0,0,0),'ajustado':(-3.0,1.8,0.8),'estudio':(-5.0,3.1,4.6)}.items():
    O=L.copy(); w=np.clip(L[...,0]/m[0],0.5,1.1)
    O[...,0]=L[...,0]+dL*w; O[...,1]+=da*w; O[...,2]+=db*w
    novo=np.clip(cv2.cvtColor(O.astype(np.float32),cv2.COLOR_LAB2RGB),0,1)
    enc_n=cv2.inpaint(u8(novo),faixa,5,cv2.INPAINT_TELEA).astype(np.float32)/255
    borda=np.clip(G+cob[...,None]*(enc_n-enc_v),0,1)
    fin=np.where(nucleo[...,None]>0,novo,np.where(cob[...,None]>0.002,borda,G))
    Image.fromarray(u8(fin)).save(f'ambF/Bege_ia_{nome}.jpg',quality=95,subsampling=0)
    F_=lab(fin); print(nome,np.median(np.concatenate([F_[y0:y1,x0:x1].reshape(-1,3) for x0,y0,x1,y1 in AB]),0).round(1))
from PIL import ImageDraw
st=rd(open('saida_frente45.txt',encoding='utf-8').read());m=cv2.erode((np.array(Image.open('m_frente45_suave.png'))>250).astype(np.uint8),np.ones((15,15),np.uint8))>0
print('estudio frente',np.median(lab(st)[m],0).round(1))
F=ImageFont.truetype('arialbd.ttf',26)
Z=Image.new('RGB',(3*710-10,745),(180,0,0)); d=ImageDraw.Draw(Z)
for i,(t,p,bx) in enumerate((('estúdio',open('saida_frente45.txt',encoding='utf-8').read(),(150,250,1900,2000)),('IA como veio','ambF/Bege_ia_puro.jpg',(450,850,1750,2150)),('IA no tom do estúdio','ambF/Bege_ia_estudio.jpg',(450,850,1750,2150)))):
    Z.paste(Image.open(p).convert('RGB').crop(bx).resize((700,700),Image.LANCZOS),(i*710,40)); d.text((i*710+6,6),t,fill=(255,255,255),font=F)
Z.save('bege_ia_cmp.jpg',quality=96)
