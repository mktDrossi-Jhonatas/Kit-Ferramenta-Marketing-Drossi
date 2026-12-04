# 96222: Bege = IA no tom do banco. Escuras saem da mestre Grafite (curva de luz + tom). Cinza e Marrom Rato saem da luz do Bege por IA (sombra realista).
import json,glob,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
d=glob.glob('W:/2026/Dmov/Corre*Fotos/Marisa/50990 *')[0]+'/'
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
# Bege
med=np.median(B[E],0);O=B.copy()
# luz: assento ao sol desce de L90,6 para o do banco (como na 96222); a,b: tira a tendencia da foto e aplica a curva da sala 96222 aprovada
O[...,0]=np.interp(B[...,0],[0,30,50,70,80,88.5,95,100],[0,29,46.5,63,72.5,82,89,100])
src=B[E];qs=np.percentile(src[:,0],np.linspace(0,100,25));xc=[];tr=[]
for p_,q_ in zip(qs[:-1],qs[1:]):
    k=src[(src[:,0]>=p_)&(src[:,0]<=q_)];xc.append(np.median(k[:,0]));tr.append(np.median(k[:,1:],0))
tr=np.array(tr)
for c_,ys in enumerate([[2.4,2.3,2.0,0.9,0.6,0.5,0.6],[14.0,14.0,13.0,10.8,9.6,8.4,6.5]]):
    O[...,c_+1]+=np.interp(O[...,0],[30,45,55,70,81,89,95],ys)-np.interp(B[...,0],xc,tr[:,c_])
compoe(O,'Bege')
R=json.load(open('../recolor_estudio_giratoria-mm30_50990/rec.json',encoding='utf-8'))
ms=cv2.erode((np.array(Image.open('../recolor_estudio_giratoria-mm30_50990/m_frente45_suave.png'))>250).astype(np.uint8),np.ones((15,15),np.uint8))>0
est=lambda c:np.median(lab(rd(d+R[c+'|frente45'].replace('_v1.jpg','_v2.jpg')))[ms],0)
def curva(L,med,alvo):
    g=np.log(alvo/100)/np.log(med/100);return 100*np.clip(L/100,0,1)**g
gm=float(np.median(G[E][:,0])); bm=float(med[0])
g8,g92=np.percentile(G[E][:,0],[8,92])
for c,(r,hi) in {'Azul Marinho':(0.88,47),'Grafite':(1.0,56),'Marrom':(0.74,38),'Preto':(0.72,35)}.items():
    t=est(c)[1:]
    L=np.interp(G[...,0],[0,g8,gm,(gm+g92)/2,g92,100],[0,g8*r,gm*r,gm*r+(hi-gm*r)*0.55,hi,hi+18]).astype(np.float32)
    L=0.85*cv2.GaussianBlur(L,(0,0),0.4)+0.15*L
    L=np.where(L<6,6-5*np.tanh((6-L)/5),L)
    esc=np.clip(L/22,0.45,1.05 if c=='Azul Marinho' else 1.35)[...,None]   # azul: sem saturar (chroma do banco)
    compoe(np.dstack([L,t*esc]),c)
for c in ('Cinza','Marrom Rato'):
    t=est(c)[1:]+np.array([0,0.8]);L=curva(B[...,0],bm,bm*0.78)
    L=np.where(L>60,60+(L-60)*0.62,L)
    esc=np.clip(L/(bm*0.78),0.85,1.15)[...,None]
    compoe(np.dstack([L,t*esc]),c)
C=['Bege','Azul Marinho','Cinza','Grafite','Marrom','Marrom Rato','Preto']
ft=ImageFont.truetype('arialbd.ttf',28)
T=Image.new('RGB',(4*710-10,2*740),(180,0,0));dt=ImageDraw.Draw(T);Z=Image.new('RGB',(4*710-10,2*562),(180,0,0));dz=ImageDraw.Draw(Z)
for i,c in enumerate(C):
    a=Image.open(f"ambF/{c.replace(' ','-')}.jpg");x,y=(i%4)*710,(i//4)*740
    T.paste(a.resize((700,700),Image.LANCZOS),(x,y+38));dt.text((x+8,y+4),c,fill='white',font=ft)
    y=(i//4)*562;Z.paste(a.crop((300,750,1700,1800)).resize((700,525),Image.LANCZOS),(x,y+37));dz.text((x+8,y+4),c,fill='white',font=ft)
T.save('50990_ambientes.jpg',quality=94);Z.save('50990_ambientes_perto.jpg',quality=95)
