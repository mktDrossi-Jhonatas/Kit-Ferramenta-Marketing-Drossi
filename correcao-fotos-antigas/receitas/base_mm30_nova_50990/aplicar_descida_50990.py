# aplica a poltrona descida (Bege aprovado) nas 7 cores; o fundo reconstruido e o mesmo em todas (calculado uma vez). arquivos NOVOS
import cv2,numpy as np,os
import preencher as P
_orig=P.preencher; cache={}
def uma_vez(img,alvo,proibido,*a,**k):
    if 'r' not in cache: cache['r']=_orig(img,alvo,proibido,*a,**k); cache['alvo']=alvo.copy()
    assert (cache['alvo']==alvo).all(); return cache['r']
P.preencher=uma_vez
from descer_50990 import fazer,d,S
l=[]
for cor in ('Bege','Azul-Marinho','Cinza','Grafite','Marrom','Marrom-Rato','Preto'):
    a,r,occ,el=fazer(cor)
    alvo=d+cor+'_ambiente_descido_v2.jpg'; assert not os.path.exists(alvo),alvo
    open(alvo,'xb').write(cv2.imencode('.jpg',r,[1,95])[1].tobytes()); print('salvo',os.path.basename(alvo),flush=True); l.append((cor,r))
x=cv2.imread(S+'50990_amb_descida_55.png'); print('Bege x aprovado: dif media',round(float(np.abs(x.astype(int)-l[0][1]).mean()),2))
def q(i,t,h):
    i=cv2.resize(i,(int(i.shape[1]*h/i.shape[0]),h),interpolation=cv2.INTER_AREA); f=np.full((h+44,i.shape[1],3),255,np.uint8); f[44:]=i
    cv2.putText(f,t,(12,30),0,0.8,(0,0,0),2,cv2.LINE_AA); return f
def fila(v):
    o=[]
    for c in v: o+=[c,np.full((c.shape[0],8,3),60,np.uint8)]
    return np.hstack(o[:-1])
def grade(h,corte,nome):
    t=[q(i[corte],c,h) for c,i in l]
    while len(t)%4: t.append(np.full_like(t[0],255))
    a,b=fila(t[:4]),fila(t[4:]); cv2.imwrite(S+nome,np.vstack([a,np.full((8,a.shape[1],3),60,np.uint8),b]),[1,93])
grade(640,(slice(None),slice(None)),'50990_amb_descidos.jpg')
grade(520,(slice(750,1650),slice(350,1600)),'50990_amb_descidos_zoom.jpg')
