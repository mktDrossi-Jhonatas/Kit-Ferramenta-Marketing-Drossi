# conjunto 50376: cores da mestre Grafite; cada peça tratada à parte (a poltrona saiu bem mais escura que a namoradeira na mestre)
import numpy as np,cv2,glob
from PIL import Image,ImageDraw,ImageFont
rd=lambda p:np.array(Image.open(p).convert('RGB')).astype(np.float32)/255
lab=lambda x:cv2.cvtColor(x.astype(np.float32),cv2.COLOR_RGB2LAB)
u8=lambda x:np.round(np.clip(x,0,1)*255).astype(np.uint8)
ia=rd(open('sala_mestre.txt',encoding='utf-8').read()); G=lab(ia)
cob=np.array(Image.open('masc_amb_suave.png').convert('L')).astype(np.float32)/255
E=cv2.erode((cob>0.99).astype(np.uint8),np.ones((9,9),np.uint8))>0
mm=cv2.erode((cob>0.99).astype(np.uint8),np.ones((3,3),np.uint8)).astype(np.float32)
base=cv2.bilateralFilter(np.where(mm>0,G[...,0],-500).astype(np.float32),31,9,12)
base=np.where(mm>0,base,G[...,0]); det=np.clip(G[...,0]-base,-7,7)
col=np.arange(2048)[None,:].repeat(2048,0)
pecas={'sofa':col<1100,'poltrona':col>=1100}
nucleo=cv2.erode((cob>0.99).astype(np.uint8),np.ones((5,5),np.uint8))
fx=cv2.dilate((cob>0.002).astype(np.uint8),np.ones((9,9),np.uint8))
faixa=((nucleo==0)&(fx>0)).astype(np.uint8); faixa=faixa|(cv2.dilate(faixa,np.ones((13,13),np.uint8))&(fx==0).astype(np.uint8))
enc_v=cv2.inpaint(u8(ia),faixa,5,cv2.INPAINT_TELEA).astype(np.float32)/255
alvos={'Azul Marinho':[22,1.8,-17.4],'Cinza':[54,1.7,-2.4],'Grafite':[28,0.6,2.6],'Marrom':[15,4.8,7.1],'Marrom Rato':[54,3.8,10.6],'Preto':[13.5,0,0]}
rel={'sofa':1.0,'poltrona':0.88}
for c,al0 in alvos.items():
    claro=al0[0]>40; L=np.zeros_like(G[...,0])
    for nome,reg in pecas.items():
        S=E&reg; p8,med,p92=np.percentile(G[...,0][S],[8,50,92]); alvo=al0[0]*(1.0 if nome=='sofa' else (0.87 if claro else 0.76))
        if not claro:
            amp=float(np.clip(al0[0]*1.05+4,16,30))                      # amplitude luz/sombra desejada (p8..p92)
            k=float(np.clip(amp/max(p92-p8,1),0.75,1.6)); Lp=alvo+(G[...,0]-med)*k
        else:
            Ym=((np.clip(base,0,100)+16)/116)**3; topo=float(np.percentile(base[S],92)); r=Ym/(((topo+16)/116)**3)
            r=np.where(r>1,1+(r-1)*0.3,r); g=0.62 if nome=='sofa' else 0.45; Yn=np.clip(r,0.02,None)**g
            lo,hi=0.05,3.0
            for _ in range(30):
                k_=(lo+hi)/2; t_=116*np.cbrt(np.maximum(Yn*k_,0.009))-16; t_=np.where(t_>82,82+9*np.tanh((t_-82)/9),t_)
                lo,hi=(k_,hi) if np.median(t_[S])<alvo else (lo,k_)
            Lp=116*np.cbrt(np.maximum(Yn*k_,0.009))-16; Lp=np.where(Lp>82,82+9*np.tanh((Lp-82)/9),Lp)+det*(0.95 if nome=='sofa' else 1.2)
        L=np.where(reg,Lp,L)
    L=np.where(L>90,90+8*np.tanh((L-90)/8),L); L=np.where(L<6,6-5*np.tanh((6-L)/5),L)
    al=np.array(al0,np.float32)
    ref=al[0]*np.where(pecas['sofa'],1.0,0.87 if claro else 0.76)
    esc=np.clip(L/ref,0.9 if claro else 0.65,1.18 if claro else 1.25)
    novo=np.clip(cv2.cvtColor(np.dstack([np.clip(L,0,100),al[1:]*esc[...,None]]).astype(np.float32),cv2.COLOR_LAB2RGB),0,1)
    enc_n=cv2.inpaint(u8(novo),faixa,5,cv2.INPAINT_TELEA).astype(np.float32)/255
    borda=np.clip(ia+cob[...,None]*(enc_n-enc_v),0,1)
    fin=np.where(nucleo[...,None]>0,novo,np.where(cob[...,None]>0.002,borda,ia))
    Image.fromarray(u8(fin)).save(f"ambF/{c.replace(' ','-')}.jpg",quality=95,subsampling=0)
    F=lab(fin);print(c,'sofa',np.median(F[E&pecas['sofa']],0).round(1),'poltrona',np.median(F[E&pecas['poltrona']],0).round(1))
C=list(alvos)
ft=ImageFont.truetype('arialbd.ttf',28)
T=Image.new('RGB',(3*710-10,2*740),(180,0,0)); dt=ImageDraw.Draw(T)
Z=Image.new('RGB',(2*1210-10,3*500),(180,0,0)); dz=ImageDraw.Draw(Z)
for i,c in enumerate(C):
    a=Image.open(f"ambF/{c.replace(' ','-')}.jpg")
    x,y=(i%3)*710,(i//3)*740; T.paste(a.resize((700,700),Image.LANCZOS),(x,y+38)); dt.text((x+8,y+4),c,fill='white',font=ft)
    x,y=(i%2)*1210,(i//2)*500; Z.paste(a.crop((60,980,1990,1720)).resize((1200,460),Image.LANCZOS),(x,y+36)); dz.text((x+8,y+4),c,fill='white',font=ft)
T.save('50376_ambientes.jpg',quality=94); Z.save('50376_ambientes_perto.jpg',quality=95)
