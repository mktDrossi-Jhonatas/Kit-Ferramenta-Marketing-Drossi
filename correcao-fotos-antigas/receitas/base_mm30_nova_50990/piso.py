# piso de madeira: continua as tabuas ao longo da direcao delas (interpola entre os dois lados); tapete: retalhos so de tapete
import cv2,numpy as np
from preencher import preencher as retalhos_
def direcao(img,reg):
    g=cv2.GaussianBlur(cv2.cvtColor(img,cv2.COLOR_BGR2GRAY).astype(np.float32),(0,0),1.5)
    gx=cv2.Sobel(g,cv2.CV_32F,1,0)[reg]; gy=cv2.Sobel(g,cv2.CV_32F,0,1)[reg]
    melhor=max(np.arange(-0.6,0.61,0.01),key=lambda s:-np.mean(np.minimum(np.abs(gx+s*gy)/np.hypot(1,s),12)))
    return float(melhor)
def piso(img,alvo,ruim,s):
    H,W=alvo.shape; ys,xs=np.where(alvo); af=img.astype(np.float32)
    suave=cv2.GaussianBlur(af,(0,0),0.7)
    soma=np.zeros((len(ys),3)); peso=np.zeros(len(ys))
    for lado in (1,-1):
        achou=np.zeros(len(ys),bool); n=0; ac=np.zeros((len(ys),3)); q=np.zeros(len(ys)); dist=np.zeros(len(ys))
        for t in range(1,420):
            x=xs+lado*t; y=np.round(ys+lado*t*s).astype(int)
            ok=(x>=0)&(x<W)&(y>=0)&(y<H); ok[ok]&=~ruim[y[ok],x[ok]]
            usa=ok&(q<7)&(t>=1)
            ac[usa]+=suave[y[usa],x[usa]]; q[usa]+=1; dist[usa&(q==1)]=t
            if (q>=7).all(): break
        tem=q>0; w=np.where(tem,1/np.maximum(dist,1),0)
        soma[tem]+=ac[tem]/q[tem,None]*w[tem,None]; peso+=w
    out=af.copy(); ok=peso>0; out[ys[ok],xs[ok]]=soma[ok]/peso[ok,None]
    falta=np.zeros((H,W),np.uint8); falta[ys[~ok],xs[~ok]]=255
    if falta.any(): out=cv2.inpaint(np.clip(out,0,255).astype(np.uint8),falta,5,cv2.INPAINT_NS).astype(np.float32)
    # grao: devolve a textura fina medida no piso limpo
    fino=af-cv2.GaussianBlur(af,(0,0),1.2); amp=float(fino[(~ruim)&(cv2.dilate(alvo.astype(np.uint8),np.ones((61,61),np.uint8))>0)].std())
    r=np.random.default_rng(11).normal(0,1,(H,W)).astype(np.float32)
    k=int(41); K=np.zeros((k,k),np.float32)
    for t in range(-9,10): K[int(round(20+t*s)),20+t]=1
    r=cv2.filter2D(r,-1,K/K.sum()); r=r/r.std()*amp*0.8
    out[alvo]+=r[alvo][:,None]
    return np.clip(out+0.5,0,255).astype(np.uint8)
