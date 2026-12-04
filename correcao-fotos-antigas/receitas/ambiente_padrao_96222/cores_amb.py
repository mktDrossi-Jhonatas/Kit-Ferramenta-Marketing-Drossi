# 96222: Bege = IA no tom do banco. Escuras saem da mestre Grafite (curva de luz + tom). Cinza e Marrom Rato saem da luz do Bege por IA (sombra realista).
import json,glob,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
d=glob.glob('W:/2026/Dmov/Corre*Fotos/Marisa/96222 *')[0]+'/'
rd=lambda p:np.array(Image.open(p).convert('RGB')).astype(np.float32)/255
lab=lambda x:cv2.cvtColor(x.astype(np.float32),cv2.COLOR_RGB2LAB)
u8=lambda x:np.round(np.clip(x,0,1)*255).astype(np.uint8)
ia=rd(open('sala_mestre.txt',encoding='utf-8').read());G=lab(ia);B=lab(rd('bege_ia_sem_sombra.png'))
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
w=np.clip(np.hypot(B[...,1],B[...,2])/np.hypot(*med[1:]),0,1.2)[...,None];O[...,1:]+=(np.array([0.55,12.0])-med[1:])*w
seat=np.median(O[1335:1368,900:1150].reshape(-1,3),0);dd=np.array([0.9,9.6])-seat[1:]
O[...,1:]+=dd*(np.clip(O[...,0]/seat[0],0.2,1.05)**1.6)[...,None]
compoe(O,'Bege')
F=json.load(open('fontes.json'));R=json.load(open('rec.json',encoding='utf-8'))
ms=cv2.erode((np.array(Image.open('m_frente45_suave.png'))>250).astype(np.uint8),np.ones((15,15),np.uint8))>0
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
    esc=np.clip(L/22,0.45,1.35)[...,None]
    compoe(np.dstack([L,t*esc]),c)
for c in ('Cinza','Marrom Rato'):
    t=est(c)[1:]+np.array([0,0.8]);L=curva(B[...,0],bm,bm*0.78)
    L=np.where(L>60,60+(L-60)*0.62,L)
    esc=np.clip(L/(bm*0.78),0.85,1.15)[...,None]
    compoe(np.dstack([L,t*esc]),c)
C=['Bege','Azul Marinho','Cinza','Grafite','Marrom','Marrom Rato','Preto']
ft=ImageFont.truetype('arialbd.ttf',28)
T=Image.new('RGB',(4*710-10,2*740),(180,0,0));dt=ImageDraw.Draw(T);Z=Image.new('RGB',(4*710-10,2*555),(180,0,0));dz=ImageDraw.Draw(Z)
for i,c in enumerate(C):
    a=Image.open(f"ambF/{c.replace(' ','-')}.jpg");x,y=(i%4)*710,(i//4)*740
    T.paste(a.resize((700,700),Image.LANCZOS),(x,y+38));dt.text((x+8,y+4),c,fill='white',font=ft)
    y=(i//4)*555;Z.paste(a.crop((690,1000,1830,1840)).resize((700,516),Image.LANCZOS),(x,y+37));dz.text((x+8,y+4),c,fill='white',font=ft)
T.save('96222_ambientes.jpg',quality=94);Z.save('96222_ambientes_perto.jpg',quality=95)
