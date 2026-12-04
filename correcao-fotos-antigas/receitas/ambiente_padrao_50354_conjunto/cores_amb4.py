# cores da sala a partir de UMA mestre escura (Grafite por IA). Escuras: só o tom. Claras: volume comprimido + textura da mestre.
from PIL import Image, ImageDraw, ImageFont
import numpy as np, cv2, glob, json
d=glob.glob('W:/2026/Dmov/Corre*Fotos/Marisa/50354 *')[0]+'/_novas/'
rgb=lambda p:np.array(Image.open(p).convert('RGB')).astype(np.float32)/255
lab=lambda x:cv2.cvtColor(x.astype(np.float32),cv2.COLOR_RGB2LAB)
u8=lambda x:np.round(np.clip(x,0,1)*255).astype(np.uint8)
ia=rgb(d+'Grafite_ambiente_2k_sala_pufEfp_v2.png'); G=lab(ia)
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
import sys
forca=float(sys.argv[1]); suf=sys.argv[2]
base=cv2.bilateralFilter(np.where(mm>0,G[...,0],-500).astype(np.float32),31,9,12)
base=np.where(mm>0,base,G[...,0]); det=np.clip(G[...,0]-base,-7,7); medb=float(np.median(base[E]))
alvos={'Bege':[71,3.4,13.6],'Azul Marinho':[21.4,1.8,-17.5],'Cinza':[50.6,1.8,-2.5],'Grafite':[26.5,-0.4,2.6],'Marrom':[14.3,5.5,7.2],'Marrom Rato':[50.6,3.7,9.9],'Preto':[15.6,0,0]}
for c,al in alvos.items():
    al=np.array(al,np.float32)
    if al[0]<40:
        k=float(np.clip((al[0]+30)/(med[0]+30),0.7,1.35)); L=al[0]+(G[...,0]-med[0])*k
    else:
        Ym=((base+16)/116)**3; topo=float(np.percentile(base[E],92)); r=Ym/(((topo+16)/116)**3)
        r=np.where(r>1,1+(r-1)*0.3,r)                                   # luz acima do assento não estoura
        tL={'Bege':88,'Cinza':70,'Marrom Rato':71}[c]
        Yn=(((tL+16)/116)**3)*np.clip(r,0,None)**forca                  # mesma proporção luz/sombra da mestre
        alvoM={'Bege':64,'Cinza':48,'Marrom Rato':48}[c]; lo,hi=0.3,2.5
        for _ in range(30):                                      # escala a luz para a claridade média ficar certa, mantendo a proporção da sombra
            k_=(lo+hi)/2; t_=116*np.cbrt(np.maximum(Yn*k_,0.009))-16; t_=np.where(t_>84,84+9*np.tanh((t_-84)/9),t_)
            lo,hi=(k_,hi) if np.median(t_[E])<alvoM else (lo,k_)
        L=116*np.cbrt(np.maximum(Yn*k_,0.009))-16; L=np.where(L>84,84+9*np.tanh((L-84)/9),L)+det*0.95
    L=np.where(L>90,90+8*np.tanh((L-90)/8),L); L=np.where(L<7,7-6*np.tanh((7-L)/6),L)
    esc=np.clip(L/max(al[0],1),0.9 if al[0]>=40 else 0.65,1.18 if al[0]>=40 else 1.25)
    novo=np.clip(cv2.cvtColor(np.dstack([np.clip(L,0,100),al[1:]*esc[...,None]]).astype(np.float32),cv2.COLOR_LAB2RGB),0,1)
    enc_n=cv2.inpaint(u8(novo),faixa,5,cv2.INPAINT_TELEA).astype(np.float32)/255
    borda=np.clip(ia+cob[...,None]*(enc_n-enc_v),0,1)
    fin=np.where(nucleo[...,None]>0,novo,np.where(cob[...,None]>0.002,borda,ia))
    n=c.replace(' ','-'); Image.fromarray(u8(fin)).save(f'amb{suf}_{n}.jpg',quality=95,subsampling=0)
    print(c,'saiu',np.median(lab(fin)[E],0).round(1),'alvo',al.round(1))
F=ImageFont.truetype('arialbd.ttf',28)
T=Image.new('RGB',(4*610,2*650),'white'); Z=Image.new('RGB',(4*640,2*280),'white')
for i,c in enumerate(alvos):
    im=Image.open(f"amb{suf}_{c.replace(' ','-')}.jpg")
    x,y=(i%4)*610,(i//4)*650; T.paste(im.resize((600,600),Image.LANCZOS),(x,y+40)); ImageDraw.Draw(T).text((x+8,y+4),c,fill=(0,0,0),font=F)
    x,y=(i%4)*640,(i//4)*280; Z.paste(im.crop((60,1040,1960,1740)).resize((630,232),Image.LANCZOS),(x,y+40)); ImageDraw.Draw(Z).text((x+8,y+4),c,fill=(0,0,0),font=F)
T.save(f'amb{suf}_cores.jpg',quality=95); Z.save(f'amb{suf}_cores_perto.jpg',quality=96)
