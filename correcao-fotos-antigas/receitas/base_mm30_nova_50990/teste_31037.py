import cv2,numpy as np,json
from abaixar import abaixar
S='C:/Users/USER/AppData/Local/Temp/claude/f9c9311b7dccd06d/df93910e-fdbb-4689-90ee-e6f1a0d88033/scratchpad/base_mm30/'
F=json.load(open('costas_fontes.json',encoding='utf-8'))
m=cv2.imread('m_31037_costas_suave.png',0).astype(np.float32)/255
ler=lambda p:cv2.imdecode(np.fromfile(p,np.uint8),1)
a=ler(F['elisa-2|Bege']); r=abaixar(a,m,30,folga=9); cv2.imwrite(S+'31037_costas_abaixada_30.png',r)
def q(i,t,h):
    i=cv2.resize(i,(int(i.shape[1]*h/i.shape[0]),h),interpolation=cv2.INTER_CUBIC if h>i.shape[0] else cv2.INTER_AREA); f=np.full((h+44,i.shape[1],3),255,np.uint8); f[44:]=i
    cv2.putText(f,t,(12,30),0,0.8,(0,0,0),2,cv2.LINE_AA); return f
def fila(v):
    o=[]
    for c in v: o+=[c,np.full((c.shape[0],8,3),60,np.uint8)]
    return np.hstack(o[:-1])
l=[('Atual',a),('Abaixada 30 px',r)]
x=fila([q(i,c,700) for c,i in l]); z=fila([q(i[540:820,300:800],c,392) for c,i in l]); z=cv2.resize(z,(x.shape[1],int(z.shape[0]*x.shape[1]/z.shape[1])))
cv2.imwrite(S+'31037_costas_teste.jpg',np.vstack([x,np.full((8,x.shape[1],3),60,np.uint8),z]),[1,94])
t=r[60:330,40:984].astype(np.float32)
cv2.imwrite(S+'31037_topo.jpg',np.vstack([r[60:330,40:984],np.clip((t-235)*6+128,0,255).astype(np.uint8)]))
