# aplica o assento alongado (55 px, aprovado) nos 7 ambientes da 50990. salva arquivos NOVOS em _novas (nunca sobrescreve) + folhas
import cv2, numpy as np, glob, os
src=open('alongar_amb.py',encoding='utf-8').read()
cab=src[:src.index('a=ler(d+')]; corpo=src[src.index('# borda de baixo'):src.index('Ds=[int')]
exec(cab)
fila_=[]
for cor in ('Bege','Azul-Marinho','Cinza','Grafite','Marrom','Marrom-Rato','Preto'):
    a=ler(d+'/_novas/'+cor+'_ambiente_sala_v1.jpg'); H,W=a.shape[:2]
    g=dict(globals()); g.update(a=a,H=H,W=W,af=a.astype(np.float32),m=ler('../ambiente_padrao_50990/masc_amb_suave.png',0).astype(np.float32)/255)
    exec(corpo,g); r=g['alongar'](55)
    alvo=d+'/_novas/'+cor+'_ambiente_alongado_v1.jpg'; assert not os.path.exists(alvo),alvo
    open(alvo,'xb').write(cv2.imencode('.jpg',r,[1,95])[1].tobytes()); print('salvo',os.path.basename(alvo),flush=True)
    fila_.append((cor,r))
def q(i,t,h):
    i=cv2.resize(i,(int(i.shape[1]*h/i.shape[0]),h),interpolation=cv2.INTER_AREA); f=np.full((h+44,i.shape[1],3),255,np.uint8); f[44:]=i
    cv2.putText(f,t,(12,30),0,0.8,(0,0,0),2,cv2.LINE_AA); return f
def fila(l):
    o=[]
    for c in l: o+=[c,np.full((c.shape[0],8,3),60,np.uint8)]
    return np.hstack(o[:-1])
def grade(h,corte):
    t=[q(i[corte],n,h) for n,i in fila_]
    while len(t)%4: t.append(np.full_like(t[0],255))
    a,b=fila(t[:4]),fila(t[4:]); return np.vstack([a,np.full((8,a.shape[1],3),60,np.uint8),b])
cv2.imwrite(S+'50990_amb_cores_alongadas.jpg',grade(640,(slice(None),slice(None))),[1,93])
cv2.imwrite(S+'50990_amb_cores_zoom.jpg',grade(560,(slice(950,1850),slice(350,1600))),[1,93])
x=ler(S+'50990_amb_alongado_55.jpg'); print('Bege igual ao aprovado: dif max',int(np.abs(x.astype(int)-ler(d+'/_novas/Bege_ambiente_alongado_v1.jpg')).max()))
