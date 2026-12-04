# 125066: costas abaixadas 30 px (aprovado) nas 3 cores; arquivos NOVOS em _novas + folha
import cv2,numpy as np,glob,os
from abaixar import abaixar
S='C:/Users/USER/AppData/Local/Temp/claude/f9c9311b7dccd06d/df93910e-fdbb-4689-90ee-e6f1a0d88033/scratchpad/base_mm30/'
d=glob.glob('W:/2026/Corre*/_site/*/125066 *')[0].replace(chr(92),'/')+'/_novas/'
m=cv2.imread('m_125066_costas_suave.png',0).astype(np.float32)/255
l=[]
for c in ('Bege','Verde','Whisky'):
    a=cv2.imdecode(np.fromfile(d+c+'_costas45_baseMM30_v1.png',np.uint8),1); r=abaixar(a,m,30)
    alvo=d+c+'_costas45_abaixada_v1.png'; assert not os.path.exists(alvo),alvo
    open(alvo,'xb').write(cv2.imencode('.png',r)[1].tobytes()); print('salvo',c); l.append((c,r))
def q(i,t,h):
    i=cv2.resize(i,(int(i.shape[1]*h/i.shape[0]),h),interpolation=cv2.INTER_CUBIC if h>i.shape[0] else cv2.INTER_AREA); f=np.full((h+44,i.shape[1],3),255,np.uint8); f[44:]=i
    cv2.putText(f,t,(12,30),0,0.8,(0,0,0),2,cv2.LINE_AA); return f
def fila(v):
    o=[]
    for c in v: o+=[c,np.full((c.shape[0],8,3),60,np.uint8)]
    return np.hstack(o[:-1])
a_=fila([q(i,c,700) for c,i in l]); z=fila([q(i[540:820,300:800],c,392) for c,i in l]); z=cv2.resize(z,(a_.shape[1],int(z.shape[0]*a_.shape[1]/z.shape[1])))
cv2.imwrite(S+'125066_costas_cores.jpg',np.vstack([a_,np.full((8,a_.shape[1],3),60,np.uint8),z]),[1,94])
