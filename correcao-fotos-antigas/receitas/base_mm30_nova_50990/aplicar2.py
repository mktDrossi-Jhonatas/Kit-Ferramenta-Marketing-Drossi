# 125066 Verde/Whisky refeitas com mascara propria (v2) e teste das costas 31037
import cv2,numpy as np,glob,os,json
from abaixar import abaixar
S='C:/Users/USER/AppData/Local/Temp/claude/f9c9311b7dccd06d/df93910e-fdbb-4689-90ee-e6f1a0d88033/scratchpad/base_mm30/'
F=json.load(open('costas_fontes.json',encoding='utf-8'))
ler=lambda p:cv2.imdecode(np.fromfile(p,np.uint8),1)
msk=lambda t:cv2.imread('m_%s_suave.png'%t,0).astype(np.float32)/255
d=glob.glob('W:/2026/Corre*/_site/*/125066 *')[0].replace(chr(92),'/')+'/_novas/'
l=[('Bege',ler(d+'Bege_costas45_abaixada_v1.png'))]
for c in ('Verde','Whisky'):
    r=abaixar(ler(F['elisa-20|'+c]),msk('125066_costas_'+c),30); alvo=d+c+'_costas45_abaixada_v2.png'; assert not os.path.exists(alvo)
    open(alvo,'xb').write(cv2.imencode('.png',r)[1].tobytes()); l.append((c,r)); print('salvo',c,'v2')
def q(i,t,h):
    i=cv2.resize(i,(int(i.shape[1]*h/i.shape[0]),h),interpolation=cv2.INTER_CUBIC if h>i.shape[0] else cv2.INTER_AREA); f=np.full((h+44,i.shape[1],3),255,np.uint8); f[44:]=i
    cv2.putText(f,t,(12,30),0,0.8,(0,0,0),2,cv2.LINE_AA); return f
def fila(v):
    o=[]
    for c in v: o+=[c,np.full((c.shape[0],8,3),60,np.uint8)]
    return np.hstack(o[:-1])
def duas(l,nome):
    a=fila([q(i,c,700) for c,i in l]); z=fila([q(i[540:820,300:800],c,392) for c,i in l]); z=cv2.resize(z,(a.shape[1],int(z.shape[0]*a.shape[1]/z.shape[1])))
    cv2.imwrite(S+nome,np.vstack([a,np.full((8,a.shape[1],3),60,np.uint8),z]),[1,94])
duas(l,'125066_costas_cores.jpg')
# topo ampliado, para ver rastros da posicao antiga
cv2.imwrite(S+'125066_topos.jpg',np.vstack([i[60:330,40:984] for c,i in l]))
a=ler(F['elisa-2|Bege']); t=[('Atual',a)]
for D in (30,): r=abaixar(a,msk('31037_costas'),D); cv2.imwrite(S+'31037_costas_abaixada_%d.png'%D,r); t.append(('Abaixada %d px'%D,r))
duas(t,'31037_costas_teste.jpg'); cv2.imwrite(S+'31037_topo.jpg',r[60:330,40:984])
