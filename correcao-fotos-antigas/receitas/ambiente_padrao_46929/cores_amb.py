# cores da sala a partir de UMA mestre escura (Grafite por IA). Escuras: só o tom. Claras: volume comprimido + textura da mestre.
from PIL import Image, ImageDraw, ImageFont
import numpy as np, cv2, glob, json
d=glob.glob('W:/2026/Dmov/Corre*Fotos/Marisa/46929 *')[0]+'/_novas/'
rgb=lambda p:np.array(Image.open(p).convert('RGB')).astype(np.float32)/255
lab=lambda x:cv2.cvtColor(x.astype(np.float32),cv2.COLOR_RGB2LAB)
u8=lambda x:np.round(np.clip(x,0,1)*255).astype(np.uint8)
ia=rgb(d+'Grafite_ambiente_2k_sala_fLr55S_v1.png'); G=lab(ia)
cob=np.array(Image.open('masc_amb_suave.png').convert('L')).astype(np.float32)/255
E=cv2.erode((cob>0.99).astype(np.uint8),np.ones((9,9),np.uint8))>0
med=np.median(G[E],0); print('mestre',med.round(1))
mm=cv2.erode((cob>0.99).astype(np.uint8),np.ones((3,3),np.uint8)).astype(np.float32)
liso=cv2.GaussianBlur(G[...,0]*mm,(0,0),5)/np.maximum(cv2.GaussianBlur(mm,(0,0),5),1e-4)
liso=np.where(mm>0,liso,G[...,0]); fino=np.clip(G[...,0]-liso,-6,6)
nucleo=cv2.erode((cob>0.99).astype(np.uint8),np.ones((5,5),np.uint8))
fx=cv2.dilate((cob>0.002).astype(np.uint8),np.ones((9,9),np.uint8))
faixa=((nucleo==0)&(fx>0)).astype(np.uint8); faixa=faixa|(cv2.dilate(faixa,np.ones((13,13),np.uint8))&(fx==0).astype(np.uint8))
enc_v=cv2.inpaint(u8(ia),faixa,5,cv2.INPAINT_TELEA).astype(np.float32)/255
alvos={'Bege':[71,3.2,12.5],'Azul Marinho':[21.4,1.8,-17.5],'Cinza':[50.6,1.8,-2.5],'Grafite':[26.5,-0.4,2.6],'Marrom':[14.3,5.5,7.2],'Marrom Rato':[50.6,3.7,9.9],'Preto':[15.6,0,0]}
for c,al in alvos.items():
    al=np.array(al,np.float32)
    if al[0]<40:
        k=float(np.clip((al[0]+30)/(med[0]+30),0.7,1.35)); L=al[0]+(G[...,0]-med[0])*k
    else:
        v=liso-med[0]; kv=0.55+al[0]/200
        teto=94-al[0]; v=np.where(v>0,teto*np.tanh(v*kv*1.05/teto),v*kv)      # luz forte comprimida, sem estourar
        L=al[0]+v+fino*0.8
    L=np.where(L>90,90+8*np.tanh((L-90)/8),L); L=np.where(L<7,7-6*np.tanh((7-L)/6),L)
    esc=np.clip(L/max(al[0],1),0.65,1.18 if al[0]>=40 else 1.25)
    novo=np.clip(cv2.cvtColor(np.dstack([np.clip(L,0,100),al[1:]*esc[...,None]]).astype(np.float32),cv2.COLOR_LAB2RGB),0,1)
    enc_n=cv2.inpaint(u8(novo),faixa,5,cv2.INPAINT_TELEA).astype(np.float32)/255
    borda=np.clip(ia+cob[...,None]*(enc_n-enc_v),0,1)
    fin=np.where(nucleo[...,None]>0,novo,np.where(cob[...,None]>0.002,borda,ia))
    n=c.replace(' ','-'); Image.fromarray(u8(fin)).save(f'amb_{n}.jpg',quality=95,subsampling=0)
    print(c,'saiu',np.median(lab(fin)[E],0).round(1),'alvo',al.round(1))
F=ImageFont.truetype('arialbd.ttf',28)
T=Image.new('RGB',(4*610,2*650),'white'); Z=Image.new('RGB',(4*640,2*480),'white')
for i,c in enumerate(alvos):
    im=Image.open(f"amb_{c.replace(' ','-')}.jpg")
    x,y=(i%4)*610,(i//4)*650; T.paste(im.resize((600,600),Image.LANCZOS),(x,y+40)); ImageDraw.Draw(T).text((x+8,y+4),c,fill=(0,0,0),font=F)
    x,y=(i%4)*640,(i//4)*480; Z.paste(im.crop((460,990,1610,1760)).resize((630,422),Image.LANCZOS),(x,y+40)); ImageDraw.Draw(Z).text((x+8,y+4),c,fill=(0,0,0),font=F)
T.save('amb_cores.jpg',quality=95); Z.save('amb_cores_perto.jpg',quality=96)
