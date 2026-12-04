# ambiente: alonga so a parte de baixo do assento para cobrir a uniao da madeira. uso: python alongar_amb.py D1 D2 ...
import cv2, numpy as np, glob, sys
from scipy.ndimage import map_coordinates, gaussian_filter1d, median_filter
S='C:/Users/USER/AppData/Local/Temp/claude/f9c9311b7dccd06d/df93910e-fdbb-4689-90ee-e6f1a0d88033/scratchpad/base_mm30/'
def ler(p,f=1): return cv2.imdecode(np.fromfile(p,np.uint8),f)
d=glob.glob('W:/2026/Corre*/_site/*/50990 *')[0].replace(chr(92),'/')
a=ler(d+'/_novas/Bege_ambiente_sala_v1.jpg'); H,W=a.shape[:2]; af=a.astype(np.float32)
m=ler('../ambiente_padrao_50990/masc_amb_suave.png',0).astype(np.float32)/255
# borda de baixo do estofado, coluna a coluna
bin_=m>0.5
cols=np.where((bin_[int(H*0.55):].sum(0)>0))[0]; x0,x1=cols.min(),cols.max()
b=np.array([np.where(bin_[:,x])[0].max()+0.5 if bin_[:,x].any() else 0 for x in range(x0,x1+1)])
print('assento: colunas',x0,x1,'borda y',int(b.min()),int(b.max()))
A=200.0
# a mesa esconde parte do braco: usa so o trecho de estofado abaixo dela; colunas que terminam na mesa ficam intactas
alt=np.zeros(len(b))
for k,x in enumerate(range(x0,x1+1)):
    y=np.where(bin_[:,x])[0]
    if len(y): alt[k]=np.split(y,np.where(np.diff(y)>1)[0]+1)[-1].size
valida=(b>1290)
lim=np.clip(alt-4,40,A)
Ax=np.minimum(gaussian_filter1d(lim,6),lim)
Y,X=np.mgrid[0:H,x0:x1+1].astype(np.float64)
def alongar(D):
    bb=b[None,:]; y0=bb-Ax[None,:]
    zona=(Y>y0)&(Y<=bb+D+3)&valida[None,:]
    ys=np.where(zona,y0+(Y-y0)*Ax[None,:]/(Ax[None,:]+D),Y)
    wm=map_coordinates(m,[ys,X],order=1)
    wi=np.stack([map_coordinates(af[...,k],[ys,X],order=3,mode='nearest') for k in range(3)],-1)
    orig=m[:,x0:x1+1]
    # so mexe onde ja era estofado ou na extensao abaixo da borda (nao passa por cima da mesa)
    pode=zona&((orig>0.02)|(Y>bb-12))
    w=np.where(pode,wm,0.0)
    res=af.copy(); sub=res[:,x0:x1+1]
    novo_m=m.copy(); novo_m[:,x0:x1+1]=np.maximum(orig,w)
    # sombra do assento sobre a madeira, logo abaixo da nova borda
    lab=cv2.cvtColor(af/255,cv2.COLOR_BGR2LAB)
    mad=((np.hypot(lab[...,1],lab[...,2])>24)&(lab[...,0]<68)&(m<0.1)).astype(np.float32); mad[:int(H*0.6)]=0
    mad=cv2.GaussianBlur(mad,(0,0),1.0)
    desce=cv2.warpAffine(novo_m,np.float32([[1,0,0],[0,1,20]]),(W,H))
    sombra=cv2.GaussianBlur(desce,(0,0),11)
    res*=(1-0.45*sombra*mad*(1-novo_m))[...,None]
    sub=res[:,x0:x1+1]
    res[:,x0:x1+1]=sub*(1-w[...,None])+wi*w[...,None]
    return np.clip(res+0.5,0,255).astype(np.uint8)
Ds=[int(v) for v in sys.argv[1:]]
saidas=[('Atual',a)]
for D in Ds:
    r=alongar(D); cv2.imwrite(S+'50990_amb_alongado_%d.jpg'%D,r,[1,95]); saidas.append(('Alongado %d px'%D,r))
def q(i,t,h):
    i=cv2.resize(i,(int(i.shape[1]*h/i.shape[0]),h),interpolation=cv2.INTER_AREA); f=np.full((h+50,i.shape[1],3),255,np.uint8); f[50:]=i
    cv2.putText(f,t,(14,35),0,0.9,(0,0,0),2,cv2.LINE_AA); return f
def fila(l):
    o=[]
    for c in l: o+=[c,np.full((c.shape[0],10,3),60,np.uint8)]
    return np.hstack(o[:-1])
cv2.imwrite(S+'50990_amb_alongar_comparar.jpg',fila([q(i,t,800) for t,i in saidas]),[1,93])
cv2.imwrite(S+'50990_amb_alongar_zoom.jpg',fila([q(i[int(H*.55):int(H*.95),int(W*.2):int(W*.8)],t,560) for t,i in saidas]),[1,93])
