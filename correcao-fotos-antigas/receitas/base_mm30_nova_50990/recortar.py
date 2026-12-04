# recorta a base do anuncio avulso (fundo branco): alfa com contorno suave -> base_rgba.png
import numpy as np,cv2
from PIL import Image
a=np.array(Image.open('../../referencias_bases/mm30_avulsa/base_mm30_avulsa_1.jpg').convert('RGB'))
H,W=a.shape[:2];L=cv2.cvtColor(a.astype(np.float32)/255,cv2.COLOR_RGB2LAB);C=np.hypot(L[...,1],L[...,2])
# madeira = cor; metal e sapatas = escuro. A sombra no chao e clara e sem cor.
obj=((C>16)|(L[...,0]<55)).astype(np.uint8)
obj=cv2.morphologyEx(obj,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))
n,lab,st,_=cv2.connectedComponentsWithStats(obj);obj=(lab==1+np.argmax(st[1:,4])).astype(np.uint8)
gc=np.where(obj>0,cv2.GC_PR_FGD,cv2.GC_PR_BGD).astype(np.uint8)
gc[cv2.erode(obj,np.ones((7,7),np.uint8))>0]=cv2.GC_FGD
gc[(cv2.dilate(obj,np.ones((15,15),np.uint8))==0)]=cv2.GC_BGD
bg=np.zeros((1,65));fg=np.zeros((1,65));cv2.grabCut(a[...,::-1].copy(),gc,None,bg,fg,6,cv2.GC_INIT_WITH_MASK)
m=((gc==cv2.GC_FGD)|(gc==cv2.GC_PR_FGD)).astype(np.uint8)
n,lab,st,_=cv2.connectedComponentsWithStats(m);m=np.isin(lab,[i for i in range(1,n) if st[i,4]>150]).astype(np.uint8)
# brilho branco no pe da frente: fecha os furos dentro dele; e tira a sobra de sombra ao lado do pe de tras
furos=np.zeros_like(m);cs,_h=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);cv2.drawContours(furos,cs,-1,1,-1)
cx=np.zeros_like(m);cv2.rectangle(cx,(535,355),(615,545),1,-1)
m=np.where((cx>0)&(furos>0),1,m).astype(np.uint8)
m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8)) if False else m
cv2.fillPoly(m,[np.array([(405,480),(424,488),(420,532),(405,534)],np.int32)],0)
S=4;big=cv2.GaussianBlur(cv2.resize(m.astype(np.float32),None,fx=S,fy=S,interpolation=cv2.INTER_CUBIC),(0,0),S*0.8)
al=cv2.resize((big>0.55).astype(np.float32),(W,H),interpolation=cv2.INTER_AREA)
# tira o halo branco: cor da borda puxada de dentro
nuc=cv2.erode((al>0.99).astype(np.uint8),np.ones((3,3),np.uint8)).astype(np.float32)
num=cv2.GaussianBlur(a.astype(np.float32)*nuc[...,None],(0,0),1.6);den=cv2.GaussianBlur(nuc,(0,0),1.6)
dentro=num/np.maximum(den,1e-4)[...,None]
rgb=np.where(((nuc==0)&(den>0.02))[...,None],dentro,a)
Image.fromarray(np.dstack([np.clip(rgb,0,255),al*255]).astype(np.uint8),'RGBA').save('base_rgba.png')
ys,xs=np.where(al>0.5);print('caixa',xs.min(),ys.min(),xs.max(),ys.max())
v=np.full((H,W,3),(60,120,200),np.float32);v=v*(1-al[...,None])+rgb*al[...,None];Image.fromarray(v.astype(np.uint8)).save('ver_recorte.jpg',quality=93)
