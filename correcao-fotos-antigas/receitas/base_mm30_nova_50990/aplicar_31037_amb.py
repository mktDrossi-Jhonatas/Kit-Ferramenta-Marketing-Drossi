# 31037 ambiente: poltrona descida 30 px (escolhido) nas 7 cores. fundo preenchido calculado no Bege. arquivos NOVOS em _novas
import cv2,numpy as np,glob,os,sys
src=open('teste_31037_amb.py',encoding='utf-8').read()
ini=src.index('import preencher as P'); fim=src.index("S='C:")
sys.argv=['x','30']; exec(src[ini:fim])          # preenchimento parede/folhagem
cheio=P.preencher; cache={}
def uma(img,alvo,proibido,*a,**k):
    if 'r' not in cache: cache['r']=cheio(img,alvo,proibido,*a,**k); cache['a']=alvo.copy()
    assert (cache['a']==alvo).all(); return cache['r']
P.preencher=uma
S='C:/Users/USER/AppData/Local/Temp/claude/f9c9311b7dccd06d/df93910e-fdbb-4689-90ee-e6f1a0d88033/scratchpad/base_mm30/'
d=glob.glob('W:/2026/Corre*/_site/*/31037 *')[0].replace(chr(92),'/')+'/_novas/'
al=cv2.imread('m_31037_amb_suave.png',0).astype(np.float32)/255; H,W=al.shape; D=30
bloco=src[src.index('t_=cv2.dilate'):src.index('res=descer(a,al,D,1380,')]; exec(bloco)
l=[]; g=lambda i:cv2.cvtColor(i,cv2.COLOR_BGR2GRAY).astype(np.float32); ref=None
for c in ('Bege','Azul-Marinho','Marrom','Preto','Grafite','Cinza','Marrom-Rato'):
    f=d+('Bege_ambiente_runr4tYY4_1_v1.png' if c=='Bege' else c+'_ambiente_recolor_rcmwe0_v3.jpg')
    orig=cv2.imdecode(np.fromfile(f,np.uint8),1); n=orig.shape[0]
    a=orig if n==H else cv2.resize(orig,(W,H),interpolation=cv2.INTER_CUBIC)
    if ref is None: ref=a
    else:
        for nm,(y0,y1,x0,x1) in dict(pes=(1450,1750,850,1750),parede=(300,700,1100,1900)).items():
            (dx,dy),r_=cv2.phaseCorrelate(g(ref[y0:y1,x0:x1]),g(a[y0:y1,x0:x1])); assert abs(dx)<0.6 and abs(dy)<0.6,(c,nm,dx,dy)
    r=descer(a,al,D,1380,retalhos=True,pes=(850,1400,1750,1800))
    if n!=H:
        mud=cv2.dilate((np.abs(r.astype(int)-a).max(2)>2).astype(np.uint8),np.ones((5,5),np.uint8)).astype(np.float32)
        mud=cv2.resize(mud,(n,n),interpolation=cv2.INTER_AREA)[...,None]
        r=np.clip(orig*(1-mud)+cv2.resize(r,(n,n),interpolation=cv2.INTER_AREA)*mud+0.5,0,255).astype(np.uint8)
    alvo=d+c+'_ambiente_descido_v1.png'; assert not os.path.exists(alvo),alvo
    open(alvo,'xb').write(cv2.imencode('.png',r)[1].tobytes()); print('salvo',c,r.shape,flush=True); l.append((c,cv2.resize(r,(2048,2048),interpolation=cv2.INTER_CUBIC)))
x=cv2.imread(S+'31037_amb_descido_30.png'); print('Bege x escolhido',int(np.abs(x.astype(int)-l[0][1]).max()))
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
grade(600,(slice(None),slice(None)),'31037_amb_cores.jpg')
grade(560,(slice(600,1750),slice(550,1850)),'31037_amb_cores_zoom.jpg')
