# geral (ambientes): alonga D px so a parte de baixo do estofado (mascara 0..1). ymin = bordas acima disso ficam intactas
import cv2, numpy as np
from scipy.ndimage import map_coordinates, gaussian_filter1d
def alongar(a,m,D,ymin,alt_max=None):
    H,W=a.shape[:2]; k=W/2048; af=a.astype(np.float32); A=alt_max or 200*k
    bin_=m>0.5; cols=np.where(bin_[int(ymin):].any(0))[0]; x0,x1=cols.min(),cols.max()
    b=np.zeros(x1-x0+1); alt=np.zeros(x1-x0+1)
    for j,x in enumerate(range(x0,x1+1)):
        y=np.where(bin_[:,x])[0]
        if len(y): b[j]=y.max()+0.5; alt[j]=np.split(y,np.where(np.diff(y)>1)[0]+1)[-1].size
    valida=b>ymin; lim=np.clip(alt-4*k,40*k,A); Ax=np.minimum(gaussian_filter1d(lim,6*k),lim)
    # borda alisada entre colunas (sem degraus de 1 px que serrilham o contorno novo)
    peso=gaussian_filter1d(valida.astype(float),3)
    b=np.where(valida,gaussian_filter1d(b*valida,3)/np.maximum(peso,1e-6),b)
    Y,X=np.mgrid[0:H,x0:x1+1].astype(np.float64)
    bb=b[None,:]; y0=bb-Ax[None,:]
    zona=(Y>y0)&(Y<=bb+D+3)&valida[None,:]
    ys=np.where(zona,y0+(Y-y0)*Ax[None,:]/(Ax[None,:]+D),Y)
    wm=map_coordinates(m,[ys,X],order=1)
    wi=np.stack([map_coordinates(af[...,c],[ys,X],order=3,mode='nearest') for c in range(3)],-1)
    orig=m[:,x0:x1+1]
    w=np.where(zona&((orig>0.02)|(Y>bb-12*k)),wm,0.0)
    novo=m.copy(); novo[:,x0:x1+1]=np.maximum(orig,w)
    lab=cv2.cvtColor(af/255,cv2.COLOR_BGR2LAB)
    mad=((np.hypot(lab[...,1],lab[...,2])>20)&(lab[...,0]<62)&(m<0.1)).astype(np.float32); mad[:int(ymin)]=0
    # so as pecas grandes de madeira (os pes); veios e manchas do piso ficam de fora
    n,lb,st,_=cv2.connectedComponentsWithStats(cv2.morphologyEx(mad.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3),np.uint8)))
    mad=np.isin(lb,[j for j in range(1,n) if st[j,4]>2500*k*k]).astype(np.float32)
    mad=cv2.GaussianBlur(mad,(0,0),max(0.6,k))
    sombra=cv2.GaussianBlur(cv2.warpAffine(novo,np.float32([[1,0,0],[0,1,20*k]]),(W,H)),(0,0),11*k)
    res=af*(1-0.45*sombra*mad*(1-novo))[...,None]
    res[:,x0:x1+1]=res[:,x0:x1+1]*(1-w[...,None])+wi*w[...,None]
    return np.clip(res+0.5,0,255).astype(np.uint8)
