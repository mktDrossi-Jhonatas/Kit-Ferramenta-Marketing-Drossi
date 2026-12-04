# apaga a mancha redonda no braco esquerdo (criada pela IA): troca a luz media pela superficie ao redor, mantendo o grao
import numpy as np,cv2
from PIL import Image
def tirar(rgb):
    l=cv2.cvtColor((rgb/255).astype(np.float32),cv2.COLOR_RGB2LAB)
    y0,y1,x0,x1=1300,1510,630,830; c=l[y0:y1,x0:x1].copy()
    couro=cv2.erode((np.array(Image.open('masc_amb_suave.png').convert('L'))[y0:y1,x0:x1]>250).astype(np.uint8),np.ones((9,9),np.uint8))>0
    furo=np.zeros(c.shape[:2],np.uint8); cv2.ellipse(furo,(724-x0,1404-y0),(52,68),0,0,360,1,-1)
    yy,xx=np.mgrid[0:c.shape[0],0:c.shape[1]].astype(np.float64); xx/=100; yy/=100
    anel=(cv2.dilate(furo,np.ones((41,41),np.uint8))>0)&(furo==0)&couro
    base=lambda x,y:np.stack([x*0+1,x,y,x*x,x*y,y*y,x**3,x*x*y,x*y*y,y**3],-1)
    peso=cv2.GaussianBlur(cv2.dilate(furo,np.ones((9,9),np.uint8)).astype(np.float32),(0,0),7)*couro
    peso=cv2.GaussianBlur(peso,(0,0),1.5)*(np.array(Image.open('masc_amb_suave.png').convert('L'))[y0:y1,x0:x1]/255.0)
    for k in range(3):
        w=couro.astype(np.float32)
        baixo=cv2.GaussianBlur(c[...,k]*w,(0,0),2.2)/np.maximum(cv2.GaussianBlur(w,(0,0),2.2),1e-3)
        coef=np.linalg.lstsq(base(xx[anel],yy[anel]),baixo[anel],rcond=None)[0]
        novo=base(xx,yy)@coef+(c[...,k]-baixo)
        l[y0:y1,x0:x1,k]=c[...,k]*(1-peso)+novo*peso
    out=rgb.copy(); r=np.clip(cv2.cvtColor(l,cv2.COLOR_LAB2RGB),0,1)*255
    out[y0:y1,x0:x1]=r[y0:y1,x0:x1]; return out
