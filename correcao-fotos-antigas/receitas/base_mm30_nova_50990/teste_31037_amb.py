# 31037 ambiente: desce a poltrona inteira D px (sem esticar). uso: python teste_31037_amb.py D
import cv2,numpy as np,glob,sys
import preencher as P
_o=P.preencher
def separado(img,alvo,proibido,*ar,**k):
    # parede de tijolos e folhas preenchidas separadamente (sem puxar quadro para a parede)
    h,w=alvo.shape; ox,oy=cx0,cy0
    lab=cv2.cvtColor(img.astype(np.float32)/255,cv2.COLOR_BGR2LAB)
    folha=((lab[...,1]<-6)&(lab[...,0]<62)&~alvo).astype(np.uint8)
    folha=cv2.morphologyEx(folha,cv2.MORPH_OPEN,np.ones((5,5),np.uint8))
    perto=cv2.dilate(folha,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(41,41)))>0
    quadro=np.zeros_like(alvo); quadro[max(555-oy,0):max(672-oy,0),max(1085-ox,0):max(1390-ox,0)]=True
    zf=np.zeros_like(alvo); zp=alvo
    out,n=_o(img,zp,proibido|quadro|(cv2.dilate(folha,np.ones((9,9),np.uint8))>0)|zf,P=21,janela=150)
    # folhagem: espelha em cada coluna o que esta logo acima (as folhas continuam)
    Y=np.arange(h)[:,None]; gx=np.arange(w)+ox
    faixa=alvo&(Y+oy<900)&(gx[None,:]>=1380)&(gx[None,:]<1790)
    cheio=img.astype(np.float32)
    for x in np.where(faixa.any(0))[0]:
        ys=np.where(faixa[:,x])[0]; t=ys[0]
        cheio[ys,x]=img[np.clip(2*t-1-ys,0,h-1),x]
    cheio=np.where(faixa[...,None],cv2.GaussianBlur(cheio,(3,1),0),out)
    peso=np.interp(gx,[1380,1430,1760,1790],[0,1,1,0])[None,:,None]
    out=np.where(faixa[...,None],np.clip(out*(1-peso)+cheio*peso+0.5,0,255),out).astype(np.uint8)
    return out,n
P.preencher=separado
from descer_amb import descer
from contorno_px import encostar
S='C:/Users/USER/AppData/Local/Temp/claude/f9c9311b7dccd06d/df93910e-fdbb-4689-90ee-e6f1a0d88033/scratchpad/base_mm30/'
d=glob.glob('W:/2026/Corre*/_site/*/31037 *')[0].replace(chr(92),'/')+'/_novas/'
a=cv2.imdecode(np.fromfile(d+'Bege_ambiente_runr4tYY4_1_v1.png',np.uint8),1); H,W=a.shape[:2]; D=int(sys.argv[1])
m=(cv2.imread('m_31037_amb.png',0)>127).astype(np.uint8)*255
m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((5,5),np.uint8)); n,lb,st,_=cv2.connectedComponentsWithStats(m); m=np.where(lb==1+st[1:,4].argmax(),255,0).astype(np.uint8)
G=4; g=cv2.resize(cv2.GaussianBlur(m.astype(np.float32)/255,(0,0),2.0),None,fx=G,fy=G,interpolation=cv2.INTER_CUBIC)
al=cv2.GaussianBlur(cv2.resize(((g>0.5)*255).astype(np.uint8),(W,H),interpolation=cv2.INTER_AREA),(0,0),0.6).astype(np.float32)/255
al=encostar(a,al); cv2.imwrite('m_31037_amb_suave.png',np.round(al*255).astype(np.uint8))
t_=cv2.dilate((al>0.02).astype(np.uint8),np.ones((5,5),np.uint8))>0
for k_ in range(1,max(3,int(8*W/2048))): t_[:-k_]|=(al>0.02)[k_:]
nv_=cv2.warpAffine(al,np.float32([[1,0,0],[0,1,D]]),(W,H)); v_=t_&(nv_<0.995); v_=(cv2.dilate(v_.astype(np.uint8),np.ones((3,3),np.uint8))>0)&t_
cx0=max(np.where(v_.any(0))[0][0]-200,0); cy0=max(np.where(v_.any(1))[0][0]-200,0)
res=descer(a,al,D,1380,retalhos=True,pes=(850,1400,1750,1800))
cv2.imwrite(S+'31037_amb_descido_%d.png'%D,res)
