# grava os 3 ambientes da 125330 como arquivos NOVOS em _novas e faz a folha
import cv2,numpy as np,glob,os
S='C:/Users/USER/AppData/Local/Temp/claude/f9c9311b7dccd06d/df93910e-fdbb-4689-90ee-e6f1a0d88033/scratchpad/base_mm30/'
d=glob.glob('W:/2026/Corre*/_site/*/125330 *')[0].replace(chr(92),'/')+'/_novas/'
l=[]
for c in ('Bege','Verde','Whisky'):
    f=S+'125330_amb_pes%s.png'%('' if c=='Bege' else '_'+c); r=cv2.imread(f); alvo=d+c+'_ambiente_pes_v1.png'; assert not os.path.exists(alvo),alvo
    open(alvo,'xb').write(open(f,'rb').read()); print('salvo',c,r.shape); l.append((c,cv2.resize(r,(2048,2048),interpolation=cv2.INTER_CUBIC)))
def q(i,t,h):
    i=cv2.resize(i,(int(i.shape[1]*h/i.shape[0]),h),interpolation=cv2.INTER_AREA); f=np.full((h+44,i.shape[1],3),255,np.uint8); f[44:]=i
    cv2.putText(f,t,(12,30),0,0.8,(0,0,0),2,cv2.LINE_AA); return f
def fila(v):
    o=[]
    for c in v: o+=[c,np.full((c.shape[0],8,3),60,np.uint8)]
    return np.hstack(o[:-1])
g=fila([q(i,c,700) for c,i in l]); z=fila([q(i[1150:1800,150:1500],c,400) for c,i in l]); z=cv2.resize(z,(g.shape[1],int(z.shape[0]*g.shape[1]/z.shape[1])),interpolation=cv2.INTER_AREA)
cv2.imwrite(S+'125330_amb_cores.jpg',np.vstack([g,np.full((8,g.shape[1],3),60,np.uint8),z]),[1,94])
cv2.imwrite(S+'ver_desc.jpg',np.vstack([i[1150:1800,150:1500] for c,i in l[1:]]))
