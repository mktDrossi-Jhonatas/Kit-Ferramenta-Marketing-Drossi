# fundo branco por correcao de campo (sem recorte): ajusta o fundo como superficie suave e divide
import cv2, numpy as np, glob, sys
S='C:/Users/USER/AppData/Local/Temp/claude/24e6ce73db33f066/58790aa4-2b5c-4086-ac1d-2a88d482fac1/scratchpad/'
src=glob.glob('W:/2026/Dmov/*/Marisa/90889*/_novas/Bege_frente45_pe-ferro-alta_runYtK2vD_v1.png')[0]
a=cv2.imdecode(np.fromfile(src,np.uint8),1).astype(np.float32); H,W=a.shape[:2]
# produto (grabcut) so para excluir do ajuste e dosar o ganho
sm=cv2.resize(a.astype(np.uint8),(1024,1024))
m=np.zeros((1024,1024),np.uint8); b1=np.zeros((1,65)); f1=np.zeros((1,65))
cv2.grabCut(sm,m,(130,120,770,845),b1,f1,6,cv2.GC_INIT_WITH_RECT)
fg=((m==1)|(m==3)).astype(np.uint8)
n,l,st,_=cv2.connectedComponentsWithStats(fg); fg=(l==1+np.argmax(st[1:,4])).astype(np.uint8)
hull=np.zeros_like(fg); c,_=cv2.findContours(fg,0,2); cv2.fillPoly(hull,[cv2.convexHull(max(c,key=cv2.contourArea))],1)
fg=cv2.resize(fg,(W,H),interpolation=0); hull=cv2.resize(hull,(W,H),interpolation=0)
gray=a.mean(2)
out_h=(cv2.dilate(hull,np.ones((81,81),np.uint8))==0)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); xx=xx/W*2-1; yy=yy/H*2-1
def basis(x,y): return np.stack([x**i*y**j for i in range(6) for j in range(6-i)],-1)
sel=np.zeros((H,W),bool); sel[::8,::8]=True; sel&=out_h
B=basis(xx[sel],yy[sel]); bg=np.zeros_like(a)
full=basis(xx[::4,::4],yy[::4,::4])
for k in range(3):
    v=a[...,k][sel]; w=np.ones_like(v)
    for it in range(6):
        co=np.linalg.lstsq(B*w[:,None],v*w,rcond=None)[0]; r=v-B@co; w=np.where(r<-2,0.15,1.0)
    bg[...,k]=cv2.resize((full@co).astype(np.float32),(W,H))
bg=np.clip(bg,200,255)
gain=255.0/np.maximum(bg-2.0,1)
w=1-0.95*cv2.GaussianBlur(cv2.erode(fg,np.ones((5,5),np.uint8)).astype(np.float32),(0,0),2.5)
o=np.clip(a*(1+(gain-1)*w[...,None]),0,255)
# quase-branco -> 255, so fora do produto
t=np.clip((o.min(2)-236)/11,0,1)*(1-cv2.GaussianBlur(cv2.dilate(fg,np.ones((7,7),np.uint8)).astype(np.float32),(0,0),6))
o=o+(255-o)*t[...,None]
o=o.round().astype(np.uint8)
dst=src.replace('runYtK2vD_v1','branco_v4')
import os
assert not os.path.exists(dst)
cv2.imencode('.png',o)[1].tofile(dst)
for p in [(3,3),(W-4,3),(3,H-4),(W-4,H-4),(W//2,5),(5,H//2),(W-5,H//2)]: print(p,o[p[1],p[0]])
d=np.clip((255-o.astype(float))*12,0,255).astype(np.uint8)
cv2.imwrite(S+'889_branco2.jpg',np.hstack([cv2.resize(o,(1100,1100)),cv2.resize(d,(1100,1100))]))
