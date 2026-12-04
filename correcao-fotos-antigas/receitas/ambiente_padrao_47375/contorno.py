# contorno suave da máscara: tira a escadinha, encosta na borda real da foto e redesenha com antisserrilhado
from PIL import Image
import numpy as np, cv2, glob
from scipy.ndimage import gaussian_filter1d, map_coordinates
d=glob.glob('W:/2026/Dmov/Corre*Fotos/Marisa/47375 *')[0]+'/_novas/'
m=np.array(Image.open('masc3.png').convert('L')).astype(np.float32)/255
G=[cv2.GaussianBlur(cv2.cvtColor(np.array(Image.open(d+n).convert('RGB')),cv2.COLOR_RGB2LAB).astype(np.float32),(0,0),0.8) for n in ('Grafite_ambiente_2k_sala3_Elxf3p_v1.png','Bege_ambiente_2k_sala3_puaMvC_v2.png')]
S=4
big=cv2.resize(cv2.GaussianBlur(m,(0,0),1.2),None,fx=S,fy=S,interpolation=cv2.INTER_CUBIC)
cs,h=cv2.findContours((big>0.5).astype(np.uint8),cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE)
out=np.zeros((2048*S,2048*S),np.uint8); pols=[]; furos=[]
for i,c in enumerate(cs):
    if cv2.contourArea(c)<200*S*S: continue
    p=(c[:,0,:].astype(np.float64)+0.5)/S-0.5
    seg=np.r_[0,np.cumsum(np.hypot(*np.diff(np.r_[p,p[:1]],axis=0).T))]; n=int(seg[-1])    # um ponto por pixel
    t=np.linspace(0,seg[-1],n,endpoint=False); q=np.stack([np.interp(t,seg,np.r_[p[:,k],p[0,k]]) for k in (0,1)],1)
    q=gaussian_filter1d(q,3.5,axis=0,mode='wrap')
    tg=gaussian_filter1d(np.roll(q,-3,0)-np.roll(q,3,0),2,axis=0,mode='wrap'); nr=np.stack([tg[:,1],-tg[:,0]],1); nr/=np.maximum(np.linalg.norm(nr,axis=1,keepdims=True),1e-6)
    of=np.arange(-4,4.01,0.5); forca=0
    for img in G:
        pts=q[:,None,:]+nr[:,None,:]*of[None,:,None]
        gr=0
        for ch in range(3):
            a=map_coordinates(img[...,ch],[pts[...,1]+nr[:,None,1]*0.8,pts[...,0]+nr[:,None,0]*0.8],order=1)
            b=map_coordinates(img[...,ch],[pts[...,1]-nr[:,None,1]*0.8,pts[...,0]-nr[:,None,0]*0.8],order=1)
            gr=gr+(a-b)**2
        forca=forca+np.sqrt(gr)
    nota=forca*np.exp(-(of/3.0)**2); k=nota.argmax(1); des=of[k]; conf=np.clip((nota[np.arange(n),k]-8)/25,0,1)
    from scipy.ndimage import median_filter
    des=median_filter(des*conf,15,mode='wrap'); des=gaussian_filter1d(des,5,mode='wrap')
    q2=gaussian_filter1d(q+nr*des[:,None],1.6,axis=0,mode='wrap')
    pi=np.round((q2+0.5)*S*16-8).astype(np.int32)
    (furos if h[0][i][3]>=0 else pols).append(pi)
    print('contorno',len(q),'ajuste médio',round(float(np.abs(des).mean()),2),'máx',round(float(np.abs(des).max()),2))
for p in pols: cv2.fillPoly(out,[p],255,cv2.LINE_8,4)
for p in furos: cv2.fillPoly(out,[p],0,cv2.LINE_8,4)
al=cv2.resize(out,(2048,2048),interpolation=cv2.INTER_AREA).astype(np.float32)/255
al=cv2.GaussianBlur(al,(0,0),0.6)
Image.fromarray(np.round(al*255).astype(np.uint8)).save('masc3_suave.png')
print('area',int((m>0.5).sum()),'->',int((al>0.5).sum()))
