# preenchimento por trecho deslocado inteiro (sem blocos): acha o deslocamento que melhor casa a borda e ajusta o tom suavemente
import cv2,numpy as np
def preencher(img,alvo,proibido,**k):
    H,W=alvo.shape; out=img.astype(np.float32).copy(); falta=alvo.copy(); ruim=(alvo|proibido)
    k7=np.ones((9,9),np.uint8); feitos=0
    for passo in range(60):
        if not falta.any(): break
        n,lb=cv2.connectedComponents(falta.astype(np.uint8))
        comp=lb==1+np.argmax(np.bincount(lb[lb>0])[1:])
        ys,xs=np.where(comp)
        # fatias horizontais baixas: cada uma procura o proprio deslocamento (segue piso, borda do tapete)
        comp&=(np.arange(H)[:,None]<ys.min()+46); ys,xs=np.where(comp)
        anel=(cv2.dilate(comp.astype(np.uint8),k7)>0)&~falta&~(proibido&~(alvo&~falta))
        ay,ax=np.where(anel)
        melhor=None
        def nota(dx,dy):
            sy,sx=ys+dy,xs+dx
            if sy.min()<0 or sx.min()<0 or sy.max()>=H or sx.max()>=W or ruim[sy,sx].any(): return None
            by,bx=ay+dy,ax+dx; ok=(by>=0)&(bx>=0)&(by<H)&(bx<W)
            ok[ok]&=~ruim[by[ok],bx[ok]]
            if ok.sum()<0.4*len(ay) or not len(ay): return None
            df=out[ay[ok],ax[ok]]-img[by[ok],bx[ok]]; df-=df.mean(0)
            return float((df**2).mean())+0.04*np.hypot(dx,dy)
        for dy in range(-120,121,4):
            for dx in range(-240,241,4):
                v=nota(dx,dy)
                if v is not None and (melhor is None or v<melhor[0]): melhor=(v,dx,dy)
        if melhor is None: raise RuntimeError('sem trecho para %d px'%len(ys))
        _,bx_,by_=melhor
        for dy in range(by_-3,by_+4):
            for dx in range(bx_-3,bx_+4):
                v=nota(dx,dy)
                if v is not None and v<melhor[0]: melhor=(v,dx,dy)
        _,dx,dy=melhor
        by,bx=ay+dy,ax+dx; ok=(by>=0)&(bx>=0)&(by<H)&(bx<W); ok[ok]&=~ruim[by[ok],bx[ok]]
        D=np.zeros((H,W,3),np.float32); P=np.zeros((H,W),np.float32)
        D[ay[ok],ax[ok]]=out[ay[ok],ax[ok]]-img[by[ok],bx[ok]]; P[ay[ok],ax[ok]]=1
        corr=np.zeros_like(D); resta=np.ones((H,W),bool)
        y0,y1,x0,x1=max(ys.min()-80,0),min(ys.max()+80,H),max(xs.min()-80,0),min(xs.max()+80,W); c=(slice(y0,y1),slice(x0,x1))
        for s in (5,12,30,70):
            p=cv2.GaussianBlur(P[c],(0,0),s); v=cv2.GaussianBlur(D[c],(0,0),s)/np.maximum(p,1e-6)[...,None]
            q=resta[c]&(p>0.03); sub=corr[c]; sub[q]=v[q]; r_=resta[c]; r_[q]=False
        out[ys,xs]=np.clip(img[ys+dy,xs+dx]+np.clip(corr[ys,xs],-40,40),0,255)
        falta&=~comp; feitos+=1
    return np.clip(out+0.5,0,255).astype(np.uint8),feitos
