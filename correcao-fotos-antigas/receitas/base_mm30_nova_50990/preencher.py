# preenchimento por trechos (Criminisi): copia retalhos reais da vizinhanca, priorizando continuar linhas
import cv2, numpy as np
def preencher(img,alvo,proibido,P=15,janela=170):
    H,W=alvo.shape; R=P//2; out=img.astype(np.float32).copy()
    falta=alvo.copy(); conhecido=(~alvo)&(~proibido)
    fonte=cv2.erode(((~alvo)&(~proibido)).astype(np.uint8),np.ones((P,P),np.uint8),borderValue=0)>0
    conf=conhecido.astype(np.float32); k3=np.ones((3,3),np.uint8); it=0
    gray=cv2.cvtColor(img,cv2.COLOR_BGR2GRAY).astype(np.float32)
    while falta.any():
        frente=falta&(cv2.dilate(conhecido.astype(np.uint8),k3)>0)
        if not frente.any(): break
        c=cv2.boxFilter(conf*conhecido,-1,(P,P))
        g=cv2.GaussianBlur(gray,(0,0),1); gx=cv2.Sobel(g,cv2.CV_32F,1,0); gy=cv2.Sobel(g,cv2.CV_32F,0,1)
        ok=cv2.erode(conhecido.astype(np.uint8),k3)>0; gx*=ok; gy*=ok
        mag=np.hypot(gx,gy); forte=cv2.dilate(mag,np.ones((5,5),np.uint8))
        n=cv2.GaussianBlur(falta.astype(np.float32),(0,0),2); nx=cv2.Sobel(n,cv2.CV_32F,1,0); ny=cv2.Sobel(n,cv2.CV_32F,0,1); nn=np.hypot(nx,ny)+1e-6
        # isofota (perpendicular ao gradiente) alinhada com a normal da frente = linha entrando no buraco
        sel=(mag>=forte*0.999)&(mag>0)
        Ix=cv2.dilate(np.where(sel,np.abs(gy),0).astype(np.float32),np.ones((5,5),np.uint8)); Iy=cv2.dilate(np.where(sel,np.abs(gx),0).astype(np.float32),np.ones((5,5),np.uint8))
        dado=(Ix*np.abs(nx/nn)+Iy*np.abs(ny/nn))/255
        pri=np.where(frente,c*(dado+0.02),-1)
        y,x=np.unravel_index(int(pri.argmax()),pri.shape)
        y0,y1,x0,x1=max(y-R,0),min(y+R+1,H),max(x-R,0),min(x+R+1,W)
        ty0,ty1,tx0,tx1=y-R,y+R+1,x-R,x+R+1
        if ty0<0 or tx0<0 or ty1>H or tx1>W: falta[y,x]=False; conhecido[y,x]=True; continue
        tpl=out[ty0:ty1,tx0:tx1].astype(np.float32); mk=np.repeat(conhecido[ty0:ty1,tx0:tx1,None],3,2).astype(np.float32)
        J=janela
        while True:
            sy0,sy1,sx0,sx1=max(y-J,0),min(y+J+1,H),max(x-J,0),min(x+J+1,W)
            val=fonte[sy0+R:sy1-R,sx0+R:sx1-R]
            if val.any(): break
            J*=2
        s=cv2.matchTemplate(out[sy0:sy1,sx0:sx1],tpl,cv2.TM_SQDIFF,mask=mk)
        yy,xx=np.mgrid[sy0+R:sy1-R,sx0+R:sx1-R]
        dist=np.hypot((yy-y)*2.0,xx-x)                     # prefere retalhos ao lado (moveis e paineis seguem na horizontal)
        s=np.where(val,s*(1+dist/400)+dist*mk.sum()*0.05,np.inf)
        i,j=np.unravel_index(int(np.argmin(s)),s.shape); a,b=sy0+i,sx0+j
        novo=falta[ty0:ty1,tx0:tx1].copy()
        out[ty0:ty1,tx0:tx1][novo]=out[a:a+P,b:b+P][novo]
        gray[ty0:ty1,tx0:tx1][novo]=cv2.cvtColor(np.clip(out[ty0:ty1,tx0:tx1],0,255).astype(np.uint8),cv2.COLOR_BGR2GRAY)[novo]
        conf[ty0:ty1,tx0:tx1][novo]=c[y,x]; falta[ty0:ty1,tx0:tx1]=False; conhecido[ty0:ty1,tx0:tx1]|=novo; it+=1
    return np.clip(out+0.5,0,255).astype(np.uint8),it
