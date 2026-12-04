# só o sofá do Bege por IA entra na sala das outras cores (fundo idêntico); depois ajuste fino de tom para o estúdio
import numpy as np,cv2,glob
from PIL import Image,ImageDraw,ImageFont
base=glob.glob('W:/2026/Dmov/Corre*Fotos/Marisa/46929 *')[0]+'/'
rd=lambda p:np.array(Image.open(p).convert('RGB')).astype(np.float32)/255
lab=lambda x:cv2.cvtColor(x.astype(np.float32),cv2.COLOR_RGB2LAB)
u8=lambda x:np.round(np.clip(x,0,1)*255).astype(np.uint8)
G=rd(base+'_novas/Grafite_ambiente_2k_sala_fLr55S_v1.png'); B=rd(sorted(glob.glob(base+'_novas/Bege_ambiente_2k_sala_*_v1.png'))[-1])
cob=np.array(Image.open('masc_amb_suave.png').convert('L')).astype(np.float32)/255
nucleo=cv2.erode((cob>0.99).astype(np.uint8),np.ones((5,5),np.uint8))
fx=cv2.dilate((cob>0.002).astype(np.uint8),np.ones((9,9),np.uint8))
faixa=((nucleo==0)&(fx>0)).astype(np.uint8); faixa=faixa|(cv2.dilate(faixa,np.ones((13,13),np.uint8))&(fx==0).astype(np.uint8))
enc_v=cv2.inpaint(u8(G),faixa,5,cv2.INPAINT_TELEA).astype(np.float32)/255
L=lab(B); AB=[(720,1275,1000,1305),(950,1080,1200,1150)]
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
F=ImageFont.truetype('arialbd.ttf',26)
Z=Image.new('RGB',(3*610,645),'white'); d=ImageDraw.Draw(Z)
for i,(t,p,bx) in enumerate((('estúdio',base+'_final/basecor46950_frente45_Bege_v3.jpg',(230,330,730,830)),('IA como veio','ambF/Bege_ia_puro.jpg',(620,950,1420,1750)),('IA com tom ajustado','ambF/Bege_ia_ajustado.jpg',(620,950,1420,1750)))):
    Z.paste(Image.open(p).convert('RGB').crop(bx).resize((600,600),1),(i*610,40)); d.text((i*610+6,6),t,fill=(0,0,0),font=F)
Z.save('bege_ia_cmp.jpg',quality=96)
E=Image.new('RGB',(5*410,410),(190,0,0)); im=Image.open('ambF/Bege_ia_ajustado.jpg')
for k,(x,y) in enumerate([(520,1175),(1470,1060),(560,1385),(1280,1500),(800,1090)]): E.paste(im.crop((x-50,y-50,x+50,y+50)).resize((400,400),Image.BICUBIC),(k*410,0))
E.save('bege_ia_bordas.jpg',quality=96)
