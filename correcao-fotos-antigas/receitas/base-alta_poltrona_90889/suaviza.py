# suaviza rugas (faixa media) da v2 mantendo grao fino, costuras fortes e a luz geral
import cv2, numpy as np, glob, os
S='C:/Users/USER/AppData/Local/Temp/claude/24e6ce73db33f066/58790aa4-2b5c-4086-ac1d-2a88d482fac1/scratchpad/'
src=glob.glob('W:/2026/Dmov/*/Marisa/90889*/_novas/Bege_frente45_pe-ferro-alta_branco_v4.png')[0]
a=cv2.imdecode(np.fromfile(src,np.uint8),1).astype(np.float32)
lab=cv2.cvtColor(a/255,cv2.COLOR_BGR2LAB); L=lab[...,0]
# estofado: creme (croma) sem fundo nem ferro
chroma=np.hypot(lab[...,1],lab[...,2])
m=((chroma>9)&(L>35)).astype(np.uint8)
m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((15,15),np.uint8))
n,l,st,_=cv2.connectedComponentsWithStats(m)
m=np.isin(l,[i for i in range(1,n) if st[i,4]>20000]).astype(np.float32)
def blur(x,s,w): return cv2.GaussianBlur(x*w,(0,0),s)/(cv2.GaussianBlur(w,(0,0),s)+1e-6)
# costuras e juncoes: bordas fortes ficam protegidas
g=cv2.GaussianBlur(L,(0,0),2)
mag=np.hypot(cv2.Sobel(g,cv2.CV_32F,1,0),cv2.Sobel(g,cv2.CV_32F,0,1))/8
strong=cv2.dilate((mag>3.6).astype(np.uint8),np.ones((7,7),np.uint8))
w=m*(1-strong.astype(np.float32)); w=cv2.erode(w,np.ones((3,3),np.uint8))
mid=blur(L,1.8,w)-blur(L,38,w)
soft=cv2.GaussianBlur(cv2.erode(w,np.ones((7,7),np.uint8)),(0,0),5)*m
mid=np.clip(mid,-9,9)
lab[...,0]=np.clip(L-0.93*mid*soft,0,100)
for k in (1,2): lab[...,k]=lab[...,k]+(blur(lab[...,k],22,m)-lab[...,k])*0.9*cv2.GaussianBlur(cv2.erode(m,np.ones((9,9),np.uint8)),(0,0),4)*m
o=cv2.cvtColor(lab,cv2.COLOR_LAB2BGR)*255
o=np.where((m>0)[...,None],o,a)
o=np.clip(o,0,255).round().astype(np.uint8)
dst=src.replace('branco_v4','suave_v7'); assert not os.path.exists(dst)
cv2.imencode('.png',o)[1].tofile(dst)
H,W=a.shape[:2]
def lab_(im,t): im=im.copy(); cv2.putText(im,t,(20,60),0,1.8,(0,0,0),3,cv2.LINE_AA); return im
b=(250,750,1450,1600)
cv2.imwrite(S+'889_suave.jpg',np.vstack([np.hstack([lab_(cv2.resize(o,(1200,1200)),'suavizada'),lab_(cv2.resize(a.astype(np.uint8),(1200,1200)),'antes')]),
 np.hstack([o[b[1]:b[3],b[0]:b[2]],a.astype(np.uint8)[b[1]:b[3],b[0]:b[2]]])]),[1,92])
