# 34015: puff abaixado 15 px (escolhido) nas 7 cores. mascara e fundo preenchido sao os mesmos do Bege. arquivos NOVOS em _novas
import cv2,numpy as np,glob,os
import preencher as P
_o=P.preencher; cache={}
def uma(img,alvo,proibido,*a,**k):
    if 'r' not in cache: cache['r']=_o(img,alvo,proibido,*a,**k); cache['a']=alvo.copy()
    assert (cache['a']==alvo).all(); return cache['r']
P.preencher=uma
from descer_amb import descer
S='C:/Users/USER/AppData/Local/Temp/claude/f9c9311b7dccd06d/df93910e-fdbb-4689-90ee-e6f1a0d88033/scratchpad/base_mm30/'
d=glob.glob('W:/2026/Corre*/_site/*/34015 *')[0].replace(chr(92),'/')+'/_novas/'
al=cv2.imread('m_34015_amb_suave.png',0).astype(np.float32)/255; H,W=al.shape; D=15
src=open('teste_34015.py',encoding='utf-8').read(); fn=src[src.index('def cortina(res):'):src.index('res=cortina(res)')]
l=[]
for c in ('Bege','Azul-Marinho','Preto','Marrom','Grafite','Cinza','Marrom-Rato'):
    f=d+('Bege_ambiente_runky8lq5_1_v1.png' if c=='Bege' else c+'_ambiente_recolor_rcmwdv_v1.jpg')
    orig=cv2.imdecode(np.fromfile(f,np.uint8),1); n=orig.shape[0]
    a=orig if n==H else cv2.resize(orig,(W,H),interpolation=cv2.INTER_CUBIC)
    r=descer(a,al,D,1200,retalhos=True,pes=(900,1240,1500,1440))
    g={'cv2':cv2,'np':np,'al':al,'a':a,'W':W,'H':H,'D':D}; exec(fn,g); r=g['cortina'](r)
    if n!=H:
        mud=cv2.dilate((np.abs(r.astype(int)-a).max(2)>2).astype(np.uint8),np.ones((5,5),np.uint8)).astype(np.float32)
        mud=cv2.resize(mud,(n,n),interpolation=cv2.INTER_AREA)[...,None]
        r=np.clip(orig*(1-mud)+cv2.resize(r,(n,n),interpolation=cv2.INTER_AREA)*mud+0.5,0,255).astype(np.uint8)
    alvo=d+c+'_ambiente_abaixado_v1.png'; assert not os.path.exists(alvo),alvo
    open(alvo,'xb').write(cv2.imencode('.png',r)[1].tobytes()); print('salvo',c,r.shape,flush=True); l.append((c,cv2.resize(r,(2048,2048),interpolation=cv2.INTER_CUBIC)))
x=cv2.imread(S+'34015_amb_descido_15.png'); print('Bege x aprovado',int(np.abs(x.astype(int)-l[0][1]).max()))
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
grade(600,(slice(None),slice(None)),'34015_amb_cores.jpg')
grade(520,(slice(880,1700),slice(620,1620)),'34015_amb_cores_zoom.jpg')
