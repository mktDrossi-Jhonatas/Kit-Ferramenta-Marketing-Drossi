# cores a partir do Grafite feito por IA: troca só o tom, mantendo cada detalhe do tecido (sem desfoque). Grátis.
from PIL import Image, ImageDraw, ImageFont
import numpy as np, cv2, glob
d=glob.glob('W:/2026/Dmov/Corre*Fotos/Marisa/47375 *')[0]+'/_novas/'
rgb=lambda p:np.array(Image.open(p).convert('RGB')).astype(np.float32)/255
lab=lambda x:cv2.cvtColor(x.astype(np.float32),cv2.COLOR_RGB2LAB)
u8=lambda x:np.round(np.clip(x,0,1)*255).astype(np.uint8)
car=lambda p:np.array(Image.open(p).convert('L')).astype(np.float32)/255
ia=rgb(d+'Grafite_ambiente_2k_sala3_Elxf3p_v1.png'); G=lab(ia)
cob=car('masc3_suave.png'); E=cv2.erode((cob>0.99).astype(np.uint8),np.ones((9,9),np.uint8))>0
E0=cv2.erode((car('masc2k_nova_lisa.png')>0.99).astype(np.uint8),np.ones((9,9),np.uint8))>0
med=np.median(G[E],0)
dentro=cv2.erode((cob>0.99).astype(np.uint8),np.ones((3,3),np.uint8))
fundo=cv2.inpaint(u8(ia),cv2.dilate((cob>0.02).astype(np.uint8),np.ones((5,5),np.uint8)),5,cv2.INPAINT_TELEA).astype(np.float32)/255
a2=cv2.GaussianBlur(cob,(0,0),0.5)[...,None]
bege=rgb(d+'Bege_ambiente_2k_sala3_puaMvC_v2.png'); Lb=lab(bege)[...,0]; mm=(cob>0.99).astype(np.float32)
mf=cv2.erode(mm,np.ones((3,3),np.uint8))
low=cv2.GaussianBlur(G[...,0]*mf,(0,0),16)/np.maximum(cv2.GaussianBlur(mf,(0,0),16),1e-4)
tex=np.clip(G[...,0]-low,-6,6)*cv2.GaussianBlur(cv2.erode(mm,np.ones((13,13),np.uint8)),(0,0),3)
alvos={'Bege':np.median(lab(rgb(d+'Bege_ambiente_2k_sala3_puaMvC_v2.png'))[E],0)}
for c in ['Azul Marinho','Cinza','Grafite','Marrom','Marrom Rato','Preto']:
    alvos[c]=np.median(lab(rgb(f"final/{c.replace(' ','-')}_ambiente_2k_v3.jpg"))[E0],0)
for c,al in alvos.items():
    k=float(np.clip((al[0]+30)/(med[0]+30),0.7,1.35))          # tecido claro mostra mais contraste, escuro menos
    dL=G[...,0]-med[0]
    if al[0]<40: L=al[0]+dL*k                                     # escuras: foto da IA inteira, só muda o tom
    else:                                                          # claras: luz e costuras da sala Bege + só a textura da IA
        medb=float(np.median(Lb[E])); v=Lb-medb; kv=float(np.clip(0.35+al[0]/100*0.95,0.7,1.0))
        L=al[0]+np.where(v>0,v*kv*0.85,v*kv)+tex*float(np.clip(0.45+al[0]/200,0.65,0.85))
    L=np.where(L>88,88+10*np.tanh((L-88)/10),L); L=np.where(L<8,8-7*np.tanh((8-L)/7),L)
    esc=np.clip(L/max(al[0],1),0.65,1.25)
    ab=al[1:]*esc[...,None]
    novo=np.clip(cv2.cvtColor(np.dstack([np.clip(L,0,100),ab]).astype(np.float32),cv2.COLOR_LAB2RGB),0,1)
    nucleo=cv2.erode((cob>0.99).astype(np.uint8),np.ones((5,5),np.uint8))
    faixa=((nucleo==0)&(cv2.dilate((cob>0.002).astype(np.uint8),np.ones((9,9),np.uint8))>0)).astype(np.uint8)   # só a borda (rápido)
    fora=(cv2.dilate((cob>0.002).astype(np.uint8),np.ones((9,9),np.uint8))==0).astype(np.uint8); faixa=faixa|(cv2.dilate(faixa,np.ones((13,13),np.uint8))&fora)
    enc_n=cv2.inpaint(u8(novo),faixa,5,cv2.INPAINT_TELEA).astype(np.float32)/255
    enc_v=cv2.inpaint(u8(ia),faixa,5,cv2.INPAINT_TELEA).astype(np.float32)/255
    borda=np.clip(ia+cob[...,None]*(enc_n-enc_v),0,1)
    fin=np.where(nucleo[...,None]>0,novo,np.where(cob[...,None]>0.002,borda,ia))
    if c=='Bege': fin=bege
    n=c.replace(' ','-'); Image.fromarray(u8(fin)).save(f'final3/{n}.jpg',quality=95,subsampling=0)
    print(c,'saiu',np.median(lab(fin)[E],0).round(1),'alvo',al.round(1),'k',round(k,2))
F=ImageFont.truetype('arialbd.ttf',28)
nomes=['Bege','Azul Marinho','Cinza','Grafite','Marrom','Marrom Rato','Preto']
T=Image.new('RGB',(4*610,2*650),'white'); P=Image.new('RGB',(4*650,2*710),'white')
for i,c in enumerate(nomes):
    im=Image.open(f"final3/{c.replace(' ','-')}.jpg")
    x,y=(i%4)*610,(i//4)*650; T.paste(im.resize((600,600),Image.LANCZOS),(x,y+40)); ImageDraw.Draw(T).text((x+8,y+4),c,fill=(0,0,0),font=F)
    x,y=(i%4)*650,(i//4)*710; P.paste(im.crop((240,1060,880,1720)),(x,y+40)); ImageDraw.Draw(P).text((x+8,y+4),c,fill=(0,0,0),font=F)
T.save('cores3_folha.jpg',quality=95); P.save('cores3_perto.jpg',quality=96)
