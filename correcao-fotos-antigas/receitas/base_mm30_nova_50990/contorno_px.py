# contorno suave que encosta na borda real (mesmo metodo do contorno.py)
import numpy as np, cv2
from scipy.ndimage import gaussian_filter1d, map_coordinates, median_filter
def encostar(bgr,m):
    H,W=m.shape; t=''
    img=cv2.GaussianBlur(cv2.cvtColor(bgr,cv2.COLOR_BGR2LAB).astype(np.float32),(0,0),0.8)
    S=4; big=cv2.resize(cv2.GaussianBlur(m,(0,0),0.8),None,fx=S,fy=S,interpolation=cv2.INTER_CUBIC)
    cs,h=cv2.findContours((big>0.5).astype(np.uint8),cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE)
    fora=[]; furos=[]
    for i,c in enumerate(cs):
        if cv2.contourArea(c)<60*S*S: continue
        p=(c[:,0,:].astype(np.float64)+0.5)/S-0.5
        seg=np.r_[0,np.cumsum(np.hypot(*np.diff(np.r_[p,p[:1]],axis=0).T))]; n=int(seg[-1]); u=np.linspace(0,seg[-1],n,endpoint=False)
        q=np.stack([np.interp(u,seg,np.r_[p[:,k],p[0,k]]) for k in (0,1)],1); q=gaussian_filter1d(q,4.0,axis=0,mode='wrap')
        tg=gaussian_filter1d(np.roll(q,-2,0)-np.roll(q,2,0),1.5,axis=0,mode='wrap'); nr=np.stack([tg[:,1],-tg[:,0]],1); nr/=np.maximum(np.linalg.norm(nr,axis=1,keepdims=True),1e-6)
        of=np.arange(-6,6.01,0.25); pts=q[:,None,:]+nr[:,None,:]*of[None,:,None]; g=0
        for ch in range(3):
            a=map_coordinates(img[...,ch],[pts[...,1]+nr[:,None,1]*0.7,pts[...,0]+nr[:,None,0]*0.7],order=1,mode='nearest')
            b=map_coordinates(img[...,ch],[pts[...,1]-nr[:,None,1]*0.7,pts[...,0]-nr[:,None,0]*0.7],order=1,mode='nearest')
            g=g+(a-b)**2
        nota=np.sqrt(g)*np.exp(-(of/5.0)**2); k=nota.argmax(1); conf=np.clip((nota[np.arange(n),k]-5)/15,0,1)
        des=gaussian_filter1d(median_filter(of[k]*conf,25,mode='wrap'),6,mode='wrap')
        q2=gaussian_filter1d(q+nr*des[:,None],1.0,axis=0,mode='wrap')
        (furos if h[0][i][3]>=0 else fora).append(np.round((q2+0.5)*S*16-8).astype(np.int32))
        pass
    out=np.zeros((H*S,W*S),np.uint8)
    for p in fora: cv2.fillPoly(out,[p],255,cv2.LINE_8,4)
    for p in furos: cv2.fillPoly(out,[p],0,cv2.LINE_8,4)
    al=cv2.GaussianBlur(cv2.resize(out,(W,H),interpolation=cv2.INTER_AREA),(0,0),0.5)
    return al.astype(np.float32)/255
