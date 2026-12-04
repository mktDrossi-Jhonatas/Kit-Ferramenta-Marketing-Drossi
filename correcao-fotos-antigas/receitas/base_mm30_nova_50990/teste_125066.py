import cv2,numpy as np,glob
from abaixar import abaixar
S='C:/Users/USER/AppData/Local/Temp/claude/f9c9311b7dccd06d/df93910e-fdbb-4689-90ee-e6f1a0d88033/scratchpad/base_mm30/'
d=glob.glob('W:/2026/Corre*/_site/*/125066 *')[0].replace(chr(92),'/')+'/'
a=cv2.imdecode(np.fromfile(d+'_novas/Bege_costas45_baseMM30_v1.png',np.uint8),1)
m=cv2.imread('m_125066_costas_suave.png',0).astype(np.float32)/255
l=[('Atual',a)]
for D in (30,40):
    r=abaixar(a,m,D); cv2.imwrite(S+'125066_costas_abaixada_%d.png'%D,r); l.append(('Abaixada %d px'%D,r))
def q(i,t,h):
    i=cv2.resize(i,(int(i.shape[1]*h/i.shape[0]),h),interpolation=cv2.INTER_CUBIC if h>i.shape[0] else cv2.INTER_AREA); f=np.full((h+44,i.shape[1],3),255,np.uint8); f[44:]=i
    cv2.putText(f,t,(12,30),0,0.8,(0,0,0),2,cv2.LINE_AA); return f
def fila(v):
    o=[]
    for c in v: o+=[c,np.full((c.shape[0],8,3),60,np.uint8)]
    return np.hstack(o[:-1])
cv2.imwrite(S+'125066_costas_comparar.jpg',fila([q(i,t,760) for t,i in l]),[1,94])
cv2.imwrite(S+'125066_costas_zoom.jpg',fila([q(i[540:820,300:800],t,420) for t,i in l]),[1,94])
