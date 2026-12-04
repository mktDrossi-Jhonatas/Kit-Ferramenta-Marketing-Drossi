# 112056: Bege = IA com tom ajustado; Grafite e Verde saem da mestre Grafite; as outras pela luz do Bege (escala de albedo em L*)
import json,glob,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
d=glob.glob('W:/2026/Dmov/Corre*Fotos/Marisa/112056 *')[0]+'/'
rd=lambda p:np.array(Image.open(p).convert('RGB')).astype(np.float32)/255
lab=lambda x:cv2.cvtColor(x.astype(np.float32),cv2.COLOR_RGB2LAB)
u8=lambda x:np.round(np.clip(x,0,1)*255).astype(np.uint8)
ia=rd(open('sala_mestre.txt',encoding='utf-8').read());G=lab(ia);B=lab(rd(open('saida_ambiente_bege.txt',encoding='utf-8').read().strip()))
cob=np.array(Image.open('masc_amb_suave.png').convert('L')).astype(np.float32)/255
E=cv2.erode((cob>0.99).astype(np.uint8),np.ones((9,9),np.uint8))>0
nucleo=cv2.erode((cob>0.99).astype(np.uint8),np.ones((5,5),np.uint8))
fx=cv2.dilate((cob>0.002).astype(np.uint8),np.ones((9,9),np.uint8))
faixa=((nucleo==0)&(fx>0)).astype(np.uint8);faixa=faixa|(cv2.dilate(faixa,np.ones((13,13),np.uint8))&(fx==0).astype(np.uint8))
enc_v=cv2.inpaint(u8(ia),faixa,5,cv2.INPAINT_TELEA).astype(np.float32)/255
def compoe(O,nome):
    novo=np.clip(cv2.cvtColor(O.astype(np.float32),cv2.COLOR_LAB2RGB),0,1)
    enc_n=cv2.inpaint(u8(novo),faixa,5,cv2.INPAINT_TELEA).astype(np.float32)/255
    borda=np.clip(ia+cob[...,None]*(enc_n-enc_v),0,1)
    fin=np.where(nucleo[...,None]>0,novo,np.where(cob[...,None]>0.002,borda,ia))
    Image.fromarray(u8(fin)).save(f"ambF/{nome.replace(' ','-')}.jpg",quality=95,subsampling=0)
    F=lab(fin);print(f'{nome:12s}',np.percentile(F[E][:,0],[8,50,92]).round(1),np.median(F[E],0).round(1))
R=json.load(open('../recolor_estudio_boucle_pe-madeira_112056/rec.json'))
ms=cv2.erode((np.array(Image.open('../recolor_estudio_boucle_pe-madeira_112056/m_frente45_suave.png'))>250).astype(np.uint8),np.ones((15,15),np.uint8))>0
est=lambda c:np.median(lab(rd(d+R[c+'|frente45']))[ms],0)
# Bege
O=B.copy()
O[...,0]=np.interp(B[...,0],[0,30,47,60,82,91,100],[0,31,50,65,85,93,100])
m0=np.median(B[E],0);peso=np.clip(B[...,0]/m0[0],0.6,1.1)
O[...,1]=B[...,1]-0.6*peso;O[...,2]=B[...,2]-2.6*peso
compoe(O,'Bege');BG=O.copy();bm=float(np.median(BG[E][:,0]))
# Off White: Bege quase neutro e mais claro
O=BG.copy();L=BG[...,0];O[...,0]=L+(100-L)*0.22*np.clip((L-20)/50,0,1)
O[...,1]=BG[...,1]*0.25;O[...,2]=BG[...,2]*0.38
compoe(O,'Off White')
for c,t_ in {'Cinza':54.0,'Pistache':47.0,'Mostarda':45.0,'Terra':33.0}.items():
    t=est(c)[1:]+({'Cinza':np.array([0.2,1.8])}.get(c,np.array([0.0,0.0])))
    k=(t_+16)/(bm+16);L=np.maximum((BG[...,0]+16)*k-16,3).astype(np.float32)
    esc=np.clip(L/t_,0.55,1.12)[...,None]
    compoe(np.dstack([L,t*esc]),c)
g8,g50,g92=np.percentile(G[E][:,0],[8,50,92])
for c,(m_,hi,piso) in {'Grafite':(26.0,63.0,13.0),'Verde':(17.0,43.0,8.0)}.items():
    L=np.interp(G[...,0],[0,g8,g50,g92,100],[3,piso,m_,hi,hi+25]).astype(np.float32)
    if c=='Grafite': ab=G[...,1:].copy()
    else:
        ab=np.ones(G.shape[:2]+(2,),np.float32)*est(c)[1:]*np.clip(L/m_,0.55,1.15)[...,None]
    compoe(np.dstack([L,ab]),c)
C=['Bege','Off White','Cinza','Grafite','Mostarda','Pistache','Terra','Verde']
ft=ImageFont.truetype('arialbd.ttf',28)
T=Image.new('RGB',(4*710-10,2*740),(60,60,60));dt=ImageDraw.Draw(T);Z=Image.new('RGB',(4*710-10,2*562),(60,60,60));dz=ImageDraw.Draw(Z)
for i,c in enumerate(C):
    a=Image.open(f"ambF/{c.replace(' ','-')}.jpg");x,y=(i%4)*710,(i//4)*740
    T.paste(a.resize((700,700),Image.LANCZOS),(x,y+38));dt.text((x+8,y+4),c,fill='white',font=ft)
    y=(i//4)*562;Z.paste(a.crop((400,900,1660,1850)).resize((700,528),Image.LANCZOS),(x,y+34));dz.text((x+8,y+2),c,fill='white',font=ft)
S='C:/Users/USER/AppData/Local/Temp/claude/f9c9311b7dccd06d/df93910e-fdbb-4689-90ee-e6f1a0d88033/scratchpad/k112056/'
T.save(S+'112056_ambientes.jpg',quality=94);Z.save(S+'112056_ambientes_perto.jpg',quality=95)
