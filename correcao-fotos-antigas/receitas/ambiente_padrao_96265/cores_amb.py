# cores da sala a partir da mestre Grafite por IA; Bege = IA no tom do estúdio. Escuras: só o tom. Claras: proporção luz/sombra da mestre (gama .62). Tom a,b igualado à frente de estúdio.
import numpy as np,cv2,glob,json,shutil
from PIL import Image,ImageDraw,ImageFont
d=glob.glob('W:/2026/Dmov/Corre*Fotos/Marisa/96265 *')[0]+'/'
rd=lambda p:np.array(Image.open(p).convert('RGB')).astype(np.float32)/255
lab=lambda x:cv2.cvtColor(x.astype(np.float32),cv2.COLOR_RGB2LAB)
u8=lambda x:np.round(np.clip(x,0,1)*255).astype(np.uint8)
ia=rd(open('sala_mestre.txt',encoding='utf-8').read()); G=lab(ia)
cob=np.array(Image.open('masc_amb_suave.png').convert('L')).astype(np.float32)/255
E=cv2.erode((cob>0.99).astype(np.uint8),np.ones((9,9),np.uint8))>0
med=np.median(G[E],0)
mm=cv2.erode((cob>0.99).astype(np.uint8),np.ones((3,3),np.uint8)).astype(np.float32)
base=cv2.bilateralFilter(np.where(mm>0,G[...,0],-500).astype(np.float32),31,9,12)
base=np.where(mm>0,base,G[...,0]); det=np.clip(G[...,0]-base,-7,7)
nucleo=cv2.erode((cob>0.99).astype(np.uint8),np.ones((5,5),np.uint8))
fx=cv2.dilate((cob>0.002).astype(np.uint8),np.ones((9,9),np.uint8))
faixa=((nucleo==0)&(fx>0)).astype(np.uint8); faixa=faixa|(cv2.dilate(faixa,np.ones((13,13),np.uint8))&(fx==0).astype(np.uint8))
enc_v=cv2.inpaint(u8(ia),faixa,5,cv2.INPAINT_TELEA).astype(np.float32)/255
shutil.copyfile('ambF/Bege_ia_estudio.jpg','ambF/Bege.jpg')
medBege=float(np.median(lab(rd('ambF/Bege.jpg'))[E][:,0])); print('mestre',med.round(1),'Bege mediana',round(medBege,1))
F=json.load(open('fontes.json'));R=json.load(open('rec.json',encoding='utf-8'))
ms=cv2.erode((np.array(Image.open('m_frente45_suave.png'))>250).astype(np.uint8),np.ones((15,15),np.uint8))>0
AB=[(960,1225,1450,1255),(800,1040,1200,1140)]
reg=lambda l:np.concatenate([l[y0:y1,x0:x1].reshape(-1,3) for x0,y0,x1,y1 in AB])
alvos={'Azul Marinho':[24.0,1.8,-17.5],'Cinza':[None,1.8,-2.5],'Grafite':[31.5,-0.1,3.0],'Marrom':[17.0,5.0,7.0],'Marrom Rato':[None,3.6,9.9],'Preto':[17.0,0,0]}
for c,al in alvos.items():
    claro=al[0] is None
    if claro: al[0]=medBege*0.765
    al=np.array(al,np.float32)
    if not claro:
        k=float(np.clip((al[0]+30)/(med[0]+30),0.7,1.35)); L=al[0]+(G[...,0]-med[0])*k
    else:
        Ym=((base+16)/116)**3; topo=float(np.percentile(base[E],92)); r=Ym/(((topo+16)/116)**3)
        r=np.where(r>1,1+(r-1)*0.3,r); Yn=np.clip(r,0,None)**0.62
        lo,hi=0.05,3.0
        for _ in range(30):
            k_=(lo+hi)/2; t_=116*np.cbrt(np.maximum(Yn*k_,0.009))-16; t_=np.where(t_>84,84+9*np.tanh((t_-84)/9),t_)
            lo,hi=(k_,hi) if np.median(t_[E])<al[0] else (lo,k_)
        L=116*np.cbrt(np.maximum(Yn*k_,0.009))-16; L=np.where(L>84,84+9*np.tanh((L-84)/9),L)+det*0.95
    L=np.where(L>90,90+8*np.tanh((L-90)/8),L); L=np.where(L<7,7-6*np.tanh((7-L)/6),L)
    esc=np.clip(L/max(al[0],1),0.9 if claro else 0.65,1.18 if claro else 1.25)
    O=np.dstack([np.clip(L,0,100),al[1:]*esc[...,None]]).astype(np.float32)
    # tom igual à foto de estúdio do mesmo anúncio (assento e encosto)
    est=np.median(lab(rd(d+R[c+'|frente45']))[ms],0); tem=np.median(reg(O),0)
    dab=est[1:]+np.array([0.0,0.8 if claro else 0.0])-tem[1:]
    w=np.clip(O[...,0]/max(float(tem[0]),8),0.45,1.15)[...,None]; O[...,1:]+=dab*w
    novo=np.clip(cv2.cvtColor(O.astype(np.float32),cv2.COLOR_LAB2RGB),0,1)
    enc_n=cv2.inpaint(u8(novo),faixa,5,cv2.INPAINT_TELEA).astype(np.float32)/255
    borda=np.clip(ia+cob[...,None]*(enc_n-enc_v),0,1)
    fin=np.where(nucleo[...,None]>0,novo,np.where(cob[...,None]>0.002,borda,ia))
    Image.fromarray(u8(fin)).save(f"ambF/{c.replace(' ','-')}.jpg",quality=95,subsampling=0)
    print(f'{c:12s} estudio {est.round(1)} ambiente {np.median(reg(lab(fin)),0).round(1)}')
C=['Bege','Azul Marinho','Cinza','Grafite','Marrom','Marrom Rato','Preto']
ft=ImageFont.truetype('arialbd.ttf',28)
T=Image.new('RGB',(4*710-10,2*740),(180,0,0)); dt=ImageDraw.Draw(T)
Z=Image.new('RGB',(4*710-10,2*500),(180,0,0)); dz=ImageDraw.Draw(Z)
for i,c in enumerate(C):
    a=Image.open(f"ambF/{c.replace(' ','-')}.jpg")
    x,y=(i%4)*710,(i//4)*740; T.paste(a.resize((700,700),Image.LANCZOS),(x,y+38)); dt.text((x+8,y+4),c,fill='white',font=ft)
    y=(i//4)*500; Z.paste(a.crop((500,900,1700,1700)).resize((700,467),Image.LANCZOS),(x,y+33)); dz.text((x+8,y+2),c,fill='white',font=ft)
T.save('96265_ambientes.jpg',quality=94); Z.save('96265_ambientes_perto.jpg',quality=95)
