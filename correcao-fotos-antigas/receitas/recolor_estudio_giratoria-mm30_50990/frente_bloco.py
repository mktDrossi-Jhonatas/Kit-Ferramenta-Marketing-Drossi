# tira a emenda horizontal da frente do assento (herdada do capitone): o assento vira um bloco unico, como no anuncio
import numpy as np,cv2
from PIL import Image
from scipy.ndimage import median_filter,map_coordinates,gaussian_filter1d
S='C:/Users/USER/AppData/Local/Temp/claude/f9c9311b7dccd06d/df93910e-fdbb-4689-90ee-e6f1a0d88033/scratchpad/m50990/'
im=np.array(Image.open(open('saida_frente45.txt',encoding='utf-8').read().strip()).convert('RGB')).astype(np.float32);H,W=im.shape[:2]
p=np.array([(433,1159),(513,1180),(647,1205),(780,1228),(913,1253),(1047,1278),(1147,1297),(1187,1308)],float)
c=np.polyfit(p[:,0],p[:,1],3);xs=np.arange(440,1181);L=im.mean(2)
of=np.arange(-9,9.1,0.5);pr=map_coordinates(L,[np.polyval(c,xs)[None,:]+of[:,None],np.tile(xs,(len(of),1)).astype(float)],order=1)
y0=np.polyval(c,xs)+of[pr.argmin(0)];c=np.polyfit(xs,median_filter(y0,41),5)
x0,x1=425,1232;X=np.arange(x0,x1);yc=np.polyval(c,np.clip(X,440,1190))+np.where(X>1190,(X-1190)*0.2,0)
cima,baixo=34,28      # faixa refeita acima/abaixo da emenda
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
Y=np.interp(xx,X,yc);t=(yy-(Y-cima))/(cima+baixo)
baixa=cv2.GaussianBlur(im,(0,0),2.0)
def borda(off):
    v=np.stack([map_coordinates(baixa[...,k],[yc+off,X.astype(float)],order=1) for k in range(3)],-1)
    v=median_filter(v,size=(9,1));return gaussian_filter1d(v,5,axis=0)
a,b=borda(-cima-2),borda(baixo+2)
ix=np.clip(xx.astype(int)-x0,0,len(X)-1);u=np.clip(t,0,1)[...,None]
novo=a[ix]*(1-u)+b[ix]*u
# grao do proprio suede, de um trecho liso
g=im[1120:1160,640:900];g=g-cv2.GaussianBlur(g,(0,0),1.6);g=cv2.copyMakeBorder(g,0,H-40,0,W-260,cv2.BORDER_REFLECT)
novo=novo+g*0.95
m=((yy>=Y-cima)&(yy<=Y+baixo)&(xx>=x0)&(xx<x1)).astype(np.float32);m=cv2.GaussianBlur(m,(0,0),4)*np.clip((xx-x0)/18,0,1)*np.clip((1174-xx)/16,0,1)
out=im*(1-m[...,None])+novo*m[...,None]
# canto direito: continua a costura vertical da ponta do assento para baixo, copiando o trecho logo acima ao longo dela
dx,dy=-3.0,72.0       # deslocamento ao longo da costura
src=np.stack([map_coordinates(im[...,k],[yy-dy,xx-dx],order=1,mode='nearest') for k in range(3)],-1)
poly=np.array([(1163,1258),(1222,1262),(1222,1330),(1163,1328)],np.int32)
q=np.zeros((H,W),np.float32);cv2.fillPoly(q,[poly],1.0);q=cv2.GaussianBlur(q,(0,0),5)
tom=cv2.GaussianBlur(out,(0,0),14)-cv2.GaussianBlur(src,(0,0),14)
out=out*(1-q[...,None])+(src+tom*0.6)*q[...,None]
out=np.clip(out,0,255)
Image.fromarray(np.round(out).astype(np.uint8)).save(S+'frente_bloco.jpg',quality=95,subsampling=0)
b_=Image.fromarray(np.round(out).astype(np.uint8))
b_.crop((380,1060,1660,1420)).resize((1920,540),Image.LANCZOS).save(S+'zoom.jpg',quality=95)
